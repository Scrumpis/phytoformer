#!/bin/bash --login
#SBATCH --time=72:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=20
#SBATCH --gres=gpu:h200:1
#SBATCH --mem=300G
#SBATCH --job-name=ft_all_subsets
#SBATCH --mail-type=END
#SBATCH --mail-user=john7932@msu.edu
#SBATCH -o "stdout.%x.%j.%N"
#SBATCH -e "stderr.%x.%j.%N"

set -euo pipefail

# === Env ===
module purge
module load Conda/3

# Robust conda activation for non-interactive shells
# (pick ONE of the activation lines that works on your cluster)
eval "$(conda shell.bash hook)"      # recommended on MSU HPCC
conda activate enformer
# or: source activate enformer

export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True

# Debug GPU
nvidia-smi || true
date

# === Paths ===
SUBSETS_DIR="/mnt/gs21/scratch/john7932/enformer/athaliana/evaluation/subsets"
FT_PY="${SUBSETS_DIR}/finetune_enformer_v25.py"

# Find all subset target TSVs and iterate deterministically
mapfile -t TARGET_FILES < <(find "${SUBSETS_DIR}" -maxdepth 1 -type f -name 'tair10_targets_*.txt' ! -name '*_log.txt' | sort)
if [[ ${#TARGET_FILES[@]} -eq 0 ]]; then
  echo "No targets files found under ${SUBSETS_DIR}"; exit 1
fi

echo "Found ${#TARGET_FILES[@]} subsets. First few:"
printf '  - %s\n' "${TARGET_FILES[@]:0:5}"

for TGT in "${TARGET_FILES[@]}"; do
  STEM="${TGT%.txt}"                               # /.../tair10_targets_64_rep3
  OUTDIR="${STEM}"                                 # per-subset dir
  TFR_DIR="${OUTDIR}/tfrecords"
  TRAIN_GLOB="${TFR_DIR}/train-*.tfr"
  VALID_FILE="${TFR_DIR}/valid-0.tfr"
  BASE="$(basename "${OUTDIR}")"
  SAVE_PATH="${OUTDIR}/${BASE}_finetuned_enformer.pth"

  # Count total tracks (rows minus header)
  N_TRACKS=$(awk 'NR>1{c++} END{print c+0}' "${TGT}")

  # Presence checks
  if ! compgen -G "${TRAIN_GLOB}" >/dev/null; then
    echo "❌ Missing train TFRs at ${TRAIN_GLOB}"
    continue
  fi
  if [[ ! -f "${VALID_FILE}" ]]; then
    echo "❌ Missing valid TFR at ${VALID_FILE}"
    continue
  fi

  # Skip if already trained
  if [[ -s "${SAVE_PATH}" ]]; then
    echo "⏩  Skipping $(basename "${TGT}") — checkpoint exists at ${SAVE_PATH}"
    continue
  fi

  echo "=== $(date) ==="
  echo "Subset:     $(basename "${TGT}")"
  echo "Tracks:     ${N_TRACKS}"
  echo "Train glob: ${TRAIN_GLOB}"
  echo "Valid file: ${VALID_FILE}"
  echo "Save path:  ${SAVE_PATH}"

  # Launch fine-tuning directly (no nested srun)
  python -u "${FT_PY}" \
    --train_glob "${TRAIN_GLOB}" \
    --valid_glob "${VALID_FILE}" \
    --num_tracks "${N_TRACKS}" \
    --save_path "${SAVE_PATH}" \
    --batch_size 2 \
    --accum_steps 8 \
    --epochs 100 \
    --patience 8 \
    --min_delta 1e-3 \
    --warmup_steps 5000 \
    --reverse_complement \
    --jitter_bp 3

done

date

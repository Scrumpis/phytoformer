#!/bin/bash --login
#SBATCH --time=3:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=80
#SBATCH --mem=300G
#SBATCH --job-name=basenji_data_serial
#SBATCH --mail-type=END
#SBATCH --mail-user=john7932@msu.edu
#SBATCH -o "stdout.%x.%j.%N"
#SBATCH -e "stderr.%x.%j.%N"

set -euo pipefail
date

FASTA="/mnt/gs21/scratch/john7932/enformer/athaliana/data/GCF_000001735.4_TAIR10.1_genomic_clean.fa"
GAPS="/mnt/gs21/scratch/john7932/enformer/athaliana/data/gaps_tair10_clean.bed"
SIF="/mnt/gs21/scratch/john7932/enformer/athaliana/singularity/basenji-preprocess.sif"

TARGETS_DIR="/mnt/gs21/scratch/john7932/enformer/athaliana/evaluation/subsets"
GLOB="tair10_targets_*.txt"

THREADS="${SLURM_CPUS_PER_TASK:-80}"
export OMP_NUM_THREADS="$THREADS"

echo "Using THREADS=${THREADS}"
echo "Scanning: ${TARGETS_DIR}/${GLOB}"

mapfile -t FILES < <(compgen -G "${TARGETS_DIR}/${GLOB}" | sort)
if [[ ${#FILES[@]} -eq 0 ]]; then
  echo "No targets files found at ${TARGETS_DIR}/${GLOB}"
  exit 1
fi

echo "Found ${#FILES[@]} target file(s). First few:"
printf '  - %s\n' "${FILES[@]:0:5}"

for TARGETS in "${FILES[@]}"; do
  OUTDIR_BASE="${TARGETS%.txt}"
  LOG="${OUTDIR_BASE}_log.txt"

  # If TFRs already exist, skip
  if compgen -G "${OUTDIR_BASE}/tfrecords/*.tfr" > /dev/null; then
    echo "⏩  Skipping $(basename "${TARGETS}") — TFRs already present in ${OUTDIR_BASE}/tfrecords"
    continue
  fi

  # Decide whether to pass --restart based on existing outdir
  RESTART_FLAG=()
  if [[ -d "${OUTDIR_BASE}" ]]; then
    echo "🔁 Outdir exists → using --restart"
    RESTART_FLAG=(--restart)
  fi

  echo "=== $(date) ==="
  echo "Targets:    ${TARGETS}"
  echo "Outdir:     ${OUTDIR_BASE}"
  echo "Log:        ${LOG}"

  echo "🚀 Starting basenji_data.py for $(basename "${TARGETS}")" | tee "${LOG}"

  singularity exec \
    --env PATH=/opt/basenji_minimal:$PATH \
    "${SIF}" \
    python3 /opt/basenji_minimal/basenji_data.py \
      -g "${GAPS}" \
      -l 196608 \
      --snap 128 \
      --stride_train 196608 \
      --stride_test 196608 \
      --local \
      -o "${OUTDIR_BASE}" \
      -p "${THREADS}" \
      -t .1 \
      -v .1 \
      -w 128 \
      -c 40960 \
      "${RESTART_FLAG[@]}" \
      "${FASTA}" \
      "${TARGETS}" | tee -a "${LOG}"

  echo "✅ basenji_data.py finished for $(basename "${TARGETS}")" | tee -a "${LOG}"
  echo "📁 Generated TFRs:" | tee -a "${LOG}"
  find "${OUTDIR_BASE}/tfrecords" -type f -name '*.tfr' -printf "  - %p\n" | tee -a "${LOG}"
done

date

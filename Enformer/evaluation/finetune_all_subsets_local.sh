#!/bin/bash
# Assumes you've already done: conda activate enformer
set -euo pipefail

# === Paths ===
SUBSETS_DIR="/mnt/gs21/scratch/john7932/enformer/athaliana/evaluation/subsets"
FT_PY="/mnt/gs21/scratch/john7932/enformer/athaliana/evaluation/subsets/finetune_enformer_v25.py"

# Optional: show GPU; harmless if no GPU
command -v nvidia-smi >/dev/null && nvidia-smi || true
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True

# Find subset target TSVs
mapfile -t TARGET_FILES < <(compgen -G "${SUBSETS_DIR}/tair10_targets_*.txt" | grep -v '_log\.txt$' | sort)
if [[ ${#TARGET_FILES[@]} -eq 0 ]]; then
  echo "No targets files found under ${SUBSETS_DIR}"
  exit 1
fi

echo "Found ${#TARGET_FILES[@]} subsets. First few:"
printf '  - %s\n' "${TARGET_FILES[@]:0:5}"

for TGT in "${TARGET_FILES[@]}"; do
  STEM="${TGT%.txt}"                         # /.../tair10_targets_64_rep3
  OUTDIR="${STEM}"
  TFR_DIR="${OUTDIR}/tfrecords"
  TRAIN_GLOB="${TFR_DIR}/train-*.tfr"
  VALID_FILE="${TFR_DIR}/valid-0.tfr"

  BASENAME="$(basename "${OUTDIR}")"         # e.g., tair10_targets_64_rep3
  SAVE_PATH="${OUTDIR}/${BASENAME}_finetuned_enformer.pth"

  # Count total tracks (rows minus header)
  N_TRACKS=$(awk 'NR>1{c++} END{print c+0}' "${TGT}")

  # Presence checks
  if ! compgen -G "${TRAIN_GLOB}" >/dev/null; then
    echo "❌ No train TFRs at ${TRAIN_GLOB}; skipping ${BASENAME}"
    continue
  fi
  if [[ ! -f "${VALID_FILE}" ]]; then
    echo "❌ Missing valid TFR at ${VALID_FILE}; skipping ${BASENAME}"
    continue
  fi

  # Skip if already trained
  if [[ -s "${SAVE_PATH}" ]]; then
    echo "⏩  Skipping ${BASENAME} — checkpoint exists at ${SAVE_PATH}"
    continue
  fi

  echo "=== $(date) ==="
  echo "Subset:     ${BASENAME}"
  echo "Tracks:     ${N_TRACKS}"
  echo "Train glob: ${TRAIN_GLOB}"
  echo "Valid file: ${VALID_FILE}"
  echo "Save path:  ${SAVE_PATH}"

  # Launch fine-tuning (plain python; env already active)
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

echo "Done: $(date)"

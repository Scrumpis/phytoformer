#!/usr/bin/env bash
set -euo pipefail

SUBSETS_DIR="/mnt/gs21/scratch/john7932/enformer/athaliana/evaluation/subsets"

mapfile -t TARGET_FILES < <(compgen -G "${SUBSETS_DIR}/tair10_targets_*.txt" | grep -v '_log\.txt$' | sort)

for TGT in "${TARGET_FILES[@]}"; do
  BASENAME="$(basename "${TGT%.txt}")"
  echo "Submitting ${BASENAME}"
  sbatch --export=TARGET_FILE="${TGT}" finetune_subsets.sb
done

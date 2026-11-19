#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$root/../../../.." && pwd)"
parity_root="${PHYTOFORMER_PARITY_ROOT:-/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/conda_vs_singularity_parity}"
sif="${PHYTOFORMER_SIF:-$repo/../enformer-pytorch.sif}"
output_root="$parity_root/singularity_finetune"
singularity exec --nv "$sif" env \
  PYTHON_BIN=/usr/bin/python \
  PHYTOFORMER_SUBSET_OUTPUT_ROOT="$output_root" \
  bash "$repo/reproducibility/protocols/subset_finetune_frozen_preprocessing/run_subset_finetune.sh" \
    --subset tair10_targets_1_rep1 --seed 42 --run-direct

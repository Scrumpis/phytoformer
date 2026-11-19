#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$root/../../../.." && pwd)"
parity_root="${PHYTOFORMER_PARITY_ROOT:-/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/conda_vs_singularity_parity}"
sif="${PHYTOFORMER_SIF:-$repo/../enformer-pytorch.sif}"
output_root="$parity_root/singularity_finetune"
run_dir="$output_root/tair10_targets_1_rep1/run_f6c8c815e811ecdc"
eval_dir="$run_dir/evaluation"
singularity exec --nv "$sif" env \
  PYTHON_BIN=/usr/bin/python \
  PHYTOFORMER_SUBSET_OUTPUT_ROOT="$output_root" \
  PHYTOFORMER_EVAL_OUTDIR="$eval_dir" \
  bash "$repo/reproducibility/protocols/subset_finetune_frozen_preprocessing/evaluate_subset.sh" "$run_dir"
"${PHYTOFORMER_CONDA_PYTHON:-/mnt/home/john7932/anaconda3/envs/enformer/bin/python}" \
  "$root/compare_evaluations.py" \
  --left "/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_frozen_preprocessing/tair10_targets_1_rep1/run_f6c8c815e811ecdc/evaluation_pathfix" \
  --right "$eval_dir" \
  --output-json "$parity_root/full_training_evaluation_comparison.json" \
  --output-md "$parity_root/full_training_evaluation_comparison.md"
"${PHYTOFORMER_CONDA_PYTHON:-/mnt/home/john7932/anaconda3/envs/enformer/bin/python}" \
  "$root/compare_training_runs.py" \
  --conda-run "/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_frozen_preprocessing/tair10_targets_1_rep1/run_f6c8c815e811ecdc" \
  --singularity-run "$run_dir" \
  --output "$parity_root/full_training_trajectory_comparison.json"

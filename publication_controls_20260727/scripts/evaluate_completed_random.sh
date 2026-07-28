#!/usr/bin/env bash
set -euo pipefail
[[ $# -eq 1 ]] || { echo "usage: $0 REPLICATE(1|2|3)" >&2; exit 2; }
rep="$1"
case "$rep" in
  1) run_name=random_full_model_rep1_restart_to_early_stop; seed=42 ;;
  2) run_name=random_full_model_rep2; seed=43 ;;
  3) run_name=random_full_model_rep3; seed=44 ;;
  *) echo "invalid replicate: $rep" >&2; exit 2 ;;
esac
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd "$root/.." && pwd)"
run="$root/runs/$run_name"
checkpoint="$run/train/random_rep${rep}.pth"
[[ -s "$checkpoint" ]] || { echo "missing checkpoint: $checkpoint" >&2; exit 3; }
[[ ! -e "$run/evaluation" ]] || { echo "refusing existing evaluation: $run/evaluation" >&2; exit 3; }
hash="$(sha256sum "$checkpoint" | cut -d' ' -f1)"
image="/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif"
python_bin="/mnt/home/john7932/anaconda3/envs/enformer/bin/python"
base="/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c"
data="/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap"
selected="/mnt/gs21/scratch/john7932/enformer/athaliana/evaluation/subsets/tair10_targets_2_rep${rep}.txt"
singularity exec --nv \
  --bind "$repo:$repo" \
  --bind "/mnt/gs21/scratch/john7932/enformer/athaliana:/mnt/gs21/scratch/john7932/enformer/athaliana" \
  --bind "/mnt/home/john7932/.cache/huggingface:/mnt/home/john7932/.cache/huggingface" \
  --bind "/mnt/home/john7932/anaconda3/envs/enformer:/mnt/home/john7932/anaconda3/envs/enformer" \
  "$image" "$python_bin" -u \
  "$repo/revalidation/evaluate_publication_checkpoint.py" \
  --checkpoint "$checkpoint" --checkpoint-sha256 "$hash" \
  --base-model-dir "$base" \
  --base-model-sha256 99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c \
  --test-glob "$data/tfrecords/test-*.tfr" \
  --statistics "$data/statistics.json" \
  --sequences-bed "$data/sequences.bed" --targets "$data/targets.txt" \
  --selected-targets "$selected" --model-type finetuned \
  --outdir "$run/evaluation" --repo-root "$repo" --batch-size 2 \
  --seed "$seed" --rc-tta --training-amp-mode bf16 \
  --model-selection-statement \
  "Random initialization; validation-selected checkpoint; early stopping reached; test excluded from training and selection." \
  2>&1 | tee "$run/evaluation.log"

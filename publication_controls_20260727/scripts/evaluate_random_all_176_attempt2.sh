#!/usr/bin/env bash
set -euo pipefail
umask 002

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd "$root/.." && pwd)"
run="$root/runs/random_full_model_all_176_seed42_attempt2"
checkpoint="$run/train/random_all_176_seed42.pth"
outdir="$run/evaluation"
log="$run/evaluation_retry.log"
expected_checkpoint_sha="003b06a2bf7b2efe813334f3d26c6498b5c1daa660768ef7e7f2b8678078a081"
base="/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c"
data="/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap"
image="/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif"
python_bin="/mnt/home/john7932/anaconda3/envs/enformer/bin/python"

[[ -s "$checkpoint" ]] || { echo "missing checkpoint: $checkpoint" >&2; exit 3; }
actual_checkpoint_sha="$(sha256sum "$checkpoint" | cut -d' ' -f1)"
[[ "$actual_checkpoint_sha" == "$expected_checkpoint_sha" ]] || {
  echo "checkpoint SHA-256 mismatch: $actual_checkpoint_sha" >&2
  exit 4
}
[[ ! -e "$outdir" ]] || {
  echo "refusing existing evaluation output: $outdir" >&2
  exit 5
}
[[ ! -e "$log" ]] || {
  echo "refusing existing evaluation log: $log" >&2
  exit 5
}

command=(singularity exec --nv
  --bind "$repo:$repo"
  --bind "/mnt/gs21/scratch/john7932/enformer/athaliana:/mnt/gs21/scratch/john7932/enformer/athaliana"
  --bind "/mnt/home/john7932/.cache/huggingface:/mnt/home/john7932/.cache/huggingface"
  --bind "/mnt/home/john7932/anaconda3/envs/enformer:/mnt/home/john7932/anaconda3/envs/enformer"
  "$image" "$python_bin" -u
  "$repo/revalidation/evaluate_publication_checkpoint.py"
  --checkpoint "$checkpoint"
  --checkpoint-sha256 "$expected_checkpoint_sha"
  --base-model-dir "$base"
  --base-model-sha256 "99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c"
  --test-glob "$data/tfrecords/test-*.tfr"
  --statistics "$data/statistics.json"
  --sequences-bed "$data/sequences.bed"
  --targets "$data/targets.txt"
  --model-type finetuned
  --outdir "$outdir"
  --repo-root "$repo"
  --batch-size 2
  --seed 42
  --rc-tta
  --training-amp-mode bf16
  --model-selection-statement
  "Random initialization; all 176 Arabidopsis tracks; validation-selected epoch 63 checkpoint; early stopping triggered at epoch 71; held-out test data excluded from training and model selection.")

{
  echo "start_utc=$(date -u +%FT%TZ)"
  echo "checkpoint_sha256=$actual_checkpoint_sha"
  printf 'command='
  printf '%q ' "${command[@]}"
  echo
} | tee "$log"

"${command[@]}" 2>&1 | tee -a "$log"
echo "completion_utc=$(date -u +%FT%TZ)" | tee -a "$log"

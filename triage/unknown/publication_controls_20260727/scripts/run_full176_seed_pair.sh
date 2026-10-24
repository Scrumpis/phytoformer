#!/usr/bin/env bash
set -euo pipefail
umask 002

[[ $# -eq 2 ]] || { echo "usage: $0 random|pretrained 43|44" >&2; exit 2; }
initialization="$1"
seed="$2"
[[ "$initialization" == "random" || "$initialization" == "pretrained" ]] || {
  echo "initialization must be random or pretrained" >&2; exit 2;
}
[[ "$seed" == "43" || "$seed" == "44" ]] || {
  echo "seed must be 43 or 44" >&2; exit 2;
}

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd "$root/.." && pwd)"
run="$root/runs/${initialization}_full_model_all_176_seed${seed}"
checkpoint="$run/train/${initialization}_all_176_seed${seed}.pth"
log="$run/train/stdout_stderr.log"
image="/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif"
python_bin="/mnt/home/john7932/anaconda3/envs/enformer/bin/python"
base="/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c"
base_weights="$base/pytorch_model.bin"
base_sha="99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c"
data="/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap"

[[ ! -e "$run" ]] || { echo "refusing existing output: $run" >&2; exit 3; }
[[ "$(sha256sum "$base_weights" | cut -d' ' -f1)" == "$base_sha" ]] || {
  echo "base-model SHA-256 mismatch" >&2; exit 4;
}

if [[ "$initialization" == "random" ]]; then
  trainer="$root/scripts/run_random_initialization.py"
  initialization_statement="random_config_only_no_mammalian_weights"
else
  trainer="$repo/finetune/finetune_enformer.py"
  initialization_statement="mammalian_pretrained_snapshot_loaded"
fi

command=(singularity exec --nv
  --bind "$repo:$repo"
  --bind "/mnt/gs21/scratch/john7932/enformer/athaliana:/mnt/gs21/scratch/john7932/enformer/athaliana"
  --bind "/mnt/home/john7932/.cache/huggingface:/mnt/home/john7932/.cache/huggingface"
  --bind "/mnt/home/john7932/anaconda3/envs/enformer:/mnt/home/john7932/anaconda3/envs/enformer"
  "$image" "$python_bin" -u "$trainer"
  --base_model "$base"
  --train_glob "$data/tfrecords/train-*.tfr"
  --valid_glob "$data/tfrecords/valid-*.tfr"
  --save_path "$checkpoint"
  --input_num_tracks 176 --num_tracks 176
  --batch_size 2 --accum_steps 8 --epochs 150 --patience 8
  --min_delta 0.001 --warmup_steps 625 --jitter_bp 3 --seed "$seed"
  --learning-rate 1e-4 --gradient-clip-max-norm 0.2
  --amp-mode bf16 --gradient-diagnostics boundary
  --diagnostics_path "$run/train/diagnostics.jsonl"
  --checkpoint_metadata_path "$run/train/checkpoint_metadata.json"
  --training_summary_path "$run/train/training_summary.json"
  --nonfinite-policy fail)

mkdir -p "$run/train"
{
  echo "start_utc=$(date -u +%FT%TZ)"
  echo "git_commit=$(git -C "$repo" rev-parse HEAD)"
  echo "initialization=$initialization"
  echo "initialization_statement=$initialization_statement"
  echo "seed=$seed"
  echo "input_num_tracks=176"
  echo "num_tracks=176"
  echo "target_indices=ALL"
  echo "base_model_config=$base/config.json"
  echo "base_model_weights=$base_weights"
  echo "base_model_sha256=$base_sha"
  printf 'command='; printf '%q ' "${command[@]}"; echo
} | tee "$log"

"${command[@]}" 2>&1 | tee -a "$log"
grep -Fq "[INFO] Early stopping triggered." "$log" || {
  echo "FAIL: run reached the 150-epoch ceiling without genuine early stopping" | tee -a "$log"
  exit 9
}
sha256sum "$checkpoint" > "$run/train/checkpoint.sha256"
echo "completion_utc=$(date -u +%FT%TZ)" | tee -a "$log"

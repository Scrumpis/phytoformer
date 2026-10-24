#!/usr/bin/env bash
set -euo pipefail
umask 002
[[ $# -ge 1 && $# -le 2 ]] || { echo "usage: $0 REPLICATE(1|2|3) [--plan]" >&2; exit 2; }
rep="$1"
plan=0
if [[ $# -eq 2 ]]; then
  [[ "$2" == "--plan" ]] || { echo "unknown option: $2" >&2; exit 2; }
  plan=1
fi
case "$rep" in
  1) indices="105,70,32,165"; seed=42; run_name="random_full_model_rep1_restart_to_early_stop" ;;
  2) indices="101,175,102,172"; seed=43; run_name="random_full_model_rep2" ;;
  3) indices="39,128,38,52"; seed=44; run_name="random_full_model_rep3" ;;
  *) echo "invalid replicate: $rep" >&2; exit 2 ;;
esac
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd "$root/.." && pwd)"
run="$root/runs/$run_name"
if (( ! plan )); then
  [[ ! -e "$run" ]] || { echo "refusing existing output: $run" >&2; exit 3; }
fi
image="/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif"
python_bin="/mnt/home/john7932/anaconda3/envs/enformer/bin/python"
base="/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c"
data="/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap"
log="$run/train/stdout_stderr.log"
checkpoint="$run/train/random_rep${rep}.pth"
command=(singularity exec --nv
  --bind "$repo:$repo"
  --bind "/mnt/gs21/scratch/john7932/enformer/athaliana:/mnt/gs21/scratch/john7932/enformer/athaliana"
  --bind "/mnt/home/john7932/.cache/huggingface:/mnt/home/john7932/.cache/huggingface"
  --bind "/mnt/home/john7932/anaconda3/envs/enformer:/mnt/home/john7932/anaconda3/envs/enformer"
  "$image" "$python_bin" -u
  "$root/scripts/run_random_initialization.py"
  --base_model "$base"
  --train_glob "$data/tfrecords/train-*.tfr"
  --valid_glob "$data/tfrecords/valid-*.tfr"
  --save_path "$checkpoint"
  --input_num_tracks 176 --num_tracks 4 --target_indices "$indices"
  --batch_size 2 --accum_steps 8 --epochs 150 --patience 8
  --min_delta 0.001 --warmup_steps 625 --jitter_bp 3 --seed "$seed"
  --learning-rate 1e-4 --gradient-clip-max-norm 0.2
  --amp-mode bf16 --gradient-diagnostics boundary
  --diagnostics_path "$run/train/diagnostics.jsonl"
  --checkpoint_metadata_path "$run/train/checkpoint_metadata.json"
  --training_summary_path "$run/train/training_summary.json"
  --nonfinite-policy fail)
if (( plan )); then
  printf 'replicate=%s seed=%s target_indices=%s output=%s\n' "$rep" "$seed" "$indices" "$run"
  printf 'command='; printf '%q ' "${command[@]}"; printf '\n'
  exit 0
fi
mkdir -p "$run/train"
{
  echo "start_utc=$(date -u +%FT%TZ)"
  echo "git_commit=$(git -C "$repo" rev-parse HEAD)"
  echo "replicate=$rep"
  echo "seed=$seed"
  echo "target_indices=$indices"
  echo "source_initialization=random_config_only_no_mammalian_weights"
  printf 'command='; printf '%q ' "${command[@]}"; echo
} | tee "$log"
"${command[@]}" 2>&1 | tee -a "$log"
grep -Fq "[INFO] Early stopping triggered." "$log" || {
  echo "FAIL: run reached the 150-epoch ceiling without genuine early stopping" | tee -a "$log"
  exit 9
}
sha256sum "$checkpoint" > "$run/train/checkpoint.sha256"
echo "completion_utc=$(date -u +%FT%TZ)" | tee -a "$log"

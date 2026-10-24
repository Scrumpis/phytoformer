#!/usr/bin/env bash
set -euo pipefail
umask 002
[[ $# -eq 1 ]] || { echo "usage: $0 REPLICATE(1|2|3)" >&2; exit 2; }
rep="$1"
case "$rep" in
  1) indices="105,70,32,165" ;;
  2) indices="101,175,102,172" ;;
  3) indices="39,128,38,52" ;;
  *) echo "invalid replicate: $rep" >&2; exit 2 ;;
esac
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd "${root}/.." && pwd)"
run="${root}/runs/random_full_model_rep${rep}"
[[ ! -e "$run" ]] || { echo "refusing collision: $run" >&2; exit 3; }
mkdir -p "$run/train"
log="${run}/train/stdout_stderr.log"
checkpoint="${run}/train/random_rep${rep}.pth"
base="/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c"
data="/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap"
selected="/mnt/gs21/scratch/john7932/enformer/athaliana/evaluation/subsets/tair10_targets_2_rep${rep}.txt"
image="/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif"
python_bin="/mnt/home/john7932/anaconda3/envs/enformer/bin/python"
command=(singularity exec --nv "$image" "$python_bin" -u
  "${root}/scripts/run_random_initialization.py"
  --base_model "$base"
  --train_glob "${data}/tfrecords/train-*.tfr"
  --valid_glob "${data}/tfrecords/valid-*.tfr"
  --save_path "$checkpoint"
  --input_num_tracks 176 --num_tracks 4 --target_indices "$indices"
  --batch_size 2 --accum_steps 8 --epochs 60 --patience 8
  --min_delta 0.001 --warmup_steps 625 --jitter_bp 3 --seed 42
  --learning-rate 1e-4 --gradient-clip-max-norm 0.2
  --amp-mode bf16 --gradient-diagnostics boundary
  --diagnostics_path "${run}/train/diagnostics.jsonl"
  --checkpoint_metadata_path "${run}/train/checkpoint_metadata.json"
  --training_summary_path "${run}/train/training_summary.json"
  --nonfinite-policy fail)
{
  echo "start_utc=$(date -u +%FT%TZ)"
  echo "git_commit=$(git -C "$repo" rev-parse HEAD)"
  echo "replicate=$rep"
  echo "seed=42"
  echo "selected_targets=$selected"
  echo "target_indices=$indices"
  printf 'command='; printf '%q ' "${command[@]}"; echo
} | tee "$log"
set +e
"${command[@]}" 2>&1 | tee -a "$log"
status="${PIPESTATUS[0]}"
set -e
{
  echo "end_utc=$(date -u +%FT%TZ)"
  echo "exit_status=$status"
} | tee -a "$log"
[[ "$status" -eq 0 ]] || exit "$status"
sha256sum "$checkpoint" > "${run}/train/checkpoint.sha256"
checkpoint_hash="$(cut -d' ' -f1 "${run}/train/checkpoint.sha256")"
eval_command=(singularity exec --nv "$image" "$python_bin" -u
  "${repo}/revalidation/evaluate_publication_checkpoint.py"
  --checkpoint "$checkpoint" --checkpoint-sha256 "$checkpoint_hash"
  --base-model-dir "$base"
  --base-model-sha256 99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c
  --test-glob "${data}/tfrecords/test-*.tfr"
  --statistics "${data}/statistics.json"
  --sequences-bed "${data}/sequences.bed"
  --targets "${data}/targets.txt" --selected-targets "$selected"
  --model-type finetuned --outdir "${run}/evaluation"
  --repo-root "$repo" --batch-size 2 --seed 42 --rc-tta
  --training-amp-mode bf16
  --model-selection-statement "Random initialization; checkpoint selected using validation loss only; test excluded from selection.")
printf 'evaluation_command=' >> "$log"
printf '%q ' "${eval_command[@]}" >> "$log"
printf '\n' >> "$log"
"${eval_command[@]}" 2>&1 | tee "${run}/evaluation.log"
echo "completed_utc=$(date -u +%FT%TZ)" | tee -a "$log"

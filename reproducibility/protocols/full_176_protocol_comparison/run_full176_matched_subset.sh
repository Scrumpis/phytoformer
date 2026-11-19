#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$root/../../.." && pwd)"
python="${PYTHON_BIN:-python3}"
data="${PHYTOFORMER_DATA_ROOT:-/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap}"
base="${PHYTOFORMER_BASE_MODEL:-/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c}"
output="${PHYTOFORMER_FULL176_COMPARISON_OUTPUT:-/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/full_176_matched_subset_bf16_lr1e-4}"
mode=preflight

while (($#)); do
  case "$1" in
    --preflight-only) mode=preflight; shift ;;
    --run|--run-direct) mode=run; shift ;;
    *) echo "Usage: $0 [--preflight-only|--run]" >&2; exit 2 ;;
  esac
done

trainer="$repo/finetune/finetune_enformer.py"
helper="$repo/finetune/training_utils.py"
checkpoint="$output/full_176_finetuned.pth"

"$python" -c 'import torch,enformer_pytorch,tfrecord; from google.protobuf.internal import builder'
printf '%s  %s\n' 41844e130240d09572bed92416dab30683d3325c1f038b23b4e0ec5aa7ebb9c3 "$trainer" | sha256sum -c
printf '%s  %s\n' 6824c5b4852fd719090db2a06f7e3d449848307407f9b2623ed7615808cfbfbf "$helper" | sha256sum -c
printf '%s  %s\n' 99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c "$base/pytorch_model.bin" | sha256sum -c
printf '%s  %s\n' 90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d "$data/targets.txt" | sha256sum -c
printf '%s  %s\n' ddacc644a52006574df2d0182c13079e28d15b76b5721b9b37151c816fd682a0 "$data/sequences.bed" | sha256sum -c
printf '%s  %s\n' d56584cf1c28dff4ac283c20a056d86e2c666d40443b6dfcabadf6e5722b09f5 "$data/statistics.json" | sha256sum -c
test "$("$python" -c 'import json,sys; x=json.load(open(sys.argv[1])); print((x["num_targets"],x["seq_length"],x["target_length"],x["train_seqs"],x["valid_seqs"]))' "$data/statistics.json")" = "(176, 196608, 896, 473, 46)"

command=("$python" -u "$output/code/finetune_enformer.py"
  --base_model "$base"
  --train_glob "$data/tfrecords/train-*.tfr"
  --valid_glob "$data/tfrecords/valid-*.tfr"
  --save_path "$checkpoint"
  --input_num_tracks 176 --num_tracks 176
  --batch_size 2 --accum_steps 8 --epochs 100 --patience 8
  --min_delta 0.001 --warmup_steps 625 --jitter_bp 3 --seed 42
  --learning-rate 0.0001 --gradient-clip-max-norm 0.2
  --amp-mode bf16 --gradient-diagnostics boundary
  --training-log-every-n-batches 20
  --diagnostics_path "$output/numerical_diagnostics.jsonl"
  --checkpoint_metadata_path "$output/checkpoint_metadata.json"
  --training_summary_path "$output/training_summary.json"
  --nonfinite-policy recover-last-good)

echo 'FULL-176 MATCHED-SUBSET PREFLIGHT'
echo 'dataset: soft-clipped sum-scale-1, 176 tracks, 473/46 train/valid'
echo 'training: BF16, Adam 1e-4, batch 2, accumulation 8, warmup 625'
echo 'stopping: maximum 100 epochs, patience 8, min_delta 0.001'
echo 'augmentation: reverse complement, jitter 3 bp'
echo 'diagnostics: accumulation boundaries; progress every 20 successful batches'
printf 'command:'; printf ' %q' "${command[@]}"; echo
echo 'STATUS: PASS'

if [[ "$mode" == preflight ]]; then
  echo 'PREFLIGHT ONLY: no output created and no training launched'
  exit 0
fi

test ! -e "$output" || { echo "Refusing existing output: $output" >&2; exit 4; }
mkdir -p "$output/code"
trap 'test -f "$output/run_provenance.tsv" || rmdir "$output/code" "$output" 2>/dev/null || true' ERR
cp "$trainer" "$output/code/finetune_enformer.py"
cp "$helper" "$output/code/training_utils.py"
{
  echo "started_at_utc=$(date -u +%FT%TZ)"
  echo "repository_commit=$(git -C "$repo" rev-parse HEAD)"
  echo "repository_dirty=$(test -n "$(git -C "$repo" status --porcelain)" && echo true || echo false)"
  echo "trainer_sha256=41844e130240d09572bed92416dab30683d3325c1f038b23b4e0ec5aa7ebb9c3"
  echo "helper_sha256=6824c5b4852fd719090db2a06f7e3d449848307407f9b2623ed7615808cfbfbf"
  echo "dataset=$data"
  echo "output=$output"
  printf 'command='; printf '%q ' "${command[@]}"; echo
} > "$output/run_provenance.tsv"

"${command[@]}" 2>&1 | tee "$output/training.log"
test -s "$checkpoint"
sha256sum "$checkpoint" > "$output/checkpoint.sha256"
echo "completed_at_utc=$(date -u +%FT%TZ)" >> "$output/run_provenance.tsv"

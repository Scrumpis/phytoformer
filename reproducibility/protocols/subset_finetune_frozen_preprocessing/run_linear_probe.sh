#!/usr/bin/env bash
# Train and evaluate one frozen-preprocessing linear probe.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$root/../../.." && pwd)"
python="${PYTHON_BIN:-python3}"
data="${PHYTOFORMER_DATA_ROOT:-/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap}"
base="${PHYTOFORMER_BASE_MODEL:-/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c}"
output_root="${PHYTOFORMER_LINEAR_PROBE_OUTPUT_ROOT:-/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_frozen_preprocessing_linear_probes}"
subset=""
mode=preflight

while (($#)); do
  case "$1" in
    --subset) subset="$2"; shift 2 ;;
    --preflight-only) mode=preflight; shift ;;
    --run|--run-direct) mode=run; shift ;;
    *) echo "Usage: $0 --subset NAME [--preflight-only|--run-direct]" >&2; exit 2 ;;
  esac
done
test -n "$subset"

resolved="$($python "$root/workflow.py" --subset "$subset" --seed 42 --json --allow-existing-output)"
readarray -t values < <($python - "$resolved" <<'PY'
import json, sys
x = json.loads(sys.argv[1])
print(",".join(map(str, x["indices"])))
print(x["tracks"])
print(x["manifest"])
print(x["manifest_sha256"])
PY
)
indices="${values[0]}"
tracks="${values[1]}"
selected="${values[2]}"
selected_sha="${values[3]}"
run_dir="$output_root/$subset/probe_v1_seed42"
checkpoint="$run_dir/linear_probe.pth"
evaluation="$run_dir/evaluation"

printf '%s  %s\n' 93df139d0d4f780ba0f8ac68642e3de7d77cbf0984bb405d896d41f65f027c5d "$repo/finetune/eval_enformer.py" | sha256sum -c
printf '%s  %s\n' dd619886102da6cd76b4103d70263e13cb50b8a40974c5ab4d25376437423d17 "$repo/reproducibility/protocols/evaluate_publication_checkpoint.py" | sha256sum -c
printf '%s  %s\n' "$selected_sha" "$selected" | sha256sum -c

echo "LINEAR PROBE PREFLIGHT: subset=$subset tracks=$tracks"
echo 'training: frozen trunk; 5000 steps maximum; validation every 200 steps'
echo 'optimizer: AdamW lr=3e-4 weight_decay=1e-4; seed=42; deterministic'
echo 'evaluation: corrected 46-window test; batch=2; RC-TTA; BF16 autocast'
echo 'STATUS: PASS'
if [[ "$mode" == preflight ]]; then
  echo 'PREFLIGHT ONLY: no output created'
  exit 0
fi

test ! -e "$run_dir" || { echo "Refusing existing output: $run_dir" >&2; exit 4; }
mkdir -p "$run_dir"
export CUBLAS_WORKSPACE_CONFIG=:4096:8
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONHASHSEED=42
{
  echo "record_type=frozen_preprocessing_linear_probe"
  echo "subset=$subset"
  echo "tracks=$tracks"
  echo "selected_targets=$selected"
  echo "selected_targets_sha256=$selected_sha"
  echo "data_root=$data"
  echo "seed=42"
  echo "probe_steps_maximum=5000"
  echo "probe_validation_interval=200"
  echo "probe_learning_rate=0.0003"
  echo "probe_weight_decay=0.0001"
  echo "probe_shuffle_buffer=128"
  echo "probe_train_reverse_complement=true"
  echo "test_used_for_selection=false"
  echo "start_time_utc=$(date -u +%FT%TZ)"
} > "$run_dir/run_provenance.tsv"

"$python" -u "$repo/finetune/eval_enformer.py" \
  --baseline linear_probe --probe-only \
  --save-probe-ckpt "$checkpoint" \
  --probe-metadata-path "$run_dir/checkpoint_metadata.json" \
  --base-model "$base" \
  --num-tracks "$tracks" --input-num-tracks 176 \
  --target-indices "$indices" --batch-size 2 \
  --train-glob "$data/tfrecords/train-*.tfr" \
  --valid-glob "$data/tfrecords/valid-*.tfr" \
  --test-glob "$data/tfrecords/test-*.tfr" \
  --probe-steps 5000 --probe-lr 3e-4 --probe-weight-decay 1e-4 \
  --probe-validation-interval 200 --probe-shuffle-buffer 128 \
  --probe-train-reverse-complement --deterministic --seed 42 \
  --outdir "$run_dir/probe_training_scratch" \
  2>&1 | tee "$run_dir/training.log"

test -s "$checkpoint"
checkpoint_sha="$(sha256sum "$checkpoint" | cut -d' ' -f1)"
test "$checkpoint_sha" = "$($python -c 'import json,sys; print(json.load(open(sys.argv[1]))["checkpoint_sha256"])' "$run_dir/checkpoint_metadata.json")"

"$python" -u "$repo/reproducibility/protocols/evaluate_publication_checkpoint.py" \
  --checkpoint "$checkpoint" --checkpoint-sha256 "$checkpoint_sha" \
  --base-model-dir "$base" \
  --base-model-sha256 99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c \
  --test-glob "$data/tfrecords/test-*.tfr" \
  --statistics "$data/statistics.json" \
  --sequences-bed "$data/sequences.bed" \
  --targets "$data/targets.txt" --selected-targets "$selected" \
  --model-type linear_probe --outdir "$evaluation" --repo-root "$repo" \
  --batch-size 2 --seed 42 --rc-tta --training-amp-mode not_applicable \
  --model-selection-statement \
  'Probe checkpoint selected by validation Poisson loss only; test metrics were not used for selection, tuning, or training.' \
  2>&1 | tee "$run_dir/evaluation.log"

"$python" - "$evaluation" "$tracks" <<'PY'
import json, sys
from pathlib import Path
root, tracks = Path(sys.argv[1]), int(sys.argv[2])
summary = json.loads((root / "summary.json").read_text())
assert summary["test_examples"] == 46
assert summary["tracks"] == tracks
assert summary["finite_pearson_tracks"] == tracks
assert summary["undefined_pearson_tracks"] == 0
provenance = json.loads((root / "provenance.json").read_text())
assert provenance["final_exit_status"] == 0
assert provenance["evaluation"]["model_type"] == "linear_probe"
print("LINEAR PROBE TRAINING AND EVALUATION: PASS")
PY
sha256sum "$checkpoint" "$evaluation/provenance.json" "$evaluation/summary.tsv" > "$run_dir/SHA256SUMS"
echo "completion_time_utc=$(date -u +%FT%TZ)" >> "$run_dir/run_provenance.tsv"

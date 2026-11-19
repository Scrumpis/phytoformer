#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$root/../../.." && pwd)"
python="${PYTHON_BIN:-python3}"
data="${PHYTOFORMER_DATA_ROOT:-/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap}"
base="${PHYTOFORMER_BASE_MODEL:-/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c}"
run_dir="${PHYTOFORMER_FULL176_COMPARISON_OUTPUT:-/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/full_176_matched_subset_bf16_lr1e-4}"
checkpoint="$run_dir/full_176_finetuned.pth"
outdir="${PHYTOFORMER_EVAL_OUTDIR:-$run_dir/evaluation}"

test -s "$checkpoint"
test -s "$run_dir/checkpoint_metadata.json"
test -s "$run_dir/training_summary.json"
test ! -e "$outdir" || {
  echo "Refusing existing evaluation output: $outdir" >&2
  exit 4
}
printf '%s  %s\n' dd619886102da6cd76b4103d70263e13cb50b8a40974c5ab4d25376437423d17 "$repo/reproducibility/protocols/evaluate_publication_checkpoint.py" | sha256sum -c
printf '%s  %s\n' 99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c "$base/pytorch_model.bin" | sha256sum -c
printf '%s  %s\n' 90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d "$data/targets.txt" | sha256sum -c
printf '%s  %s\n' ddacc644a52006574df2d0182c13079e28d15b76b5721b9b37151c816fd682a0 "$data/sequences.bed" | sha256sum -c
printf '%s  %s\n' d56584cf1c28dff4ac283c20a056d86e2c666d40443b6dfcabadf6e5722b09f5 "$data/statistics.json" | sha256sum -c
printf '%s  %s\n' 04f30a43dad957dff541cb68055a4a637db653c5f70bfd9d96e4edf6d8f7bfc0 "$data/tfrecords/test-0.tfr" | sha256sum -c
checkpoint_sha="$(sha256sum "$checkpoint" | cut -d' ' -f1)"
recorded_sha="$($python -c 'import json,sys; print(json.load(open(sys.argv[1]))["checkpoint_sha256"])' "$run_dir/checkpoint_metadata.json")"
test "$checkpoint_sha" = "$recorded_sha"

"$python" -u "$repo/reproducibility/protocols/evaluate_publication_checkpoint.py" \
  --checkpoint "$checkpoint" \
  --checkpoint-sha256 "$checkpoint_sha" \
  --base-model-dir "$base" \
  --base-model-sha256 99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c \
  --test-glob "$data/tfrecords/test-*.tfr" \
  --statistics "$data/statistics.json" \
  --sequences-bed "$data/sequences.bed" \
  --targets "$data/targets.txt" \
  --model-type finetuned \
  --outdir "$outdir" \
  --repo-root "$repo" \
  --batch-size 2 \
  --seed 42 \
  --rc-tta \
  --training-amp-mode bf16 \
  --model-selection-statement \
  'Checkpoint selected using training/validation information only; test metrics were not used for selection, tuning, early stopping, or training.'

test -s "$outdir/summary.json"
test -s "$outdir/per_track_metrics.tsv"
test -s "$outdir/provenance.json"
"$python" - "$outdir" <<'PY'
import csv
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
summary = json.loads((root / "summary.json").read_text())
assert summary["test_examples"] == 46
assert summary["target_bins"] == 896
assert summary["tracks"] == 176
assert summary["finite_pearson_tracks"] == 176
assert summary["undefined_pearson_tracks"] == 0
rows = list(csv.DictReader((root / "per_track_metrics.tsv").open(), delimiter="\t"))
assert len(rows) == 176
provenance = json.loads((root / "provenance.json").read_text())
assert provenance["final_exit_status"] == 0
assert provenance["numerical_precision"]["training_amp_mode"] == "bf16"
print("FULL-176 MATCHED EVALUATION: PASS")
PY

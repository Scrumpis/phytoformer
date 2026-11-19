#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; repo="$(cd "$root/../../.." && pwd)"
python="${PYTHON_BIN:-python3}"
run_dir="${1:?Usage: $0 RUN_DIRECTORY}"
manifest="$run_dir/run_manifest.json"; test -s "$manifest"; test -s "$run_dir/model.pth"
eval_outdir="${PHYTOFORMER_EVAL_OUTDIR:-$run_dir/evaluation}"
if [[ -e "$eval_outdir" ]]; then
  printf 'Evaluation output already exists; refusing to overwrite: %s\n' "$eval_outdir" >&2
  exit 1
fi
readarray -t v < <($python - "$manifest" <<'PY'
import json,sys
x=json.load(open(sys.argv[1]));print(x['subset']);print(x['manifest']);print(x['config']['seed'])
PY
)
$python "$root/workflow.py" --subset "${v[0]}" --seed "${v[2]}" --allow-existing-output
selected_targets="$($python - "$repo" "${v[1]}" <<'PY'
import pathlib
import sys

repo = pathlib.Path(sys.argv[1]).resolve()
value = pathlib.Path(sys.argv[2]).expanduser()
# Preserve recorded paths; resolve only the former repository-relative source prefix.
if value.parts[:1] == ("revalidation",):
    value = pathlib.Path("reproducibility/protocols", *value.parts[1:])
print((value if value.is_absolute() else repo / value).resolve())
PY
)"
checkpoint_sha=$(sha256sum "$run_dir/model.pth"|cut -d' ' -f1)
$python -u "$repo/reproducibility/protocols/evaluate_publication_checkpoint.py" \
 --checkpoint "$run_dir/model.pth" --checkpoint-sha256 "$checkpoint_sha" \
 --base-model-dir "${PHYTOFORMER_BASE_MODEL:-/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c}" \
 --base-model-sha256 99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c \
 --test-glob "${PHYTOFORMER_DATA_ROOT:-/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap}/tfrecords/test-*.tfr" \
 --statistics "${PHYTOFORMER_DATA_ROOT:-/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap}/statistics.json" \
 --sequences-bed "${PHYTOFORMER_DATA_ROOT:-/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap}/sequences.bed" \
 --targets "${PHYTOFORMER_DATA_ROOT:-/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap}/targets.txt" \
 --selected-targets "$selected_targets" --model-type finetuned --outdir "$eval_outdir" --repo-root "$repo" \
 --batch-size 2 --seed "${v[2]}" --rc-tta --training-amp-mode bf16 \
 --model-selection-statement 'Checkpoint selected using training/validation information only; test metrics were not used for selection, tuning, early stopping, or training.'

#!/usr/bin/env bash
# Resumable direct Singularity loop for the 21 frozen-preprocessing probes.
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
image="${PHYTOFORMER_SIF:-/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif}"
output_root="${PHYTOFORMER_LINEAR_PROBE_OUTPUT_ROOT:-/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_frozen_preprocessing_linear_probes}"
mode=run
case "${1:-}" in
  "") ;;
  --plan) mode=plan ;;
  *) echo "Usage: $0 [--plan]" >&2; exit 2 ;;
esac
(( $# <= 1 )) || exit 2

test -s "$image"
case "$output_root" in
  /mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/*) ;;
  *) echo "Unsafe output root: $output_root" >&2; exit 3 ;;
esac
test ! -L "$output_root"

sizes=(1 2 4 8 16 32 64)
for task in $(seq 0 20); do
  per_assay="${sizes[$((task / 3))]}"
  replicate=$((task % 3 + 1))
  subset="tair10_targets_${per_assay}_rep${replicate}"
  run_dir="$output_root/$subset/probe_v1_seed42"

  if [[ -s "$run_dir/evaluation/provenance.json" ]] &&
     /usr/bin/python3 - "$run_dir/evaluation/provenance.json" <<'PY'
import json, sys
x = json.load(open(sys.argv[1]))
raise SystemExit(0 if (
    x.get("final_exit_status") == 0
    and x.get("evaluation", {}).get("model_type") == "linear_probe"
    and x.get("evaluation", {}).get("test_examples") == 46
) else 1)
PY
  then
    echo "SKIP COMPLETE: $subset"
    continue
  fi

  if [[ -e "$run_dir" ]]; then
    archive_root="$output_root/interrupted_attempts/$subset"
    archive="$archive_root/probe_v1_seed42.interrupted.$(date -u +%Y%m%dT%H%M%SZ)"
    test ! -L "$run_dir"
    test ! -e "$archive"
    if [[ "$mode" == plan ]]; then
      echo "WOULD ARCHIVE INCOMPLETE: $run_dir -> $archive"
    else
      mkdir -p "$archive_root"
      mv "$run_dir" "$archive"
      echo "ARCHIVED INCOMPLETE: $archive"
    fi
  fi

  if [[ "$mode" == plan ]]; then
    echo "WOULD RUN: $subset"
    continue
  fi
  echo "STARTING: $subset"
  singularity exec --nv "$image" \
    env \
      PYTHON_BIN=/usr/bin/python \
      PHYTOFORMER_LINEAR_PROBE_OUTPUT_ROOT="$output_root" \
    bash "$repo/reproducibility/protocols/subset_finetune_frozen_preprocessing/run_linear_probe.sh" \
      --subset "$subset" --run-direct
  echo "COMPLETED: $subset"
done

if [[ "$mode" == plan ]]; then
  echo 'PLAN COMPLETE: no probe output changed'
else
  echo 'ALL 21 FROZEN-PREPROCESSING LINEAR PROBES COMPLETE'
fi

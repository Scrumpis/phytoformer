#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$root/../../.." && pwd)"
python="${PYTHON_BIN:-python3}"
output_root="${PHYTOFORMER_LINEAR_PROBE_STUDY_OUTPUT_ROOT:-/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/linear_probe_optimization_study}"
image="${PHYTOFORMER_SIF:-/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif}"
subset=""
seed=""
mode=""

while (($#)); do
  case "$1" in
    --subset) subset="$2"; shift 2 ;;
    --seed) seed="$2"; shift 2 ;;
    --preflight-only) mode=preflight; shift ;;
    --run-direct) mode=run; shift ;;
    *) echo "Usage: $0 --subset NAME --seed INT [--preflight-only|--run-direct]" >&2; exit 2 ;;
  esac
done

test -n "$subset"
test -n "$seed"
test -n "$mode"
export CUBLAS_WORKSPACE_CONFIG=:4096:8
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export PYTHONHASHSEED="$seed"

common=(
  --repo-root "$repo"
  --output-root "$output_root"
  --subset "$subset"
  --seed "$seed"
  --singularity-image "$image"
)

"$python" "$root/study.py" preflight "${common[@]}"
if [[ "$mode" == preflight ]]; then
  echo "PREFLIGHT ONLY: no study output created"
  exit 0
fi

"$python" "$root/study.py" run "${common[@]}" \
  --executed-command "singularity exec --nv $image env PYTHON_BIN=$python PHYTOFORMER_LINEAR_PROBE_STUDY_OUTPUT_ROOT=$output_root PHYTOFORMER_SIF=$image bash $root/run_linear_probe_optimization_study.sh --subset $subset --seed $seed --run-direct"

echo "LINEAR-PROBE OPTIMIZATION STUDY COMPLETE"
echo "Summary: $output_root/$subset/seed${seed}/convergence_summary.tsv"

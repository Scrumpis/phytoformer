#!/usr/bin/env bash
set -euo pipefail
trap 'status=$?; echo "ERROR: ${BASH_SOURCE[0]} failed at line ${LINENO} with exit ${status}" >&2; exit "${status}"' ERR

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
study_root="${PHYTOFORMER_LINEAR_PROBE_STUDY_OUTPUT_ROOT:-/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/linear_probe_optimization_study}"
image="${PHYTOFORMER_SIF:-/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif}"
python="${PYTHON_BIN:-python3}"
subset=
seed=
mode=preflight

while (($#)); do
  case "$1" in
    --subset) subset="$2"; shift 2 ;;
    --seed) seed="$2"; shift 2 ;;
    --preflight-only) mode=preflight; shift ;;
    --run-direct) mode=run; shift ;;
    *) echo "Usage: $0 --subset tair10_targets_8_rep1 --seed 42 [--preflight-only|--run-direct]" >&2; exit 2 ;;
  esac
done

[[ "$subset" == tair10_targets_8_rep1 ]] || { echo "Invalid subset: $subset" >&2; exit 2; }
[[ "$seed" == 42 ]] || { echo "Invalid seed: $seed" >&2; exit 2; }
[[ -f "$image" ]] || { echo "Missing Singularity image: $image" >&2; exit 2; }

# Match the immutable 40k wrapper. This must be present before Python imports
# Torch or initializes CUDA so deterministic cuBLAS GEMMs use the same mode.
export CUBLAS_WORKSPACE_CONFIG=:4096:8
export PYTHONHASHSEED="$seed"

script="$repo/reproducibility/protocols/linear_probe_optimization_study/extension_80k.py"
quoted_command="singularity exec --nv $image env CUBLAS_WORKSPACE_CONFIG=:4096:8 PYTHON_BIN=/usr/bin/python PHYTOFORMER_LINEAR_PROBE_STUDY_OUTPUT_ROOT=$study_root PHYTOFORMER_SIF=$image bash $repo/reproducibility/protocols/linear_probe_optimization_study/run_extension_80k.sh --subset $subset --seed $seed --run-direct"
common=(--repo-root "$repo" --study-output-root "$study_root" --subset "$subset"
  --seed "$seed" --singularity-image "$image" --executed-command "$quoted_command")

"$python" "$script" preflight "${common[@]}"
if [[ "$mode" == preflight ]]; then
  echo "PREFLIGHT ONLY: original study/cache were read and hash-verified; no extension output was created"
  exit 0
fi

"$python" "$script" run "${common[@]}"

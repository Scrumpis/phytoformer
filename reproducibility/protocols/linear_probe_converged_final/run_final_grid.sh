#!/usr/bin/env bash
set -euo pipefail
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
python="${PYTHON_BIN:-python3}"
output="${PHYTOFORMER_CONVERGED_PROBE_OUTPUT_ROOT:-/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/linear_probe_converged_final}"
mode=preflight
while (($#)); do case "$1" in --preflight-only) mode=preflight; shift;; --run-direct) mode=run; shift;; *) echo 'Usage: run_final_grid.sh [--preflight-only|--run-direct]' >&2; exit 2;; esac; done
export CUBLAS_WORKSPACE_CONFIG=:4096:8 PYTHONHASHSEED=42 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export PHYTOFORMER_SIF="${PHYTOFORMER_SIF:-/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif}"
export PHYTOFORMER_EXECUTED_COMMAND="singularity exec --nv $PHYTOFORMER_SIF env CUBLAS_WORKSPACE_CONFIG=:4096:8 PYTHON_BIN=/usr/bin/python PHYTOFORMER_CONVERGED_PROBE_OUTPUT_ROOT=$output PHYTOFORMER_SIF=$PHYTOFORMER_SIF bash reproducibility/protocols/linear_probe_converged_final/run_final_grid.sh --run-direct"
script="$repo/reproducibility/protocols/linear_probe_converged_final/workflow.py"
"$python" "$script" preflight --output "$output"
[[ "$mode" == run ]] || { echo 'PREFLIGHT ONLY: no final-grid output created'; exit 0; }
"$python" "$script" run --output "$output"

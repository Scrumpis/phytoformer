#!/usr/bin/env bash
# Run only publication subset task 0 from an already active GPU shell.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
OUTPUT_ROOT="/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/pilot_rerun_seed42_amp_recovery_20260724"
LAUNCHER="${REPO_ROOT}/reproducibility/protocols/run_subsets_no_overlap_sequential.sh"

if (($#)); then
  echo "This pilot script takes no arguments; its scientific settings are fixed." >&2
  exit 2
fi
[[ -x "${LAUNCHER}" ]] || { echo "Missing launcher: ${LAUNCHER}" >&2; exit 3; }
[[ -n "${CUDA_VISIBLE_DEVICES:-}" ]] ||
  echo "[INFO] CUDA_VISIBLE_DEVICES is unset; PyTorch GPU visibility will be checked directly."

set +e
"${LAUNCHER}" --task 0 --runtime conda --output-root "${OUTPUT_ROOT}" \
  --nonfinite-policy recover-last-good
status=$?
set -e

echo "Give Codex this exact output directory:"
echo "${OUTPUT_ROOT}"
exit "${status}"

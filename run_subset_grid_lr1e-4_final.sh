#!/usr/bin/env bash
# User-run publication Figure 2 subset workflow: 21 fine-tunes then 21 probes.
set -euo pipefail

usage() {
  cat >&2 <<'EOF'
Usage:
  ./run_subset_grid_lr1e-4_final.sh [--full] [--amp-mode MODE] [--plan]
  ./run_subset_grid_lr1e-4_final.sh --finetuned-only [--amp-mode MODE] [--plan]
  ./run_subset_grid_lr1e-4_final.sh --linear-probes-only [--amp-mode MODE] [--plan]
  ./run_subset_grid_lr1e-4_final.sh --task N [--amp-mode MODE] [--plan]
  ./run_subset_grid_lr1e-4_final.sh --force-rerun N [--amp-mode MODE] [--plan]
  ./run_subset_grid_lr1e-4_final.sh --force-rerun-linear-probes [--plan]

The output root is fixed and cannot import or reuse older audit roots.
Fine-tuning AMP MODE is exactly one of fp16, bf16, or off (default: fp16).
Linear-probe settings are unchanged; --amp-mode does not alter them.
--force-rerun-linear-probes archives and rebuilds only tasks 21-41.
EOF
}

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUTPUT_ROOT="/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_grid_lr1e-4_final_20260724"
LAUNCHER="${REPO_ROOT}/revalidation/run_subsets_no_overlap_sequential.sh"
FINALIZER="${REPO_ROOT}/revalidation/finalize_subset_grid.py"
PYTHON="/mnt/home/john7932/anaconda3/envs/enformer/bin/python"

MODE="full"
TASK=""
FORCE_TASK=""
FORCE_LINEAR_PROBES=0
PLAN=0
AMP_MODE="fp16"
while (($#)); do
  case "$1" in
    --full) MODE="full"; shift ;;
    --finetuned-only) MODE="finetuned"; shift ;;
    --linear-probes-only) MODE="linear_probe"; shift ;;
    --task) MODE="task"; TASK="$2"; shift 2 ;;
    --force-rerun) MODE="task"; TASK="$2"; FORCE_TASK="$2"; shift 2 ;;
    --force-rerun-linear-probes)
      MODE="linear_probe"; FORCE_LINEAR_PROBES=1; shift
      ;;
    --amp-mode) AMP_MODE="$2"; shift 2 ;;
    --plan|--dry-run) PLAN=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) usage; exit 2 ;;
  esac
done
if ((FORCE_LINEAR_PROBES)) && [[ -n "${FORCE_TASK}" || -n "${TASK}" ]]; then
  { echo "--force-rerun-linear-probes cannot be combined with a task selector" >&2; exit 2; }
fi
[[ "${AMP_MODE}" == fp16 || "${AMP_MODE}" == bf16 || "${AMP_MODE}" == off ]] ||
  { echo "Invalid AMP mode: ${AMP_MODE}; expected fp16, bf16, or off" >&2; exit 2; }
[[ -x "${LAUNCHER}" && -r "${FINALIZER}" && -x "${PYTHON}" ]] ||
  { echo "Missing required workflow component" >&2; exit 3; }

case "${MODE}" in
  full) START=0; END=41 ;;
  finetuned) START=0; END=20 ;;
  linear_probe) START=21; END=41 ;;
  task)
    [[ "${TASK}" =~ ^([0-9]|[1-3][0-9]|4[01])$ ]] || { usage; exit 2; }
    START="${TASK}"; END="${TASK}"
    ;;
esac

for ((task=START; task<=END; task++)); do
  model_type="finetuned"
  ((task >= 21)) && model_type="linear_probe"
  task_amp_mode="${AMP_MODE}"
  [[ "${model_type}" == linear_probe ]] && task_amp_mode="not_applicable"
  printf 'planned_task=%s\tmodel_type=%s\toutput_root=%s\tamp_mode=%s\n' \
    "${task}" "${model_type}" "${OUTPUT_ROOT}" "${task_amp_mode}"
done

if ((FORCE_LINEAR_PROBES)); then
  for ((task=21; task<=41; task++)); do
    plan="$("${REPO_ROOT}/revalidation/run_subset_task.sh" \
      --stage train --task-id "${task}" --output-root "${OUTPUT_ROOT}" \
      --seed 42 --attempt-number 1 --dry-run)"
    cell_dir="$(printf '%s\n' "${plan}" | awk -F '\t' \
      'NR==1 {for (i=1; i<=NF; i++) if ($i ~ /^cell_output=/) {sub(/^cell_output=/, "", $i); print $i}}')"
    expected_prefix="${OUTPUT_ROOT}/"
    [[ "${cell_dir}" == "${expected_prefix}"*/linear_probe &&
       ! -L "${cell_dir}" ]] ||
      { echo "Unsafe linear-probe rerun target: ${cell_dir}" >&2; exit 4; }
    if [[ -e "${cell_dir}" && "${PLAN}" -eq 0 ]]; then
      stamp="$(date -u +%Y%m%dT%H%M%SZ)"
      archive="${OUTPUT_ROOT}/rerun_archive/$(basename "$(dirname "${cell_dir}")")_linear_probe.${stamp}.$$"
      mkdir -p "$(dirname "${archive}")"
      mv "${cell_dir}" "${archive}"
      echo "Archived prior linear-probe output to ${archive}"
    elif [[ -e "${cell_dir}" ]]; then
      echo "would_archive_linear_probe=${cell_dir}"
    fi
  done
fi

if [[ -n "${FORCE_TASK}" ]]; then
  plan="$("${REPO_ROOT}/revalidation/run_subset_task.sh" \
    --stage train --task-id "${FORCE_TASK}" --output-root "${OUTPUT_ROOT}" \
    --seed 42 --attempt-number 1 --learning-rate 0.0001 \
    --gradient-clip-max-norm 0.2 --amp-mode "${AMP_MODE}" --dry-run)"
  cell_dir="$(printf '%s\n' "${plan}" | awk -F '\t' \
    'NR==1 {for (i=1; i<=NF; i++) if ($i ~ /^cell_output=/) {sub(/^cell_output=/, "", $i); print $i}}')"
  expected_prefix="${OUTPUT_ROOT}/"
  [[ "${cell_dir}" == "${expected_prefix}"* && ! -L "${cell_dir}" ]] ||
    { echo "Unsafe force-rerun target: ${cell_dir}" >&2; exit 4; }
  if [[ -e "${cell_dir}" && "${PLAN}" -eq 0 ]]; then
    stamp="$(date -u +%Y%m%dT%H%M%SZ)"
    archive="${OUTPUT_ROOT}/rerun_archive/$(basename "$(dirname "${cell_dir}")")_$(basename "${cell_dir}").${stamp}"
    mkdir -p "$(dirname "${archive}")"
    mv "${cell_dir}" "${archive}"
    echo "Archived prior task output to ${archive}"
  elif [[ -e "${cell_dir}" ]]; then
    echo "would_archive=${cell_dir}"
  fi
fi

launcher_args=(
  --start-task "${START}" --end-task "${END}"
  --output-root "${OUTPUT_ROOT}"
  --nonfinite-policy recover-last-good
  --seed-list 42,43,44
  --amp-mode "${AMP_MODE}"
)
((PLAN)) && launcher_args+=(--plan)
if ((PLAN && FORCE_LINEAR_PROBES)); then
  launcher_args+=(--fresh-linear-probe-plan)
fi

set +e
"${LAUNCHER}" "${launcher_args[@]}"
status=$?
set -e
if ((PLAN)); then
  exit "${status}"
fi

"${PYTHON}" "${FINALIZER}" --root "${OUTPUT_ROOT}" \
  --fine-tune-amp-mode "${AMP_MODE}" --allow-incomplete
if ((status != 0)); then
  exit "${status}"
fi
if [[ "${MODE}" == "full" ]]; then
  "${PYTHON}" "${FINALIZER}" --root "${OUTPUT_ROOT}" \
    --fine-tune-amp-mode "${AMP_MODE}"
fi

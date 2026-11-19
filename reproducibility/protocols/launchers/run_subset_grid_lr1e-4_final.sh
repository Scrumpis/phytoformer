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
  ./run_subset_grid_lr1e-4_final.sh [--task N] --force-reevaluate [--runtime conda|sif] [--plan]

The output root is fixed and cannot import or reuse older audit roots.
Fine-tuning AMP MODE is exactly one of fp16, bf16, or off (default: fp16).
Linear-probe settings are unchanged; --amp-mode does not alter them.
--force-rerun-linear-probes archives and rebuilds only tasks 21-41.
--force-reevaluate skips training and reevaluates verified accepted checkpoints.
EOF
}

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
OUTPUT_ROOT="/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_grid_lr1e-4_final_20260724"
LAUNCHER="${REPO_ROOT}/reproducibility/protocols/run_subsets_no_overlap_sequential.sh"
FINALIZER="${REPO_ROOT}/reproducibility/protocols/finalize_subset_grid.py"
PYTHON="/mnt/home/john7932/anaconda3/envs/enformer/bin/python"

MODE="full"
TASK=""
FORCE_TASK=""
FORCE_LINEAR_PROBES=0
FORCE_REEVALUATE=0
PLAN=0
AMP_MODE="fp16"
RUNTIME="conda"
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
    --force-reevaluate) FORCE_REEVALUATE=1; shift ;;
    --runtime) RUNTIME="$2"; shift 2 ;;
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
[[ "${RUNTIME}" == conda || "${RUNTIME}" == sif ]] ||
  { echo "Invalid runtime: ${RUNTIME}; expected conda or sif" >&2; exit 2; }
if ((FORCE_REEVALUATE)) && [[ -n "${FORCE_TASK}" || "${FORCE_LINEAR_PROBES}" -eq 1 ]]; then
  { echo "--force-reevaluate cannot be combined with a training force-rerun" >&2; exit 2; }
fi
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
  probe_cells=()
  probe_archives=()
  fine_identity_files=()
  fine_amp_mode=""
  archive_batch="$(date -u +%Y%m%dT%H%M%SZ).$$"
  for ((task=21; task<=41; task++)); do
    plan="$("${REPO_ROOT}/reproducibility/protocols/run_subset_task.sh" \
      --stage train --task-id "${task}" --output-root "${OUTPUT_ROOT}" \
      --seed 42 --attempt-number 1 --dry-run)"
    cell_dir="$(printf '%s\n' "${plan}" | awk -F '\t' \
      'NR==1 {for (i=1; i<=NF; i++) if ($i ~ /^cell_output=/) {sub(/^cell_output=/, "", $i); print $i}}')"
    expected_prefix="${OUTPUT_ROOT}/"
    [[ "${cell_dir}" == "${expected_prefix}"*/linear_probe &&
       ! -L "${cell_dir}" ]] ||
      { echo "Unsafe linear-probe rerun target: ${cell_dir}" >&2; exit 4; }
    archive="${OUTPUT_ROOT}/rerun_archive/$(basename "$(dirname "${cell_dir}")")_linear_probe.${archive_batch}"
    [[ ! -e "${archive}" ]] ||
      { echo "Archive destination already exists: ${archive}" >&2; exit 4; }
    probe_cells+=("${cell_dir}")
    probe_archives+=("${archive}")
    fine_manifest="$(dirname "${cell_dir}")/finetuned/accepted_attempt.tsv"
    [[ -s "${fine_manifest}" ]] ||
      { echo "Fine-tuned task $((task - 21)) is not accepted: ${fine_manifest}" >&2; exit 4; }
    recorded_amp="$(awk -F '\t' '$1=="amp_mode"{print $2}' "${fine_manifest}")"
    [[ "${recorded_amp}" == fp16 || "${recorded_amp}" == bf16 ||
       "${recorded_amp}" == off ]] ||
      { echo "Invalid fine-tuned AMP identity: ${fine_manifest}" >&2; exit 4; }
    if [[ -z "${fine_amp_mode}" ]]; then
      fine_amp_mode="${recorded_amp}"
    fi
    [[ "${recorded_amp}" == "${fine_amp_mode}" ]] ||
      { echo "Fine-tuned cells have mixed AMP identities" >&2; exit 4; }
    fine_cell="$(dirname "${cell_dir}")/finetuned"
    fine_attempt="$(awk -F '\t' '$1=="attempt_dir"{print $2}' "${fine_manifest}")"
    fine_name="$(basename "$(dirname "${cell_dir}")")"
    fine_identity_files+=(
      "${fine_manifest}"
      "${fine_cell}/pilot_or_cell_classification.tsv"
      "${fine_attempt}/train/provenance.tsv"
      "${fine_attempt}/evaluate/complete.tsv"
      "${fine_attempt}/${fine_name}_finetuned.pth.sha256"
      "${fine_cell}/accepted_plotting_outputs/provenance.json"
    )
    if [[ -e "${cell_dir}" && "${PLAN}" -eq 1 ]]; then
      echo "would_archive_linear_probe=${cell_dir}"
    fi
  done
  if ((PLAN == 0)); then
    "${PYTHON}" "${FINALIZER}" --root "${OUTPUT_ROOT}" \
      --fine-tune-amp-mode "${fine_amp_mode}" \
      --validate-only-model-type finetuned
    fine_snapshot_before="$(
      for identity_file in "${fine_identity_files[@]}"; do
        sha256sum "${identity_file}"
      done | sha256sum | cut -d' ' -f1
    )"
    "${REPO_ROOT}/reproducibility/protocols/run_subset_task.sh" \
      --stage train --task-id 21 --output-root "${OUTPUT_ROOT}" \
      --seed 42 --attempt-number 1 --preflight-only
    mkdir -p "${OUTPUT_ROOT}/rerun_archive"
    moved_indices=()
    rollback_probe_archives() {
      local position moved_index
      for ((position=${#moved_indices[@]}-1; position>=0; position--)); do
        moved_index="${moved_indices[$position]}"
        if [[ -e "${probe_archives[$moved_index]}" &&
              ! -e "${probe_cells[$moved_index]}" ]]; then
          mv "${probe_archives[$moved_index]}" \
            "${probe_cells[$moved_index]}" || true
        fi
      done
    }
    trap rollback_probe_archives ERR INT TERM
    for index in "${!probe_cells[@]}"; do
      if [[ -e "${probe_cells[$index]}" ]]; then
        mv "${probe_cells[$index]}" "${probe_archives[$index]}"
        moved_indices+=("${index}")
        echo "Archived prior linear-probe output to ${probe_archives[$index]}"
      fi
    done
    trap - ERR INT TERM
  fi
fi

if ((FORCE_REEVALUATE)); then
  reevaluate_fine_amp_mode=""
  for ((fine_task=0; fine_task<=20; fine_task++)); do
    sizes=(1 2 4 8 16 32 64)
    fine_size="${sizes[$((fine_task / 3))]}"
    fine_rep=$((fine_task % 3 + 1))
    fine_manifest="${OUTPUT_ROOT}/tair10_targets_${fine_size}_rep${fine_rep}/finetuned/accepted_attempt.tsv"
    [[ -s "${fine_manifest}" ]] ||
      { echo "Missing fine-tuned acceptance provenance: ${fine_manifest}" >&2; exit 4; }
    recorded_amp="$(awk -F '\t' '$1=="amp_mode"{print $2}' "${fine_manifest}")"
    [[ "${recorded_amp}" == fp16 || "${recorded_amp}" == bf16 ||
       "${recorded_amp}" == off ]] ||
      { echo "Invalid fine-tuned AMP provenance: ${fine_manifest}" >&2; exit 4; }
    if [[ -z "${reevaluate_fine_amp_mode}" ]]; then
      reevaluate_fine_amp_mode="${recorded_amp}"
    fi
    [[ "${recorded_amp}" == "${reevaluate_fine_amp_mode}" ]] ||
      { echo "Fine-tuned cells have mixed AMP identities" >&2; exit 4; }
  done
fi

if [[ -n "${FORCE_TASK}" ]]; then
  plan="$("${REPO_ROOT}/reproducibility/protocols/run_subset_task.sh" \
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
  --runtime "${RUNTIME}"
)
((PLAN)) && launcher_args+=(--plan)
((FORCE_REEVALUATE)) && launcher_args+=(--force-reevaluate)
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
if ((status != 0)); then
  exit "${status}"
fi
if ((FORCE_LINEAR_PROBES)); then
  fine_snapshot_after="$(
    for identity_file in "${fine_identity_files[@]}"; do
      sha256sum "${identity_file}"
    done | sha256sum | cut -d' ' -f1
  )"
  [[ "${fine_snapshot_after}" == "${fine_snapshot_before}" ]] ||
    { echo "Fine-tuned task identity changed during probe rerun" >&2; exit 5; }
  "${PYTHON}" "${FINALIZER}" --root "${OUTPUT_ROOT}" \
    --fine-tune-amp-mode "${fine_amp_mode}" \
    --validate-only-model-type finetuned
fi
finalize_amp_mode="${AMP_MODE}"
if ((FORCE_LINEAR_PROBES)); then
  finalize_amp_mode="${fine_amp_mode}"
fi
if ((FORCE_REEVALUATE)); then
  finalize_amp_mode="${reevaluate_fine_amp_mode}"
fi
"${PYTHON}" "${FINALIZER}" --root "${OUTPUT_ROOT}" \
  --fine-tune-amp-mode "${finalize_amp_mode}" --allow-incomplete
if [[ "${MODE}" == "full" ]]; then
  "${PYTHON}" "${FINALIZER}" --root "${OUTPUT_ROOT}" \
    --fine-tune-amp-mode "${finalize_amp_mode}"
fi

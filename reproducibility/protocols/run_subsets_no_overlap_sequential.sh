#!/usr/bin/env bash
# Scheduler-independent corrected subset grid launcher.
set -euo pipefail

usage() {
  cat >&2 <<'EOF'
Usage:
  reproducibility/protocols/run_subsets_no_overlap_sequential.sh --task N [options]
  reproducibility/protocols/run_subsets_no_overlap_sequential.sh --start-task N --end-task N [options]
  reproducibility/protocols/run_subsets_no_overlap_sequential.sh --full [options]

Options:
  --runtime conda|sif
  --output-root PATH
  --nonfinite-policy fail|recover-last-good
  --seed-list CSV  Ordered numerical-retry seeds (default: 42,43,44).
  --amp-mode fp16|bf16|off  Fine-tuning precision only (default: fp16).
  --force-reevaluate  Evaluate accepted checkpoints only; never train.
  --plan        Display resolved train/evaluate commands without running.
  --fresh-linear-probe-plan
                With --plan, ignore existing probe acceptance artifacts.
EOF
}

START=""
END=""
FULL=0
PLAN=0
FORCE_REEVALUATE=0
FRESH_LINEAR_PROBE_PLAN=0
RUNTIME="conda"
OUTPUT_ROOT="${SUBSET_PUBLICATION_ROOT:-/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_grid_lr1e-4_final_20260724}"
NONFINITE_POLICY="recover-last-good"
SEED_LIST="42,43,44"
FINETUNE_LEARNING_RATE="0.0001"
FINETUNE_GRADIENT_CLIP_MAX_NORM="0.2"
FINETUNE_AMP_MODE="fp16"
while (($#)); do
  case "$1" in
    --task) START="$2"; END="$2"; shift 2 ;;
    --start-task) START="$2"; shift 2 ;;
    --end-task) END="$2"; shift 2 ;;
    --full) FULL=1; shift ;;
    --runtime) RUNTIME="$2"; shift 2 ;;
    --output-root) OUTPUT_ROOT="$2"; shift 2 ;;
    --nonfinite-policy) NONFINITE_POLICY="$2"; shift 2 ;;
    --seed-list) SEED_LIST="$2"; shift 2 ;;
    --amp-mode) FINETUNE_AMP_MODE="$2"; shift 2 ;;
    --force-reevaluate) FORCE_REEVALUATE=1; shift ;;
    --fresh-linear-probe-plan) FRESH_LINEAR_PROBE_PLAN=1; shift ;;
    --plan|--dry-run) PLAN=1; shift ;;
    *) usage; exit 2 ;;
  esac
done
if ((FULL)); then
  [[ -z "${START}" && -z "${END}" ]] || { usage; exit 2; }
  START=0
  END=41
fi
[[ "${START}" =~ ^([0-9]|[1-3][0-9]|4[01])$ ]] || { usage; exit 2; }
END="${END:-${START}}"
[[ "${END}" =~ ^([0-9]|[1-3][0-9]|4[01])$ ]] || { usage; exit 2; }
((START <= END)) || { echo "start task exceeds end task" >&2; exit 2; }
[[ "${RUNTIME}" == conda || "${RUNTIME}" == sif ]] || { usage; exit 2; }
[[ "${NONFINITE_POLICY}" == fail || "${NONFINITE_POLICY}" == recover-last-good ]] ||
  { usage; exit 2; }
[[ "${SEED_LIST}" == "42,43,44" ]] ||
  { echo "Publication retry seed list must be predeclared as 42,43,44" >&2; exit 2; }
[[ "${FINETUNE_AMP_MODE}" == fp16 || "${FINETUNE_AMP_MODE}" == bf16 ||
   "${FINETUNE_AMP_MODE}" == off ]] ||
  { echo "Invalid AMP mode: ${FINETUNE_AMP_MODE}; expected fp16, bf16, or off" >&2; exit 2; }
if ((FRESH_LINEAR_PROBE_PLAN)) && ((PLAN == 0)); then
  echo "--fresh-linear-probe-plan requires --plan" >&2
  exit 2
fi

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TASK_RUNNER="${REPO_ROOT}/reproducibility/protocols/run_subset_task.sh"
[[ -x "${TASK_RUNNER}" ]] ||
  { echo "Task runner is not executable: ${TASK_RUNNER}" >&2; exit 3; }

run_stage() {
  local stage="$1"
  local task="$2"
  local seed="${3:-42}"
  local attempt="${4:-1}"
  local amp_mode="${5:-${FINETUNE_AMP_MODE}}"
  local future_checkpoint="${6:-0}"
  # `not_applicable` is recorded for linear-probe training provenance, but it
  # is not a valid task-runner CLI value. The task runner derives that identity
  # itself from task >= 21.
  if ((task >= 21)) && [[ "${amp_mode}" == not_applicable ]]; then
    amp_mode="${FINETUNE_AMP_MODE}"
  fi
  local args=(
    --stage "${stage}" --task-id "${task}" --runtime "${RUNTIME}"
    --output-root "${OUTPUT_ROOT}" --nonfinite-policy "${NONFINITE_POLICY}"
    --seed "${seed}" --attempt-number "${attempt}"
    --learning-rate "${FINETUNE_LEARNING_RATE}"
    --gradient-clip-max-norm "${FINETUNE_GRADIENT_CLIP_MAX_NORM}"
    --amp-mode "${amp_mode}"
  )
  ((PLAN)) && args+=(--dry-run)
  ((future_checkpoint)) && args+=(--future-checkpoint)
  "${TASK_RUNNER}" "${args[@]}"
}

resolve_train_paths() {
  local task="$1"
  local seed="$2"
  local attempt="$3"
  local task_plan
  task_plan="$("${TASK_RUNNER}" --stage train --task-id "${task}" \
    --runtime "${RUNTIME}" --output-root "${OUTPUT_ROOT}" \
    --nonfinite-policy "${NONFINITE_POLICY}" --seed "${seed}" \
    --attempt-number "${attempt}" \
    --learning-rate "${FINETUNE_LEARNING_RATE}" \
    --gradient-clip-max-norm "${FINETUNE_GRADIENT_CLIP_MAX_NORM}" \
    --amp-mode "${FINETUNE_AMP_MODE}" --dry-run)"
  RESOLVED_RUN_DIR="$(printf '%s\n' "${task_plan}" | awk -F '\t' \
    'NR==1 {for (i=1; i<=NF; i++) if ($i ~ /^output=/) {sub(/^output=/, "", $i); print $i}}')"
  RESOLVED_CELL_DIR="$(printf '%s\n' "${task_plan}" | awk -F '\t' \
    'NR==1 {for (i=1; i<=NF; i++) if ($i ~ /^cell_output=/) {sub(/^cell_output=/, "", $i); print $i}}')"
}

archive_incomplete_attempt() {
  local run_dir="$1"
  local cell_dir="$2"
  local archive_root="${cell_dir}/interrupted_attempts"
  local stamp
  [[ -e "${run_dir}" ]] || return 0
  stamp="$(date -u +%Y%m%dT%H%M%SZ)"
  mkdir -p "${archive_root}"
  mv "${run_dir}" \
    "${archive_root}/$(basename "${run_dir}").interrupted.${stamp}.$$"
}

verified_finetune_terminal() {
  local run_dir="$1"
  local summary="${run_dir}/training_summary.json"
  local marker=""
  local provenance="${run_dir}/train/provenance.tsv"
  [[ -s "${summary}" ]] || return 1
  [[ -s "${provenance}" ]] &&
    grep -qx $'amp_mode\t'"${FINETUNE_AMP_MODE}" "${provenance}" || return 1
  if grep -q '"status": "clean_complete"' "${summary}"; then
    marker="${run_dir}/train/complete.tsv"
    [[ -s "${marker}" ]] &&
      grep -qx $'status\tcomplete' "${marker}" &&
      grep -qx $'final_exit_status\t0' "${marker}" &&
      grep -qx $'amp_mode\t'"${FINETUNE_AMP_MODE}" "${marker}" || return 1
  elif grep -q '"status": "recovered_from_nonfinite"' "${summary}"; then
    marker="${run_dir}/train/recovered_from_nonfinite.tsv"
    [[ -s "${marker}" ]] &&
      grep -qx $'status\trecovered_from_nonfinite' "${marker}" &&
      grep -qx $'final_exit_status\t20' "${marker}" &&
      grep -qx $'amp_mode\t'"${FINETUNE_AMP_MODE}" "${marker}" || return 1
  elif grep -q '"status": "failure"' "${summary}"; then
    marker="${run_dir}/train/failure.tsv"
    [[ -s "${marker}" ]] &&
      grep -qx $'status\tfailure' "${marker}" || return 1
    return 0
  else
    return 1
  fi
  checkpoint_hash="$(find "${run_dir}" -maxdepth 1 -type f \
    -name '*.pth.sha256' -print -quit)"
  [[ -n "${checkpoint_hash}" ]] &&
    sha256sum --check --status "${checkpoint_hash}"
}

prepare_evaluation_resume() {
  local run_dir="$1"
  local cell_dir="$2"
  local stage_dir="${run_dir}/evaluate"
  local eval_dir="${cell_dir}/accepted_plotting_outputs"
  local archive_root stamp archive_dir
  local expected_amp_mode="${FINETUNE_AMP_MODE}"
  ((task >= 21)) && expected_amp_mode="not_applicable"
  local amp_matches=1
  if ((task < 21)); then
    grep -qx $'amp_mode\t'"${expected_amp_mode}" \
      "${stage_dir}/complete.tsv" 2>/dev/null || amp_matches=0
  fi
  if [[ -s "${stage_dir}/complete.tsv" ]] &&
     grep -qx $'status\tcomplete' "${stage_dir}/complete.tsv" &&
     grep -qx $'final_exit_status\t0' "${stage_dir}/complete.tsv" &&
     ((amp_matches)) &&
     [[ -s "${eval_dir}/summary.json" && -s "${eval_dir}/provenance.json" ]]; then
    return 0
  fi
  if [[ -e "${stage_dir}" || -e "${stage_dir}.lock" || -e "${eval_dir}" ]]; then
    stamp="$(date -u +%Y%m%dT%H%M%SZ)"
    archive_root="${cell_dir}/interrupted_evaluations"
    archive_dir="${archive_root}/evaluation.interrupted.${stamp}.$$"
    mkdir -p "${archive_dir}"
    [[ -e "${stage_dir}" ]] && mv "${stage_dir}" "${archive_dir}/stage"
    [[ -e "${stage_dir}.lock" ]] && mv "${stage_dir}.lock" "${archive_dir}/stage.lock"
    [[ -e "${eval_dir}" ]] && mv "${eval_dir}" "${archive_dir}/outputs"
  fi
}

resolve_cell_identity() {
  local task="$1"
  local sizes=(1 2 4 8 16 32 64)
  local cell=$((task % 21))
  local per_assay="${sizes[$((cell / 3))]}"
  local replicate=$((cell % 3 + 1))
  REEVAL_MODEL_TYPE="finetuned"
  ((task >= 21)) && REEVAL_MODEL_TYPE="linear_probe"
  REEVAL_NAME="tair10_targets_${per_assay}_rep${replicate}"
  REEVAL_CELL_DIR="${OUTPUT_ROOT}/${REEVAL_NAME}/${REEVAL_MODEL_TYPE}"
}

read_accepted_reevaluation() {
  local task="$1"
  local manifest checkpoint_name expected_run expected_status marker
  local training_provenance recorded_checkpoint_hash
  resolve_cell_identity "${task}"
  manifest="${REEVAL_CELL_DIR}/accepted_attempt.tsv"
  if [[ ! -s "${manifest}" ]]; then
    REEVAL_SKIP_REASON="missing accepted_attempt.tsv"
    return 1
  fi
  REEVAL_ATTEMPT="$(awk -F '\t' '$1=="attempt_number"{print $2}' "${manifest}")"
  REEVAL_SEED="$(awk -F '\t' '$1=="seed"{print $2}' "${manifest}")"
  REEVAL_RUN_DIR="$(awk -F '\t' '$1=="attempt_dir"{print $2}' "${manifest}")"
  REEVAL_CLASSIFICATION="$(awk -F '\t' '$1=="classification"{print $2}' \
    "${manifest}")"
  REEVAL_AMP_MODE="$(awk -F '\t' '$1=="amp_mode"{print $2}' "${manifest}")"
  if [[ ! "${REEVAL_ATTEMPT}" =~ ^[1-3]$ ||
        ! "${REEVAL_SEED}" =~ ^[0-9]+$ ]]; then
    REEVAL_SKIP_REASON="accepted manifest has invalid attempt or seed"
    return 1
  fi
  expected_run="${REEVAL_CELL_DIR}/attempts/attempt_${REEVAL_ATTEMPT}_seed${REEVAL_SEED}"
  if [[ "${REEVAL_RUN_DIR}" != "${expected_run}" || ! -d "${REEVAL_RUN_DIR}" ]]; then
    REEVAL_SKIP_REASON="accepted attempt directory is missing or inconsistent"
    return 1
  fi
  if [[ "$(awk -F '\t' '$1=="test_used_for_retry_acceptance_or_selection"{print $2}' \
      "${manifest}")" != false ]]; then
    REEVAL_SKIP_REASON="accepted manifest does not exclude test-based selection"
    return 1
  fi
  case "${REEVAL_CLASSIFICATION}" in
    clean_pass)
      marker="${REEVAL_RUN_DIR}/train/complete.tsv"
      expected_status=0
      ;;
    recovered_pass)
      marker="${REEVAL_RUN_DIR}/train/recovered_from_nonfinite.tsv"
      expected_status=20
      ;;
    *)
      REEVAL_SKIP_REASON="accepted classification is not clean_pass or recovered_pass"
      return 1
      ;;
  esac
  if [[ ! -s "${marker}" ]] ||
     ! grep -qx $'final_exit_status\t'"${expected_status}" "${marker}"; then
    REEVAL_SKIP_REASON="accepted training terminal marker is missing or invalid"
    return 1
  fi
  if [[ "${REEVAL_MODEL_TYPE}" == finetuned ]]; then
    if [[ "${REEVAL_AMP_MODE}" != fp16 && "${REEVAL_AMP_MODE}" != bf16 &&
          "${REEVAL_AMP_MODE}" != off ]]; then
      REEVAL_SKIP_REASON="accepted fine-tuning AMP mode is missing or invalid"
      return 1
    fi
    if ! "${CONDA_PYTHON:-/mnt/home/john7932/anaconda3/envs/enformer/bin/python}" - \
      "${REEVAL_RUN_DIR}/training_summary.json" "${REEVAL_CLASSIFICATION}" <<'PY'
import json
import math
import sys
from pathlib import Path

path, classification = Path(sys.argv[1]), sys.argv[2]
if not path.is_file():
    raise SystemExit(1)
summary = json.loads(path.read_text())
expected = "clean_complete" if classification == "clean_pass" else "recovered_from_nonfinite"
checkpoint = summary.get("checkpoint") or {}
valid = (
    summary.get("status") == expected
    and checkpoint.get("strict_load", {}).get("succeeded") is True
    and checkpoint.get("stored_state", {}).get("nonfinite_tensor_count") == 0
    and isinstance(checkpoint.get("sha256"), str)
    and math.isfinite(checkpoint.get("validation_poisson_nll", float("nan")))
)
raise SystemExit(0 if valid else 1)
PY
    then
      REEVAL_SKIP_REASON="training summary does not prove a finite strict checkpoint"
      return 1
    fi
  else
    REEVAL_AMP_MODE="not_applicable"
  fi
  checkpoint_name="${REEVAL_NAME}_${REEVAL_MODEL_TYPE}.pth"
  REEVAL_CHECKPOINT="${REEVAL_RUN_DIR}/${checkpoint_name}"
  REEVAL_CHECKPOINT_HASH_FILE="${REEVAL_CHECKPOINT}.sha256"
  if [[ ! -s "${REEVAL_CHECKPOINT}" ||
        ! -s "${REEVAL_CHECKPOINT_HASH_FILE}" ]]; then
    REEVAL_SKIP_REASON="checkpoint or checkpoint SHA-256 file is missing"
    return 1
  fi
  if ! sha256sum --check --status "${REEVAL_CHECKPOINT_HASH_FILE}"; then
    REEVAL_SKIP_REASON="checkpoint SHA-256 verification failed"
    return 1
  fi
  REEVAL_CHECKPOINT_SHA256="$(cut -d' ' -f1 "${REEVAL_CHECKPOINT_HASH_FILE}")"
  training_provenance="${REEVAL_RUN_DIR}/train/provenance.tsv"
  recorded_checkpoint_hash="$(awk -F '\t' \
    '$1=="checkpoint_sha256"{value=$2} END{print value}' \
    "${training_provenance}" 2>/dev/null || true)"
  if [[ ! "${recorded_checkpoint_hash}" =~ ^[0-9a-f]{64}$ ]]; then
    REEVAL_SKIP_REASON="training provenance has no valid checkpoint SHA-256"
    return 1
  fi
  if [[ "${recorded_checkpoint_hash}" != "${REEVAL_CHECKPOINT_SHA256}" ]]; then
    REEVAL_SKIP_REASON="checkpoint hash differs from training provenance"
    return 1
  fi
  if [[ "${REEVAL_MODEL_TYPE}" == finetuned ]] &&
     ! "${CONDA_PYTHON:-/mnt/home/john7932/anaconda3/envs/enformer/bin/python}" - \
       "${REEVAL_RUN_DIR}/training_summary.json" \
       "${REEVAL_CHECKPOINT_SHA256}" <<'PY'
import json
import sys
from pathlib import Path

summary = json.loads(Path(sys.argv[1]).read_text())
raise SystemExit(0 if summary["checkpoint"]["sha256"] == sys.argv[2] else 1)
PY
  then
    REEVAL_SKIP_REASON="checkpoint hash differs from training summary"
    return 1
  fi
  REEVAL_STAGE_DIR="${REEVAL_RUN_DIR}/evaluate"
  REEVAL_OUTPUT_DIR="${REEVAL_CELL_DIR}/accepted_plotting_outputs"
  return 0
}

archive_forced_evaluation() {
  local stamp archive_root
  stamp="$(date -u +%Y%m%dT%H%M%SZ)"
  archive_root="${REEVAL_CELL_DIR}/interrupted_evaluations"
  REEVAL_ARCHIVE_DIR="${archive_root}/evaluation.interrupted.${stamp}.$$"
  if [[ -e "${REEVAL_STAGE_DIR}" || -e "${REEVAL_STAGE_DIR}.lock" ||
        -e "${REEVAL_OUTPUT_DIR}" ]]; then
    mkdir -p "${REEVAL_ARCHIVE_DIR}"
    [[ -e "${REEVAL_STAGE_DIR}" ]] &&
      mv "${REEVAL_STAGE_DIR}" "${REEVAL_ARCHIVE_DIR}/stage"
    [[ -e "${REEVAL_STAGE_DIR}.lock" ]] &&
      mv "${REEVAL_STAGE_DIR}.lock" "${REEVAL_ARCHIVE_DIR}/stage.lock"
    [[ -e "${REEVAL_OUTPUT_DIR}" ]] &&
      mv "${REEVAL_OUTPUT_DIR}" "${REEVAL_ARCHIVE_DIR}/outputs"
  fi
  return 0
}

if ((FORCE_REEVALUATE)); then
  reevaluation_failures=0
  reevaluation_eligible=0
  reevaluation_skipped=0
  for ((task=START; task<=END; task++)); do
    if ! read_accepted_reevaluation "${task}"; then
      printf 'force_reevaluate_task=%s\tstatus=skipped\treason=%s\n' \
        "${task}" "${REEVAL_SKIP_REASON}"
      reevaluation_skipped=$((reevaluation_skipped + 1))
      continue
    fi
    reevaluation_eligible=$((reevaluation_eligible + 1))
    if ((PLAN)); then
      printf 'force_reevaluate_task=%s\tstatus=eligible\tmodel_type=%s\taccepted_seed=%s\taccepted_attempt=%s\taccepted_run_dir=%s\tcheckpoint=%s\tcheckpoint_sha256=%s\tarchive_stage=%s\tarchive_outputs=%s\n' \
        "${task}" "${REEVAL_MODEL_TYPE}" "${REEVAL_SEED}" \
        "${REEVAL_ATTEMPT}" "${REEVAL_RUN_DIR}" "${REEVAL_CHECKPOINT}" \
        "${REEVAL_CHECKPOINT_SHA256}" "${REEVAL_STAGE_DIR}" \
        "${REEVAL_OUTPUT_DIR}"
      run_stage evaluate "${task}" "${REEVAL_SEED}" "${REEVAL_ATTEMPT}" \
        "${REEVAL_AMP_MODE}"
      continue
    fi
    archive_forced_evaluation
    set +e
    run_stage evaluate "${task}" "${REEVAL_SEED}" "${REEVAL_ATTEMPT}" \
      "${REEVAL_AMP_MODE}"
    reevaluation_status=$?
    set -e
    if ((reevaluation_status != 0)); then
      reevaluation_failures=$((reevaluation_failures + 1))
      printf 'force_reevaluate_task=%s\tstatus=failed\texit_status=%s\n' \
        "${task}" "${reevaluation_status}" >&2
    else
      printf 'force_reevaluate_task=%s\tstatus=complete\n' "${task}"
    fi
  done
  printf 'force_reevaluate_summary\teligible=%s\tskipped=%s\tfailed=%s\n' \
    "${reevaluation_eligible}" "${reevaluation_skipped}" \
    "${reevaluation_failures}"
  ((reevaluation_failures == 0 && reevaluation_skipped == 0)) || exit 24
  exit 0
fi

overall_status=0
IFS=',' read -r -a retry_seeds <<< "${SEED_LIST}"
for ((task=START; task<=END; task++)); do
  if ((PLAN)); then
    if ((task < 21)); then
      for attempt_index in "${!retry_seeds[@]}"; do
        run_stage train "${task}" "${retry_seeds[$attempt_index]}" "$((attempt_index + 1))"
      done
    else
      run_stage train "${task}" 42 1
    fi
    future_checkpoint=0
    if ((FRESH_LINEAR_PROBE_PLAN && task >= 21)); then
      future_checkpoint=1
    fi
    run_stage evaluate "${task}" 42 1 "${FINETUNE_AMP_MODE}" \
      "${future_checkpoint}"
    continue
  fi

  if ((task >= 21)); then
    # The numerical epoch retry rule applies to the epoch-based fine-tuning
    # cells. Linear probes retain their established fixed-seed, fail-closed
    # training path.
    resolve_train_paths "${task}" 42 1
    run_dir="${RESOLVED_RUN_DIR}"
    cell_dir="${RESOLVED_CELL_DIR}"
    if [[ -e "${run_dir}" ]] &&
       ! { [[ -s "${run_dir}/train/complete.tsv" ]] &&
           grep -qx $'status\tcomplete' "${run_dir}/train/complete.tsv" &&
           grep -qx $'final_exit_status\t0' "${run_dir}/train/complete.tsv" &&
           compgen -G "${run_dir}/tair10_targets_*_linear_probe.pth" >/dev/null; }; then
      archive_incomplete_attempt "${run_dir}" "${cell_dir}"
    fi
    run_stage train "${task}" 42 1
    mkdir -p "${cell_dir}"
    {
      printf 'attempt_number\t1\nseed\t42\nattempt_dir\t%s\n' "${run_dir}"
      printf 'classification\tclean_pass\n'
      printf 'amp_mode\tnot_applicable\n'
      printf 'test_used_for_retry_acceptance_or_selection\tfalse\n'
    } > "${cell_dir}/accepted_attempt.tsv"
    seed=42
    attempt=1
    train_status=0
    attempt_status=clean_pass
  else
  accepted=0
  for attempt_index in "${!retry_seeds[@]}"; do
    seed="${retry_seeds[$attempt_index]}"
    attempt=$((attempt_index + 1))
    resolve_train_paths "${task}" "${seed}" "${attempt}"
    run_dir="${RESOLVED_RUN_DIR}"
    cell_dir="${RESOLVED_CELL_DIR}"
    summary="${run_dir}/training_summary.json"
    if verified_finetune_terminal "${run_dir}"; then
      classification="$("${CONDA_PYTHON:-/mnt/home/john7932/anaconda3/envs/enformer/bin/python}" \
        "${REPO_ROOT}/reproducibility/protocols/numerical_retry_protocol.py" classify "${summary}")"
      attempt_status="$(printf '%s\n' "${classification}" |
        "${CONDA_PYTHON:-/mnt/home/john7932/anaconda3/envs/enformer/bin/python}" -c \
        'import json,sys; print(json.load(sys.stdin)["attempt_status"])')"
      acceptable="$(printf '%s\n' "${classification}" |
        "${CONDA_PYTHON:-/mnt/home/john7932/anaconda3/envs/enformer/bin/python}" -c \
        'import json,sys; print(str(json.load(sys.stdin)["acceptable"]).lower())')"
      if [[ "${acceptable}" == true ]]; then
        train_status="$(printf '%s\n' "${classification}" |
          "${CONDA_PYTHON:-/mnt/home/john7932/anaconda3/envs/enformer/bin/python}" -c \
          'import json,sys; print(20 if json.load(sys.stdin)["attempt_status"]=="recovered_pass" else 0)')"
      else
        echo "Task ${task} attempt ${attempt} seed ${seed}: preserved ${attempt_status}; continuing retry protocol." >&2
        continue
      fi
    else
      archive_incomplete_attempt "${run_dir}" "${cell_dir}"
    set +e
    run_stage train "${task}" "${seed}" "${attempt}"
    train_status=$?
    set -e
    summary="${run_dir}/training_summary.json"
    if [[ -s "${summary}" ]]; then
      classification="$("${CONDA_PYTHON:-/mnt/home/john7932/anaconda3/envs/enformer/bin/python}" \
        "${REPO_ROOT}/reproducibility/protocols/numerical_retry_protocol.py" classify "${summary}")"
      attempt_status="$(printf '%s\n' "${classification}" |
        "${CONDA_PYTHON:-/mnt/home/john7932/anaconda3/envs/enformer/bin/python}" -c \
        'import json,sys; print(json.load(sys.stdin)["attempt_status"])')"
      acceptable="$(printf '%s\n' "${classification}" |
        "${CONDA_PYTHON:-/mnt/home/john7932/anaconda3/envs/enformer/bin/python}" -c \
        'import json,sys; print(str(json.load(sys.stdin)["acceptable"]).lower())')"
      printf '%s\n' "${classification}" > "${run_dir}/attempt_classification.json"
    else
      attempt_status="failed"
      acceptable="false"
    fi
    fi
    {
      printf 'attempt_number\t%s\nseed\t%s\ntraining_exit_status\t%s\n' \
        "${attempt}" "${seed}" "${train_status}"
      printf 'attempt_status\t%s\naccepted\t%s\n' "${attempt_status}" "${acceptable}"
      printf 'amp_mode\t%s\n' "${FINETUNE_AMP_MODE}"
    } > "${run_dir}/attempt_status.tsv"
    if [[ "${acceptable}" == true ]]; then
      mkdir -p "${cell_dir}"
      {
        printf 'attempt_number\t%s\nseed\t%s\nattempt_dir\t%s\n' \
          "${attempt}" "${seed}" "${run_dir}"
        printf 'classification\t%s\naccepted_at\t%s\n' \
          "${attempt_status}" "$(date --iso-8601=seconds)"
        printf 'amp_mode\t%s\n' "${FINETUNE_AMP_MODE}"
        printf 'test_used_for_retry_acceptance_or_selection\tfalse\n'
      } > "${cell_dir}/accepted_attempt.tsv"
      accepted=1
      break
    fi
    echo "Task ${task} attempt ${attempt} seed ${seed}: ${attempt_status}; retrying." >&2
  done
  if ((accepted == 0)); then
    echo "Task ${task}: all three predeclared numerical attempts failed; stopping." >&2
    exit 23
  fi
  fi

  prepare_evaluation_resume "${run_dir}" "${cell_dir}"
  set +e
  run_stage evaluate "${task}" "${seed}" "${attempt}"
  eval_status=$?
  set -e
  if ((eval_status != 0)); then
    echo "Task ${task} evaluation failed with status ${eval_status}; stopping." >&2
    exit "${eval_status}"
  fi

  classification="${attempt_status}"
  final_status=0
  [[ "${classification}" == recovered_pass ]] && final_status=20
  {
    printf 'classification\t%s\n' "${classification}"
    printf 'training_exit_status\t%s\n' "${train_status}"
    printf 'evaluation_exit_status\t%s\n' "${eval_status}"
    printf 'classified_at\t%s\n' "$(date --iso-8601=seconds)"
    printf 'test_used_for_checkpoint_selection\tfalse\n'
    printf 'accepted_seed\t%s\n' "${seed}"
    printf 'accepted_attempt\t%s\n' "${attempt}"
    if ((task < 21)); then
      printf 'amp_mode\t%s\n' "${FINETUNE_AMP_MODE}"
    else
      printf 'amp_mode\tnot_applicable\n'
    fi
  } > "${cell_dir}/pilot_or_cell_classification.tsv"
  echo "Task ${task}: ${classification}; output=${cell_dir}"
  if ((final_status == 20)); then
    overall_status=20
    echo "Recovered task is evaluable but is not a clean completion." >&2
  fi
done

echo "Audit output root: ${OUTPUT_ROOT}"
exit "${overall_status}"

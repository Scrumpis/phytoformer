#!/usr/bin/env bash
# Source this file from a revalidation job after defining RUN_DIR and COMMAND_TEXT.
set -euo pipefail

record_pre_run_provenance() {
  local repo_root="$1" checkpoint="$2" targets="$3" statistics="$4" sequences="$5" script="$6" selection_list="${7:-}"
  mkdir -p "${RUN_DIR}"
  {
    echo "recorded_at=$(date --iso-8601=seconds)"
    echo "git_commit=$(git -C "${repo_root}" rev-parse HEAD)"
    echo "git_status_begin"
    git -C "${repo_root}" status --short
    echo "git_status_end"
    echo "activation_contract=HeadAdapterWrapper output_activation=nn.Softplus; callers do not reactivate; Poisson receives wrapper output"
    echo "command=${COMMAND_TEXT}"
    echo "slurm_job_id=${SLURM_JOB_ID:-not_running_under_slurm}"
    echo "slurm_array_job_id=${SLURM_ARRAY_JOB_ID:-not_an_array}"
    echo "slurm_array_task_id=${SLURM_ARRAY_TASK_ID:-not_an_array}"
    echo "slurm_job_name=${SLURM_JOB_NAME:-not_running_under_slurm}"
    echo "slurm_node_list=${SLURM_JOB_NODELIST:-not_running_under_slurm}"
    for provenance_script in ${SCRIPT_HASH_PATHS:-${script}}; do sha256sum "${provenance_script}"; done
    [[ -n "${checkpoint}" ]] && sha256sum "${checkpoint}"
    sha256sum "${targets}" "${statistics}" "${sequences}"
    if [[ -n "${selection_list}" ]]; then sha256sum "${selection_list}"; else echo "sequence_selection_list=none_all_examples"; fi
    echo "python=$(python --version 2>&1)"
    python -m pip freeze
  } > "${RUN_DIR}/provenance.pre.txt"
}

record_post_run_provenance() {
  date --iso-8601=seconds > "${RUN_DIR}/completed_at.txt"
  find "${RUN_DIR}" -type f ! -name 'output_hashes.sha256' -print0 \
    | sort -z | xargs -0 sha256sum > "${RUN_DIR}/output_hashes.sha256"
}

#!/usr/bin/env bash
# Sequential corrected subset launcher for an existing interactive H200 allocation.
set -euo pipefail

usage() {
  echo "Usage: $0 --stage train|evaluate --start-task N [--end-task N] [--runtime conda|sif] [--dry-run]" >&2
}

STAGE=""
START=""
END=""
RUNTIME="conda"
DRY_RUN=0
while (($#)); do
  case "$1" in
    --stage) STAGE="$2"; shift 2 ;;
    --start-task) START="$2"; shift 2 ;;
    --end-task) END="$2"; shift 2 ;;
    --runtime) RUNTIME="$2"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    *) usage; exit 2 ;;
  esac
done
[[ "${STAGE}" == train || "${STAGE}" == evaluate ]] || { usage; exit 2; }
[[ "${START}" =~ ^([0-9]|[1-3][0-9]|4[01])$ ]] || { usage; exit 2; }
END="${END:-${START}}"
[[ "${END}" =~ ^([0-9]|[1-3][0-9]|4[01])$ ]] || { usage; exit 2; }
((START <= END)) || { echo "start task exceeds end task" >&2; exit 2; }
[[ "${RUNTIME}" == conda || "${RUNTIME}" == sif ]] || { usage; exit 2; }

REPO_ROOT="/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer"
TASK_RUNNER="${REPO_ROOT}/revalidation/run_subset_task.sh"
[[ -x "${TASK_RUNNER}" ]] || { echo "Task runner is not executable: ${TASK_RUNNER}" >&2; exit 3; }
if ((!DRY_RUN)); then
  [[ -n "${SLURM_JOB_ID:-}" ]] || {
    echo "This launcher requires an existing interactive Slurm allocation." >&2
    exit 3
  }
  [[ -n "${CUDA_VISIBLE_DEVICES:-}" ]] || { echo "No allocated GPU is visible." >&2; exit 3; }
fi

for ((task=START; task<=END; task++)); do
  if ((!DRY_RUN)) && command -v scontrol >/dev/null; then
    end_epoch="$(scontrol show job "${SLURM_JOB_ID}" |
      sed -n 's/.*EndTime=\\([^ ]*\\).*/\\1/p' | head -1)"
    if [[ -n "${end_epoch}" && "${end_epoch}" != Unknown ]]; then
      remaining=$(( $(date -d "${end_epoch}" +%s) - $(date +%s) ))
      if ((remaining < 1800)); then
        echo "Stopping before task ${task}: less than 30 minutes remain."
        printf 'Resume: %q --stage %q --start-task %q --end-task %q --runtime %q\n' \
          "$0" "${STAGE}" "${task}" "${END}" "${RUNTIME}"
        exit 0
      fi
    fi
  fi
  args=(--stage "${STAGE}" --task-id "${task}" --runtime "${RUNTIME}")
  ((DRY_RUN)) && args+=(--dry-run)
  "${TASK_RUNNER}" "${args[@]}"
done

if ((END < 41)); then
  next=$((END + 1))
  printf 'Resume: %q --stage %q --start-task %q --end-task 41 --runtime %q\n' \
    "$0" "${STAGE}" "${next}" "${RUNTIME}"
fi

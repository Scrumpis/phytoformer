#!/usr/bin/env bash
set -euo pipefail

SUBSETS_DIR="/mnt/gs21/scratch/john7932/enformer/athaliana/evaluation/subsets"
JOB_SCRIPT="eval_subset.sb"
DO_FINETUNED=1
DO_PROBE=1
RETRIES=5

# Which split to evaluate (train|valid|test)
EVAL_SPLIT="${EVAL_SPLIT:-test}"

# NEW: how many tracks per “unit” in the subset name (ATAC+ChIP => 2)
TRACK_MULTIPLIER="${TRACK_MULTIPLIER:-2}"

[[ -f "${JOB_SCRIPT}" ]] || { echo "ERROR: job script not found: ${JOB_SCRIPT}"; exit 2; }

mkdir -p logs

# Safe against no matches even with pipefail
mapfile -t TARGET_FILES < <(compgen -G "${SUBSETS_DIR}/tair10_targets_*.txt" | grep -v '_log\.txt$' | sort || true)
echo "Found ${#TARGET_FILES[@]} target files under ${SUBSETS_DIR}"

submitted=0 skipped=0 failed=0

submit_job () {
  local tgt="$1" baseline="$2"
  local attempt=1
  while (( attempt <= RETRIES )); do
    if jid=$(sbatch --parsable \
        --export=ALL,TARGET_FILE="${tgt}",BASELINE="${baseline}",EVAL_SPLIT="${EVAL_SPLIT}",TRACK_MULTIPLIER="${TRACK_MULTIPLIER}" \
        "${JOB_SCRIPT}" 2>&1); then
      echo "  → submitted [${baseline}] JobID ${jid}"
      ((++submitted))          # pre-increment (safe with set -e)
      return 0
    else
      echo "  ✖ submit failed (attempt ${attempt}/${RETRIES}) for ${tgt} [${baseline}]: ${jid}"
      sleep $((attempt))
    fi
    ((attempt++))
  done
  ((++failed))                 # pre-increment
  return 1
}

for TGT in "${TARGET_FILES[@]}"; do
  STEM="${TGT%.txt}"
  BASENAME="$(basename "${STEM}")"
  OUTDIR="${STEM}"

  if (( DO_FINETUNED )); then
    OUT_FT="${OUTDIR}/eval_finetuned/summary.json"
    if [[ -s "${OUT_FT}" ]]; then
      echo "⏩  Skip ${BASENAME} [finetuned] — exists"
      ((++skipped))            # pre-increment
    else
      echo "🚀 Submitting ${BASENAME} [finetuned] (EVAL_SPLIT=${EVAL_SPLIT}, TRACK_MULTIPLIER=${TRACK_MULTIPLIER})"
      submit_job "${TGT}" "finetuned" || true
      sleep 0.1
    fi
  fi

  if (( DO_PROBE )); then
    OUT_PR="${OUTDIR}/eval_probe/summary.json"
    if [[ -s "${OUT_PR}" ]]; then
      echo "⏩  Skip ${BASENAME} [linear_probe] — exists"
      ((++skipped))            # pre-increment
    else
      echo "🚀 Submitting ${BASENAME} [linear_probe] (EVAL_SPLIT=${EVAL_SPLIT}, TRACK_MULTIPLIER=${TRACK_MULTIPLIER})"
      submit_job "${TGT}" "linear_probe" || true
      sleep 0.1
    fi
  fi
done

echo "Done. Submitted: ${submitted}  Skipped: ${skipped}  Failed: ${failed}"

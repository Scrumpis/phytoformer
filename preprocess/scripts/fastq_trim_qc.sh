#!/bin/bash
# fastq_trim_qc.sh
# Run this script *inside* your container: singularity exec ... ./fastq_trim_qc.sh

set -euo pipefail

# Defaults
THREADS=4
OUTDIR="."
LIST=""
SINGLE=""
SKIP_FASTQC=false

usage() {
  echo "Usage:"
  echo "  $0 -i SRR12345678 [-t 8] [-o output_dir] [-s]"
  echo "  $0 -l sra_ids.txt    [-t 8] [-o output_dir] [-s]"
  echo "  -s : Skip FastQC (optional)"
  exit 1
}

while getopts ":i:l:t:o:s" opt; do
  case "$opt" in
    i) SINGLE="$OPTARG" ;;
    l) LIST="$OPTARG" ;;
    t) THREADS="$OPTARG" ;;
    o) OUTDIR="$OPTARG" ;;
    s) SKIP_FASTQC=true ;;
    \?) echo "Invalid option: -$OPTARG" >&2; usage ;;
    :)  echo "Option -$OPTARG requires an argument." >&2; usage ;;
  esac
done

# Basic checks
if [[ -z "${SINGLE}" && -z "${LIST}" ]]; then
  echo "Error: Provide -i (SRA ID) or -l (list of SRA IDs)." >&2
  usage
fi

# Tool checks
need() { command -v "$1" >/dev/null 2>&1 || { echo "Error: '$1' not found in PATH." >&2; exit 1; }; }
need fastp
need jq
if [[ "${SKIP_FASTQC}" != true ]]; then
  need fastqc
fi

# Prepare output
mkdir -p "${OUTDIR}"
TMP_SUMMARY_DIR="${OUTDIR}/tmp_summary"
mkdir -p "${TMP_SUMMARY_DIR}"
SUMMARY="${OUTDIR}/summary.tsv"

# Header if new
if [[ ! -f "${SUMMARY}" ]]; then
  echo -e "SRA_ID\tMode\tRaw_Reads\tClean_Reads\tQ30_Rate(%)\tDup_Rate(%)" > "${SUMMARY}"
fi

# Track already summarized SRRs
declare -A DONE
while IFS=$'\t' read -r id _rest; do
  [[ "${id}" == "SRA_ID" ]] && continue
  DONE["${id}"]=1 || true
done < "${SUMMARY}"

# Cleanup tmp summary dir on exit
cleanup() { [[ -d "${TMP_SUMMARY_DIR}" ]] && rm -rf "${TMP_SUMMARY_DIR}"; }
trap cleanup EXIT

process_trim_qc() {
  local SRA_ID="$1"
  # Skip if already summarized
  if [[ -n "${DONE[${SRA_ID}]:-}" ]]; then
    echo "  ⚠️  ${SRA_ID} already in summary.tsv — skipping."
    return 0
  fi

  echo "==> Processing ${SRA_ID}"
  local SRA_DIR="${OUTDIR}/${SRA_ID}"
  mkdir -p "${SRA_DIR}"

  local R1="${SRA_DIR}/${SRA_ID}_1.fastq.gz"
  local R2="${SRA_DIR}/${SRA_ID}_2.fastq.gz"
  local SE="${SRA_DIR}/${SRA_ID}.fastq.gz"

  local MODE=""
  if [[ -f "${R1}" && -f "${R2}" ]]; then
    MODE="PE"
  elif [[ -f "${SE}" ]]; then
    MODE="SE"
    R1="${SE}"
  else
    echo "  ❌ No valid FASTQ files found for ${SRA_ID} — skipping."
    return 1
  fi
  echo "  🔍 Mode: ${MODE}"

  local TRIM_R1="${SRA_DIR}/${SRA_ID}_trimmed_1.fastq.gz"
  local TRIM_R2="${SRA_DIR}/${SRA_ID}_trimmed_2.fastq.gz"
  local FASTP_JSON="${SRA_DIR}/${SRA_ID}_fastp.json"

  # Skip if final outputs exist
  if [[ "${MODE}" == "PE" && -f "${TRIM_R1}" && -f "${TRIM_R2}" && -f "${FASTP_JSON}" ]]; then
    echo "  ✅ Trimmed PE files and fastp JSON found — skipping."
    echo -e "${SRA_ID}\t${MODE}\t(skipped — files exist)" > "${TMP_SUMMARY_DIR}/${SRA_ID}.tsv"
    return 0
  elif [[ "${MODE}" == "SE" && -f "${TRIM_R1}" && -f "${FASTP_JSON}" ]]; then
    echo "  ✅ Trimmed SE file and fastp JSON found — skipping."
    echo -e "${SRA_ID}\t${MODE}\t(skipped — files exist)" > "${TMP_SUMMARY_DIR}/${SRA_ID}.tsv"
    return 0
  fi

  if [[ "${SKIP_FASTQC}" != true ]]; then
    echo "  📊 FastQC (pre-trim)"
    if [[ "${MODE}" == "PE" ]]; then
      fastqc -t "${THREADS}" -o "${SRA_DIR}" "${R1}" "${R2}"
    else
      fastqc -t "${THREADS}" -o "${SRA_DIR}" "${R1}"
    fi
  fi

  echo "  ✂️  Trimming with fastp"
  if [[ "${MODE}" == "PE" ]]; then
    fastp -w "${THREADS}" -i "${R1}" -I "${R2}" -o "${TRIM_R1}" -O "${TRIM_R2}" \
      --detect_adapter_for_pe -h "${SRA_DIR}/${SRA_ID}_fastp.html" -j "${FASTP_JSON}"
  else
    fastp -w "${THREADS}" -i "${R1}" -o "${TRIM_R1}" \
      -h "${SRA_DIR}/${SRA_ID}_fastp.html" -j "${FASTP_JSON}"
  fi

  if [[ "${SKIP_FASTQC}" != true ]]; then
    echo "  📊 FastQC (post-trim)"
    if [[ "${MODE}" == "PE" ]]; then
      fastqc -t "${THREADS}" -o "${SRA_DIR}" "${TRIM_R1}" "${TRIM_R2}"
    else
      fastqc -t "${THREADS}" -o "${SRA_DIR}" "${TRIM_R1}"
    fi
  fi

  # Extract metrics from fastp JSON
  local METRICS
  METRICS=$(jq -r \
    '.summary | [.before_filtering.total_reads, .after_filtering.total_reads, .after_filtering.q30_rate, .duplication.rate] | @tsv' \
    "${FASTP_JSON}")

  echo -e "${SRA_ID}\t${MODE}\t${METRICS}" > "${TMP_SUMMARY_DIR}/${SRA_ID}.tsv"
  echo "  ✅ Done with ${SRA_ID}"
}

export -f process_trim_qc
export OUTDIR THREADS SKIP_FASTQC TMP_SUMMARY_DIR
# DONE associative array is local to this script; presence is captured per-run

if [[ -n "${SINGLE}" ]]; then
  process_trim_qc "${SINGLE}"
else
  [[ -f "${LIST}" ]] || { echo "Error: List file '${LIST}' not found." >&2; exit 1; }

  PER_JOB_THREADS=4
  JOBS=$(( THREADS / PER_JOB_THREADS ))
  [[ "${JOBS}" -lt 1 ]] && JOBS=1
  echo "🧵 Running with ${THREADS} threads total, ${PER_JOB_THREADS} per job → ${JOBS} jobs in parallel."

  if head -n 1 "${LIST}" | grep -q -P '\bRun\b'; then
    echo "  🔍 Detected TSV format with 'Run' column — extracting SRRs"
    tail -n +2 "${LIST}" | cut -f1 | grep -v '^$' | xargs -n 1 -P "${JOBS}" -I {} bash -c 'process_trim_qc "$@"' _ {}
  else
    echo "  🔍 Detected plain list of SRA IDs"
    grep -v '^$' "${LIST}" | xargs -n 1 -P "${JOBS}" -I {} bash -c 'process_trim_qc "$@"' _ {}
  fi

  # Merge results into summary
  cat "${TMP_SUMMARY_DIR}"/*.tsv >> "${SUMMARY}"
fi

echo "✅ All done. Summary written to: ${SUMMARY}"

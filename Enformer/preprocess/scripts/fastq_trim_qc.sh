#!/bin/bash

# Default values
THREADS=4
OUTDIR="."
LIST=""
SINGLE=""
CONTAINER=""
SKIP_FASTQC=false

usage() {
  echo "Usage:"
  echo "  $0 -c container.sif -i SRR12345678 [-t 8] [-o output_dir] [-s]"
  echo "  $0 -c container.sif -l sra_ids.txt [-t 8] [-o output_dir] [-s]"
  echo "  -s : Skip FastQC (optional)"
  exit 1
}

while getopts ":i:l:t:o:c:s" opt; do
  case $opt in
    i) SINGLE="$OPTARG" ;;
    l) LIST="$OPTARG" ;;
    t) THREADS="$OPTARG" ;;
    o) OUTDIR="$OPTARG" ;;
    c) CONTAINER="$OPTARG" ;;
    s) SKIP_FASTQC=true ;;
    \?) echo "Invalid option -$OPTARG" >&2; usage ;;
  esac
done

# Check required inputs
if [[ -z "$SINGLE" && -z "$LIST" ]]; then
  echo "Error: Provide -i (SRA ID) or -l (list of SRA IDs)." >&2
  usage
fi

if [[ -z "$CONTAINER" ]]; then
  echo "Error: Provide path to Singularity container with -c." >&2
  usage
fi

if [[ ! -f "$CONTAINER" ]]; then
  echo "Error: Singularity container '$CONTAINER' not found." >&2
  exit 1
fi

# Create output dir and prepare temp summary file directory
mkdir -p "$OUTDIR"
TMP_SUMMARY_DIR="$OUTDIR/tmp_summary"
mkdir -p "$TMP_SUMMARY_DIR"
SUMMARY="$OUTDIR/summary.tsv"

# Write header only if summary doesn't exist
if [[ ! -f "$SUMMARY" ]]; then
  echo -e "SRA_ID\tMode\tRaw_Reads\tClean_Reads\tQ30_Rate(%)\tDup_Rate(%)" > "$SUMMARY"
fi

# Get set of SRRs already summarized
declare -A DONE
while IFS=$'\t' read -r id _; do
  [[ "$id" == "SRA_ID" ]] && continue  # Skip header
  DONE["$id"]=1
done < "$SUMMARY"

# Function: trim & QC for one SRA
process_trim_qc() {
  SRA_ID=$1
  # Skip if already summarized
  if [[ -n "${DONE[$SRA_ID]}" ]]; then
    echo "  ⚠️  $SRA_ID already in summary.tsv — skipping."
    return 0
  fi
  echo "==> Processing $SRA_ID"
  SRA_DIR="$OUTDIR/$SRA_ID"
  mkdir -p "$SRA_DIR"

  R1="$SRA_DIR/${SRA_ID}_1.fastq.gz"
  R2="$SRA_DIR/${SRA_ID}_2.fastq.gz"
  SE="$SRA_DIR/${SRA_ID}.fastq.gz"

  # Determine mode
  if [[ -f "$R1" && -f "$R2" ]]; then
    MODE="PE"
  elif [[ -f "$SE" ]]; then
    MODE="SE"
    R1="$SE"
  else
    echo "  ❌ No valid FASTQ files found for $SRA_ID — skipping."
    return 1
  fi

  TRIM_R1="$SRA_DIR/${SRA_ID}_trimmed_1.fastq.gz"
  TRIM_R2="$SRA_DIR/${SRA_ID}_trimmed_2.fastq.gz"
  FASTP_JSON="$SRA_DIR/${SRA_ID}_fastp.json"

  # === SKIP ENTIRELY if final output exists
  if [[ "$MODE" == "PE" && -f "$TRIM_R1" && -f "$TRIM_R2" && -f "$FASTP_JSON" ]]; then
    echo "  ✅ Trimmed PE files and fastp JSON found — skipping."
    echo -e "${SRA_ID}\t${MODE}\t(skipped — files exist)" > "$TMP_SUMMARY_DIR/${SRA_ID}.tsv"
    return 0
  elif [[ "$MODE" == "SE" && -f "$TRIM_R1" && -f "$FASTP_JSON" ]]; then
    echo "  ✅ Trimmed SE file and fastp JSON found — skipping."
    echo -e "${SRA_ID}\t${MODE}\t(skipped — files exist)" > "$TMP_SUMMARY_DIR/${SRA_ID}.tsv"
    return 0
  fi

  echo "  🔍 Mode: $MODE"

  if [[ "$SKIP_FASTQC" != true ]]; then
    echo "  📊 FastQC (pre-trim)"
    if [[ "$MODE" == "PE" ]]; then
      singularity exec "$CONTAINER" fastqc -t "$THREADS" -o "$SRA_DIR" "$R1" "$R2"
    else
      singularity exec "$CONTAINER" fastqc -t "$THREADS" -o "$SRA_DIR" "$R1"
    fi
  fi

  TRIM_R1="$SRA_DIR/${SRA_ID}_trimmed_1.fastq.gz"
  TRIM_R2="$SRA_DIR/${SRA_ID}_trimmed_2.fastq.gz"

  echo "  ✂️  Trimming with fastp"
  if [[ "$MODE" == "PE" ]]; then
    singularity exec "$CONTAINER" fastp -w "$THREADS" -i "$R1" -I "$R2" -o "$TRIM_R1" -O "$TRIM_R2" \
      --detect_adapter_for_pe -h "$SRA_DIR/${SRA_ID}_fastp.html" -j "$SRA_DIR/${SRA_ID}_fastp.json"
  else
    singularity exec "$CONTAINER" fastp -w "$THREADS" -i "$R1" -o "$TRIM_R1" \
      -h "$SRA_DIR/${SRA_ID}_fastp.html" -j "$SRA_DIR/${SRA_ID}_fastp.json"
  fi

  if [[ "$SKIP_FASTQC" != true ]]; then
    echo "  📊 FastQC (post-trim)"
    if [[ "$MODE" == "PE" ]]; then
      singularity exec "$CONTAINER" fastqc -t "$THREADS" -o "$SRA_DIR" "$TRIM_R1" "$TRIM_R2"
    else
      singularity exec "$CONTAINER" fastqc -t "$THREADS" -o "$SRA_DIR" "$TRIM_R1"
    fi
  fi

  METRICS=$(singularity exec "$CONTAINER" jq -r \
    '.summary | [.before_filtering.total_reads, .after_filtering.total_reads, .after_filtering.q30_rate, .duplication.rate] | @tsv' \
    "$SRA_DIR/${SRA_ID}_fastp.json")

  echo -e "${SRA_ID}\t${MODE}\t${METRICS}" > "$TMP_SUMMARY_DIR/${SRA_ID}.tsv"
  echo "  ✅ Done with $SRA_ID"
}

export -f process_trim_qc
export CONTAINER THREADS OUTDIR SKIP_FASTQC TMP_SUMMARY_DIR

if [[ -n "$SINGLE" ]]; then
  process_trim_qc "$SINGLE"
elif [[ -n "$LIST" ]]; then
  if [[ ! -f "$LIST" ]]; then echo "Error: List file '$LIST' not found." >&2; exit 1; fi

  PER_JOB_THREADS=4
  JOBS=$(( THREADS / PER_JOB_THREADS ))
  echo "🧵 Running with $THREADS threads total, $PER_JOB_THREADS per job → $JOBS jobs in parallel."

  if head -n 1 "$LIST" | grep -q -P '\bRun\b'; then
    echo "  🔍 Detected TSV format with 'Run' column — extracting SRRs"
    tail -n +2 "$LIST" | cut -f1 | grep -v '^$' | xargs -n 1 -P "$JOBS" -I {} bash -c 'process_trim_qc "$@"' _ {}
  else
    echo "  🔍 Detected plain list of SRA IDs"
    grep -v '^$' "$LIST" | xargs -n 1 -P "$JOBS" -I {} bash -c 'process_trim_qc "$@"' _ {}
  fi

  # Concatenate results
  cat "$TMP_SUMMARY_DIR"/*.tsv >> "$SUMMARY"
  rm -r "$TMP_SUMMARY_DIR"
fi

echo "✅ All done. Summary written to: $SUMMARY"

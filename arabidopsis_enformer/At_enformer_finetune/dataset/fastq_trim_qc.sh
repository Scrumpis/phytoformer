#!/bin/bash

# Default values
THREADS=4
OUTDIR="."
LIST=""
SINGLE=""
CONTAINER=""

usage() {
  echo "Usage:"
  echo "  $0 -c container.sif -i SRR12345678 [-t 8] [-o output_dir]"
  echo "  $0 -c container.sif -l sra_ids.txt [-t 8] [-o output_dir]"
  exit 1
}

while getopts ":i:l:t:o:c:" opt; do
  case $opt in
    i) SINGLE="$OPTARG" ;;
    l) LIST="$OPTARG" ;;
    t) THREADS="$OPTARG" ;;
    o) OUTDIR="$OPTARG" ;;
    c) CONTAINER="$OPTARG" ;;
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

# Create OUTDIR for summary only
mkdir -p "$OUTDIR"
SUMMARY="$OUTDIR/summary.tsv"

# Header for TSV
echo -e "SRA_ID\tMode\tRaw_Reads\tClean_Reads\tQ30_Rate(%)\tDup_Rate(%)" > "$SUMMARY"

# Function: trim & QC for one SRA
process_trim_qc() {
  SRA_ID=$1
  echo "==> Processing $SRA_ID"

  SRA_DIR="$OUTDIR/$SRA_ID"
  if [[ ! -d "$SRA_DIR" ]]; then
    echo "  ⚠️  $SRA_DIR does not exist — skipping."
    return 1
  fi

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

  echo "  🔍 Mode: $MODE"

  # FastQC pre-trim
  echo "  📊 FastQC (pre-trim)"
  if [[ "$MODE" == "PE" ]]; then
    singularity exec "$CONTAINER" fastqc -t "$THREADS" -o "$SRA_DIR" "$R1" "$R2"
  else
    singularity exec "$CONTAINER" fastqc -t "$THREADS" -o "$SRA_DIR" "$R1"
  fi

  # Trimmed output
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

  # FastQC post-trim
  echo "  📊 FastQC (post-trim)"
  if [[ "$MODE" == "PE" ]]; then
    singularity exec "$CONTAINER" fastqc -t "$THREADS" -o "$SRA_DIR" "$TRIM_R1" "$TRIM_R2"
  else
    singularity exec "$CONTAINER" fastqc -t "$THREADS" -o "$SRA_DIR" "$TRIM_R1"
  fi

  # Parse fastp json
  METRICS=$(singularity exec "$CONTAINER" jq -r '.summary | [.before_filtering.total_reads, .after_filtering.total_reads, .after_filtering.q30_rate, .duplication.
rate] | @tsv' "$SRA_DIR/${SRA_ID}_fastp.json")
  echo -e "${SRA_ID}\t${MODE}\t${METRICS}" >> "$SUMMARY"

  echo "  ✅ Done with $SRA_ID"
}

# Run on inputs
if [[ -n "$SINGLE" ]]; then
  process_trim_qc "$SINGLE"
elif [[ -n "$LIST" ]]; then
  while IFS= read -r sra || [ -n "$sra" ]; do
    [[ -z "$sra" ]] && continue
    process_trim_qc "$sra"
  done < "$LIST"
fi

echo "✅ All done."

#!/bin/bash

# Default values
THREADS=4
OUTDIR="."
LIST=""
SINGLE=""
CONTAINER=""

# Help message
usage() {
  echo "Usage:"
  echo "  $0 -c container.sif -i SRR12345678 [-t 8] [-o output_dir]"
  echo "  $0 -c container.sif -l srr_ids.txt [-t 8] [-o output_dir]"
  exit 1
}

# Default: don't clean .sra files
CLEAN_SRR=false

# Parse flags
while getopts ":c:i:l:t:o:x" opt; do
  case $opt in
    c) CONTAINER="$OPTARG" ;;
    i) SINGLE="$OPTARG" ;;
    l) LIST="$OPTARG" ;;
    t) THREADS="$OPTARG" ;;
    o) OUTDIR="$OPTARG" ;;
    x) CLEAN_SRR=true ;;  # delete SRR files after extracting data
    \?) echo "Invalid option -$OPTARG" >&2; exit 1 ;;
  esac
done

# Check required args
if [[ -z "$CONTAINER" ]]; then
  echo "Error: Singularity container (-c) is required." >&2
  usage
fi

if [[ -z "$SINGLE" && -z "$LIST" ]]; then
  echo "Error: Provide either -i (single SRR ID) or -l (list of SRR IDs)." >&2
  usage
fi

# Create output dir if it doesn't exist
mkdir -p "$OUTDIR"

# Absolute paths
OUTDIR=$(realpath "$OUTDIR")
CONTAINER=$(realpath "$CONTAINER")

# Function to run prefetch and fasterq-dump via Singularity
process_srr() {
  SRR_ID=$1
  echo "==> Processing $SRR_ID"

  SRR_DIR="$OUTDIR/$SRR_ID"
  mkdir -p "$SRR_DIR"

  SRA_PATH="$SRR_DIR/$SRR_ID.sra"

  # Check if FASTQ files already exist
  echo "  🔍 Looking for fastqs matching: $SRR_DIR/${SRR_ID}*.fastq"
  if compgen -G "$SRR_DIR/${SRR_ID}*.fastq.gz" > /dev/null; then
    echo "  ✅ FASTQ files already exist for $SRR_ID, skipping fasterq-dump and prefetch."

    # Optionally delete .sra if it still exists
    if $CLEAN_SRR && [[ -f "$SRA_PATH" ]]; then
      echo "  🧹 Cleaning up $SRA_PATH"
      rm -f "$SRA_PATH"
    fi
    return 0
  fi

  # Check if we need to prefetch
  if [[ -f "$SRA_PATH" ]]; then
    echo "  🗃 Found existing .sra for $SRR_ID, skipping prefetch."
  else
    echo "  ⬇️  Fetching .sra file for $SRR_ID"
    singularity exec \
      --bind "$OUTDIR:/data","$HOME:/home" \
      "$CONTAINER" \
      prefetch "$SRR_ID" --output-directory /data

    if [ $? -ne 0 ]; then
      echo "  ❌ Failed to prefetch $SRR_ID"
      return 1
    fi
  fi

  # Run fasterq-dump
  echo "  🚀 Running fasterq-dump for $SRR_ID"
  singularity exec \
    --bind "$OUTDIR:/data","$HOME:/home","/tmp:/tmp" \
    "$CONTAINER" \
    fasterq-dump "$SRR_ID" -O "/data/$SRR_ID" --threads "$THREADS" --temp /tmp

  if [ $? -ne 0 ]; then
    echo "  ❌ Failed to convert $SRR_ID to FASTQ"
    return 1
  fi

  # Gzip the fastq files to save space (slow)
  gzip "$SRR_DIR/${SRR_ID}"*.fastq

  # Optionally delete .srr file
  if $CLEAN_SRR && [[ -f "$SRA_PATH" ]]; then
    echo "  🧹 Cleaning up $SRA_PATH"
    rm -f "$SRA_PATH"
  fi
}

# Process SRR IDs
if [[ -n "$SINGLE" ]]; then
  process_srr "$SINGLE"
elif [[ -n "$LIST" ]]; then
  if [[ ! -f "$LIST" ]]; then
    echo "Error: List file '$LIST' not found." >&2
    exit 1
  fi
  while IFS= read -r srr || [ -n "$srr" ]; do
    [[ -z "$srr" ]] && continue
    process_srr "$srr"
  done < "$LIST"
fi

echo "✅ Done."

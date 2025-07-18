#!/bin/bash

# From either a single (-i) or row separated text file list (-l), download SRA files, download associated fastq files and gzip them, and remove used .sra (-x).

# Download sratoolkit container from DockerHub
#singularity pull sratoolkit_3.2.1.sif docker://scrumpis/sratoolkit:latest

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
  echo "  $0 -c container.sif -l sra_ids.txt [-t 8] [-o output_dir]"
  exit 1
}

# Default: don't clean .sra files
CLEAN_SRA=false

# Parse flags
while getopts ":c:i:l:t:o:x" opt; do
  case $opt in
    c) CONTAINER="$OPTARG" ;;
    i) SINGLE="$OPTARG" ;;
    l) LIST="$OPTARG" ;;
    t) THREADS="$OPTARG" ;;
    o) OUTDIR="$OPTARG" ;;
    x) CLEAN_SRA=true ;;  # delete SRA files after extracting data
    \?) echo "Invalid option -$OPTARG" >&2; exit 1 ;;
  esac
done

# Check required args
if [[ -z "$CONTAINER" ]]; then
  echo "Error: Singularity container (-c) is required." >&2
  usage
fi

if [[ -z "$SINGLE" && -z "$LIST" ]]; then
  echo "Error: Provide either -i (single SRA ID) or -l (list of SRA IDs)." >&2
  usage
fi

# Create output dir if it doesn't exist
mkdir -p "$OUTDIR"

# Absolute paths
OUTDIR=$(realpath "$OUTDIR")
CONTAINER=$(realpath "$CONTAINER")

# Function to run prefetch and fasterq-dump via Singularity
process_sra() {
  SRA_ID=$1
  echo "==> Processing $SRA_ID"

  SRA_DIR="$OUTDIR/$SRA_ID"
  mkdir -p "$SRA_DIR"

  SRA_PATH="$SRA_DIR/$SRA_ID.sra"

  # Check if FASTQ files already exist
  echo "  🔍 Looking for fastqs matching: $SRA_DIR/${SRA_ID}*.fastq"
  if compgen -G "$SRA_DIR/${SRA_ID}*.fastq.gz" > /dev/null; then
    echo "  ✅ FASTQ files already exist for $SRA_ID, skipping fasterq-dump and prefetch."

    # Optionally delete .sra if it still exists
    if $CLEAN_SRA && [[ -f "$SRA_PATH" ]]; then
      echo "  🧹 Cleaning up $SRA_PATH"
      rm -f "$SRA_PATH"
    fi
    return 0
  fi

  # Check if we need to prefetch
  if [[ -f "$SRA_PATH" ]]; then
    echo "  🗃 Found existing .sra for $SRA_ID, skipping prefetch."
  else
    echo "  ⬇️  Fetching .sra file for $SRA_ID"
    singularity exec \
      --bind "$OUTDIR:/data","$HOME:/home" \
      "$CONTAINER" \
      prefetch "$SRA_ID" --output-directory /data

    if [ $? -ne 0 ]; then
      echo "  ❌ Failed to prefetch $SRA_ID"
      return 1
    fi
  fi

  # Run fasterq-dump
  echo "  🚀 Running fasterq-dump for $SRA_ID"
  singularity exec \
    --bind "$OUTDIR:/data","$HOME:/home","/tmp:/tmp" \
    "$CONTAINER" \
    fasterq-dump "$SRA_ID" -O "/data/$SRA_ID" --threads "$THREADS" --temp /tmp

  if [ $? -ne 0 ]; then
    echo "  ❌ Failed to convert $SRA_ID to FASTQ"
    return 1
  fi

  # Gzip the fastq files to save space (slow)
  gzip "$SRA_DIR/${SRA_ID}"*.fastq

  # Optionally delete .sra file
  if $CLEAN_SRA && [[ -f "$SRA_PATH" ]]; then
    echo "  🧹 Cleaning up $SRA_PATH"
    rm -f "$SRA_PATH"
  fi
}

# Process SRA IDs
if [[ -n "$SINGLE" ]]; then
  process_sra "$SINGLE"
elif [[ -n "$LIST" ]]; then
  if [[ ! -f "$LIST" ]]; then
    echo "Error: List file '$LIST' not found." >&2
    exit 1
  fi
  while IFS= read -r sra || [ -n "$sra" ]; do
    [[ -z "$sra" ]] && continue
    process_sra "$sra"
  done < "$LIST"
fi

echo "✅ Done."

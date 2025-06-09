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
  echo "  $0 -c container.sif -l sra_ids.txt [-t 8] [-o output_dir]"
  exit 1
}

# Parse arguments
while getopts ":i:l:t:o:c:" opt; do
  case $opt in
    i) SINGLE=$OPTARG ;;
    l) LIST=$OPTARG ;;
    t) THREADS=$OPTARG ;;
    o) OUTDIR=$OPTARG ;;
    c) CONTAINER=$OPTARG ;;
    \?) echo "Invalid option: -$OPTARG" >&2; usage ;;
    :) echo "Option -$OPTARG requires an argument." >&2; usage ;;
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

  singularity exec \
    --bind "$OUTDIR:/data","$HOME:/home" \
    "$CONTAINER" \
    prefetch "$SRA_ID" --output-directory /data

  if [ $? -ne 0 ]; then
    echo "  ❌ Failed to prefetch $SRA_ID"
    return 1
  fi

singularity exec \
  --bind "$OUTDIR:/data","$HOME:/home","/tmp:/tmp" \
  "$CONTAINER" \
  fasterq-dump "$SRA_ID" -O /data --threads "$THREADS" --temp /tmp

  if [ $? -ne 0 ]; then
    echo "  ❌ Failed to convert $SRA_ID to FASTQ"
    return 1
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

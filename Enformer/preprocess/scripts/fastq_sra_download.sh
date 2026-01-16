#!/bin/bash

# Download SRA files, convert to FASTQ, compress with pigz or gzip, optionally clean up .sra files

# === Default values ===
THREADS=4
OUTDIR="."
LIST=""
SINGLE=""
CONTAINER=""
CLEAN_SRA=false
PER_JOB_THREADS=4
TMPDIR="/mnt/gs21/scratch/$USER/fasterq_tmp" # Make this an input flag with default to ./fasterq_tmp
mkdir -p "$TMPDIR"
export TMPDIR

# === Help message ===
usage() {
  echo "Usage:"
  echo "  $0 -c container.sif -i SRR12345678 [-t 8] [-o output_dir]"
  echo "  $0 -c container.sif -l sra_ids.txt [-t 8] [-o output_dir]"
  echo "Options:"
  echo "  -x    Delete .sra files after conversion"
  exit 1
}

# === Parse flags ===
while getopts ":c:i:l:t:o:x" opt; do
  case $opt in
    c) CONTAINER="$OPTARG" ;;
    i) SINGLE="$OPTARG" ;;
    l) LIST="$OPTARG" ;;
    t) THREADS="$OPTARG" ;;
    o) OUTDIR="$OPTARG" ;;
    x) CLEAN_SRA=true ;;
    \?) echo "Invalid option -$OPTARG" >&2; exit 1 ;;
  esac
done

# === Check required args ===
if [[ -z "$CONTAINER" ]]; then echo "Error: Singularity container (-c) is required." >&2; usage; fi
if [[ -z "$SINGLE" && -z "$LIST" ]]; then echo "Error: Provide -i (single) or -l (list)." >&2; usage; fi

# === Create output and log dirs ===
mkdir -p "$OUTDIR"
mkdir -p "$OUTDIR/logs"
OUTDIR=$(realpath "$OUTDIR")
CONTAINER=$(realpath "$CONTAINER")

# === Compression command ===
if command -v pigz &>/dev/null; then
  COMPRESS="pigz -p $PER_JOB_THREADS"
else
  COMPRESS="gzip"
fi

# === Core SRA processing function ===
process_sra() {
  SRA_ID=$1
  LOGFILE="$OUTDIR/logs/${SRA_ID}.log"

  {
    echo "==> Processing $SRA_ID"
    SRA_DIR="$OUTDIR/$SRA_ID"
    mkdir -p "$SRA_DIR"
    SRA_PATH="$SRA_DIR/$SRA_ID.sra"

    if compgen -G "$SRA_DIR/${SRA_ID}"*.fastq.gz > /dev/null; then
      echo "  ✅ FASTQ files already exist, skipping."
      [[ "$CLEAN_SRA" == true && -f "$SRA_PATH" ]] && rm -f "$SRA_PATH"
      exit 0
    fi

    if [[ -f "$SRA_PATH" ]]; then
      echo "  🗃 Found .sra file"
    else
      echo "  ⬇️  Prefetching $SRA_ID"
      singularity exec \
        --bind "$OUTDIR:/data","$HOME:/home" \
        "$CONTAINER" \
        prefetch "$SRA_ID" --max-size 60g --output-directory /data
      [[ $? -ne 0 ]] && echo "  ❌ Prefetch failed" && exit 1
    fi

    echo "  🚀 Running fasterq-dump"
    singularity exec \
      --bind "$OUTDIR:/data","$HOME:/home","$TMPDIR:/tmp" \
      "$CONTAINER" \
      fasterq-dump "$SRA_ID" \
        -O "/data/$SRA_ID" \
        --threads "$PER_JOB_THREADS" \
        --temp /tmp

    [[ $? -ne 0 ]] && echo "  ❌ fasterq-dump failed" && exit 1

    echo "  📦 Compressing fastqs with $COMPRESS"
    $COMPRESS "$SRA_DIR/${SRA_ID}"*.fastq
    rm -rf "$TMPDIR/$SRA_ID"
    [[ "$CLEAN_SRA" == true && -f "$SRA_PATH" ]] && rm -f "$SRA_PATH"

    echo "✅ Done with $SRA_ID"
  } &> "$LOGFILE"
}

export -f process_sra
export OUTDIR CONTAINER CLEAN_SRA PER_JOB_THREADS COMPRESS

# === Process single ID ===
if [[ -n "$SINGLE" ]]; then
  process_sra "$SINGLE"

# === Process list of IDs in parallel ===
elif [[ -n "$LIST" ]]; then
  if [[ ! -f "$LIST" ]]; then echo "Error: List file '$LIST' not found." >&2; exit 1; fi

  JOBS=$(( THREADS / PER_JOB_THREADS ))
  if [[ "$JOBS" -lt 1 ]]; then JOBS=1; fi
  echo "🧵 Running with $THREADS threads total, $PER_JOB_THREADS per job → $JOBS jobs in parallel."

  # Read first column by default.
  # If the first non-empty (non-comment) line starts with "Run" in col1, treat it as a header and skip it.
  SRR_LIST=$(
    awk '
      BEGIN { header_checked=0 }
      /^[[:space:]]*$/ { next }                 # skip blank lines
      /^[[:space:]]*#/ { next }                 # skip comments
      {
        # Split on tabs or spaces
        n = split($0, a, /[[:space:]]+/)
        sra = a[1]

        if (header_checked == 0) {
          header_checked = 1
          if (sra == "Run") next               # header line from SRA RunTable
        }

        print sra
      }
    ' "$LIST"
  )

  echo "$SRR_LIST" | grep -v '^[[:space:]]*$' | xargs -n 1 -P "$JOBS" -I {} bash -c 'process_sra "$@"' _ {}
fi

echo "✅ All jobs submitted. Check $OUTDIR/logs/*.log for output."

#!/bin/bash
set -euo pipefail

# Download SRA files, convert to FASTQ, compress with pigz or gzip, optionally clean up .sra files.
# Intended usage: run this script inside a container context, e.g.:
#   singularity exec --bind ... your_container.sif bash download_sra.sh -l runs.tsv -t 16 -o outdir

# === Default values ===
THREADS=4
OUTDIR="."
LIST=""
SINGLE=""
CLEAN_SRA=false
PER_JOB_THREADS=4

# === Help message ===
usage() {
  echo "Usage:"
  echo "  $0 -i SRR12345678 [-t 8] [-o output_dir] [-x]"
  echo "  $0 -l sra_ids.txt [-t 8] [-o output_dir] [-x]"
  echo "Options:"
  echo "  -i    Single SRA run accession (SRR/ERR/DRR...)"
  echo "  -l    File containing SRA runs in first column; if first non-empty row has 'Run' header, it is skipped"
  echo "  -t    Total threads available (default: $THREADS)"
  echo "  -o    Output directory (default: $OUTDIR)"
  echo "  -x    Delete .sra files after conversion"
  exit 1
}

# === Parse flags ===
while getopts ":i:l:t:o:x" opt; do
  case $opt in
    i) SINGLE="$OPTARG" ;;
    l) LIST="$OPTARG" ;;
    t) THREADS="$OPTARG" ;;
    o) OUTDIR="$OPTARG" ;;
    x) CLEAN_SRA=true ;;
    \?) echo "Invalid option -$OPTARG" >&2; usage ;;
  esac
done

# === Check required args ===
if [[ -z "${SINGLE}" && -z "${LIST}" ]]; then
  echo "Error: Provide -i (single) or -l (list)." >&2
  usage
fi

# === Sanity check: required tools on PATH ===
for tool in prefetch fasterq-dump; do
  if ! command -v "$tool" >/dev/null 2>&1; then
    echo "Error: '$tool' not found on PATH." >&2
    echo "Run this script via 'singularity exec <container> ...' (or otherwise ensure SRA Toolkit is available)." >&2
    exit 1
  fi
done

# === Create output and log dirs ===
mkdir -p "$OUTDIR"
mkdir -p "$OUTDIR/logs"
OUTDIR=$(realpath "$OUTDIR")

# === Run-scoped temporary directory (under output dir) ===
RUN_TMPDIR="$OUTDIR/.tmp"
mkdir -p "$RUN_TMPDIR"
export RUN_TMPDIR

# === Compression command ===
if command -v pigz >/dev/null 2>&1; then
  COMPRESS="pigz -p $PER_JOB_THREADS"
else
  COMPRESS="gzip"
fi

# === Core SRA processing function ===
process_sra() {
  local SRA_ID="$1"
  local LOGFILE="$OUTDIR/logs/${SRA_ID}.log"

  {
    echo "==> Processing $SRA_ID"
    local SRA_DIR="$OUTDIR/$SRA_ID"
    mkdir -p "$SRA_DIR"
    local SRA_PATH="$SRA_DIR/$SRA_ID.sra"

    if compgen -G "$SRA_DIR/${SRA_ID}"*.fastq.gz > /dev/null; then
      echo "  ✅ FASTQ files already exist, skipping."
      [[ "$CLEAN_SRA" == true && -f "$SRA_PATH" ]] && rm -f "$SRA_PATH"
      exit 0
    fi

    if [[ -f "$SRA_PATH" ]]; then
      echo "  🗃 Found .sra file"
    else
      echo "  ⬇️  Prefetching $SRA_ID"
      prefetch "$SRA_ID" --max-size 60g --output-directory "$SRA_DIR"
      [[ $? -ne 0 ]] && echo "  ❌ Prefetch failed" && exit 1
    fi

    # Create per-job temp dir inside run temp root
    local JOB_TMP
    JOB_TMP="$(mktemp -d -p "$RUN_TMPDIR" "${SRA_ID}.XXXXXX")"
    echo "  🧪 Using temp dir: $JOB_TMP"

    echo "  🚀 Running fasterq-dump"
    fasterq-dump "$SRA_ID" \
      -O "$SRA_DIR" \
      --threads "$PER_JOB_THREADS" \
      --temp "$JOB_TMP"

    [[ $? -ne 0 ]] && echo "  ❌ fasterq-dump failed" && exit 1

    echo "  📦 Compressing fastqs with $COMPRESS"
    $COMPRESS "$SRA_DIR/${SRA_ID}"*.fastq

    rm -rf "$JOB_TMP"
    [[ "$CLEAN_SRA" == true && -f "$SRA_PATH" ]] && rm -f "$SRA_PATH"

    echo "✅ Done with $SRA_ID"
  } &> "$LOGFILE"
}

export -f process_sra
export OUTDIR CLEAN_SRA PER_JOB_THREADS COMPRESS RUN_TMPDIR

# === Process single ID ===
if [[ -n "$SINGLE" ]]; then
  process_sra "$SINGLE"

# === Process list of IDs in parallel ===
elif [[ -n "$LIST" ]]; then
  if [[ ! -f "$LIST" ]]; then
    echo "Error: List file '$LIST' not found." >&2
    exit 1
  fi

  local_jobs=$(( THREADS / PER_JOB_THREADS ))
  if [[ "$local_jobs" -lt 1 ]]; then local_jobs=1; fi
  echo "🧵 Running with $THREADS threads total, $PER_JOB_THREADS per job → $local_jobs jobs in parallel."

  # First column default; skip first non-empty/comment line if col1 == "Run"
  SRR_LIST=$(
    awk '
      BEGIN { header_checked=0 }
      /^[[:space:]]*$/ { next }            # blank
      /^[[:space:]]*#/ { next }            # comments
      {
        n = split($0, a, /[[:space:]]+/)
        sra = a[1]

        if (header_checked == 0) {
          header_checked = 1
          if (sra == "Run") next
        }

        print sra
      }
    ' "$LIST"
  )

  echo "$SRR_LIST" \
    | grep -v '^[[:space:]]*$' \
    | xargs -n 1 -P "$local_jobs" -I {} bash -c 'process_sra "$@"' _ {}
fi

echo "✅ All jobs submitted. Check $OUTDIR/logs/*.log for output."

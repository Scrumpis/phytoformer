#!/bin/bash
# align_dedup.sh
# Run this script *inside* your container:
#   singularity exec -B /paths/to/bind .../container.sif ./align_dedup.sh [args]

set -euo pipefail

# -------------------------------
# Defaults
# -------------------------------
THREADS=8
LIST=""
FASTA=""
OUTDIR="."
CLEAN_INTERMEDIATES=false

usage() {
  cat <<EOF
Usage:
  $0 -f genome.fa -l runs.tsv [-o outdir] [-t 80] [-x]

Required:
  -f  Reference FASTA (absolute or relative path)
  -l  List/TSV of runs; first column = SRR IDs; header 'Run' optional

Optional:
  -o  Output directory for BAMs (default: .)
  -t  Total threads to use (default: 8)
  -x  Clean intermediate BAMs after dedup (keep only *.dedup.bam + .bai)

Notes:
  • Run this script via: singularity exec -B <binds> CONTAINER.sif ./align_and_dedup.sh ...
  • Container must have bwa-mem2 and samtools on PATH.

Examples:
  # 80 total threads; auto splits into ~3:1 (bwa:samtools)
  singularity exec -B /mnt:/mnt container.sif \\
    ./align_and_dedup.sh -f TAIR10.fa -l srr.tsv -o preprocess -t 80 -x
EOF
  exit 1
}

# -------------------------------
# Parse args
# -------------------------------
while getopts ":f:l:o:t:x" opt; do
  case $opt in
    f) FASTA="$OPTARG" ;;
    l) LIST="$OPTARG" ;;
    o) OUTDIR="$OPTARG" ;;
    t) THREADS="$OPTARG" ;;
    x) CLEAN_INTERMEDIATES=true ;;
    \?) echo "Invalid option -$OPTARG" >&2; usage ;;
    :)  echo "Option -$OPTARG requires an argument." >&2; usage ;;
  esac
done

# -------------------------------
# Validate required
# -------------------------------
[[ -z "$FASTA" ]] && { echo "Error: -f FASTA is required."; usage; }
[[ -z "$LIST" ]] && { echo "Error: -l list/TSV is required."; usage; }

if [[ ! -f "$FASTA" ]]; then
  echo "Error: FASTA '$FASTA' not found." >&2; exit 1;
fi
if [[ ! -f "$LIST" ]]; then
  echo "Error: list/TSV '$LIST' not found." >&2; exit 1;
fi

# Tool checks (must be available inside the container PATH)
need() { command -v "$1" >/dev/null 2>&1 || { echo "Error: '$1' not found in PATH." >&2; exit 1; }; }
need bwa-mem2
need samtools

mkdir -p "$OUTDIR"

# -------------------------------
# Resolve absolute paths
# -------------------------------
# realpath may not exist on some systems; fall back if needed
_abspath() { python3 - <<'PY' "$1"
import os,sys; print(os.path.abspath(sys.argv[1]))
PY
}
if command -v realpath >/dev/null 2>&1; then
  FASTA=$(realpath "$FASTA")
  LIST=$(realpath "$LIST")
  OUTDIR=$(realpath "$OUTDIR")
else
  FASTA=$(_abspath "$FASTA")
  LIST=$(_abspath "$LIST")
  OUTDIR=$(_abspath "$OUTDIR")
fi

# -------------------------------
# Derive thread split
# -------------------------------
# 3:1-ish split (bwa: samtools); ensure >=1 for both
SAMTOOLS_THREADS=$(( THREADS / 4 ))
(( SAMTOOLS_THREADS < 1 )) && SAMTOOLS_THREADS=1
BWA_THREADS=$(( THREADS - SAMTOOLS_THREADS ))
(( BWA_THREADS < 1 )) && BWA_THREADS=1

echo "Threads: total=$THREADS  bwa_mem2=$BWA_THREADS  samtools=$SAMTOOLS_THREADS"

# -------------------------------
# Check bwa-mem2 index
# -------------------------------
# bwa-mem2 creates multiple index files; .bwt.2bit.64 is a reliable sentinel
if [[ ! -f "${FASTA}.bwt.2bit.64" ]]; then
  echo "Indexing FASTA for bwa-mem2 at $(date)"
  bwa-mem2 index "$FASTA"
else
  echo "bwa-mem2 index present — skipping index."
fi

# -------------------------------
# Helper: run alignment+dedup for one SRR
# -------------------------------
process_srr() {
  local SRR=$1
  echo "==> $SRR"

  local SRR_DIR="$OUTDIR/$SRR"
  if [[ ! -d "$SRR_DIR" ]]; then
    echo "  ⚠️  Missing SRR dir: $SRR_DIR — skipping."
    return 1
  fi

  # inputs
  local R1="$SRR_DIR/${SRR}_trimmed_1.fastq.gz"
  local R2="$SRR_DIR/${SRR}_trimmed_2.fastq.gz"

  local MODE=""
  if [[ -f "$R1" && -f "$R2" ]]; then
    MODE="PE"
  elif [[ -f "$R1" ]]; then
    MODE="SE"   # single-end expects _trimmed_1.fastq.gz per earlier pipeline
  else
    echo "  ❌ No trimmed FASTQs found — skipping."
    return 1
  fi
  echo "  Mode: $MODE"

  local PREFIX="$SRR_DIR/${SRR}"
  local SORTED="${PREFIX}.sorted.bam"
  local NAME_SORT="${PREFIX}.name_sorted.bam"
  local FIXMATE="${PREFIX}.fixmate.bam"
  local COORD_SORT="${PREFIX}.coord_sorted.bam"
  local DEDUP="${PREFIX}.dedup.bam"

  # Skip whole SRR if final exists
  if [[ -f "$DEDUP" && -f "${DEDUP}.bai" ]]; then
    echo "  ✅ Dedup BAM exists — skipping."
    return 0
  fi

  # Alignment: bwa-mem2 mem | samtools sort
  echo "  🧬 Aligning $SRR ..."
  if [[ "$MODE" == "PE" ]]; then
    bwa-mem2 mem -t "$BWA_THREADS" -h 16 "$FASTA" "$R1" "$R2" | \
      samtools sort -@ "$SAMTOOLS_THREADS" -o "$SORTED" -
  else
    bwa-mem2 mem -t "$BWA_THREADS" -h 16 "$FASTA" "$R1" | \
      samtools sort -@ "$SAMTOOLS_THREADS" -o "$SORTED" -
  fi

  # Dedup pipeline
  echo "  🔄 Deduplicating ..."
  samtools sort -n -@ "$SAMTOOLS_THREADS" -o "$NAME_SORT" "$SORTED"

  # fixmate only valid for paired reads; skip for SE
  if [[ "$MODE" == "PE" ]]; then
    samtools fixmate -m "$NAME_SORT" "$FIXMATE"
  else
    # For SE, just pass name_sorted to next step
    cp "$NAME_SORT" "$FIXMATE"
  fi

  samtools sort -@ "$SAMTOOLS_THREADS" -o "$COORD_SORT" "$FIXMATE"

  # samtools markdup requires position-sorted BAM with mate info for PE; for SE, it still runs but won't find pairs
  samtools markdup -r "$COORD_SORT" "$DEDUP"

  samtools index "$DEDUP"

  # Cleanup intermediates
  if [[ "$CLEAN_INTERMEDIATES" == true ]]; then
    rm -f "$SORTED" "$NAME_SORT" "$FIXMATE" "$COORD_SORT"
  fi

  echo "  ✅ Done: $DEDUP"
}

export -f process_srr
export FASTA OUTDIR BWA_THREADS SAMTOOLS_THREADS CLEAN_INTERMEDIATES

# -------------------------------
# Iterate SRRs
# -------------------------------
if head -n 1 "$LIST" | grep -q -P '\bRun\b'; then
  echo "Detected TSV w/ 'Run' column."
  SRR_STREAM=$(tail -n +2 "$LIST" | cut -f1)
else
  echo "Detected plain list of SRRs."
  SRR_STREAM=$(cat "$LIST")
fi

# Run serially (full threads per SRR)
# If you ever want parallel: pipe SRR_STREAM into xargs -P, but *reduce THREADS* per job.
while read -r SRR; do
  [[ -z "$SRR" ]] && continue
  process_srr "$SRR"
done <<< "$SRR_STREAM"

echo "🎉 All SRRs processed."

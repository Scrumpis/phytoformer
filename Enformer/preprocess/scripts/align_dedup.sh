#!/bin/bash
set -euo pipefail

# -------------------------------
# Defaults
# -------------------------------
THREADS=8
LIST=""
CONTAINER=""
FASTA=""
OUTDIR="."
BIND_BASE=""
CLEAN_INTERMEDIATES=false

usage() {
  cat <<EOF
Usage:
  $0 -c container.sif -f genome.fa -l runs.tsv [-o outdir] [-t 80] [-x] [-m bind_base]

Required:
  -c  Singularity container (.sif) with bwa-mem2 + samtools
  -f  Reference FASTA (absolute or relative path)
  -l  List/TSV of runs; first column = SRR IDs; header 'Run' optional

Optional:
  -o  Output directory for BAMs (default: .)
  -t  Total threads to use (default: 8)
  -m  Base path to bind inside container (default: autodetect from args' common dir)
  -x  Clean intermediate BAMs after dedup (keep only *.dedup.bam + .bai)

Examples:
  # 80 total threads; auto splits into 60 bwa + 20 samtools
  $0 -c basenji_preprocess.sif -f TAIR10.fa -l srr.tsv -o preprocess -t 80

  # Clean intermediates
  $0 -c c.sif -f g.fa -l runs.tsv -x
EOF
  exit 1
}

# -------------------------------
# Parse args
# -------------------------------
while getopts ":c:f:l:o:t:m:x" opt; do
  case $opt in
    c) CONTAINER="$OPTARG" ;;
    f) FASTA="$OPTARG" ;;
    l) LIST="$OPTARG" ;;
    o) OUTDIR="$OPTARG" ;;
    t) THREADS="$OPTARG" ;;
    m) BIND_BASE="$OPTARG" ;;
    x) CLEAN_INTERMEDIATES=true ;;
    \?) echo "Invalid option -$OPTARG" >&2; usage ;;
    :)  echo "Option -$OPTARG requires an argument." >&2; usage ;;
  esac
done

# -------------------------------
# Validate required
# -------------------------------
[[ -z "$CONTAINER" ]] && { echo "Error: -c container is required."; usage; }
[[ -z "$FASTA" ]] && { echo "Error: -f FASTA is required."; usage; }
[[ -z "$LIST" ]] && { echo "Error: -l list/TSV is required."; usage; }

if [[ ! -f "$CONTAINER" ]]; then
  echo "Error: container '$CONTAINER' not found." >&2; exit 1;
fi
if [[ ! -f "$FASTA" ]]; then
  echo "Error: FASTA '$FASTA' not found." >&2; exit 1;
fi
if [[ ! -f "$LIST" ]]; then
  echo "Error: list/TSV '$LIST' not found." >&2; exit 1;
fi

mkdir -p "$OUTDIR"

# -------------------------------
# Resolve absolute paths
# -------------------------------
CONTAINER=$(realpath "$CONTAINER")
FASTA=$(realpath "$FASTA")
LIST=$(realpath "$LIST")
OUTDIR=$(realpath "$OUTDIR")

# If no --bind base provided, bind the top-level dir shared by FASTA + OUTDIR
if [[ -z "$BIND_BASE" ]]; then
  # crude but works: pick the rootmost of OUTDIR
  BIND_BASE="$(dirname "$OUTDIR")"
fi
BIND_BASE=$(realpath "$BIND_BASE")

# -------------------------------
# Derive thread split
# -------------------------------
# floor division; ensure >=1
SAMTOOLS_THREADS=$(( THREADS / 4 ))
if (( SAMTOOLS_THREADS < 1 )); then SAMTOOLS_THREADS=1; fi
BWA_THREADS=$(( THREADS - SAMTOOLS_THREADS ))
if (( BWA_THREADS < 1 )); then BWA_THREADS=1; fi

echo "Threads: total=$THREADS  bwa_mem2=$BWA_THREADS  samtools=$SAMTOOLS_THREADS"

# -------------------------------
# Check bwa-mem2 index
# bwa-mem2 makes multiple files: .0123, .amb, .ann, .pac, .bwt.2bit.64, .sa, etc.
# We'll test for .bwt.2bit.64; if missing, index.
# -------------------------------
if ! singularity exec --bind "$BIND_BASE" "$CONTAINER" test -f "${FASTA}.bwt.2bit.64"; then
  echo "Indexing FASTA for bwa-mem2 at $(date)"
  singularity exec --bind "$BIND_BASE" "$CONTAINER" bwa-mem2 index "$FASTA"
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
    singularity exec --bind "$BIND_BASE" "$CONTAINER" \
      bwa-mem2 mem -t "$BWA_THREADS" -h 16 "$FASTA" "$R1" "$R2" | \
    singularity exec --bind "$BIND_BASE" "$CONTAINER" \
      samtools sort -@ "$SAMTOOLS_THREADS" -o "$SORTED" -
  else
    singularity exec --bind "$BIND_BASE" "$CONTAINER" \
      bwa-mem2 mem -t "$BWA_THREADS" -h 16 "$FASTA" "$R1" | \
    singularity exec --bind "$BIND_BASE" "$CONTAINER" \
      samtools sort -@ "$SAMTOOLS_THREADS" -o "$SORTED" -
  fi

  # Dedup pipeline
  echo "  🔄 Deduplicating ..."
  singularity exec --bind "$BIND_BASE" "$CONTAINER" \
    samtools sort -n -@ "$SAMTOOLS_THREADS" -o "$NAME_SORT" "$SORTED"

  # fixmate only valid for paired reads; skip for SE
  if [[ "$MODE" == "PE" ]]; then
    singularity exec --bind "$BIND_BASE" "$CONTAINER" \
      samtools fixmate -m "$NAME_SORT" "$FIXMATE"
  else
    # For SE, just pass name_sorted to next step
    cp "$NAME_SORT" "$FIXMATE"
  fi

  singularity exec --bind "$BIND_BASE" "$CONTAINER" \
    samtools sort -@ "$SAMTOOLS_THREADS" -o "$COORD_SORT" "$FIXMATE"

  # samtools markdup requires position-sorted BAM with mate info for PE; for SE, it still runs but won't find pairs
  singularity exec --bind "$BIND_BASE" "$CONTAINER" \
    samtools markdup -r "$COORD_SORT" "$DEDUP"

  singularity exec --bind "$BIND_BASE" "$CONTAINER" \
    samtools index "$DEDUP"

  # Cleanup intermediates
  if [[ "$CLEAN_INTERMEDIATES" == true ]]; then
    rm -f "$SORTED" "$NAME_SORT" "$FIXMATE" "$COORD_SORT"
  fi

  echo "  ✅ Done: $DEDUP"
}

export -f process_srr
export CONTAINER FASTA OUTDIR BIND_BASE BWA_THREADS SAMTOOLS_THREADS CLEAN_INTERMEDIATES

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

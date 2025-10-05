#!/usr/bin/env bash
set -euo pipefail

# make_windows.sh
# From (GFF/GFF3 OR TSS BED) + FASTA (or sizes) -> TSS-centered windows.
# Features:
#   * GFF/GFF3 -> TSS BED (1 bp) OR use provided TSS BED directly
#   * Build sizes via samtools faidx (or accept .sizes)
#   * TSS-centered windows of fixed width W
#   * Edge handling: drop (default) or crop at chrom ends
#   * Optional de-duplication: none | greedy | cluster, with a min-sep (bp)
#   * Regex filter for seqids
#   * NEW: Normalize regional chrom labels (e.g., Chr4:9292529-18585056) to absolute coords
#
# Requirements: awk, sort; samtools if --fasta; bedtools if --dedup cluster

usage() {
cat <<'EOF'
Usage:
  make_windows.sh [( -G genes.gff3 | -B tss.bed )] ( -F genome.fa | -S genome.sizes ) [options]

Inputs (provide ONE path for TSS source and ONE for genome sizes):
  -G, --gff FILE             GFF/GFF3 annotation (if generating TSS)
  -B, --tss-bed FILE         Precomputed TSS BED (BED6 preferred; 1bp recommended)

Genome / sizes (provide ONE):
  -F, --fasta FILE           Genome FASTA (sizes from samtools faidx)
  -S, --sizes FILE           Precomputed genome sizes (chrom<TAB>length)

TSS generation options (used only if --gff is set):
  -T, --tss-type STR         TSS type: gene | transcript           [default: gene]
  -R, --regex STR            Keep only seqids matching this regex  [default: "" (keep all)]

Window + output:
  -W, --window INT           Window size (must be even)            [default: 4096]
  -E, --edge STR             Edge handling: drop | crop            [default: drop]
  -D, --dedup STR            none | greedy | cluster               [default: none]
  -m, --min-sep INT          Min sep (bp) for greedy/cluster       [default: 0]
  -O, --out-prefix STR       Output prefix                         [default: windows]
  -h, --help                 Show help

Outputs:
  OUT.sizes
  OUT.tss_1bp.bed                    (generated/sanitized TSS used downstream)
  OUT.tss_1bp.abs.bed                (absolute coords if regional labels present)
  OUT.win<W>.bed                     (TSS-centered; cropped if -E crop)
  OUT.win<W>.abs.bed                 (absolute coords if regional labels present)
  OUT.win<W>.nonoverlap.bed          (if -D greedy)
  OUT.win<W>.one_per_cluster.bed     (if -D cluster)
EOF
}

# --- Defaults ---
GFF=""; TSS_IN=""; FASTA=""; SIZES=""
TSS_TYPE="gene"; REGEX=""
WINDOW=4096; EDGE="drop"; DEDUP="none"; MINSEP=0; OUT_PREFIX="windows"

# --- Parse args ---
while [[ $# -gt 0 ]]; do
  case "$1" in
    -G|--gff) GFF="$2"; shift 2;;
    -B|--tss-bed) TSS_IN="$2"; shift 2;;
    -F|--fasta) FASTA="$2"; shift 2;;
    -S|--sizes) SIZES="$2"; shift 2;;
    -T|--tss-type) TSS_TYPE="$2"; shift 2;;
    -R|--regex) REGEX="$2"; shift 2;;
    -W|--window) WINDOW="$2"; shift 2;;
    -E|--edge) EDGE="$2"; shift 2;;
    -D|--dedup) DEDUP="$2"; shift 2;;
    -m|--min-sep) MINSEP="$2"; shift 2;;
    -O|--out-prefix) OUT_PREFIX="$2"; shift 2;;
    -h|--help) usage; exit 0;;
    *) echo "[ERR] Unknown arg: $1" >&2; usage; exit 1;;
  esac
done

# --- Validate args ---
# One (and only one) of GFF or TSS_IN
if [[ -z "$GFF" && -z "$TSS_IN" ]]; then
  echo "[ERR] Provide --gff OR --tss-bed"; usage; exit 1
fi
if [[ -n "$GFF" && -n "$TSS_IN" ]]; then
  echo "[ERR] Provide ONLY one of --gff or --tss-bed"; usage; exit 1
fi
[[ -n "$GFF" && ! -f "$GFF" ]] && { echo "[ERR] GFF not found: $GFF"; exit 1; }
[[ -n "$TSS_IN" && ! -f "$TSS_IN" ]] && { echo "[ERR] TSS BED not found: $TSS_IN"; exit 1; }

# One (and only one) of FASTA or SIZES
if [[ -z "$FASTA" && -z "$SIZES" ]]; then
  echo "[ERR] Provide --fasta OR --sizes"; usage; exit 1
fi
if [[ -n "$FASTA" && -n "$SIZES" ]]; then
  echo "[ERR] Provide ONLY one of --fasta or --sizes"; usage; exit 1
fi

# Tools
command -v awk >/dev/null || { echo "[ERR] awk not found"; exit 1; }
if [[ -n "$FASTA" ]]; then
  command -v samtools >/dev/null || { echo "[ERR] samtools required with --fasta"; exit 1; }
fi
if [[ "$DEDUP" == "cluster" ]]; then
  command -v bedtools >/dev/null || { echo "[ERR] bedtools required for --dedup cluster"; exit 1; }
fi

# Value checks
if (( WINDOW % 2 )); then echo "[ERR] --window must be even"; exit 1; fi
case "$EDGE" in drop|crop) ;; *) echo "[ERR] --edge must be drop|crop"; exit 1;; esac
case "$DEDUP" in none|greedy|cluster) ;; *) echo "[ERR] --dedup must be none|greedy|cluster"; exit 1;; esac
if [[ -n "$GFF" ]]; then
  if [[ "$TSS_TYPE" != "gene" && "$TSS_TYPE" != "transcript" ]]; then
    echo "[ERR] --tss-type must be gene|transcript"; exit 1
  fi
fi

# --- Build or use sizes ---
OUT_SIZES="${OUT_PREFIX}.sizes"
if [[ -n "$FASTA" ]]; then
  echo "[INFO] samtools faidx -> ${OUT_SIZES}"
  samtools faidx "$FASTA"
  cut -f1,2 "${FASTA}.fai" > "$OUT_SIZES"
else
  echo "[INFO] Using provided sizes: $SIZES"
  cp -f "$SIZES" "$OUT_SIZES"
fi

# --- Temp & outputs ---
trap 'rm -f "$TMP_TSS" "$TMP_TSS2" "$TMP_TSS3" "$TMP_WIN"' EXIT
TMP_TSS="$(mktemp -t mw_tss.XXXXXX)"
TMP_TSS2="$(mktemp -t mw_tss2.XXXXXX)"
TMP_TSS3="$(mktemp -t mw_tss3.XXXXXX)"
TMP_WIN="$(mktemp -t mw_win.XXXXXX)"

TSS_BED_OUT="${OUT_PREFIX}.tss_1bp.bed"
H=$((WINDOW/2))
WIN_BED="${OUT_PREFIX}.win${WINDOW}.bed"

# --- Obtain TSS BED (1bp), BED6 ---
if [[ -n "$GFF" ]]; then
  echo "[INFO] Extracting ${TSS_TYPE} TSS (1bp) from GFF -> $TMP_TSS"
  # Keep only seqids present in sizes; apply optional regex on seqid
  # gene mode: feature == "gene"; transcript mode: "mRNA" or "transcript"
  if [[ "$TSS_TYPE" == "gene" ]]; then
    awk -F'\t' -v OFS='\t' '
      NR==FNR { L[$1]=1; next }
      $0 !~ /^#/ && $3=="gene" && ($1 in L) {
        id="."; if ($9 ~ /ID=[^;]+/){ id=$9; sub(/.*ID=/,"",id); sub(/;.*/,"",id) }
        tss = ($7=="+") ? $4-1 : $5-1
        print $1, tss, tss+1, id, 0, ($7=="+"||$7=="-")?$7:"+"
      }' "$OUT_SIZES" "$GFF" > "$TMP_TSS"
  else
    awk -F'\t' -v OFS='\t' '
      NR==FNR { L[$1]=1; next }
      $0 !~ /^#/ && ($3=="mRNA" || $3=="transcript") && ($1 in L) {
        id="."; if ($9 ~ /ID=[^;]+/){ id=$9; sub(/.*ID=/,"",id); sub(/;.*/,"",id) }
        tss = ($7=="+") ? $4-1 : $5-1
        print $1, tss, tss+1, id, 0, ($7=="+"||$7=="-")?$7:"+"
      }' "$OUT_SIZES" "$GFF" > "$TMP_TSS"
  fi
else
  echo "[INFO] Using provided TSS BED -> $TMP_TSS (sanitizing to BED6)"
  # Ensure BED6-ish; fill missing fields if needed
  awk -v OFS='\t' '
    {
      chr=$1; s=$2; e=$3;
      name=(NF>=4 && $4!="")?$4:".";
      score=(NF>=5 && $5!="")?$5:0;
      strand=(NF>=6 && ($6=="+"||$6=="-"))?$6:"+";
      print chr,s,e,name,score,strand
    }' "$TSS_IN" > "$TMP_TSS"
fi

# Apply seqid regex (if given) and keep only seqids present in sizes
echo "[INFO] Filtering TSS to seqids in sizes, regex='${REGEX}'"
awk -v OFS='\t' -v rx="$REGEX" '
  NR==FNR { L[$1]=1; next }
  ($1 in L) && (rx=="" || $1 ~ rx) { print }
' "$OUT_SIZES" "$TMP_TSS" \
| LC_ALL=C sort -k1,1 -k2,2n > "$TMP_TSS2"

# Save the sanitized/filtered TSS we actually use
cp -f "$TMP_TSS2" "$TSS_BED_OUT"
echo "[INFO] Wrote TSS BED used downstream: $TSS_BED_OUT"

# --- Normalize regional chrom labels in TSS BED to absolute coords ---
ABS_TSS_BED="${OUT_PREFIX}.tss_1bp.abs.bed"
echo "[INFO] Normalizing regional chrom labels in TSS -> $ABS_TSS_BED"

awk -v OFS='\t' '
{
  raw = $1
  base = raw; off = 0

  # If raw looks like Base:START-END or Base:START..END, convert to absolute
  if (index(raw, ":") > 0) {
    n = split(raw, a, ":")
    if (n == 2) {
      base = a[1]
      seg = a[2]
      gsub(/\.\./, "-", seg)       # unify .. to -
      m = split(seg, b, "-")
      if (m == 2) {
        s = b[1] + 0
        off = s - 1                # 1-based -> 0-based offset
      }
    }
  }

  $1 = base
  $2 = $2 + off
  $3 = $3 + off
  print
}
' "$TSS_BED_OUT" | LC_ALL=C sort -k1,1 -k2,2n > "$ABS_TSS_BED"

echo "[DONE] Wrote absolute TSS BED: $ABS_TSS_BED"

# --- Make windows with edge handling ---
echo "[INFO] Making TSS-centered windows (W=${WINDOW}, edge=${EDGE})"
if [[ "$EDGE" == "drop" ]]; then
  # Drop TSS whose centered window would overhang
  awk -v OFS='\t' -v H="$H" '
    NR==FNR { L[$1]=$2; next }
    {
      c = int(($2+$3)/2);
      if (c-H >= 0 && c+H <= L[$1]) {
        s=c-H; e=c+H; print $1,s,e,$4,$5,$6
      }
    }' "$OUT_SIZES" "$TMP_TSS2" \
  | LC_ALL=C sort -k1,1 -k2,2n > "$TMP_WIN"
else
  # Crop windows that would overhang (variable length near ends)
  awk -v OFS='\t' -v H="$H" '
    NR==FNR { L[$1]=$2; next }
    {
      c = int(($2+$3)/2);
      s = c-H; e = c+H;
      if (s < 0) s = 0;
      if (e > L[$1]) e = L[$1];
      print $1,s,e,$4,$5,$6
    }' "$OUT_SIZES" "$TMP_TSS2" \
  | LC_ALL=C sort -k1,1 -k2,2n > "$TMP_WIN"
fi

cp -f "$TMP_WIN" "$WIN_BED"
echo "[INFO] Wrote windows: $WIN_BED"

# --- Normalize regional chrom labels in windows to absolute coords ---
ABS_WIN_BED="${OUT_PREFIX}.win${WINDOW}.abs.bed"
echo "[INFO] Normalizing regional chrom labels to absolute coords -> $ABS_WIN_BED"

awk -v OFS='\t' '
{
  raw = $1
  base = raw; off = 0

  if (index(raw, ":") > 0) {
    n = split(raw, a, ":")
    if (n == 2) {
      base = a[1]
      seg = a[2]
      gsub(/\.\./, "-", seg)
      m = split(seg, b, "-")
      if (m == 2) {
        s = b[1] + 0
        off = s - 1
      }
    }
  }

  $1 = base
  $2 = $2 + off
  $3 = $3 + off
  print
}
' "$WIN_BED" | LC_ALL=C sort -k1,1 -k2,2n > "$ABS_WIN_BED"

echo "[DONE] Wrote absolute windows: $ABS_WIN_BED"

# --- Dedup options ---
if [[ "$DEDUP" == "greedy" ]]; then
  OUT_NON="${OUT_PREFIX}.win${WINDOW}.nonoverlap.bed"
  echo "[INFO] Greedy de-dup (min-sep=${MINSEP}) -> $OUT_NON"
  # Non-overlapping by start vs last_end + sep, single pass per chrom
  awk -v OFS='\t' -v sep="$MINSEP" '
    BEGIN{chr=""; last_end=-1}
    {
      if ($1!=chr || $2 >= last_end + sep) {
        print; chr=$1; last_end=$3
      }
    }' "$ABS_WIN_BED" > "$OUT_NON"
  echo "[DONE] Wrote: $OUT_NON"
elif [[ "$DEDUP" == "cluster" ]]; then
  OUT_CLU="${OUT_PREFIX}.win${WINDOW}.one_per_cluster.bed"
  echo "[INFO] Cluster de-dup (min-sep=${MINSEP}) -> $OUT_CLU"
  bedtools cluster -d "$MINSEP" -i "$ABS_WIN_BED" \
  | awk -v OFS='\t' '{cid=$NF} !seen[cid]++ {print $1,$2,$3,$4,$5,$6}' > "$OUT_CLU"
  echo "[DONE] Wrote: $OUT_CLU"
fi

echo "[DONE] Also wrote sizes: $OUT_SIZES"

#!/usr/bin/env bash
set -euo pipefail

# make_tss_promoters.sh
# From GFF/GFF3 + FASTA (or sizes) -> TSS (1 bp) and promoter (±flank) BEDs.
# Requirements: samtools, bedtools, awk, sort

usage() {
cat <<EOF
Usage: $(basename "$0") -G genes.gff3 (-F genome.fa | -S genome.sizes) [options]

Required:
  -G, --gff FILE           GFF/GFF3 annotation

Genome / sizes (provide ONE):
  -F, --fasta FILE         Genome FASTA (build sizes via samtools faidx)
  -S, --sizes FILE         Precomputed genome sizes (chrom<TAB>length)

Options:
  -T, --type STR           TSS type: gene | transcript   [default: gene]
  -W, --flank INT          Promoter half-window (±bp)    [default: 2048]
  -R, --regex STR          Keep only seqids matching this regex (e.g. '^scaffold_([1-8])$')
  -O, --out-prefix STR     Output prefix                 [default: promoters]
  -M, --merge              Also write merged promoters (strand-agnostic)
  -h, --help               Show help

Outputs:
  OUT.sizes
  OUT.tss_<type>_1bp.bed
  OUT.promoters_<flank>bp_<type>.bed
  OUT.promoters_<flank>bp_<type>.merged.bed   (if -M)
EOF
}

FASTA=""; SIZES=""; GFF=""
TYPE="gene"; FLANK=2048; REGEX=""; OUT_PREFIX="promoters"; DO_MERGE=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    -G|--gff) GFF="$2"; shift 2;;
    -F|--fasta) FASTA="$2"; shift 2;;
    -S|--sizes) SIZES="$2"; shift 2;;
    -T|--type) TYPE="$2"; shift 2;;
    -W|--flank) FLANK="$2"; shift 2;;
    -R|--regex) REGEX="$2"; shift 2;;
    -O|--out-prefix) OUT_PREFIX="$2"; shift 2;;
    -M|--merge) DO_MERGE=1; shift;;
    -h|--help) usage; exit 0;;
    *) echo "[ERR] Unknown arg: $1" >&2; usage; exit 1;;
  esac
done

[[ -z "$GFF" || (! -f "$GFF") ]] && { echo "[ERR] GFF missing"; usage; exit 1; }
if [[ -z "$FASTA" && -z "$SIZES" ]]; then echo "[ERR] Provide --fasta or --sizes"; usage; exit 1; fi
command -v bedtools >/dev/null || { echo "[ERR] bedtools not found"; exit 1; }
command -v awk >/dev/null || { echo "[ERR] awk not found"; exit 1; }
if [[ -n "$FASTA" ]]; then
  command -v samtools >/dev/null || { echo "[ERR] samtools required with --fasta"; exit 1; }
fi
if [[ "$TYPE" != "gene" && "$TYPE" != "transcript" ]]; then
  echo "[ERR] --type must be gene|transcript"; exit 1
fi

# Genome sizes
if [[ -n "$FASTA" ]]; then
  echo "[INFO] faidx -> sizes"
  samtools faidx "$FASTA"
  SIZES="${OUT_PREFIX}.sizes"
  cut -f1,2 "${FASTA}.fai" > "$SIZES"
else
  echo "[INFO] Using provided sizes: $SIZES"
fi

TSS_BED="${OUT_PREFIX}.tss_${TYPE}_1bp.bed"
PROM_BED="${OUT_PREFIX}.promoters_${FLANK}bp_${TYPE}.bed"
PROM_MERGED="${OUT_PREFIX}.promoters_${FLANK}bp_${TYPE}.merged.bed"

echo "[INFO] Extracting ${TYPE} TSS -> $TSS_BED"
if [[ "$TYPE" == "gene" ]]; then
  awk -F'\t' -v OFS='\t' -v rx="$REGEX" '
    NR==FNR {ok[$1]=1; next}
    $0 !~ /^#/ && $3=="gene" && ($1 in ok) && (rx=="" || $1 ~ rx) {
      id="."; if ($9 ~ /ID=[^;]+/){ id=$9; sub(/.*ID=/,"",id); sub(/;.*/,"",id) }
      tss = ($7=="+") ? $4-1 : $5-1
      print $1, tss, tss+1, id, 0, $7
    }' "$SIZES" "$GFF" \
  | LC_ALL=C sort -k1,1 -k2,2n > "$TSS_BED"
else
  awk -F'\t' -v OFS='\t' -v rx="$REGEX" '
    NR==FNR {ok[$1]=1; next}
    $0 !~ /^#/ && ($3=="mRNA" || $3=="transcript") && ($1 in ok) && (rx=="" || $1 ~ rx) {
      id="."; if ($9 ~ /ID=[^;]+/){ id=$9; sub(/.*ID=/,"",id); sub(/;.*/,"",id) }
      tss = ($7=="+") ? $4-1 : $5-1
      print $1, tss, tss+1, id, 0, $7
    }' "$SIZES" "$GFF" \
  | LC_ALL=C sort -k1,1 -k2,2n > "$TSS_BED"
fi
echo "[INFO] Wrote $TSS_BED"

echo "[INFO] Promoters ±${FLANK} bp -> $PROM_BED"
bedtools slop -s -l "$FLANK" -r "$FLANK" -g "$SIZES" -i "$TSS_BED" \
 | bedtools sort -i - > "$PROM_BED"
echo "[INFO] Wrote $PROM_BED"

if [[ $DO_MERGE -eq 1 ]]; then
  echo "[INFO] Merging promoters -> $PROM_MERGED"
  bedtools merge -i "$PROM_BED" > "$PROM_MERGED"
fi
echo "[DONE]"

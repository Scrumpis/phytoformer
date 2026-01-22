#!/usr/bin/env bash
set -euo pipefail

# === Config ===
BED="${BED:-sequences.bed}"          # sequences: chrom start end split  (extra cols OK)
CONTIGS="${CONTIGS:-contigs.bed}"    # contigs:   chrom cstart cend split
CROP="${CROP:-40960}"                # per-side context to expand (Enformer crop)

if [[ ! -f "$BED" || ! -f "$CONTIGS" ]]; then
  echo "Usage: BED=sequences.bed CONTIGS=contigs.bed CROP=40960 $0"
  exit 1
fi

TMPDIR="$(mktemp -d)"; trap 'rm -rf "$TMPDIR"' EXIT

# 0) Quick input stats
echo "[Input stats]"
printf "sequences.bed lines: %s\n" "$(wc -l < "$BED")"
printf "contigs.bed   lines: %s\n" "$(wc -l < "$CONTIGS")"
echo

# 1) Tag each sequence with its contig (left-join to detect misses too)
# out cols: <seq cols...> <contig.chrom contig.start contig.end contig.split>  or -1 fills if no overlap
bedtools intersect -wa -wb -loj -a "$BED" -b "$CONTIGS" > "$TMPDIR/sequences.with_contig.tsv"

# Sanity: how many sequences failed to find a contig?
misses=$(awk '$NF==-1' "$TMPDIR/sequences.with_contig.tsv" | wc -l | tr -d ' ')
if [[ "$misses" != "0" ]]; then
  echo "[WARN] $misses sequences did not overlap any contig. Check BED/contigs consistency."
fi

# 2) Build contig-clipped expanded windows per split
mk_expanded() {
  local SET="$1" OUT="$2"
  awk -v C="$CROP" -v S="$SET" 'BEGIN{OFS="\t"}
    $4==S && $(NF)!=-1 {                        # require same split row
      # Require sequence split == contig split
      if ($4 != $(NF)) next;

      # seq fields
      chrom=$1; s=$2; e=$3;

      # contig fields are the LAST 4 columns: [cchrom, cstart, cend, csplit]
      cstart=$(NF-2); cend=$(NF-1);

      # expand then clip to contig boundaries
      ss=s-C; if (ss < cstart) ss=cstart;
      ee=e+C; if (ee > cend)   ee=cend;

      if (ee > ss) print chrom, ss, ee;
    }' "$TMPDIR/sequences.with_contig.tsv" \
  | sort -k1,1 -k2,2n -V > "$OUT"

  # report
  echo "[$SET] expanded windows: $(wc -l < "$OUT") | total bp: $(awk '{sum+=$3-$2} END{print sum+0}' "$OUT")"
}

mk_expanded train "$TMPDIR/train.dna.contigclip.bed"
mk_expanded valid "$TMPDIR/valid.dna.contigclip.bed"
mk_expanded test  "$TMPDIR/test.dna.contigclip.bed"
echo

# 3) Helpers
uniq_olap_bp() {
  local A="$1" B="$2"
  bedtools intersect -wo -a "$A" -b "$B" \
  | awk 'BEGIN{OFS="\t"}{s=($2>$5?$2:$5); e=($3<$6?$3:$6); if(e>s) print $1,s,e}' \
  | sort -k1,1 -k2,2n -V \
  | bedtools merge -i - \
  | awk '{sum+=$3-$2} END{print sum+0}'
}
total_bp() { awk '{sum+=$3-$2} END{print sum+0}' "$1"; }

report_pair() {
  local Aname="$1" A="$2" Bname="$3" B="$4"

  echo "[$Aname vs $Bname]"
  echo -n "$Aname windows overlapping any $Bname: "
  bedtools intersect -u -a "$A" -b "$B" | wc -l

  local OLAP TOT
  OLAP="$(uniq_olap_bp "$A" "$B")"
  TOT="$(total_bp "$A")"
  echo "Unique overlapped bp: $OLAP"
  printf "Total %-5s bp:       %s\n" "$Aname" "$TOT"
  awk -v o="$OLAP" -v t="$TOT" 'BEGIN{printf("Fraction of %s DNA overlapped: %.6f\n", "'"$Aname"'", (t>0?o/t:0))}'
  echo
}

# 4) Reports (contig-aware; real base overlap only)
report_pair "Test"  "$TMPDIR/test.dna.contigclip.bed"  "Train" "$TMPDIR/train.dna.contigclip.bed"
report_pair "Valid" "$TMPDIR/valid.dna.contigclip.bed" "Train" "$TMPDIR/train.dna.contigclip.bed"
report_pair "Test"  "$TMPDIR/test.dna.contigclip.bed"  "Valid" "$TMPDIR/valid.dna.contigclip.bed"

# 5) Totals
echo "[Totals]"
printf "Train windows: %d | bp: %s\n" "$(wc -l < "$TMPDIR/train.dna.contigclip.bed")" "$(total_bp "$TMPDIR/train.dna.contigclip.bed")"
printf "Valid windows: %d | bp: %s\n" "$(wc -l < "$TMPDIR/valid.dna.contigclip.bed")" "$(total_bp "$TMPDIR/valid.dna.contigclip.bed")"
printf "Test  windows: %d | bp: %s\n" "$(wc -l < "$TMPDIR/test.dna.contigclip.bed")"  "$(total_bp "$TMPDIR/test.dna.contigclip.bed")"

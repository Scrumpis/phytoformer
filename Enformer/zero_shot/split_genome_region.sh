#!/usr/bin/env bash
set -euo pipefail

# split_genome_region.sh  (FASTA header now matches GFF seqid)
# Requirements: samtools, awk, sed

usage() {
  cat <<EOF
Usage:
  $0 -F genome.fa -G annotations.gff3 -c CHR --region START-END [--region START-END ...] [-O outprefix] [--contain-only]
  $0 -F genome.fa -G annotations.gff3 -c CHR --split-half [-O outprefix] [--contain-only]

Required:
  -F, --fasta FILE
  -G, --gff FILE
  -c, --chrom STR

Choose ONE mode:
  --region START-END        (can be repeated)
  --split-half

Options:
  -O, --out-prefix STR      [default: slice]
      --contain-only
      --keep-original-seqid
  -h, --help
EOF
}

FA=""; GFF=""; CHR=""; OUT="slice"
MODE=""
CONTAIN_ONLY=0
KEEP_ORIG_SEQID=0
REGIONS=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    -F|--fasta) FA="$2"; shift 2 ;;
    -G|--gff) GFF="$2"; shift 2 ;;
    -c|--chrom) CHR="$2"; shift 2 ;;
    -O|--out-prefix) OUT="$2"; shift 2 ;;
    --region) REGIONS+=("$2"); MODE="regions"; shift 2 ;;
    --split-half) MODE="half"; shift ;;
    --contain-only) CONTAIN_ONLY=1; shift ;;
    --keep-original-seqid) KEEP_ORIG_SEQID=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown arg: $1" >&2; usage; exit 1 ;;
  esac
done

[[ -z "$FA" || -z "$GFF" || -z "$CHR" || -z "$MODE" ]] && { echo "[ERROR] Missing required args"; usage; exit 1; }
[[ "$MODE" == "regions" && ${#REGIONS[@]} -eq 0 ]] && { echo "[ERROR] No --region provided"; exit 1; }
[[ -f "$FA" ]] || { echo "[ERROR] FASTA not found: $FA"; exit 1; }
[[ -f "$GFF" ]] || { echo "[ERROR] GFF not found:  $GFF"; exit 1; }

# Ensure FASTA indexed
[[ -f "$FA.fai" ]] || { echo "[INFO] Indexing FASTA..."; samtools faidx "$FA"; }

CHR_LEN=$(awk -v c="$CHR" '$1==c{print $2}' "$FA.fai" | head -1 || true)
[[ -n "$CHR_LEN" ]] || { echo "[ERROR] Chromosome '$CHR' not in $FA.fai"; exit 1; }

# --- helpers ---

# slice_fasta <chr> <start> <end> <out_fa> <header_name>
# NOTE: we replace the first FASTA header with the provided header_name so FASTA matches GFF seqid.
slice_fasta() {
  local chr="$1" start="$2" end="$3" outfa="$4" hdr="$5"
  samtools faidx "$FA" "${chr}:${start}-${end}" \
  | awk -v H="$hdr" 'NR==1{$0=">"H} {print}' > "$outfa"
}

# write_gff_slice <chr> <start> <end> <seqid_hdr> <outgff>
write_gff_slice() {
  local chr="$1" start="$2" end="$3" seqid_hdr="$4" outgff="$5"
  local slen=$(( end - start + 1 ))

  {
    echo "##gff-version 3"
    echo "##sequence-region ${seqid_hdr} 1 ${slen}"
    awk '
      /^##FASTA/ { exit 0 }
      /^##/ && $0 !~ /^##sequence-region/ { print }
    ' "$GFF" | sed "s/\r$//"

    awk -v chr="$chr" -v start="$start" -v end="$end" -v tag="$seqid_hdr" -v contain="'$CONTAIN_ONLY'" '
      BEGIN{ OFS="\t" }
      /^#/ { next }
      $0 ~ /^$/ { next }
      $1 != chr { next }
      {
        s=$4+0; e=$5+0
        if (contain == 1) {
          if (!(s>=start && e<=end)) next
          ns=s-start+1; ne=e-start+1
        } else {
          if (!(s<=end && e>=start)) next
          if (s<start) s=start
          if (e>end)   e=end
          ns=s-start+1; ne=e-start+1
        }
        $1=tag; $4=ns; $5=ne
        print
      }
    ' "$GFF"
  } > "$outgff"
}

do_region() {
  local start="$1" end="$2" tag="$3"

  (( start < 1 )) && start=1
  (( end > CHR_LEN )) && end="$CHR_LEN"
  (( end < start )) && { echo "[WARN] Skipping invalid slice $tag (end<start)"; return; }

  # Choose the seqid to use in BOTH GFF and FASTA header:
  local seqid_hdr
  if [[ "$KEEP_ORIG_SEQID" -eq 1 ]]; then
    seqid_hdr="$CHR"
  else
    seqid_hdr="$tag"
  fi

  local outfa="${OUT}.${tag}.fa"
  local outgff="${OUT}.${tag}.gff3"

  echo "[INFO] Writing FASTA slice: $outfa   ($CHR:${start}-${end}) with header >$seqid_hdr"
  slice_fasta "$CHR" "$start" "$end" "$outfa" "$seqid_hdr"

  echo "[INFO] Writing GFF slice:   $outgff   (seqid=$seqid_hdr)"
  write_gff_slice "$CHR" "$start" "$end" "$seqid_hdr" "$outgff"
}

if [[ "$MODE" == "half" ]]; then
  HALF=$(( CHR_LEN / 2 ))
  do_region 1 "$HALF" "${CHR}_half1"
  do_region $((HALF+1)) "$CHR_LEN" "${CHR}_half2"
else
  for r in "${REGIONS[@]}"; do
    [[ "$r" =~ ^[0-9]+-[0-9]+$ ]] || { echo "[ERROR] Bad --region format: $r"; exit 1; }
    START=${r%-*}; END=${r#*-}
    TAG="${CHR}_$START-$END"   # tag is just a filename label; FASTA/GFF seqid comes from seqid_hdr logic
    do_region "$START" "$END" "$TAG"
  done
fi

echo "[DONE] All slices written."

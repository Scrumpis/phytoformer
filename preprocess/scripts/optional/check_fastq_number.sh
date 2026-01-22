#!/bin/bash

# Checks that atac and chip are paired and cage is single end reads
# Updates filtered_metadata.tsv to remove rows which do not follow these rules

# === Config ===
INPUT_TSV="$1"
OUTPUT_DIR="$2"  # directory containing SRR subdirectories
OUT_TSV="filtered_metadata_trim.tsv"

# === Check args ===
if [[ ! -f "$INPUT_TSV" || -z "$OUTPUT_DIR" ]]; then
  echo "Usage: $0 metadata.tsv /path/to/output_dir" >&2
  exit 1
fi

# === Read header ===
header=$(head -n 1 "$INPUT_TSV")
echo "$header" > "$OUT_TSV"

# === Process lines ===
tail -n +2 "$INPUT_TSV" | while IFS=$'\t' read -r srr strategy rest; do
  srr_trimmed=$(echo "$srr" | xargs)
  strategy_lower=$(echo "$strategy" | tr '[:upper:]' '[:lower:]')
  dir="$OUTPUT_DIR/$srr_trimmed"

  if [[ ! -d "$dir" ]]; then
    continue  # Skip if SRR directory doesn't exist
  fi

  # Count raw fastqs (not trimmed) — include single and paired-end naming schemes
  raw_count=$(find "$dir" -maxdepth 1 -type f \
    \( -iname "${srr_trimmed}.fastq.gz" -o -iname "${srr_trimmed}_1.fastq.gz" -o -iname "${srr_trimmed}_2.fastq.gz" \) \
    | wc -l)

  case "$strategy_lower" in
    "atac-seq"|"chip-seq")
      if [[ "$raw_count" -eq 2 ]]; then
        grep -P "^$srr_trimmed\t" "$INPUT_TSV" >> "$OUT_TSV"
      fi
      ;;
    "cage-seq")
      if [[ "$raw_count" -eq 1 ]]; then
        grep -P "^$srr_trimmed\t" "$INPUT_TSV" >> "$OUT_TSV"
      fi
      ;;
    *)
      continue
      ;;
  esac
done

echo "✅ Done. Output saved to: $OUT_TSV"

#!/bin/bash

# Usage: ./rename_chrs.sh input_file replacements.tsv
# Any file type can be used. It's a simple sed replace.

if [ $# -ne 2 ]; then
  echo "Usage: $0 input_file replacements.tsv"
  exit 1
fi

input="$1"
tsv="$2"

# Validate input files
if [ ! -f "$input" ]; then
  echo "Error: Input file '$input' not found"
  exit 1
fi

if [ ! -f "$tsv" ]; then
  echo "Error: TSV file '$tsv' not found"
  exit 1
fi

# Generate output filename by inserting _clean before the extension
filename=$(basename -- "$input")
dirname=$(dirname -- "$input")
ext="${filename##*.}"
base="${filename%.*}"
output="${dirname}/${base}_clean.${ext}"

# Build sed script
sed_script=""
while IFS=$'\t' read -r find replace; do
  esc_find=$(echo "$find" | sed 's/[\/&]/\\&/g')
  esc_replace=$(echo "$replace" | sed 's/[\/&]/\\&/g')
  sed_script+="s/${esc_find}/${esc_replace}/g;"
done < "$tsv"

# Run sed and write to output
sed "$sed_script" "$input" > "$output"

echo "Output written to: $output"

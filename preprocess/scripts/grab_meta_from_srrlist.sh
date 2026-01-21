#!/bin/bash

# === Usage ===
# ./filter_srr_rows.sh srr_list.txt input.tsv > filtered.tsv

SRR_LIST="$1"
INPUT_TSV="$2"

# Convert SRR list to a grep pattern: ^(SRR1|SRR2|SRR3)...
pattern=$(paste -sd'|' "$SRR_LIST" | sed 's/^/^(/; s/$/)/')

# Print header
head -n 1 "$INPUT_TSV"

# Print matching rows
grep -E "$pattern" "$INPUT_TSV"

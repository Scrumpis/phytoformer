#!/usr/bin/env bash
set -euo pipefail

SCRIPT="regulatory_retrieval_metrics.py"

PRED_BW="/mnt/gs21/scratch/john7932/enformer/alyrata/zero_shot/predictions/SRR18908798_avg2.pred.bin128.bw"
TRUE_BW="/mnt/gs21/scratch/john7932/enformer/alyrata/preprocess/averaged_bws/SRR1162931_avg2.dedup.bw"

BIN_SIZE=128
SCALE="rank"

# Percent of genome to call as peaks
PERCENTS=(
0.05
0.1
0.5
1
2
2.5
5
7.5
10
15
20
30
)

for pct in "${PERCENTS[@]}"; do

    # Convert percent -> fraction expected by the Python script
    q=$(awk -v p="$pct" 'BEGIN{printf "%.8g", p/100}')

    python "$SCRIPT" \
        --pred-bw "$PRED_BW" \
        --true-bw "$TRUE_BW" \
        --out-prefix "H3K27me3_genome_top${pct}_retrieval" \
        --bin-size "$BIN_SIZE" \
        --peak-quantile "$q" \
        --scale "$SCALE" \
        --write-bed

done

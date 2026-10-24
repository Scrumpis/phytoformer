#!/usr/bin/env bash
set -euo pipefail
repo=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer
root="$repo/publication_figures_20260923_fig1c_comparison_v1/best_match_points"
singularity exec --bind /mnt/gs21,/mnt/home,/tmp /mnt/gs21/scratch/john7932/test_phytoformer/phytoformer-plots.sif env FONTCONFIG_FILE="$repo/plots/fontconfig-phytoformer.conf" R_LIBS=/mnt/home/john7932/R/x86_64-pc-linux-gnu-library/4.3 Rscript "$root/code/assemble_fig1_vector.R" --source-dir="$root/source_data" --outdir="$root" --pairwise="$root/source_data/fig1_pairwise_metrics.tsv" --shuffled-pairwise="$root/source_data/fig1_shuffled_pairwise_metrics.tsv" --shuffled-best="$root/source_data/fig1_shuffled_best_matches.tsv"

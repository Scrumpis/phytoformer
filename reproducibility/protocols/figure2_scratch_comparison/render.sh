#!/usr/bin/env bash
set -euo pipefail
repo=$(cd "$(dirname "$0")/../../.." && pwd)
out="$repo/publication_figures_20260910_scratch_comparison"
sif=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer-plots.sif
export FONTCONFIG_FILE="$repo/plots/fontconfig-phytoformer.conf"
export R_LIBS=/mnt/home/john7932/R/x86_64-pc-linux-gnu-library/4.3
singularity exec --bind /mnt/gs21,/mnt/home,/tmp "$sif" Rscript "$repo/plots/assemble_fig2_vector.R" --source-dir="$out/source_data" --outdir="$out" --scratch-paired="$out/source_data/paired_176_tracks.tsv"
singularity exec --bind /mnt/gs21,/mnt/home,/tmp "$sif" Rscript "$repo/plots/extended_data_scratch_comparison.R" "$out/source_data/paired_176_tracks.tsv" "$out"

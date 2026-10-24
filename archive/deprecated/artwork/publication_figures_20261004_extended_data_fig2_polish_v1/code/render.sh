#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
export FONTCONFIG_FILE="$root/code/fontconfig-phytoformer.conf"
export R_LIBS=/mnt/home/john7932/R/x86_64-pc-linux-gnu-library/4.3
singularity exec --bind /mnt/gs21,/mnt/home,/tmp /mnt/gs21/scratch/john7932/test_phytoformer/phytoformer-plots.sif Rscript "$root/code/extended_data_scratch_comparison.R" "$root/source_data/paired_176_tracks.tsv" "$root"
python3 "$root/code/preserve_geometry.py"
env -u LD_LIBRARY_PATH /usr/bin/python3 "$root/code/export_formats.py"

#!/usr/bin/env bash
set -euo pipefail
# From repository root. Requires existing Poppler, ImageMagick, librsvg/Cairo.
# Only writes derived previews; validate_svg.py refuses an existing PNG.
stage=audit/extended_data_formatting_20261114
preview_dir="${1:-$stage/previews}"
mkdir -p "$preview_dir"
for number in 2 3 4 6; do
  folder="$stage/donor_figures"
  if [ "$number" = 6 ]; then folder="$stage/ed6"; fi
  FONTCONFIG_FILE="$PWD/plots/fontconfig-phytoformer.conf" python -B "$stage/code/validate_svg.py" \
    "$folder/Extended_data_fig$number.svg" "$preview_dir/ED${number}_svg.png"
  FONTCONFIG_FILE="$PWD/plots/fontconfig-phytoformer.conf" python -B "$stage/code/validate_svg.py" \
    "$folder/baseline/Extended_data_fig$number.svg" "$preview_dir/ED${number}_before.png"
  pdftoppm -f 1 -l 1 -singlefile -scale-to 1400 -png \
    "$folder/Extended_data_fig$number.pdf" "$preview_dir/ED${number}_pdf"
  convert "$folder/Extended_data_fig$number.png" -resize 1000x "$preview_dir/ED${number}_png.png"
  convert "$preview_dir/ED${number}_before.png" "$preview_dir/ED${number}_svg.png" \
    +append "$preview_dir/ED${number}_comparison.png"
  pdffonts "$folder/Extended_data_fig$number.pdf" > "$preview_dir/ED${number}_fonts.txt"
  pdfimages -list "$folder/Extended_data_fig$number.pdf" > "$preview_dir/ED${number}_images.txt"
done

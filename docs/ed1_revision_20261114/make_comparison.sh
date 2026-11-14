#!/usr/bin/env bash
set -euo pipefail
# Run from repository root. Only derived inspection images in this staging folder.
stage=docs/ed1_revision_20261114
base=docs/manuscript_v1_audit_20261114/ed1_staging/final_v2
convert "$stage/exports/Extended_data_fig1.png" -resize 540x "$stage/png_preview.png"
convert "$base/Extended_data_fig1.png" -resize 540x960 \
  -background white -gravity north -extent 540x960 -gravity north -splice 0x32 \
  -font plots/arial.ttf -pointsize 16 -fill black \
  -annotate +0+7 'Previous staged reproduction' "$stage/comparison_before.png"
convert "$stage/png_preview.png" -background white -gravity north -extent 540x960 \
  -gravity north -splice 0x32 -font plots/arial.ttf -pointsize 16 -fill black \
  -annotate +0+7 'Revised ED1 (bottom cropped)' "$stage/comparison_after.png"
convert "$stage/comparison_before.png" "$stage/comparison_after.png" +append "$stage/comparison.png"

# Fig. 3a distinct tissue palette / optical alignment v12

New-only candidate based on v11. Canonical and prior figures preserved.

## Authorized changes

The single-row tissue legend shifts right 12 pt (left edge 65.85 pt, right edge 345.39 pt). A 20 pt clear gap remains before the fixed Pearson bar at 365.39–456.39 pt. This is the maximum rightward shift with the chosen comfortable minimum 20 pt separation; exact centering over the matrix would overlap the bar. The user explicitly selected optical alignment with a clear gap, without widening the canvas or adding a second band. The tissue heading is centered exactly over the full tissue-key span (205.62 pt), with species italic only. Frequency order remains unchanged.

The requested palette is applied exactly to keys and track-wise strip cells: seedling #88CC66, leaf #44AA99, root #CC6677, shoot #4C78A8, flower #B07AA1, pollen #8C8C3F, seed #DDCC77, guard cell #6B7280, mesophyll #76B7B2, rosette #2F6B5F, unknown #B3B3B3. Only display colors change; tissue assignments do not. This categorical palette improves contrast relative to the muted parent; universal color-vision distinguishability is not claimed.

## Preserved science and geometry

All 176 tracks including H3 n=1 and all 352 original Pearson values are preserved. Rows TSV and column geometry are byte-identical to v11. Exact assay/track order, boundaries, matrix coordinates, white gaps, labels/counts, below-matrix tissue strip and italic bottom species title remain unchanged. Heatmap colors/normalization are unchanged: actual symmetric limits ±0.629785234172928, displayed −0.630, 0, 0.630. No correlations, metadata assignments, or statistical analyses were recomputed.

Panel remains 510.24 × 140 pt; full figure 510.24 × 470.55 pt. Arial, canonical 6 pt legend titles and 5 pt entries/ticks, and existing 7 pt bold panel key are preserved (explicit user instruction to keep panel key). Pearson bar/title/ticks stay at their exact parent positions. Original lower SVG content is intact and unscaled; inherited raster comparison differences are reported rather than claiming pixel identity.

## Provenance and validation

`code/build.py` and `code/validate.py`, `inputs/`, `rows.tsv`, geometry JSON, `provenance.json`, `validation.json` and checksums accompany panel/full SVG, PDF and 450-dpi PNG. Source hashes protect prior/canonical files.

Executed commands:
- `FONTCONFIG_FILE="$PWD/plots/fontconfig-phytoformer.conf" python3 publication_figures_20261005_fig3a_distinct_tissues_v12/code/build.py`
- `/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20261005_fig3a_distinct_tissues_v12/code/validate.py`
- `pdfinfo` / `pdffonts` for the panel PDF; PNG visual inspection; `git diff --check`.

Validation checks exact values/order/assignments, requested palette mapping, unchanged matrix coordinates and correlation fills, fixed Pearson position, 20 pt separation, centered heading and intact original b/c SVG. Tissue remains qualitative context. No canonical promotion, jobs, dependency installation or scientific changes. Next action: visual review.

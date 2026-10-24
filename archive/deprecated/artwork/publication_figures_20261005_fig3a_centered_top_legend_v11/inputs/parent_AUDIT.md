# Fig. 3a single top legend candidate v10

Parent: `publication_figures_20261005_fig3a_bottom_annotations_heatmap_v9`. This is a new candidate; canonical Fig. 3 and prior candidates were preserved.

## Layout changes

All 11 tissue keys occupy one horizontal row above the matrix, starting at the matrix left edge (50 pt). Swatches are 3.5 pt square, with a 1.5 pt swatch/text gap and 6 pt between entries. The existing tissue colors and categories are unchanged: leaf, rosette, shoot, seedling, root, flower, seed, pollen, guard cell, mesophyll, unknown.

The horizontal Pearson’s r bar occupies the same top band, separated from the tissue keys by 16 pt. Its width remains 91 pt. Its title is centered closely above it; ticks are close beneath and aligned to the left endpoint, center, and right endpoint. Displayed ticks remain −0.630, 0, 0.630.

The matrix and its associated labels were translated downward 18 pt to accommodate the top band. Their horizontal geometry is unchanged: matrix left edge 50 pt, width 454.0768 pt, column width 2.4368 pt, row height 23 pt. The tissue strip remains immediately below the matrix. Centered diagonal assay/count labels and the centered italic A. thaliana axis title remain below it. Arial, species italics, panel key, and other typography are retained. Panel dimensions remain 510.24 × 140 pt; full-figure dimensions remain 510.24 × 470.55 pt.

## Data and provenance

No correlations were recomputed. All 176 tracks, including H3 n=1, retain their exact order, assay boundaries, tissue assignments, correlation values, and colormaps. `rows.tsv` and `column_geometry.json` are byte-identical to the parent. The observed Pearson range remains −0.12029871926759503 to 0.629785234172928; normalization remains symmetric at ±0.629785234172928, with zero neutral. Tissue is qualitative biological context; no significance tests or metadata-effect claims were added.

Input snapshots and source hashes are recorded in `inputs/` and `provenance.json`. The canonical lower Fig. 3 SVG content is embedded intact and unscaled. Raster comparison reports 79 differing pixels in the lower panels, consistent with prior rendering comparisons; vector preservation is verified, but pixel-identical raster output is not claimed.

## Executed validation

- `FONTCONFIG_FILE="$PWD/plots/fontconfig-phytoformer.conf" python3 publication_figures_20261005_fig3a_single_top_legend_v10/code/build.py` — completed; SVG, PDF, PNG panel and full-figure copy exported.
- `/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20261005_fig3a_single_top_legend_v10/code/validate.py` — PASS. Verified exact correlations/order, colors, source preservation, geometry, and all 176 tracks.
- Panel and full-figure PNG visually inspected.

This candidate changes presentation only. The scientific interpretation and underlying analysis are unchanged.

# Fig. 3a centered top legend v11

New candidate derived from v10; canonical figure and all prior outputs preserved.

## Presentation changes

Added “A. thaliana tissues” at 6 pt with only the species italicized. Tissue keys remain one horizontal row at 5 pt Arial, 3.5 pt squares, 1.5 pt square/text spacing and 6 pt entry spacing. Legend order is descending observed frequency: seedling 91, leaf 37, root 10, shoot 9, flower 7, pollen 7, seed 6, guard cell 5, mesophyll 2, rosette 1, unknown 1. Ties retain the parent legend order. Only legend entries were reordered; no tracks or tissue-strip cells moved.

The legend-to-colorbar gap increased from 16 to 32 pt. The combined span extends from 53.85 to 456.39 pt and is centered at 255.12 pt, exactly half the 510.24 pt figure width. Pearson’s r remains centered over a 91 pt horizontal bar, with close endpoint/center ticks −0.630, 0, 0.630. All vertical positions and matrix/lower-label geometry remain identical to v10.

Canonical typography is read from `plots/fig1_theme.R`: legend titles 6 pt and entries/ticks 5 pt. These agree with `revalidation/FIGURE_PRODUCTION_STANDARD.md`; both are snapshotted and hashed. The explicit request to preserve panel “a” takes precedence over the shared standard’s 8 pt panel-key setting: the existing 7 pt bold key is unchanged. Axis titles remain 6 pt and track/group labels 5 pt. Arial and species/Pearson symbol italics are retained.

## Scientific invariants

All 176 outputs, including H3 n=1, and all 352 source Pearson values are unchanged. `rows.tsv` and `column_geometry.json` are byte-identical to v10. Assay boundaries, column order, tissue assignments and both colormaps remain exact. Observed range remains −0.12029871926759503 to 0.629785234172928 and normalization ±0.629785234172928 (displayed ±0.630). Tissue remains qualitative context; no statistical analysis was performed.

Inputs, inherited full scientific provenance and protected source hashes are in `inputs/` and `provenance.json`. Original panels b/c are embedded intact and unscaled. Their raster comparison differs in 79 pixels, as in the parent, so pixel identity is not claimed.

## Commands and validation

- `FONTCONFIG_FILE="$PWD/plots/fontconfig-phytoformer.conf" python3 publication_figures_20261005_fig3a_centered_top_legend_v11/code/build.py` — successful SVG/PDF/450-dpi PNG exports, panel and full-figure copy.
- `/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20261005_fig3a_centered_top_legend_v11/code/validate.py` — PASS for exact source values, ordering, assignments, geometry, colors, descending legend frequencies and composition centering.
- `pdfinfo` and `pdffonts` on the panel PDF — 510.24 × 140 pt, embedded non-Type-3 fonts.
- Panel PNG visually inspected; no overlap in the top band.

No canonical promotion, scientific recomputation, environment changes or HPC jobs. Next action: candidate visual review.

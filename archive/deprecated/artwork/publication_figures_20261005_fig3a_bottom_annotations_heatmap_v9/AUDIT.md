# Figure 3a bottom-column-annotations candidate v9

New-only candidate derived from v8. The row table is BYTE-IDENTICAL to v8: all176 IDs, descriptions, eleven tissue assignments,352 Pearson strings, assay classes and order remain unchanged. Tissue/heatmap colors and original sources/prior artifacts are hash-preserved. No metrics, statistical calculations, clustering, recoding or inference.

## Layout changes

- Matrix starts x50 instead of55pt. Column width2.4084→2.4368pt keeps the right edge essentially unchanged and EXPANDS rather than shrinks the matrix. Group membership/order and all nine2.8pt separators remain unchanged. Total matrix width454.0768pt; two23pt rows move from y55/79 to y12/36, replacing the large top legend area with data.
- Row labels end x45 rather than50pt; they remain black5pt Arial and5pt from the matrix. Vertical6pt A. lyrata (young leaf) title stays x7 and centers at y36, with species italic and parenthetical roman. Panel a unchanged7pt bold Arial.
- Tissue cells move from y42 ABOVE the matrix to y61 BELOW it,2pt after the lower correlation row ends. Height10pt, per-track assignments and colors unchanged. Previous stacked strip title is removed.
- Jointly rotated −58° centered assay/name/n labels move to y91, under the strip. No label content, count, angle or font-size changes. Italic6pt A. thaliana x-axis title is centered across the complete matrix (including gaps) at y115, separate from diagonal labels/counts.
- Tissue legend now fills two compact bottom rows: six categories in the first row, five in the second, preserving existing category order. Swatches3.5pt, text5pt, swatch/text gap1.5pt (previously3pt), tighter per-entry spacing. No extra legend title or explanatory annotation.
- Bottom-right horizontal Pearson bar shortens124→91pt. Its italic-r title is centered x452.5 directly above the bar (baseline122, bar126–130); numeric ticks sit just below at baseline136 and coordinates407/452.5/498, matching left edge/midpoint/right edge. End labels are left-/right-anchored respectively to avoid protruding beyond the bar. Three-decimal formatting unchanged.
- Panel140pt high (previously144),180mm wide; full figure510.24×470.55pt (180×166mm), original canonical figure proportions. Original b/c SVG artwork remains embedded intact, unscaled, and at its original lower-row position. No other panel regenerated.

## Correlation/color and interpretation

Exact shared limits remain ±0.629785234172928, NOT truncated or renormalized to0.630; ±0.630 is display rounding. Observed range remains −0.12029871926759503/+0.629785234172928. PuOr interpolation #542788/#F7F7F7/#E66101 and zero neutrality unchanged. All352 heatmap cell fills are independently compared against parent. Eleven muted tissue colors remain identical. Tissue is qualitative broad biological-source context only. No new tissue-effect annotation.

## Provenance and validation

Provenance.json records original/prior file hashes, dimensions, exact limits, counts/colors. Inputs retain canonical rankings/metadata/artwork and parent audit/provenance. Rows.tsv stays byte-identical; column_geometry.json records purely expanded/translated x geometry. Canonical scientific lineage and qualifications are inherited from prior audits rather than independently revalidating prediction/metric calculations.

Successful commands:

```bash
FONTCONFIG_FILE="$PWD/plots/fontconfig-phytoformer.conf" python3 publication_figures_20261005_fig3a_bottom_annotations_heatmap_v9/code/build.py
/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20261005_fig3a_bottom_annotations_heatmap_v9/code/validate.py
```

Independent validator confirms exact canonical correlation strings, parent table identity,176 columns/H3n1, all heatmap fills/IDs/target identities, tissue fills and below-matrix y placement, centered species-title position/italics, bottom legend positions, centered Pearson title, unchanged tissue key, and original/prior hashes. All original b/c SVG content preserved; lower same-renderer comparison reports79 raster differences, so exact PNG pixel identity is not claimed. pdfinfo/pdffonts confirm dimensions and embedded fonts; panel/full PNG visually inspected; SHA256SUMS and git diff checks pass. No package/environment changes, HPC jobs, production edits, commits or canonical promotion.

Branch/commit: publication-audit-hpc /a69088b7f81d1bbd3f5e78b30092ac2d95b20f46. Next: final-width review of the bottom annotation hierarchy and caption. No HPC action needed.

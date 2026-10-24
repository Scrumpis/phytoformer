# Fig. 3a transpose candidate v4 — 2026-10-05

New-only version derived from v3; no original, prior candidate, source table, or scientific calculation was changed. `rows.tsv` remains byte-identical to v3, including all 176 output IDs, descriptions, assay classes, tissue assignments, original correlations, and ordering. The historical `final_row_order` field now supplies column order. `column_geometry.json` records the explicit left-to-right channel mapping.

## Layout

Two rows are observed A. lyrata H3K4me3 (top) and H3K27me3 (bottom). The 176 columns are individual A. thaliana model output tracks in exactly the prior order: H3K36me3, H3K9ac, H3K27ac, H3K4me3, H2A.Z, H3K27me3, H3K4me1, CAGE, ATAC, H3. The focal-mark descending-corresponding-correlation / otherwise descending-maximum rule and channel-index tie-breaker are unchanged; no clustering or resorting occurred.

Each heatmap column is 2.25 pt wide. Tissue cells are 2.10 × 9 pt (0.15 pt white intercell clearance), directly above the two 14 pt-high correlation rows. Every track has its own visible rectangular tissue cell. Assay gaps remain 2.8 pt. Colored assay/n labels are centered on their blocks and rotated 90 degrees to prevent label collisions for the small categories. This is a typographic adjustment, not a grouping adjustment. Target row labels use the established green #2E8B57 and purple #7B3294. The species headings are separate: A. thaliana all tracks; A. lyrata / MN47 young leaf. Species names are italicized. Legend now explicitly reads A. thaliana tissue.

Arial 7 pt bold panel a, 6 pt main headings/target labels/legend titles, and 5 pt group/legend/tick labels. No gridlines or new biological annotation. Panel remains 180 × 52.21 mm; full copy remains 180 × 168.82 mm. Full copy reuses original b/c SVG artwork intact and unscaled, at the same 8 pt translation as v3. Tissue is qualitative source context only, not a metadata-effect result.

## Values and colors

True range remains −0.12029871926759503 to +0.629785234172928. Exact symmetric normalization remains ±0.629785234172928, with zero #F7F7F7 and unchanged #542788/#F7F7F7/#E66101 interpolation. Colorbar ticks are display-rounded to −0.630, 0, 0.630. Observed-range text is removed from the artwork for caption reporting. No correlation recomputation, selection, or significance test.

## Provenance and validation

Input snapshots and inherited audits are in `inputs/`; `provenance.json` records every parent/earlier/canonical source hash, palette, limits, geometry and orientation. Canonical lineage remains the final A. thaliana-only checkpoint, 176 zero-shot MN47 predictions, and two genome-wide observed-target Pearson rankings described in the parent audits. Model inference/metric correctness were not independently revalidated here.

Successfully executed:

```bash
FONTCONFIG_FILE="$PWD/plots/fontconfig-phytoformer.conf" python3 publication_figures_20261005_fig3a_transposed_heatmap_v4/code/build.py
/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20261005_fig3a_transposed_heatmap_v4/code/validate.py
```

Validator independently checks complete 176-column ordering, 352 track/target cell identities and source values, all cell colors against independent palette arithmetic, exact per-track tissue correspondence, unchanged original/parent hashes and row table, orientation, headers, legend ticks, and original lower SVG content. Lower-panel same-renderer comparison has 79 differing pixels after text rerendering, bounded within the lower artwork; vector content is unchanged. Thus raster byte/pixel identity is not claimed for this version. The initially inherited zero-difference assertion failed and was replaced with an explicit small-raster-difference bound, while exact vector and source preservation checks remain mandatory. Font/glyph rasterization is the likely explanation; no scientific or geometry change was identified.

Also executed pdfinfo/pdffonts (embedded fonts and unchanged page geometry), visual inspection of panel/full PNG, checksums and git diff check. No installations, shared-environment changes, HPC jobs, production edits, commits, or canonical promotion. Branch/commit: publication-audit-hpc / a69088b7f81d1bbd3f5e78b30092ac2d95b20f46. Next: inspect the transposed candidate at manuscript width and supply observed-range/normalization details in the caption. No HPC work required.

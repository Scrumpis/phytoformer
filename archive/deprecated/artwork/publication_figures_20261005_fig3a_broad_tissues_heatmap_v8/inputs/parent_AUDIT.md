# Figure 3a specific-tissue grid candidate v7

New-only candidate derived from v6. Original/prior files are hash-preserved. All 176 tracks (including H3 n=1), assay order, within-assay order, 352 original Pearson strings and heatmap colors remain unchanged. No statistics, clustering, model inference or correlation evaluation were rerun.

## Description-based identities

The classification is rebuilt from ORIGINAL description strings, not v6's coarse display categories. No separate tissue field exists in the original target manifest. The context after the final colon is retained in `tissue_reclassification.tsv` with prior/final categories for every track. Ages, photoperiod and temperature do not determine tissue. Normalization replaces explicit underscore names with spaces, shoots with shoot, and the obvious whole_rossette misspelling with rosette. No external information is introduced.

Distinct categories/counts: leaf33; cauline leaf1; rosette leaf3; rosette1; shoot9; seedling91; root5; root tip3; root hair1; root non-hair1; flower6; flower bud1; seed3; germinating seed2; endosperm1; pollen1; pollen sperm cell1; pollen vegetative cell1; sperm cell nuclei3; microspore1; guard cell5; mesophyll2; unknown1. Total176.

Leaf, cauline leaf, rosette leaf and whole rosette remain distinct identities; rosette is no longer a catch-all for leaf. Flower with explicit unopened_buds is flower bud. Root with explicit 130um_root_tip is root tip; non_hair is root non-hair. Pollen sperm cell and sperm cell nuclei are retained separately rather than collapsed. Seed and germinating seed are separate; dry/age/protocol details remain in original descriptions. Germination alone (channel170) specifies a process without an interpretable sampled tissue, so remains unknown. Channels with root (seedling) remain root because the explicit organ is available; stage is preserved rather than used to replace organ identity.

Each class has a distinct recorded categorical hex color. The palette uses varied hue/lightness rather than reproducing the manuscript's exact assay colors, and unknown stays light gray. It is intended to aid readers with color-vision differences, but a 23-class color key cannot guarantee equally easy discrimination of every pair for every color-vision type; no formal perceptual validation is claimed. The explicit grid/table remain important for interpreting subtle classes. No broad reproductive/seed, other, or inferred leaf-origin category remains.

## Layout

Five-column × five-row regular tissue legend grid, 61 pt column spacing and 8 pt row spacing, starting x60 where the matrix starts. Last row contains three keys. No redundant tissue legend title. Upper-right Pearson bar spans x375–499 and shares the grid's header band. Stacked italic A. thaliana / upright tissue label sits immediately left of the strip. Matrix starts x60 rather than65, cell widths2.38 rather than2.35 pt; group separators remain2.8 pt. Tissue strip is at y50; two correlation rows at63 and87, each23 pt high. Group/name/count labels retain5pt Arial and centered jointly rotated −58° tspans, shifted vertically to fit the organized header. No counts, group gaps or label content change.

Exports retain EXACT v6 dimensions: panel510.24×148pt (180×52.21mm), full510.24×478.55pt (180×168.82mm); PNG450dpi. No new internal explanatory text. A. lyrata (young leaf) y-axis title, black row labels, bold7pt panel a and Arial hierarchy retained. b/c SVG artwork embedded intact/unscaled at the same8pt translation relative to canonical Fig.3.

## Correlation and provenance

Observed range remains −0.12029871926759503 to +0.629785234172928. Exact symmetric limits ±0.629785234172928; #542788/#F7F7F7/#E66101 mapping and neutral0 unchanged. Colorbar labels −0.630 /0/0.630 are display rounding only. No interpretation/range annotation inside artwork.

Provenance.json records every parent/earlier/canonical hash, exact limits, dimensions, palette and category counts/colors. Input snapshots retain original target manifest, rankings, original/canonical artwork and inherited audits. Rows.tsv changes only metadata class/reason/ambiguity fields; original descriptions and correlation strings remain exact. Scientific inference/metric correctness is inherited from canonical provenance, not independently revalidated in this presentation task.

Successfully executed:

```bash
FONTCONFIG_FILE="$PWD/plots/fontconfig-phytoformer.conf" python3 publication_figures_20261005_fig3a_specific_tissues_heatmap_v7/code/build.py
/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20261005_fig3a_specific_tissues_heatmap_v7/code/validate.py
```

Independent validator checks exact canonical correlations/order/heatmap colors, controlled metadata-only changes, explicit sentinel tissue identities (including reproductive and leaf/root subtypes),23 unique categories/colors,176 tissue cells,352 correlation cells, all counts including H3n1, centered label anchors, dimensions, original/prior hashes, and intact b/c SVG. Lower same-renderer raster comparison has79 differences; exact raster identity is not claimed. pdfinfo/pdffonts, panel/full visual inspection, checksums and git diff checks executed. No installs, HPC jobs, production changes, commits or canonical promotion.

Branch/commit: publication-audit-hpc /a69088b7f81d1bbd3f5e78b30092ac2d95b20f46. Next: manuscript-width review of23-category key and corresponding caption; no HPC work needed.

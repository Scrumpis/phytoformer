# Fig. 3a diagonal-label candidate v5

New candidate only, derived from `publication_figures_20261005_fig3a_transposed_heatmap_v4/`. Original/prior files are hash-preserved. No correlation, track identity, ordering, grouping, statistic, or source metadata was changed. The complete row table now records only the eight explicitly authorized tissue-category refinements described below.

## Visual changes

Removed A. thaliana all tracks, MN47, and the two-line row context. The single y-axis title is italic A. lyrata followed by upright (young leaf), rotated −90° for bottom-to-top reading. Row-label colors remain manuscript green/purple. Assay labels are charcoal, rotated −58° with assay name first and n second as jointly rotated tspans, end-aligned at each block's center. This places the start of the text lower and to the left. All ten groups including H3 n=1 remain; n sum is 176.

The legend retains italic A. thaliana tissue and unknown, with no generic other entry. Pearson’s italic r and ticks −0.630 / 0 / 0.630 are unchanged. Legend block moved upward 13 pt; panel height reduced 148→136 pt to remove unused lower space. Heatmap positions, dimensions, group gaps, white separators, tissue cell dimensions and colors are EXACTLY unchanged. Full copy is 180 × 164.03 mm (510.24 × 466.55 pt); original b/c vector artwork remains intact and unscaled, translated −4 pt relative to the original canonical figure. Arial hierarchy remains 7 pt bold panel key / 6 pt axis/legend titles and row labels / 5 pt assay/legend/tick text.

## Former-other audit and recoding

Audit was performed before changing labels and printed in the build output. `former_other_audit.tsv` saves all eight identifiers, assay classes, full descriptions, exact tissue/context substrings, developmental-stage tokens, former/final categories and reasons. No separate tissue or developmental-stage column exists in the input manifest: the description string is the only metadata field used. Stage tokens are reported as metadata, not used to infer tissue.

| Original output identifier | Explicit source identity | Stage token | Final category |
|---|---|---|---|
| SRR30420603_avg2 | whole_rossette | 21d | whole rosette |
| SRR26098079_avg3 | guard_cell | adult | guard cell |
| SRR26098075_avg3 | guard_cell | adult | guard cell |
| SRR26098094_avg3 | guard_cell | adult | guard cell |
| SRR26098090_avg3 | guard_cell | adult | guard cell |
| SRR26098088_avg3 | guard_cell | adult | guard cell |
| SRR26098100_avg4 | mesophyll | adult | mesophyll |
| SRR26098095_avg4 | mesophyll | adult | mesophyll |

Three specific categories were necessary to preserve explicit identity without inferring isolated leaf source: guard cell (5), mesophyll (2), whole rosette (1). None is missing/vague tissue metadata; therefore none was assigned unknown. The pre-existing genuinely ambiguous germination track remains unknown. The original spelling whole_rossette is preserved in source descriptions.

All eight previously gray strip cells remain #999999, as explicitly requested. Their three separate metadata categories consequently share a compact gray legend entry, `guard cell / mesophyll / whole rosette`. This key enumerates explicit classes, not a new inferred common tissue or an unreported generic other category; the strip does not visually distinguish these three classes. The row table/audit distinguishes them exactly. No external lookup or leaf-origin assumption was introduced. Other tracks and their assignment reasons are unchanged.

## Scientific/provenance preservation

True Pearson range remains −0.12029871926759503 to +0.629785234172928; normalization is exactly ±0.629785234172928. Palette #542788/#F7F7F7/#E66101, zero neutrality, all 352 colors and all tissue colors remain identical. No tests of tissue effects, clustering, metric recomputation, or source-model execution. Canonical scientific lineage and assumptions are inherited from parent audits in inputs; presentation validation does not independently validate model inference or genome-wide Pearson computation.

`provenance.json` hashes every parent/earlier/canonical file and records dimensions, categories and normalization. `column_geometry.json` is identical to the parent. `rows.tsv` preserves all fields except tissue category/reason/ambiguity-note changes for the eight audited tracks. Input snapshots preserve original rankings, descriptions and canonical artwork. Production and earlier candidate code/results are unchanged.

Successful commands:

```bash
FONTCONFIG_FILE="$PWD/plots/fontconfig-phytoformer.conf" python3 publication_figures_20261005_fig3a_diagonal_heatmap_v5/code/build.py
/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20261005_fig3a_diagonal_heatmap_v5/code/validate.py
```

Validator checks 176 unique IDs, all exact canonical Pearson strings, unchanged column order, exactly one H3 output, no other category, metadata changes confined to the allowed eight rows, all 352 heatmap/176 tissue cell attributes identical to v4, independent cell colors, intended text rotation/two-line n totals, parent/canonical hashes, and intact lower SVG artwork. Same-renderer lower-panel PNG comparison reports 79 differing pixels after rerendering; vector content/scale unchanged, raster identity not claimed. Panel/full PNG visually inspected. pdfinfo/pdffonts, SHA256SUMS, and git diff checks executed. No installs, HPC jobs, production changes, commits or canonical promotion.

Branch/commit: publication-audit-hpc / a69088b7f81d1bbd3f5e78b30092ac2d95b20f46. Next: review diagonal-label readability at publication width and carry MN47/range information in the caption. No HPC action needed.

# Figure 3a top-legends / enlarged matrix candidate v6

New candidate derived from v5. Original/prior files and scientific source tables remain hash-unchanged. All 352 Pearson values, assay order, within-assay column order, counts, and heatmap colors are preserved. No metric/statistical calculation, clustering, tissue-effect test, or inference was rerun.

## Layout changes

The matrix starts at x=65 pt instead of 80 pt; cell width increases 2.25→2.35 pt (4.44%) and total matrix width including nine existing 2.8 pt separators increases 421.2→438.8 pt. Each Pearson row is now 23 pt high rather than 14 pt; tissue strip is 10 pt high rather than 9 pt. This enlarges the data rather than simply scaling typography. Row labels are black Arial 5 pt, matching assay labels, and end at x=60 pt, 5 pt from the matrix. The vertical A. lyrata (young leaf) title is at x=9 pt, with the species italic and parenthetical roman.

Assay/n labels are center-anchored two-line SVG text units rotated −58°, with identical x anchors and a 6 pt baseline gap: n is centered beneath the assay name before the unit is rotated. All ten groups remain, including H3 n=1. Tissue-strip label is italic A. thaliana followed by upright tissue at the left of its strip. All other typography remains manuscript-standard Arial (7 pt bold a, 6 pt principal titles, 5 pt labels/keys/ticks). No gridlines or new explanatory annotations.

The eight tissue keys occupy a tidy two-row horizontal top band; an additional repeated tissue legend title is omitted. The Pearson’s italic r title, horizontal colorbar and −0.630/0/0.630 ticks occupy the top right. The entire bottom legend block is removed. The bottom contains only diagonal assay/n labels. Panel height is 148 pt (180 × 52.21 mm), full copy 180 × 168.82 mm; extra vertical allocation is used for substantially taller data rows. b/c are embedded unchanged and unscaled, translated down 8 pt relative to canonical Fig. 3. No source panel is overwritten.

## Tissue display recoding and colors

Final categories/counts/colors:

| Class | n | Color |
|---|---:|---|
| rosette | 38 | #009E73 |
| shoot | 9 | #56B4E9 |
| seedling | 91 | #E69F00 |
| root | 10 | #CC79A7 |
| reproductive / seed | 20 | #0072B2 |
| guard cell | 5 | #8C510A |
| mesophyll | 2 | #A6D854 |
| unknown | 1 | #EEEEEE |

As explicitly requested, the preceding 37 leaf / rosette leaf tracks and one whole rosette track (SRR30420603_avg2) merge into the display category rosette. This is a user-requested broad display alias; it does **not** assert that every original leaf description explicitly specifies a rosette leaf (original descriptions including cauline leaf remain unchanged). The original tissue-source strings remain in rows.tsv and source snapshots. `tissue_reclassification.tsv` records all 38 renamed/merged tracks and their original descriptions.

Guard cell and mesophyll remain two distinct metadata categories, as established by the v5 description audit, and now receive distinct colored cells and separate keys. Brown and light yellow-green were chosen to distinguish them from the existing teal and light blue; they are intended as colorblind-aware categorical choices, not the result of a formal perceptual validation study. Existing six category families are retained. Unknown remains the single germination-only description without definite tissue identity. No developmental inference or external metadata lookup was introduced. No generic other, shared cell-type key, or separate whole rosette category remains. Tissue remains qualitative source context only.

## Correlations, provenance, validation

True range unchanged: −0.12029871926759503 to +0.629785234172928. Exact shared normalization unchanged: ±0.629785234172928, zero neutral; #542788/#F7F7F7/#E66101 mapping unchanged. Endpoint labels alone round to three decimals. No range explanation added to artwork.

Provenance.json records all prior/canonical hashes, dimensions, exact limits, tissue counts and colors. Inputs include original rankings, metadata, canonical artwork, parent audit/provenance and v5 former-other audit. Rows.tsv changes only tissue context/reason for the 38 explicitly merged labels; all other fields, track order, descriptions and original correlation strings remain identical to v5. Column_geometry.json records the enlarged left-to-right mapping. Canonical scientific lineage and prior uncertainties remain documented in inherited audits; inference and metric correctness were not independently retested here.

Successful commands:

```bash
FONTCONFIG_FILE="$PWD/plots/fontconfig-phytoformer.conf" python3 publication_figures_20261005_fig3a_top_legends_heatmap_v6/code/build.py
/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20261005_fig3a_top_legends_heatmap_v6/code/validate.py
```

Validator verifies original/prior hashes; 176 columns; all 352 exact canonical correlation strings; unchanged per-cell heatmap colors and target identities; metadata modifications confined to authorized category/reason fields; all tissue colors; no other/whole-rosette key; centered two-line anchors/count total; H3 n=1; black row labels; and original lower SVG artwork embedded intact. Same-renderer lower-panel comparison has 79 raster differences; exact raster identity is not claimed. PDF fonts embedded and page geometry checked with pdffonts/pdfinfo; panel and full PNG visually inspected. SHA256SUMS verification and git diff --check pass. No installs, cluster jobs, source/statistical modifications, commits or canonical promotion.

Branch/commit: publication-audit-hpc / a69088b7f81d1bbd3f5e78b30092ac2d95b20f46. Smallest next action: inspect top-band readability at manuscript width and review the caption's broad rosette display alias. No HPC computation required.

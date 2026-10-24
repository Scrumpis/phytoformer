# Figure 3a broad-tissue annotation candidate v8

New-only candidate derived from v7; current/prior figures, source descriptions and scientific result files remain hash-unchanged. No correlations, statistics, clustering or model predictions were recomputed.

## Authorized tissue display grouping

The recode follows the user's explicit mapping, applied to v7's original-description identities:

| Display category | Source identities | n | Color |
|---|---|---:|---|
| leaf | leaf, cauline leaf, rosette leaf |37|#669A92|
| rosette | whole rosette only |1|#426D68|
| shoot | shoot |9|#8AAFC4|
| seedling | seedling |91|#ADB88A|
| root | root, root tip, root hair, root non-hair |10|#B88C9E|
| flower | flower, flower bud |7|#A98080|
| seed | seed, germinating seed, endosperm |6|#B7AB80|
| pollen | pollen, pollen vegetative cell, pollen sperm cell, sperm cell nuclei, microspore |7|#7D8C61|
| guard cell | guard cell |5|#6B747D|
| mesophyll | mesophyll |2|#A9C0B1|
| unknown | unresolved germination-only description |1|#EEEEEE|

All176 tracks are represented. Rosette leaf is leaf, not rosette; rosette is only SRR30420603_avg2's whole_rossette sample. The pollen label is the requested broad display group, not an assertion that sperm-cell nuclei and microspore samples are identical tissues. Original descriptions and v7 fine categories remain recoverable in inputs and `tissue_reclassification.tsv`, which records each track's prior/final category. No age-based tissue inference or outside metadata lookup. The single unknown track remains unknown. This is qualitative biological-source context, not a metadata-effect result.

Muted categorical colors reduce salience relative to the Pearson matrix. Seedling is sage, not orange; no orange tissue key competes with the positive Pearson ramp. Colors vary in lightness and hue and avoid exact manuscript assay colors. This palette is intended to improve color-vision accessibility where possible; no formal perceptual validation or guarantee that all11 categories are equally discriminable is claimed. Legend text/table preserve explicit identity.

## Layout and preservation

Four equally spaced legend columns,78pt apart, in three rows10pt apart, starting at x55 where the matrix starts; unknown occupies the last partly filled row. Pearson’s italic r bar remains upper-right with −0.630/0/0.630 ticks. Stacked italic A. thaliana / upright tissue label is retained, moved5pt left; row labels end x50,5pt from the matrix; vertical A. lyrata (young leaf) title moves x9→7pt.

Matrix moves x60→55pt; track width2.38→2.4084pt keeps the right edge essentially fixed, while all nine2.8pt assay gaps are unchanged. Tissue strip returns to y42; Pearson rows y55 and79 remain23pt high. Centered jointly rotated −58° assay/n labels keep their content and typography, moved up8pt to use space released by the shorter legend. All176 columns,352 values/heatmap colors, order, group counts and H3n1 are unchanged. Panel height148→144pt trims4pt of unnecessary whitespace; panel remains180mm wide, full copy510.24×474.55pt (180×167.41mm). Arial hierarchy and clean manuscript styling retained.

Exact Pearson limits remain ±0.629785234172928; observed range remains −0.12029871926759503/+0.629785234172928. #542788/#F7F7F7/#E66101 interpolation,0-neutral mapping and three-decimal tick display unchanged. Original b/c SVG artwork remains intact and unscaled; only its position follows the shortened a allocation (4pt below original canonical lower artwork). Same-renderer lower-panel comparison records79 differing raster pixels; vector preservation is verified and raster identity is not claimed.

## Provenance and validation

Provenance.json hashes all parent/earlier/canonical files and records exact dimensions, normalization, counts/colors. Inputs retain original target metadata, rankings, canonical artwork and parent audit/provenance. Rows.tsv modifies only authorized tissue class/reason fields; all original descriptions, metric strings and ordering fields remain exact. No production source, model, result table or canonical figure was overwritten.

Successfully executed:

```bash
FONTCONFIG_FILE="$PWD/plots/fontconfig-phytoformer.conf" python3 publication_figures_20261005_fig3a_broad_tissues_heatmap_v8/code/build.py
/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20261005_fig3a_broad_tissues_heatmap_v8/code/validate.py
```

Independent validator checks every requested fine→broad merge, metadata sentinels including rosette leaf/root non-hair,176 unique tracks and H3n1, canonical352 Pearson strings, unchanged per-cell heatmap colors/IDs/order,11 distinct colors, per-track strip/legend mapping, centered label/count anchors, original/parent hashes, exact embedded b/c SVG, and records lower raster differences. pdfinfo/pdffonts, visual inspection of panel/full PNG, SHA256SUMS and git diff checks completed. Scientific source correctness remains inherited from canonical analysis; no independent inference/metric revalidation or tissue-effect testing performed.

Branch/commit: publication-audit-hpc /a69088b7f81d1bbd3f5e78b30092ac2d95b20f46. No installations, HPC jobs, commits or canonical promotion. Next: inspect at manuscript width and use caption wording that describes the user-requested broad biological origin groups. No HPC action needed.

# Figure 1c small-multiple matrix candidate

Only panel c changed. The candidate uses five category rows and three columns:
Shuffled, All comparisons, Best matches. Separate cells contain independently
peak-normalized densities, colored gray, canonical observed blue, and canonical
category colors, respectively. Short black vertical markers indicate medians.
Column headers replace the legend; tick labels appear only at the bottom and
one Pearson’s r title serves the whole matrix. Arial 5–7 pt typography, no grids,
whitespace cell separation, original panel key and figure geometry are retained.

Transcription × Best matches contains three exact-value salmon vertical ticks,
slightly separated vertically for visibility, plus a black median tick. No KDE
is calculated for those three observations. There are 14 KDEs, not 15. Other
best-match cells have no point clouds. Every KDE uses the previously used
absolute bandwidth 0.008 and 1,024 evaluation coordinates, trimmed at observed
extrema, with independent unit maximum height. Heights do not encode sample size.

## Exact sources

Canonical root:
`/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/source_data/`

Panel c reads byte-identical local copies of:
- fig1_pairwise_metrics.tsv — complete observed correlations.
- fig1_shuffled_pairwise_metrics.tsv — canonical genomic-window-shuffled correlations.
- fig1_best_matches_by_plant_category.tsv — exact category assignments and observed maxima.

The source_data directory also preserves fig1_shuffled_best_matches.tsv,
fig1_pearson_matrix.npy, figure1_source_manifest.json and unchanged panel-d sources.
The genomic-shuffle binary source remains the repository’s
publication_audit/fig1a_zero_spike/empirical_null_pearson_matrix.npy, linked in
input_hashes.json. Exact original paths and SHA-256 hashes are retained there.
No correlations, shuffle, best-match selections or category assignments were
regenerated. Existing statistics/effect sizes/bootstrap draws were copied unchanged.

## Validation

All prior candidate files and canonical source/artwork hashes remain unchanged.
Local source/statistics copies are byte-identical. Category definitions/order
remain Active histone 56, H2A.Z 11, Accessibility 64, Repressive histone 41,
Transcription 3. The previously excluded total-H3 target remains excluded only
from panel c; overall 176-track statistics are untouched.

All 15 cell medians and counts agree with the established tables within 1e-15
TSV/R roundtrip precision; source numerical strings themselves are unchanged.
The two pairwise columns contain n × 5,313 correlations per cell; the best-match
column contains n values. The caption should state this distinction because
normalized density heights do not indicate sample size.

All 15 built plotting cells have identical x-axis display limits:
[-0.31132372061993535, 0.4464371406719249]. This is precisely the preceding range
[-0.27688004510666897, 0.41199346515865853] with the existing 5% expansion.
Shared fixed scales are asserted from the built ggplot, not inferred from labels.
Exactly 14 density groups have unit peak height. Three transcription ticks agree
with the exact canonical observations; the cell is explicitly excluded from KDE.

Panels a/b/d standalone SVGs are byte-identical to the original collaborator
candidate and canonical panels. Full-figure PNG pixel changes are confined to c.
The device-aware assembler preserves the original a/b/d geometry and key c.
Full figure is 183 × 158 mm; standalone c is 89 × 86 mm. PDF has embedded Arial
and zero raster images. The standalone matrix PNG passed visual inspection.

## Outputs and commands

Full figure: Fig1.svg / Fig1.pdf / Fig1.png.
Standalone panel: panels/Fig1c.svg / panels/Fig1c.pdf / panels/Fig1c.png.
QC: density_qc.tsv, density_vertices.tsv, transcription_ticks.tsv,
cell_axis_limits.tsv, validation.json, pdf_validation.txt, SHA256SUMS.

Commands successfully executed:
- bash publication_figures_20260923_fig1c_matrix_v1/code/render.sh
  (existing SIF; initial sandbox extraction failed, approved external retry passed).
- /mnt/home/john7932/anaconda3/envs/enformer/bin/python
  publication_figures_20260923_fig1c_matrix_v1/validate.py
  (includes pdfinfo/pdffonts/pdfimages and preservation/pixel checks).
- git diff --check -- PUBLICATION_STATUS.md

Branch publication-audit-hpc; commit 11bb642ebe9b1d897c22149f474cad4e9004e0fc.
No current reviewed or canonical figure was overwritten. No other figure, source,
scientific statistic, model, or environment was changed. Next action: user review.

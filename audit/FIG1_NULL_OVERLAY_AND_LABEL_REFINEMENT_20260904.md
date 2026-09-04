# Figure 1 null-overlay and label refinement

## Outcome

The final immutable package is
`/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7`.
The canonical validator passed. No observed correlation, shuffled correlation,
category assignment, statistical result, or browser-track value was changed.

## Plotted inputs

- Observed all-pairs distribution:
  `source_data/fig1_pairwise_metrics.tsv`, 935,088 rows, SHA-256
  `01e86976b6c9396312eeefb20d0de911b6bf618a01260ab0f035d3b8ec1c7e0c`.
- Observed binary correlation matrix:
  `source_data/fig1_pearson_matrix.npy`, shape 5,313 × 176, SHA-256
  `e524509eef98c8cd914196cd189f5fb3e4ea5e81f332d5d3ef0ac1376598b04e`.
- Audited genomic-window-shuffled matrix:
  `publication_audit/fig1a_zero_spike/empirical_null_pearson_matrix.npy`,
  shape 5,313 × 176, SHA-256
  `c32afceee7c0ce1337684c6fb99255c1c2d2bccdbbe4423cb1dc4d65c3752fb7`.
- Publication copy of shuffled all-pairs values:
  `source_data/fig1_shuffled_pairwise_metrics.tsv`, 935,088 rows, SHA-256
  `f3e38519deccca07dbbb8723e2be9a0d1b7adf2e78fb1125ac4f7001212e2f10`.
- Observed best matches:
  `source_data/fig1_best_matches_by_plant_category.tsv`, 176 rows, SHA-256
  `0aaf99bd7ffb66428cccd0cf9604c3a88c887e979b85229ec629263c71a99662`.
- Shuffled best matches, calculated as the maximum over the same 5,313
  shuffled comparisons separately for each plant target:
  `source_data/fig1_shuffled_best_matches.tsv`, 176 rows, SHA-256
  `d96598f5d028f48dfb1262bc7b9206fd2738f5178579d07c7026553212d8d34c`.

The source manifest records the external shuffled matrix path and hash. Both
histogram scripts derive one shared set of breaks from the combined observed
and shuffled range and pass those exact breaks to both histogram layers.

## Verified values

- Panel 1a observed median: `0.02485463731785468` (displayed 0.025).
- Panel 1a shuffled median: `-0.000041616247800827535`.
- Panel 1b observed best-match median: `0.19615490429706514` (displayed 0.196).
- Panel 1b max-selected shuffled median: `0.05306457051619304` (displayed 0.053).
- Panel 1c source partition: active-associated histone marks 56, H2A.Z 11,
  accessibility 64, H3K27me3 41, transcription 3, and excluded total H3 1.
  The plotted total is 175 and the excluded row is asserted to be
  `SRR9119433_avg2`.
- Panel 1d local correlations remain 0.8400915508, 0.5333841960, and
  0.0354872151 over the unchanged Chr1:16,803,840–16,828,840 window.

## Presentation changes

- Panel 1a overlays the shuffled distribution in light gray behind observed
  blue and includes one compact borderless legend.
- Panel 1b overlays the identically max-selected shuffled distribution, adds a
  gray dashed median line and `shuffled median = 0.053`, and retains the
  observed median line and label.
- Panel 1c retains its audited data/order/colors while displaying horizontal
  two-line labels: Active histone, H2A.Z, Accessibility, Repressive histone,
  and Transcription. Transcription retains three points and its median without
  a violin density.
- Pearson axes use `Pearson's` followed by a genuinely italic lowercase *r*.

## Output validation

Final output hashes are recorded in `figure1_validation.json` and
`OUTPUT_SHA256SUMS.txt`. The SVG/PDF/PNG hashes are respectively
`868fb896a0ca90e07262789a4bc27382820da36dcc2c330b7f3f51c9b0104365`,
`2464e07f3306fef7c412ed9426dee8778b0e731f7027c0bd2e643a55e2fe0583`,
and `4666fa771776e8905b0bd087cb4b796a97d60f3875b8d09962b13451fbd0d780`.
The PDF is 518 × 447 pt (approximately 183 × 158 mm), embeds Arial and Arial
Bold, and contains zero raster images. Visual inspection confirmed that the
horizontal category labels do not overlap and the compact legend is legible.

The plotting sources are `plots/fig1a_overall_distribution_histogram.R`,
`plots/fig1b_best_match_histogram.R`, `plots/fig1c_best_match_categories.R`,
and `plots/assemble_fig1_vector.R`; data binding is performed by
`revalidation/prepare_fig1_canonical_panels.py` and
`revalidation/run_fig1_canonical_figure.sh`.

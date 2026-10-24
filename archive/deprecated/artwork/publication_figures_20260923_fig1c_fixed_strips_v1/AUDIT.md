# Figure 1c fixed-y dot strips

Only panel c plotting logic changed. Every biological category has exactly three
fixed horizontal strips: top Shuffled, middle All comparisons, bottom Best matches.
All vertical jitter is removed at render time; the parent dot table and every
source file remain byte-identical copies. Strip center spacing is reduced from
0.17 to 0.14 row units. All layers use identical 0.75 mm circular markers (previous
sizes: gray 0.4, blue 0.5, best 0.85 mm). Gray/blue alpha is now 0.35/0.45; best
matches use 0.90. Opacity handles overlap; there is no density-dependent vertical
placement, horizontal jitter, connecting line, summary glyph or smoothing.

The previous 100 equally weighted empirical quantile positions per pairwise strip
are preserved exactly: probabilities 0.005, 0.015, …, 0.995 with linear interpolation.
All 175 best-match dots preserve their actual correlations. Transcription has all
three raw dots at a single fixed y; their close correlations cause partial natural
overlap. They have not been shifted apart or removed. Rasterization was unnecessary.

Canonical source root:
/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/source_data/
Operative sources: fig1_pairwise_metrics.tsv, fig1_shuffled_pairwise_metrics.tsv,
fig1_best_matches_by_plant_category.tsv. Exact source paths/hashes are retained in
input_hashes.json. Parent quantile-dot table is copied unchanged; only plotting
coordinates are overridden in fig1c_best_match_categories.R. Actual rendered
coordinates are recorded in rendered_dot_coordinates.tsv and fixed_strip_qc.tsv.
No preparation script or correlation/statistical calculation was rerun to create
new values. The validator independently reproduced the 15 existing summaries.

Validation PASS: 15 groups each with one unique rendered y; three ordered strips
per category; all 1,175 dots retained; one uniform circle size; all x values unchanged
within 1e-15 TSV/R roundtrip precision; source dot table byte-identical; 175 actual
best matches and 1,000 unchanged empirical quantiles. All existing summary statistics,
medians, categories and source files are unchanged. distribution_statistics.tsv and
SUMMARY_STATISTICS.md preserve all requested summaries from the preceding task.

One shared x-axis retains limits [-0.31132372061993535, 0.4464371406719249]. The zero
reference, category labels/colors, header, Arial styling, key c and dimensions are
preserved. Full figure: 183 × 158 mm; standalone c: 89 × 86 mm. Panels a/b/d SVGs
are byte-identical; full-figure PNG pixels outside c are identical to the original
collaborator candidate. PDF embeds Arial and contains no raster images. Standalone
PNG was visually inspected. All protected original/prior-candidate hashes passed.

Outputs: Fig1.svg / Fig1.pdf / Fig1.png; panels/Fig1c.svg / .pdf / .png.
Executed: bash publication_figures_20260923_fig1c_fixed_strips_v1/code/render.sh
(existing SIF; sandbox extraction failed, approved retry passed), and
/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20260923_fig1c_fixed_strips_v1/validate.py
(including pdfinfo/pdffonts/pdfimages, source/quantile/statistic/pixel checks).
git diff --check -- PUBLICATION_STATUS.md also passed.

Branch publication-audit-hpc; commit 11bb642ebe9b1d897c22149f474cad4e9004e0fc.
No previous candidate or canonical file overwritten. Next action: visual review.

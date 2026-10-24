# Figure 1c quantile-dot strip candidate

Presentation-only candidate; canonical artwork and all previous candidates remain
unchanged. Five canonical category rows each have tightly grouped strips ordered
Shuffled / All comparisons / Best matches from top to bottom. Only circular dots
encode values: no KDE, line connections, ridgelines, count stacks, medians, boxes,
whiskers, or quantile interval glyphs. A very light zero reference line remains.
Canonical category colors, Arial typography and left category labels are retained.

## Exact input files

Canonical directory:
/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/source_data/

Operative files, copied byte-identically into source_data/:
- fig1_pairwise_metrics.tsv
- fig1_shuffled_pairwise_metrics.tsv
- fig1_best_matches_by_plant_category.tsv

All other original source files, manifest and panel-d sources remain copied and
unchanged. input_hashes.json records exact original paths/hashes; preserved_hashes.json
covers prior candidates. All protected hashes passed. Observed correlations, null
generation, category assignment and best-match selection were not rerun or changed.

## Encoding

Each shuffled and all-comparisons strip contains exactly 100 equally weighted
empirical quantile positions p=(i+0.5)/100, i=0..99: 0.5th through 99.5th percentiles.
These are deterministic linear-interpolated sample quantiles, not sampled or
invented observations and not a smoothed density. They represent distribution
positions, not 100 raw observations. The most extreme 0.5% tails are not individual
quantile dots; they remain in all source data and descriptive calculations.
There is no binning, count normalization, fractional-dot opacity or count stacking.
Opacity is constant per layer and serves only visual emphasis.

All 175 eligible best-match values are plotted at their exact raw Pearson-r x
coordinates, one per target. The three transcription values remain exact raw
values. Small deterministic vertical visibility offsets, independent of local
counts and unrelated to r, keep overlapping best matches distinguishable; no x
jitter is used. Transcription offsets are −0.045/0/+0.045 row units so all three
larger salmon circles can be distinguished.

Pairwise strips are straight constant-y dot strips. Dot diameters are 0.4 mm
(shuffled), 0.5 mm (all comparisons), 0.85 mm (best matches), respectively. Canonical
colors are maintained; pairwise opacity is lower than best-match opacity. All
1,175 plotted dots use the same circle shape. Strip center spacing is 0.17 row
units, reduced from 0.31 in the previous count-dot candidate; each category reads
as one group. No smoothing or summary-only fallback was generated for this request.

## Axis and scientific validation

One plotting panel, one shared x-axis with unchanged display limits
[-0.31132372061993535, 0.4464371406719249]. No recentering or independent scales.
The built plot retains all 1,175 dots with finite x values. All ten pairwise strips
contain exactly 100 dots at the same probability grid. Quantile coordinates were
independently checked using sorted-array interpolation rather than numpy.quantile.
All 175 target IDs and raw best-match x values match exactly. Category counts remain
56/11/64/41/3; the established total-H3 exclusion remains unchanged.

All 15 n/mean/median/SD/IQR/Q05/Q95 summaries were recomputed only as verification
and matched the previously validated summary file. distribution_statistics.tsv is
byte-identical to the preceding candidate's file; SUMMARY_STATISTICS.md presents
the full table. SD uses ddof=0; quantiles use linear interpolation; Q25/Q75 are
also provided. Existing overall/category statistics, effects and bootstrap draws
remain byte-identical. No new P values or statistical comparisons were added.

Panels a/b/d standalone SVGs are byte-identical to the original collaborator
candidate/canonical panels. Full-figure PNG pixel differences are confined to c.
The original device-aware layout and key c were preserved. Full figure is still
183 × 158 mm; standalone c is 89 × 86 mm. Embedded Arial and vector-only PDF
checks passed. Standalone panel PNG was visually inspected, including transcription.

## Outputs and commands

Fig1.svg / Fig1.pdf / Fig1.png; panels/Fig1c.svg / .pdf / .png.
plotted_quantile_and_raw_dots.tsv contains every plotted x/y, probability, target
ID and source sample size. axis_and_dot_qc.tsv and validation.json record checks.

Executed successfully:
- /mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20260923_fig1c_quantile_dots_v1/code/prepare_quantiles.py
- bash publication_figures_20260923_fig1c_quantile_dots_v1/code/render.sh
- /mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20260923_fig1c_quantile_dots_v1/validate.py
- pdfinfo, pdffonts, pdfimages (inside validator), visual PNG inspection and
  git diff --check -- PUBLICATION_STATUS.md.

Initial sandbox container extraction failed; approved existing-SIF retry passed.
Active preparation script is prepare_quantiles.py; inherited older prepare.py and
make_dots.py are historical snapshots and were not run for this candidate.
Branch publication-audit-hpc; commit 11bb642ebe9b1d897c22149f474cad4e9004e0fc.
No canonical promotion, source/statistic changes, other figure work or HPC jobs.
Next action: user visual review.

## Suggested caption clarification

Within each regulatory class, strips show shuffled correlations, all observed
pairwise correlations, and observed best matches, from top to bottom. Pairwise
strips show 100 equally spaced empirical quantiles (0.5th–99.5th percentiles) from
n × 5,313 correlations; best-match dots show the n actual target-level maxima.
Small vertical offsets aid visibility only; Pearson-r coordinates are unchanged.

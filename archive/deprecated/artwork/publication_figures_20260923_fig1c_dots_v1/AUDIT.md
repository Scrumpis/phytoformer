# Figure 1c dot candidate and summary fallback

New candidates only. No canonical/previous candidate source, statistic, or artwork
was overwritten. Both preserve five category blocks on one shared Pearson-r axis,
with Shuffled, All comparisons, Best matches ordered top to bottom. Dot size is
0.45 mm for all plotted circles in the primary candidate; no medians clutter it.
A subtle zero line and an explicit top-to-bottom guide provide orientation.
Canonical colors and exact category labels are preserved; gridlines are off.

## Count encoding — essential caption information

Pairwise arrays contain up to 340,032 values in one subrow. Drawing one circle per
correlation is incompatible with this compact publication panel. The primary
candidate uses a fixed count unit, not downsampling or smoothing: one full opaque
pairwise dot represents 20,000 correlations. Within each bin, complete dots are
stacked, and the final dot's opacity is the remainder divided by 20,000. Thus all
positive-count bins are retained and summed dot mass reproduces the exact counts.
Very low-count tails have very low opacity and may not be visible in print.
The count unit is common to every shuffled/all-comparison subrow, with no per-row
centering or normalization. Best matches use one opaque dot per target. These
DIFFERENT dot units must be stated in the caption; do not treat relative dot
counts across pairwise and best-match subrows as equivalent sample sizes.

All 15 subrows use common bins of width 0.01, edges −0.30 to 0.45; the count table
retains even zero-count bins. Best matches are plotted at bin centers, except the
three transcription best matches, which retain exact Pearson-r x coordinates
and stack within their common bin. Binning alters only displayed positions, not
source values, selection or statistics. No individual target is dropped or added.
No sample, synthetic correlation, KDE, violin or smoothed shape is used in the
rendered panel. The bin table and per-dot mass/opacity/target IDs are retained.

## Fallback decision

Visual inspection found the fixed-count primary rendering too faint for smaller
pairwise samples (especially H2A.Z and transcription). Therefore the authorized
summary-only fallback was generated at ../publication_figures_20260923_fig1c_dots_summary_v1/.
It uses the exact same grouped rows and shared x-axis: circle = median, thick
segment = IQR, thin segment = 5th–95th percentiles. These are descriptive quantile
intervals, NOT confidence intervals. It contains no smoothing. For transcription
best matches the tiny descriptive intervals nearly coincide with the median dot;
the three raw observations are visible separately in the primary dot candidate.
Both are supplied for review; the fallback is clearer at publication dimensions.

## Sources and scientific identity

Canonical directory:
/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/source_data/

Panel c source files, copied byte-identically:
- fig1_pairwise_metrics.tsv
- fig1_shuffled_pairwise_metrics.tsv
- fig1_best_matches_by_plant_category.tsv

All original source files, source manifest, shuffled best-match table and panel-d
sources are also preserved. Exact original paths and SHA-256 hashes are in
input_hashes.json; hashes of all prior candidate files are in preserved_hashes.json.
All established overall/category statistics, effect sizes, bootstrap draws and
QC tables remain byte-identical. New distribution_statistics.tsv adds the 15
requested descriptive rows: n, mean, median, population SD (ddof=0), IQR, Q05,
Q95, plus Q25 and Q75. SUMMARY_STATISTICS.md displays the complete table.
No new P value, null generation, correlation calculation or best-match selection.

Category memberships and counts are unchanged: active histone 56, H2A.Z 11,
accessibility 64, repressive histone 41, transcription 3; the canonical lone
Total H3 exclusion remains panel-c-only. Overall summaries still retain 176 tracks.

## Validation

Both candidates passed prior/canonical hashes, byte-identical source/statistic
copies and a/b/d SVG checks. Full-figure PNG pixel differences are confined to c,
including unchanged original a/b/d geometry and panel key. Page dimensions remain
183 × 158 mm (standalone c: 89 × 86 mm), with embedded Arial and vector-only PDFs.
Both retain the same displayed Pearson-r limits:
[-0.31132372061993535, 0.4464371406719249].

Every new summary was independently recomputed from the canonical values. Each
bin count was checked with independent searchsorted/bincount arithmetic. All 549
dots account exactly for bin mass; the 175 best-match dots have unique target IDs
and one target each. Three transcription x-values match the raw values exactly.
All dots lie within the shared display limits, and all subrows are disjoint.
The initial render clipped two endpoint-bin-center dots because centers can lie
outside raw extrema. The scale was corrected to use the ALREADY EXISTING expanded
display limits with zero additional expansion; the final render retains every dot
and has no removal warnings. No final axis-range change was made.

Commands executed successfully:
- /mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20260923_fig1c_dots_v1/code/prepare.py
- /mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20260923_fig1c_dots_v1/code/make_dots.py
- bash publication_figures_20260923_fig1c_dots_v1/code/render.sh
- bash publication_figures_20260923_fig1c_dots_summary_v1/code/render.sh
- /mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20260923_fig1c_dots_v1/validate.py
- /mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20260923_fig1c_dots_v1/validate.py publication_figures_20260923_fig1c_dots_summary_v1
- pdfinfo, pdffonts, pdfimages (inside validator); visual PNG review; git diff --check -- PUBLICATION_STATUS.md.

Initial sandbox container extraction failed; approved existing-SIF retries passed.
Branch publication-audit-hpc; commit 11bb642ebe9b1d897c22149f474cad4e9004e0fc.
Next action: user review of encoding and candidate choice. Neither is promoted.

## Suggested caption for primary candidate

Within each category, subrows show shuffled pairwise correlations, observed
pairwise correlations, and observed best matches, from top to bottom. All use
0.01-wide Pearson-r bins. A full pairwise dot represents 20,000 correlations;
partially transparent dots encode the fractional remainder. Each best-match dot
represents one target; the three transcription dots retain their exact values.
The two pairwise samples contain n × 5,313 correlations each; best matches contain
n targets. Dot units differ between pairwise and best-match subrows.

# Frozen channel-11 signal and interval-geometry audit

**Conclusion: useful continuous localization is present, especially within promoters;
the interval summary understates it. The top-1% failure is nevertheless real for the
fixed input-controlled peak labels and reflects poor enrichment specificity, rather
than an overlap-matcher error.** These findings qualify the rationale of the preceding
DROP assessment. They neither validate precise annotation nor establish overall
superiority over promoter information. No KEEP/DROP label is assigned automatically.

## 1. Exact unchanged calling procedure

The population remains 84,160 original 128-bp bins (10,772,480 bp) within the same
95 target windows. Of 10,895,360 requested bp, 122,880 lack eligible predictions.
There are 844 fixed experimental cores, covering 532,061 bp (4.939% prevalence).

For budget b, the threshold is `numpy.quantile(all_eligible_prediction_scores,
1-b, method="linear")`: **one pooled global threshold across the 95 windows**,
not separate thresholds per window or chromosome. Equal-width bins make the score
quantile a base-budget quantile. Include **every bin with score >= threshold**;
no arbitrary tie-breaking occurs. Merge only directly adjacent selected bins in
the same original window. A low-scoring or missing bin, window boundary, or scaffold
boundary breaks a run. No smoothing, gap filling, extension, minimum width or trimming.
For NumPy's linear convention, sorted zero-indexed scores are interpolated at
`h=(84,160-1)*(1-b)` between `floor(h)` and `ceil(h)` before applying inclusive `>=`.

| Nominal budget | Global cutoff | Bins strictly above | Bins tied at cutoff | Selected bins | Actual eligible BP selected | Intervals |
|---|---:|---:|---:|---:|---:|---:|
| 1% | 404.0 | 839 | 5 | 844 | 1.00285% | 61 |
| 5% | 104.5 | 4,186 | 34 | 4,220 | 5.01426% | 1,151 |
| 10% | 78.5 | 6,933 | 1,498 | 8,431 | 10.01782% | 1,854 |

These remain the original frozen thresholds and calls. The separate historical
scaffold-wide cutoff 78.0 and 15.295% tied coverage are not used here.

## 2. What happens in the strongest 1%?

All **61 intervals / 108,032 bp** overlap zero reference-core bases and zero original
input-controlled peaks in **either** replicate. Thus intersection-core erosion,
reciprocal matching, or one-to-one assignment cannot explain this zero.

| Scaffold | Top-1% bins | Intervals |
|---|---:|---:|
| scaffold_13 | 179 | 10 |
| scaffold_14 | 299 | 21 |
| scaffold_3 | 33 | 4 |
| scaffold_5 | 241 | 16 |
| scaffold_7 | 22 | 3 |
| scaffold_8 | 14 | 3 |
| scaffold_9 | 56 | 4 |

`TOP1_INTERVALS.tsv` inventories every coordinate/window and signal distribution.
The two small, unannotated scaffolds 13/14 account for **56.6% of selected bases**
and 31/61 intervals. All 61 were retained in evaluation. Top-1% prediction scores
range **404–836**, with median **584** and mean **586.3**. In contrast, the maximum
prediction score on any reference-positive base is **304**. This is a genuine
global-ranking failure for the reference labels, without segmentation involvement.

**Zero peak overlap does not mean zero experimental signal.** Of the 844 top-1%
bins, 843 have positive experimental normalized coverage. Their mean observed
signal is **58.58** (median 43.12), compared with 9.89 outside the top 1%.
The predicted signal therefore often follows experimentally measured coverage,
even in these apparent failures. The model was trained on coverage-derived source
targets; the evaluation cores require input-controlled enrichment and replicate agreement.

A bounded read-only check of the existing MAPQ30 IP/input BAMs explains why this
distinction matters. Library-normalized overlapping-read rates give:

| Fixed population | IP1 / input | IP2 / input |
|---|---:|---:|
| Top-1% prediction union | 0.688 | 0.701 |
| Experimental reference-core union | 5.081 | 4.287 |
| Entire existing callable evaluation mask | 0.946 | 0.964 |

The top-1% signal is **not enriched over input in this descriptive comparison**,
whereas reference cores are. This supports a background/coverage-specificity mismatch,
not the interpretation that the caller accidentally erased strong peak evidence.
These ratios are regional read-overlap RPM ratios, not MACS fold enrichments or
new statistical peak calls. Original read-length, aligner, deduplication and repeat-
mapping differences remain; genuine biological absence is not established.

Sequence diagnostics also argue against a simple invalid-sequence explanation:
top-1% bins average **41.9% GC and 1.38% non-ACGT**, versus 33.0% GC and 8.46%
non-ACGT elsewhere. Some host windows contain substantial assembly gaps; this is
descriptive association, not a test that sequence composition causes the high scores.
No repeat/mappability annotation was invented or used to exclude these predictions.

**Implementation/coordinate checks:** all cached scores equal the actual channel-11
BigWig records at their exact coordinates; all 84,160 bins are 128 bp and aligned
to chromosome-origin multiples of 128. Prediction/observed dictionaries agree;
every eligible experimental bin is finite. BED/core coordinates remain zero-based
half-open; original MACS narrowPeak coordinates require no GFF conversion. GFF
1-based-to-BED conversion pertains only to the unchanged TSS baseline. Eleven
reference cores remain clipped at evaluation boundaries, as before. No masks,
orientations, cropping or coordinates were changed. Only **14,592/108,032 bp
(13.5%)** of the top-1% set intersects the previously corrected terminal contribution;
that known correction cannot explain most of this pattern. No offset/shift search
or replacement inference was performed. No coordinate or matching implementation
issue was found; scoring/background specificity and reference-definition differences
remain the supported explanation.

## 3. Continuous localization, independent of segmentation

Each original bin has one fixed predicted score. We count its exact reference-positive
and reference-negative bases; partial core edges are not rounded into a new binary
bin definition. Base-weighted AUROC pools score ties with half credit. **AUPRC is
reported as noninterpolated average precision (AP)**, pooling all tied scores before
computing precision/recall. AP must be compared with positive-base prevalence.

| Unchanged population | Positive-base prevalence | Model AUROC (95% interval) | Model AP (95% interval) | AP / prevalence |
|---|---:|---:|---:|---:|
| All eligible sequence | 0.0494 | 0.841 (0.779–0.884) | 0.170 (0.095–0.275) | 3.45× |
| Within fixed ±500-bp-radius promoters | 0.2144 | 0.804 (0.789–0.818) | 0.458 (0.413–0.496) | 2.13× |
| Within existing 349-bp-radius promoter baseline | 0.2113 | 0.774 (0.758–0.788) | 0.407 (0.365–0.447) | 1.93× |

Intervals use **1,000 paired scaffold-cluster bootstrap replicates**, seed 20261031,
resampling the **10 represented evaluation scaffolds** and retaining all their
windows/bins together. All replicates were valid. This accounts for within-scaffold
spatial dependence; 84,160 bins are not treated as independent observations. With
only ten clusters, intervals are descriptive/conditional on this repeatedly examined
dataset, not biological-replicate uncertainty or prospective validation.

Predicted mean score inside versus outside cores is **77.48 versus 41.34 (1.87×)**;
medians are 72.5 versus 26. Within fixed promoters, the means are **83.09 versus
45.65 (1.82×)**. The continuous model thus discriminates marked from unmarked
promoter-associated sequence, independently of interval splitting.

Actual normalized experimental signal provides a complementary, differently defined
comparison. Across all bins, prediction/observation Pearson r is **0.456**, but
Spearman rho is only **0.062**; within fixed promoters these are **0.534 / 0.532**.
These are descriptive bin-mean correlations, not IID-bin significance tests. Coverage
correlation does not imply input-controlled specificity; the top-1% example illustrates
why these endpoints must remain separate.

The unchanged BP overlap endpoints reproduce exactly:

| Budget | Predicted BP | Core-overlap BP | BP precision | BP recall | Uniform-base overlap enrichment |
|---|---:|---:|---:|---:|---:|
| 1% | 108,032 | 0 | 0.00% | 0.00% | 0.00× |
| 5% | 540,160 | 110,574 | 20.47% | 20.78% | 4.14× |
| 10% | 1,079,168 | 231,733 | 21.47% | 43.55% | 4.35× |

These are union-base endpoints and do not depend on one-to-one interval assignment.
They prevent attributing all weak annotation behavior to the matcher.

## 4. How interval geometry affects the metrics

| Budget | Predictions | Median width (IQR), bp | One-to-one TP | Predictions hitting any core | Distinct cores recovered with unrestricted overlap | Reference recovery |
|---|---:|---|---:|---:|---:|---:|
| 1% | 61 | 1,408 (640–2,688) | 0 | 0 | 0 | 0.0% |
| 5% | 1,151 | 128 (128–384) | 479 | 606 | 482 | 57.1% |
| 10% | 1,854 | 256 (128–512) | 631 | 877 | 639 | 75.7% |

Reference median width is **603 bp** (IQR 458–761). The many-to-one/unrestricted
definition counts each recovered core once even if multiple predictions hit it,
and allows one prediction to recover multiple cores. It is not the old TP count.

At 10%, **236 cores** overlap two or more predictions (maximum three), whereas
only **13 predictions** span multiple cores (maximum two). Fragmentation therefore
matters more than merging. If every prediction touching a core is counted separately,
overlap precision is **877/1,854 = 47.3%**, compared with one-to-one precision
**631/1,854 = 34.0%**. At 5%, the analogous values are 52.6% versus 41.6%.
This describes a meaningful geometry penalty on interval precision.

However, unrestricted reference recovery rises only from **631 to 639 cores**
at 10% (74.8% to 75.7%). **205 cores remain unrecovered** even with unrestricted
matching. The earlier broad-recovery conclusion was not primarily a one-to-one
recall artifact. Also, 977/1,854 predictions have no core overlap and account for
**734,464 bp, 68.1% of selected coverage**; matching cannot rescue these bases.

Reciprocal overlap additionally penalizes narrow but correctly positioned calls:
at 10%, **222 positive overlap edges** are predictions entirely inside a core but
cover less than half that core; at 5%, there are **259** such edges. Such calls
can localize signal while failing the stipulated boundary agreement rule. These are
edge counts, not additional independent true positives. All widths, overlap degrees,
coordinates, overlap fractions and boundary failures are retained in the output tables.

## 5. What remains beyond the fixed promoter baseline?

The existing interval baseline is unchanged: symmetric radii 33/171/349 bp at
the matched budgets, and a separate fixed 500-bp-radius union. Within those regions,
binary promoter membership is constant: AUROC 0.5 and AP equal to prevalence.
The model's conditional AUROC/AP above show additional experimentally associated
information beyond that membership indicator.

For a stronger descriptive annotation comparison, rank the same bins by negative
distance from bin midpoint to the same gene TSSs, with no learning or new promoter
definition. Globally, this ranking has **AUROC 0.874 / AP 0.190**, versus model
**0.841 / 0.170**. Paired model-minus-distance intervals include zero for both
metrics (AUROC −0.107 to 0.018; AP −0.083 to 0.076). **Overall superiority is not
established.** The existing fixed-promoter binary predictor has AUROC 0.748 / AP
0.151; model AP improvement over that binary comparator is uncertain (paired
difference 0.020, interval −0.043 to 0.116).

Inside the fixed 500-bp-radius promoters, distance-only ranking gives **AUROC
0.475 / AP 0.197**. Model-minus-distance AP is **0.260**, with paired interval
**0.230–0.284**; the AUROC difference is 0.330 (0.310–0.345). The corresponding
349-bp conditional comparison supports the same interpretation. A symmetric
distance score is not an optimized gene-feature model, and this is not a claim
of superiority over every possible annotation predictor. It is evidence that the
model adds useful local prioritization within a fixed promoter-associated population,
while globally high-scoring background regions limit genome-wide peak ranking.

## 6. Diagnostic figure and recommendation

`figures/signal_geometry_diagnostics.{svg,pdf,png}` shows actual unsmoothed model
and experimental signals, all three original cutoffs, reference cores and calls.
Six representatives follow the rule fixed in `POLICY.json`: median-score top-1%
failure; earliest top-1% failure on another scaffold; median-IoU reciprocal success;
median-degree fragmented core; median-width call spanning multiple cores; median-width
missed core. Ties use genomic coordinates. Views are fixed 8 kb and clipped at
existing callable-component boundaries. Categories deliberately include successes
and failures; they are outcome-stratified illustrations, not randomly sampled or
independent validation. Both linear signal scales are explicit and separate.
All 366 displayed signal bins were checked against the saved actual values; the
SVG/PDF are vector and PDF Arial fonts are embedded. The first layout is preserved.

**Recommendation:** interpret channel 11 as providing **useful continuous promoter-
region prioritization with unreliable global upper-tail enrichment specificity**.
The fixed percentile caller and one-to-one metric make that local signal look worse,
especially through fragmentation and narrow-call penalties. They do **not** account
for the top-1% specificity failure or all missed/reference-negative bases.

The earlier inference that little useful information exists beyond promoter proximity
was too broad; the conditional signal audit supplies evidence to qualify it. Conversely,
relabeling the existing interval results as accurate source-only genome-wide peak
annotation would be unsupported. A retained panel would need to make the narrower
continuous-prioritization claim, with the global and upper-tail limitations visible.
That is an editorial claim choice, not an automatic reinstatement or automatic DROP.
This diagnostic audit is complete; no further tuning, new inference or rescue experiment
is proposed, and no manuscript or accepted artwork has been modified.

## Verification and limits

Five targeted ranking tests pass, including a realistic empty-weight score-group
defect test. The initial diagnostic AP implementation returned NaN for leading zero-
weight groups in conditional masks/resamples; the defect was detected, reproduced
by a failing test, and fixed by defining zero precision for zero cumulative mass.
Initial outputs/logs are preserved as `run.initial_zero_weight_AP/` and must not be
used. This mathematical repair changed no biological procedure, labels or thresholds.
Independent sklearn reproduces all six continuous ranking comparisons, including
partial bins and ties. All three fixed-threshold BP counts and the original package
seal agree. The complete relevant suite has **31 passing tests**. BAI library totals
independently match samtools idxstats for both IPs and input. No new model inference,
training, regression, calibration, reference peaks or masks were created.

Remaining limits include the small number of scaffold clusters, previously examined
population, source/target tissue mismatch, shared input and differing historical
alignment/processing, incomplete annotation/peak references, and no independent
public assembly digest or mappability validation. Regional read ratios support a
coverage-versus-enrichment explanation; they do not establish a causal mechanism
or definitive biological false-positive status for every top-1% locus.

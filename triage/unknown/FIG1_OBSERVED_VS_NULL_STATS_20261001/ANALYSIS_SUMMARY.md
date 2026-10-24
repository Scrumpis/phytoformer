# Figure 1 observed-versus-null descriptive analysis — 2026-10-01

## Scope and result

Full canonical correlation tables were analyzed; no quantile-dot data entered any statistical calculation. No correlations, categories, source files, figures, manuscript, or previously validated statistic were changed. The current figure candidate remains `publication_figures_20261001_fig1c_larger_wider_v1/`.

The proposed “higher mean/median and greater variance” description is supported descriptively overall and in all five classes. The distributions are BOTH shifted and broader. Increased variance is not by itself better prediction, and it is not mainly confined to the extreme positive tail. No new all-pairs significance test was performed.

## Exact source files and definitions

Canonical directory: `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/source_data/`

- `fig1_pairwise_metrics.tsv`: all 935,088 observed Pearson correlations.
- `fig1_shuffled_pairwise_metrics.tsv`: all 935,088 genomic-window-shuffled correlations.
- `fig1_best_matches_by_plant_category.tsv`: category assignment and observed maximum for each of 176 targets.
- `fig1_shuffled_best_matches.tsv`: corresponding maximum from all 5,313 shuffled outputs per target.
- `fig1_pearson_matrix.npy`: independent stored matrix representation checked against the observed table.
- `figure1_source_manifest.json`: dataset identity and source chain. Null matrix independently checked against `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_audit/fig1a_zero_spike/empirical_null_pearson_matrix.npy`.

Both pairwise tables contain a complete unique 176 × 5,313 grid, with identical target/output indices and no nonfinite values or dropped pairs. Best matches are independently recomputed by maximum over the output axis and checked for exact equality with the canonical tables. Targets are paired by index and identifier, not assumed row order.

Categories are filtered by the canonical best-match table's plant target indices, retaining all 5,313 outputs for every selected target. Active-associated histone marks is displayed as Active histone; H3K27me3 is displayed as Repressive histone. The established Total H3 target SRR9119433_avg2 is included in overall a/b calculations but excluded from the five displayed c categories: 175 targets and 929,775 pairs per distribution in c versus 176 targets and 935,088 pairs overall. This is not a new filter.

All means/quantiles use the raw Pearson-r scale, not Fisher z. SD and variance use ddof=0, matching the previous descriptive summaries. Quantiles use linear interpolation; IQR = Q75 − Q25. Threshold proportions use strict `>` and denominator N. All requested TSVs retain full numerical precision; report tables use compact rounding. Pairwise N is not the number of independent biological replicates.

## Overall summary

| metric | observed | shuffled |
| --- | --- | --- |
| N | 935088 | 935088 |
| mean | 0.0298370197 | 0.001106677183 |
| median | 0.02485463732 | -4.16162478e-05 |
| sd | 0.05256909528 | 0.01332203148 |
| variance | 0.002763509779 | 0.0001774765227 |
| IQR | 0.06530188873 | 0.015255433 |
| q05 | -0.05284827687 | -0.01956067187 |
| q25 | -0.001607449736 | -0.006539488438 |
| q75 | 0.06369443899 | 0.008715944562 |
| q95 | 0.1187932206 | 0.02281873468 |
| proportion_gt_0 | 0.7287282053 | 0.4985145783 |
| proportion_gt_005 | 0.3314233527 | 0.00441669661 |
| proportion_gt_010 | 0.09373663227 | 9.410878976e-05 |
| proportion_gt_020 | 0.00271953014 | 0 |

Delta mean = 0.028730342517585; delta median = 0.0248962535656555; delta variance = 0.00258603325589709; variance ratio = 15.5711287096749; SD ratio = 3.94602695247699; IQR ratio = 4.28056606003809.

`OVERALL_OBSERVED_VS_NULL_STATS.tsv` contains both distributions and separation metrics in one machine-readable row, including threshold counts and denominators.

## Category-specific comparisons

| category | n_plant_datasets | observed_N | shuffled_N | observed_mean | shuffled_mean | delta_mean | delta_median | variance_ratio | IQR_ratio | best_match_median |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Active histone | 56 | 297528 | 297528 | 0.0119553942 | 0.005304362565 | 0.006651031635 | 0.001888725148 | 11.6164826 | 3.78900821 | 0.2261928802 |
| H2A.Z | 11 | 58443 | 58443 | 0.06261726943 | 0.008549775577 | 0.05406749386 | 0.05707792028 | 28.85831353 | 5.953003389 | 0.2098931439 |
| Accessibility | 64 | 340032 | 340032 | 0.04882992037 | -0.003525993068 | 0.05235591344 | 0.04813149549 | 17.45761806 | 5.874746863 | 0.1717202019 |
| Repressive histone | 41 | 217833 | 217833 | 0.01810918645 | 0.0009457661307 | 0.01716342032 | 0.0164359379 | 17.23891273 | 3.991346108 | 0.1635276004 |
| Transcription | 3 | 15939 | 15939 | 0.0155196204 | -0.008360474958 | 0.02388009536 | 0.022173825 | 25.16818371 | 3.818255592 | 0.1023498562 |

All five categories have observed mean > shuffled mean, observed median > shuffled median, and variance/SD/IQR ratios > 1. No category reverses this qualitative pattern. Full means, medians, variances, SDs, IQRs, ratios, quantiles, tail fractions, exact sample sizes and best-match medians are in `CATEGORY_OBSERVED_VS_NULL_STATS.tsv`; `CATEGORY_DISTRIBUTIONS_LONG.tsv` gives the underlying summaries in long format.

Active histone is the important nuance: its median shifts only 0.001889 and its mean shifts 0.006651, even though its best-match median is 0.226193. Thus strong selected matches do not imply a comparably large shift of the full pairwise background. H2A.Z and Accessibility show the largest mean shifts. Transcription supports the direction descriptively but represents only three plant datasets; its 15,939 pairwise values do not remedy that biological sample-size limitation.

## Shift, spread and positive-tail enrichment

- Center: observed mean 0.0298370197 versus 0.0011066772; median 0.0248546373 versus -0.0000416162. Both are higher.
- Broadening: SD ratio 3.9460; IQR ratio 4.2806. The 5th–95th range expands from [-0.019561, 0.022819] to [-0.052848, 0.118793]. The lower observed quantile is more negative, so a pure rightward shift cannot explain the data.
- Median-centered lower/upper 5% distances are 0.077703/0.093939 observed versus 0.019519/0.022860 shuffled: both sides broaden, with a somewhat longer upper side.
- Positive-tail enrichment: r > 0.1 occurs in 87,652/935,088 observed pairs (9.373663%) versus 88/935,088 shuffled (0.009411%); r > 0.2 occurs in 2,543 (0.271953%) versus zero. This does not imply a mathematically zero underlying null probability.
- Negative tail: r < −0.1 occurs in 8,362 observed pairs (0.894247%) versus zero shuffled pairs. Thus broadening is not exclusively positive.
- Defining the positive tail explicitly as r > 0.1, it contributes 35.77% of observed population variance around the observed mean, not a majority; the region −0.1 ≤ r ≤ 0.1 contributes 56.73%. This is an additive descriptive variance decomposition, not a causal attribution. It depends on the chosen threshold and distribution's own mean.
- After retaining each distribution's central 90% (841,578 values each), the observed variance remains 17.5026-fold greater. This sensitivity calculation is labeled separately and never replaces full-array statistics.
- Standardized skewness is 0.211192 observed and 0.602765 shuffled. Enrichment beyond a fixed positive-r threshold should therefore not be described as increased standardized skewness relative to the null.

Conclusion: use “higher center and broader distribution, with positive-tail enrichment.” Avoid “variance increased mainly because of a positive tail”; the robust spread and two-sided quantiles do not support that reduction. These facts alone establish neither conserved regulatory mechanism nor a causal regulatory-class effect.

## Verification of current Results claims

| claim | reported | recomputed | N | unit | status | explanation |
| --- | --- | --- | --- | --- | --- | --- |
| pairwise correlations | 935088 | 935088 | 935088 | count | PASS | Exact count |
| overall observed median | 0.025 | 0.02485463732 | 935088 | r | PASS | Agrees at 3 decimal places |
| observed comparisons > 0.1 | 9.37 | 9.373663227 | 935088 | percent | PASS | Agrees at 2 decimal places |
| shuffled comparisons > 0.1 | 0.009 | 0.009410878976 | 935088 | percent | PASS | Agrees at 3 decimal places |
| observed best-match median | 0.196 | 0.1961549043 | 176 | r | PASS | Agrees at 3 decimal places |
| shuffled best-match median | 0.053 | 0.05306457052 | 176 | r | PASS | Agrees at 3 decimal places |
| targets observed best > 0.1 | 89.2 | 89.20454545 | 176 | percent | PASS | 157/176; one maximum per target |
| observed maxima > matched shuffled maxima | 93.2 | 93.18181818 | 176 | percent | PASS | 164/176; paired by plant target index |
| Active histone best-match median | 0.226 | 0.2261928802 | 56 | r | PASS | Agrees at 3 decimal places |
| H2A.Z best-match median | 0.21 | 0.2098931439 | 11 | r | PASS | Agrees at 3 decimal places |
| Accessibility best-match median | 0.172 | 0.1717202019 | 64 | r | PASS | Agrees at 3 decimal places |
| Repressive histone best-match median | 0.164 | 0.1635276004 | 41 | r | PASS | Agrees at 3 decimal places |
| Transcription best-match median | 0.102 | 0.1023498562 | 3 | r | PASS | Agrees at 3 decimal places |
| category median omnibus permutation P | 5e-05 | 4.99995e-05 | 175 | P | PASS | 100000 target-label permutations, seed 20260904; 4 exceedances, plus-one correction; rounds to 5.0e-5. Preserved historical bootstrap RNG consumption. |

All 14 requested claims reproduce. Differences from printed manuscript values are rounding only. In particular, 0.009% shuffled >0.1 is the rounded value of 0.009410878976%; it is a percentage, not a proportion of 0.009. The category omnibus is 4.999950000499995e−5, rounded to 5.0 × 10−5.

The omnibus was independently reconstructed from the canonical 175 eligible maxima: T = sum n_g × (category median − global median)^2 = 0.16306288322852397. The historical code `audit/fig1c_stats/run_statistics.py` uses 100,000 target-label permutations, seed 20260904, after consuming five categories' 50,000 target-bootstrap draws. That RNG state was reproduced without regenerating unrelated analyses: four permutations met/exceeded T; plus-one correction gives (4+1)/(100000+1). This is the EXISTING category-best-match test, not a test of observed versus shuffled all-pairs means or variance. Its target-label exchangeability does not establish independence among studies; historical metadata could not recover defensible study clusters.

The historical script references an earlier Figure 1 package. To avoid version substitution, this analysis used v7 throughout and explicitly matched target IDs, category assignments and maxima to the historical target-level result before reproducing its omnibus. No historical correlation table was substituted.

## Existing uncertainty procedures (documented, not newly invented)

The September 14 analysis already performed 10,000 paired target-block bootstrap draws (seed 20260914): resample 176 plant targets with replacement, retaining each target's complete 5,313-output observed and shuffled blocks together. It used pooled first/second moments, preserving within- and between-target variation; its code includes direct pooled-array checks. Existing effect sizes agree with this analysis, and the archived replicate quantiles reproduce its stored CIs:

- Delta mean 95% percentile interval: [0.023558381336, 0.033860833471].
- Variance ratio 95% percentile interval: [13.626519265, 17.805708336].

These existing intervals are reused, not re-estimated; provenance is in `EXISTING_BLOCK_BOOTSTRAP.json`. They describe resampling targets conditional on the stored null, not uncertainty over genomic shuffles, human output collections, or independent studies. No new category CIs or all-pairs t/Mann–Whitney/F test were run.

The genomic null is one deterministic permutation of 46 whole target windows, seed 20260903, rejecting fixed points and preserving each window's 896-bin structure. It is not a repeated-shuffle ensemble. Code: `publication_audit/fig1a_zero_spike/run_audit.py`, lines 107–111.

Existing `audit/fig1c_stats/MANUSCRIPT_FIG1C_AMENDMENTS.md` also cautions that category differences in raw best matches did not establish an additional category contribution after adjustment for fine-tuned predictability and shuffled maxima (historical Freedman–Lane P = 0.563). That separate model was not rerun here; the new descriptive effect sizes do not supersede this caveat.

## Validation and commands

Executed from `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer` using the existing Enformer environment:

```
/mnt/home/john7932/anaconda3/envs/enformer/bin/python FIG1_OBSERVED_VS_NULL_STATS_20261001/analyze.py > FIG1_OBSERVED_VS_NULL_STATS_20261001/run.log 2>&1
/mnt/home/john7932/anaconda3/envs/enformer/bin/python FIG1_OBSERVED_VS_NULL_STATS_20261001/validate_independently.py
/mnt/home/john7932/anaconda3/envs/enformer/bin/python FIG1_OBSERVED_VS_NULL_STATS_20261001/write_reports.py
```

Main validation: complete finite unique grid, exact matrix/TSV identity, observed/shuffled maxima identity, category membership/counts, previous summary agreement, reproduced existing omnibus and retained bootstrap intervals. Independent validation uses Python math.fsum for mean/variance, explicit sorted-array quantile interpolation, exact threshold counts, and compares all 15 category summaries against the pre-existing figure-candidate summaries. See `VALIDATION.json`, `INDEPENDENT_VALIDATION.json`, `OMNIBUS_REPRODUCTION.json`, and `run.log`.

Canonical source and current figure-candidate SHA256 hashes were captured before and verified after analysis (`PRESERVED_INPUT_AND_FIGURE_HASHES.json`). No figure exports were regenerated. Repository branch/commit and software versions are recorded in `VALIDATION.json`. Only this new directory and the required `PUBLICATION_STATUS.md` progress entry were written. No manuscript edits, package installs, cluster jobs, or production-code changes.

## Recommended next action

Review the concise wording in `RESULTS_TEXT_OPTIONS.md`. Recommend the quantile-explicit c header or, if space is tight, the existing short header with the proposed caption sentence. Neither was changed. No new scientific blocker or canonical numerical discrepancy was found; remaining limitations are the single stored shuffle, dependent tracks/outputs, and small transcription sample.

from pathlib import Path
import pandas as pd,json
R=Path(__file__).resolve().parent;repo=R.parent
read=lambda p:pd.read_csv(p,sep='\t',float_precision='round_trip')
o=read(R/'OVERALL_OBSERVED_VS_NULL_STATS.tsv').iloc[0];c=read(R/'CATEGORY_OBSERVED_VS_NULL_STATS.tsv');d=read(R/'TAIL_DIAGNOSTICS.tsv').set_index('distribution');v=read(R/'VARIANCE_DECOMPOSITION.tsv');claims=read(R/'CLAIM_VERIFICATION.tsv');boot=json.loads((R/'EXISTING_BLOCK_BOOTSTRAP.json').read_text())
def md(frame):
 def fmt(x):return f'{x:.10g}' if isinstance(x,float) else str(x)
 return '| '+' | '.join(frame.columns)+' |\n| '+' | '.join(['---']*len(frame.columns))+' |\n'+'\n'.join('| '+' | '.join(fmt(x) for x in row)+' |' for row in frame.itertuples(index=False,name=None))+'\n'
options=f'''# Candidate Results wording — no manuscript edits

Values below are rounded for prose; full precision is retained in the TSVs. Variance is descriptive population variance (ddof=0).

## Option 1 — recommended concise mean/variance addition

The observed all-pair distribution had a higher mean Pearson’s r than the genomic-window-shuffled null ({o.observed_mean:.5f} versus {o.shuffled_mean:.5f}; Δmean = {o.delta_mean:.5f}) and {o.variance_ratio:.2f}-fold greater variance ({o.observed_variance:.7f} versus {o.shuffled_variance:.7f}).

## Option 2 — robust companion

Observed correlations were shifted and more dispersed than the shuffled null, with mean Pearson’s r of {o.observed_mean:.5f} versus {o.shuffled_mean:.5f}, {o.variance_ratio:.2f}-fold greater variance and a {o.IQR_ratio:.2f}-fold wider interquartile range.

## Option 3 — integrated with the existing positive-tail transition

Although correspondence was generally weak (median Pearson’s r = {o.observed_median:.3f}), observed correlations had a higher mean than the shuffled null ({o.observed_mean:.5f} versus {o.shuffled_mean:.5f}) and {o.variance_ratio:.2f}-fold greater variance. The observed distribution also contained an enriched positive tail, with {100*o.observed_proportion_gt_010:.2f}% of correlations exceeding 0.1 compared with {100*o.shuffled_proportion_gt_010:.4f}% after genomic-window shuffling.

## Figure 1c Results sentence

Observed pairwise correlations had higher means and medians and greater dispersion than the shuffled null in all five regulatory classes, although the magnitude of separation varied among classes (Fig. 1c).

Qualification if needed: the center shift was smallest for active histone marks; transcription comprises only three plant datasets. These are descriptive comparisons, not five new significance claims.

## Header recommendation (not applied)

Recommend `Top to bottom: Shuffled quantiles / All-comparison quantiles / Best matches` for technical precision if it remains legible at publication size. The current header correctly identifies the parent distributions, but a reader could mistake its dots for raw pairwise observations. If the expanded header is too long, retain the existing short header and use the caption below.

## Caption sentence

For each regulatory class, gray and blue strips show 100 equally spaced empirical quantiles (0.5th–99.5th percentiles) of the shuffled and observed all-pair correlations, respectively, whereas colored dots show the individual best-match correlation for each plant dataset.

No figure, header, caption or manuscript was modified.
'''
(R/'RESULTS_TEXT_OPTIONS.md').write_text(options)
metrics=['N','mean','median','sd','variance','IQR','q05','q25','q75','q95','proportion_gt_0','proportion_gt_005','proportion_gt_010','proportion_gt_020']
overall=pd.DataFrame([dict(metric=k,observed=o['observed_'+k],shuffled=o['shuffled_'+k]) for k in metrics])
compact=c[['category','n_plant_datasets','observed_N','shuffled_N','observed_mean','shuffled_mean','delta_mean','delta_median','variance_ratio','IQR_ratio','best_match_median']]
central_ratio=d.loc['Observed','central90_variance']/d.loc['Shuffled','central90_variance']
positive_share=float(v[(v.distribution=='Observed')&(v.region=='r > 0.1')].share_of_total_variance.iloc[0])
summary=f'''# Figure 1 observed-versus-null descriptive analysis — 2026-10-01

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
- `figure1_source_manifest.json`: dataset identity and source chain. Null matrix independently checked against `{repo}/publication_audit/fig1a_zero_spike/empirical_null_pearson_matrix.npy`.

Both pairwise tables contain a complete unique 176 × 5,313 grid, with identical target/output indices and no nonfinite values or dropped pairs. Best matches are independently recomputed by maximum over the output axis and checked for exact equality with the canonical tables. Targets are paired by index and identifier, not assumed row order.

Categories are filtered by the canonical best-match table's plant target indices, retaining all 5,313 outputs for every selected target. Active-associated histone marks is displayed as Active histone; H3K27me3 is displayed as Repressive histone. The established Total H3 target SRR9119433_avg2 is included in overall a/b calculations but excluded from the five displayed c categories: 175 targets and 929,775 pairs per distribution in c versus 176 targets and 935,088 pairs overall. This is not a new filter.

All means/quantiles use the raw Pearson-r scale, not Fisher z. SD and variance use ddof=0, matching the previous descriptive summaries. Quantiles use linear interpolation; IQR = Q75 − Q25. Threshold proportions use strict `>` and denominator N. All requested TSVs retain full numerical precision; report tables use compact rounding. Pairwise N is not the number of independent biological replicates.

## Overall summary

{md(overall)}
Delta mean = {o.delta_mean:.15g}; delta median = {o.delta_median:.15g}; delta variance = {o.delta_variance:.15g}; variance ratio = {o.variance_ratio:.15g}; SD ratio = {o.SD_ratio:.15g}; IQR ratio = {o.IQR_ratio:.15g}.

`OVERALL_OBSERVED_VS_NULL_STATS.tsv` contains both distributions and separation metrics in one machine-readable row, including threshold counts and denominators.

## Category-specific comparisons

{md(compact)}
All five categories have observed mean > shuffled mean, observed median > shuffled median, and variance/SD/IQR ratios > 1. No category reverses this qualitative pattern. Full means, medians, variances, SDs, IQRs, ratios, quantiles, tail fractions, exact sample sizes and best-match medians are in `CATEGORY_OBSERVED_VS_NULL_STATS.tsv`; `CATEGORY_DISTRIBUTIONS_LONG.tsv` gives the underlying summaries in long format.

Active histone is the important nuance: its median shifts only {c.iloc[0].delta_median:.6f} and its mean shifts {c.iloc[0].delta_mean:.6f}, even though its best-match median is {c.iloc[0].best_match_median:.6f}. Thus strong selected matches do not imply a comparably large shift of the full pairwise background. H2A.Z and Accessibility show the largest mean shifts. Transcription supports the direction descriptively but represents only three plant datasets; its 15,939 pairwise values do not remedy that biological sample-size limitation.

## Shift, spread and positive-tail enrichment

- Center: observed mean {o.observed_mean:.10f} versus {o.shuffled_mean:.10f}; median {o.observed_median:.10f} versus {o.shuffled_median:.10f}. Both are higher.
- Broadening: SD ratio {o.SD_ratio:.4f}; IQR ratio {o.IQR_ratio:.4f}. The 5th–95th range expands from [{o.shuffled_q05:.6f}, {o.shuffled_q95:.6f}] to [{o.observed_q05:.6f}, {o.observed_q95:.6f}]. The lower observed quantile is more negative, so a pure rightward shift cannot explain the data.
- Median-centered lower/upper 5% distances are {d.loc['Observed','median_minus_p05']:.6f}/{d.loc['Observed','p95_minus_median']:.6f} observed versus {d.loc['Shuffled','median_minus_p05']:.6f}/{d.loc['Shuffled','p95_minus_median']:.6f} shuffled: both sides broaden, with a somewhat longer upper side.
- Positive-tail enrichment: r > 0.1 occurs in 87,652/935,088 observed pairs ({100*o.observed_proportion_gt_010:.6f}%) versus 88/935,088 shuffled ({100*o.shuffled_proportion_gt_010:.6f}%); r > 0.2 occurs in 2,543 ({100*o.observed_proportion_gt_020:.6f}%) versus zero. This does not imply a mathematically zero underlying null probability.
- Negative tail: r < −0.1 occurs in 8,362 observed pairs ({100*d.loc['Observed','fraction_lt_minus_010']:.6f}%) versus zero shuffled pairs. Thus broadening is not exclusively positive.
- Defining the positive tail explicitly as r > 0.1, it contributes {100*positive_share:.2f}% of observed population variance around the observed mean, not a majority; the region −0.1 ≤ r ≤ 0.1 contributes 56.73%. This is an additive descriptive variance decomposition, not a causal attribution. It depends on the chosen threshold and distribution's own mean.
- After retaining each distribution's central 90% (841,578 values each), the observed variance remains {central_ratio:.4f}-fold greater. This sensitivity calculation is labeled separately and never replaces full-array statistics.
- Standardized skewness is {d.loc['Observed','skewness']:.6f} observed and {d.loc['Shuffled','skewness']:.6f} shuffled. Enrichment beyond a fixed positive-r threshold should therefore not be described as increased standardized skewness relative to the null.

Conclusion: use “higher center and broader distribution, with positive-tail enrichment.” Avoid “variance increased mainly because of a positive tail”; the robust spread and two-sided quantiles do not support that reduction. These facts alone establish neither conserved regulatory mechanism nor a causal regulatory-class effect.

## Verification of current Results claims

{md(claims)}
All 14 requested claims reproduce. Differences from printed manuscript values are rounding only. In particular, 0.009% shuffled >0.1 is the rounded value of 0.009410878976%; it is a percentage, not a proportion of 0.009. The category omnibus is 4.999950000499995e−5, rounded to 5.0 × 10−5.

The omnibus was independently reconstructed from the canonical 175 eligible maxima: T = sum n_g × (category median − global median)^2 = 0.16306288322852397. The historical code `audit/fig1c_stats/run_statistics.py` uses 100,000 target-label permutations, seed 20260904, after consuming five categories' 50,000 target-bootstrap draws. That RNG state was reproduced without regenerating unrelated analyses: four permutations met/exceeded T; plus-one correction gives (4+1)/(100000+1). This is the EXISTING category-best-match test, not a test of observed versus shuffled all-pairs means or variance. Its target-label exchangeability does not establish independence among studies; historical metadata could not recover defensible study clusters.

The historical script references an earlier Figure 1 package. To avoid version substitution, this analysis used v7 throughout and explicitly matched target IDs, category assignments and maxima to the historical target-level result before reproducing its omnibus. No historical correlation table was substituted.

## Existing uncertainty procedures (documented, not newly invented)

The September 14 analysis already performed 10,000 paired target-block bootstrap draws (seed 20260914): resample 176 plant targets with replacement, retaining each target's complete 5,313-output observed and shuffled blocks together. It used pooled first/second moments, preserving within- and between-target variation; its code includes direct pooled-array checks. Existing effect sizes agree with this analysis, and the archived replicate quantiles reproduce its stored CIs:

- Delta mean 95% percentile interval: [{boot['delta_mean_ci'][0]:.12f}, {boot['delta_mean_ci'][1]:.12f}].
- Variance ratio 95% percentile interval: [{boot['variance_ratio_ci'][0]:.9f}, {boot['variance_ratio_ci'][1]:.9f}].

These existing intervals are reused, not re-estimated; provenance is in `EXISTING_BLOCK_BOOTSTRAP.json`. They describe resampling targets conditional on the stored null, not uncertainty over genomic shuffles, human output collections, or independent studies. No new category CIs or all-pairs t/Mann–Whitney/F test were run.

The genomic null is one deterministic permutation of 46 whole target windows, seed 20260903, rejecting fixed points and preserving each window's 896-bin structure. It is not a repeated-shuffle ensemble. Code: `publication_audit/fig1a_zero_spike/run_audit.py`, lines 107–111.

Existing `audit/fig1c_stats/MANUSCRIPT_FIG1C_AMENDMENTS.md` also cautions that category differences in raw best matches did not establish an additional category contribution after adjustment for fine-tuned predictability and shuffled maxima (historical Freedman–Lane P = 0.563). That separate model was not rerun here; the new descriptive effect sizes do not supersede this caveat.

## Validation and commands

Executed from `{repo}` using the existing Enformer environment:

```
/mnt/home/john7932/anaconda3/envs/enformer/bin/python FIG1_OBSERVED_VS_NULL_STATS_20261001/analyze.py > FIG1_OBSERVED_VS_NULL_STATS_20261001/run.log 2>&1
/mnt/home/john7932/anaconda3/envs/enformer/bin/python FIG1_OBSERVED_VS_NULL_STATS_20261001/validate_independently.py
/mnt/home/john7932/anaconda3/envs/enformer/bin/python FIG1_OBSERVED_VS_NULL_STATS_20261001/write_reports.py
```

Main validation: complete finite unique grid, exact matrix/TSV identity, observed/shuffled maxima identity, category membership/counts, previous summary agreement, reproduced existing omnibus and retained bootstrap intervals. Independent validation uses Python math.fsum for mean/variance, explicit sorted-array quantile interpolation, exact threshold counts, and compares all 15 category summaries against the pre-existing figure-candidate summaries. See `VALIDATION.json`, `INDEPENDENT_VALIDATION.json`, `OMNIBUS_REPRODUCTION.json`, and `run.log`.

Canonical source and current figure-candidate SHA256 hashes were captured before and verified after analysis (`PRESERVED_INPUT_AND_FIGURE_HASHES.json`). No figure exports were regenerated. Repository branch/commit and software versions are recorded in `VALIDATION.json`. Only this new directory and the required `PUBLICATION_STATUS.md` progress entry were written. No manuscript edits, package installs, cluster jobs, or production-code changes.

## Recommended next action

Review the concise wording in `RESULTS_TEXT_OPTIONS.md`. Recommend the quantile-explicit c header or, if space is tight, the existing short header with the proposed caption sentence. Neither was changed. No new scientific blocker or canonical numerical discrepancy was found; remaining limitations are the single stored shuffle, dependent tracks/outputs, and small transcription sample.
'''
(R/'ANALYSIS_SUMMARY.md').write_text(summary)
print('Wrote ANALYSIS_SUMMARY.md and RESULTS_TEXT_OPTIONS.md')

# Figure 1a near-zero Pearson correlation spike audit

Audit date: 2026-09-03  
Frozen publication figure source: `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v2/source_data`  
Canonical target-manifest SHA-256: `90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d`

## VERDICT

### Near-zero spike

* Genuine continuous correlations near zero: **YES**
* Artificial exact-zero pile-up: **NO**
* Undefined correlations converted to zero: **NO**
* Strongly driven by zero/near-zero variance: **NO**
* Strongly driven by signal suppression: **NO evidence; direct pre-suppression comparison unavailable**

### Positive tail

* Positive tail exceeds negative tail: **YES**
* Positive tail persists after QC exclusions: **YES**
* Positive tail exceeds empirical shuffled null: **YES**

### Interpretation

* Supports “large null-like background + selective positive transfer”: **QUALIFIED YES**

The sharp peak is a continuous concentration of finite Pearson correlations, not an accumulation of error-coded zeros. The distribution is heterogeneous and strongly assay-composition-dependent. A large set of arbitrary pairings—especially those involving mammalian CAGE outputs—lies very close to zero, while aligned mammalian ChIP/DNase representations paired with plant ATAC and H2A.Z contribute disproportionately to the positive tail. Whole-window shuffling collapses the median to zero and nearly eliminates correlations above 0.1. This supports selective alignment-dependent transfer against a large weak/null-like background, but “unrelated” is a biological interpretation rather than a directly observed label, and the audit does not establish a formal latent mixture model.

## Exact Figure 1a reconstruction

Figure 1a is constructed by `revalidation/prepare_fig1_canonical_panels.py`, then plotted from `fig1_pairwise_metrics.tsv` by `plots/fig1a_overall_distribution_histogram.R` using 120 histogram bins. The R plot performs no filtering, clipping, imputation, or numerical rounding before binning.

Inputs and geometry:

* 5,313 Enformer human-head output tracks: 3,991 ChIP, 674 DNase, 638 CAGE, and 10 ATAC. All have metadata genome code 0; these are the mammalian-source representations used by the figure.
* 176 canonical *A. thaliana* targets: 64 ATAC, 109 ChIP, and 3 CAGE.
* 935,088 all-vs-all pairs.
* 46 leakage-safe held-out test windows, each contributing 896 128-bp target bins: 41,216 values per track and 5,275,648 bp in total.
* Pearson correlation is pooled across all 41,216 bins, not calculated per window and aggregated later.
* Zeros are retained.
* The preparation code requires every input and output value to be finite and raises on constant tracks. No `nan_to_num`, `fillna(0)`, undefined-to-zero mapping, integer conversion, or pre-plot correlation rounding occurs. The only clip is a defensive floating-point bound to [-1,1] after the dot-product calculation; no value approached that bound.

An independent float64 implementation centered each complete vector and evaluated the Pearson dot-product definition in blocks. It reproduced all 935,088 stored matrix values with maximum absolute difference `1.69 × 10⁻14`. The flattened matrix and Figure 1a TSV also agreed within `5 × 10⁻13`.

## Distribution summary

| Statistic | Value |
|---|---:|
| Minimum | -0.276880 |
| Maximum | 0.411993 |
| Mean | 0.029837 |
| Median | 0.024855 |
| Standard deviation | 0.052569 |
| Skewness | 0.211192 |
| 0.1% | -0.141626 |
| 1% | -0.096900 |
| 2.5% | -0.071935 |
| 5% | -0.052848 |
| 25% | -0.001607 |
| 50% | 0.024855 |
| 75% | 0.063694 |
| 95% | 0.118793 |
| 97.5% | 0.137372 |
| 99% | 0.161167 |
| 99.9% | 0.236431 |

| Central criterion | Count | Fraction |
|---|---:|---:|
| exactly r = 0 | 0 | 0.0000% |
| abs(r) < 0.001 | 24,958 | 2.6691% |
| abs(r) < 0.005 | 114,164 | 12.2089% |
| abs(r) < 0.01 | 189,169 | 20.2301% |
| abs(r) < 0.025 | 354,968 | 37.9609% |
| abs(r) < 0.05 | 573,616 | 61.3435% |
| abs(r) < 0.10 | 839,074 | 89.7321% |

All 189,169 correlations within |r|<0.01 are numerically distinct. They are stored as float64; the smallest spacing between sorted central values is `1.14 × 10⁻13`, and the TSV preserves approximately 16 significant decimal digits. Thus the visual spike is continuous density compressed into histogram bins, not quantization or zero filling.

## Invalid correlations, variance, and sparsity

The input tensors contain no NaN or infinite values. There are zero constant human predictions, zero constant plant targets, zero undefined pairwise correlations, and zero undefined values converted to zero. Under the prespecified near-zero definition `SD ≤ max(10⁻8, median side-specific SD × 10⁻6)`, neither side has a near-zero-variance track.

Human-track SD ranges from 0.00779 to 10.3153 (median 0.41496); plant-target SD ranges from 2.2243 to 131.099 (median 40.8598). Plant zero fractions can be high for individual sparse tracks (maximum 86.16%), but no plant target is effectively constant. Human predictions contain no exact zeros.

Median properties do not show a flat-vector explanation for the central component. For |r|<0.01 pairs, median human variance is 0.1815 and median plant variance is 1,348.6; median nonzero-bin counts are respectively 41,216 and 41,202 of 41,216. Excluding every pair involving a bottom-1%-SD track or a track with at least 99% zero bins retained 97.86% of pairs and left the median essentially unchanged (0.02499 versus 0.02485). The retained positive fractions were 9.50% above 0.1, 0.276% above 0.2, and 0.00721% above 0.3, versus 0.912% below -0.1.

The full grouped signal-statistics table is `fig1a_zero_spike/signal_properties_by_correlation_group.tsv`; it covers the requested |r|<0.01, 0.01≤r<0.10, 0.10≤r<0.20, 0.20≤r<0.30, and r≥0.30 groups.

## Upstream 0.003 suppression

The `<0.003` operation occurs upstream in Basenji `bam_cov.py`: basewise values below 0.003 are written as zero before replicate averaging and before the canonical 128-bp sum. It is not applied to correlations or Figure 1 plotting. The retained averaged BigWigs already contain the suppressed values, so an exact pre/post comparison cannot be reconstructed without rerunning coverage generation from BAMs; such regeneration was outside this audit.

Several observations argue against suppression being the source of the sharp mathematical spike:

* no pairwise correlation is exactly zero;
* no input track is constant or near-constant;
* only 0.00245% of canonical pooled plant bins are positive and below 0.003 after pooling;
* removing low-variance and extremely sparse tracks barely changes the distribution;
* the empirical aligned-versus-shuffled difference is much larger than effects expected from a tiny numerical floor.

Accordingly, there is no evidence that suppression creates the spike, particularly no exact-zero artifact. Its precise contribution to the width of the continuous central component remains **unquantified**, so this audit does not claim exact invariance to suppression or recommend changing it.

## Plant-assay decomposition

| Plant category | Pairs | Median r | Mean r | r>0 | r>0.1 | r>0.2 | r>0.3 | r<0 | abs(r)<0.01 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ATAC | 340,032 | 0.04479 | 0.04883 | 87.78% | 13.77% | 0.614% | 0.0162% | 12.22% | 17.67% |
| CAGE | 15,939 | 0.01377 | 0.01552 | 77.01% | 0.0188% | 0 | 0 | 22.99% | 29.52% |
| ChIP active | 297,528 | 0.00699 | 0.01196 | 58.13% | 5.120% | 0.0665% | 0.00370% | 41.87% | 22.54% |
| ChIP repressive | 217,833 | 0.01622 | 0.01811 | 66.83% | 4.453% | 0.0193% | 0 | 33.17% | 21.98% |
| ChIP H2A.Z | 58,443 | 0.06600 | 0.06262 | 87.57% | 27.18% | 0.366% | 0 | 12.43% | 13.63% |
| ChIP other | 5,313 | -0.02019 | -0.02113 | 18.26% | 0.132% | 0 | 0 | 81.74% | 27.82% |

By absolute count, active ChIP contributes 35.45% of |r|<0.01 pairs, ATAC 31.77%, and repressive ChIP 25.31%, largely reflecting their sizes. Plant ATAC contributes 53.42% of all r>0.1 and 82.15% of all r>0.2 pairs; H2A.Z contributes another 18.12% and 8.42%, respectively. Thus plant accessibility-related targets dominate the strongest positive component.

## Mammalian-source decomposition

| Source assay | Tracks | Pairs | Median r | Mean r | r>0 | r>0.1 | r>0.2 | r>0.3 | r<0 | abs(r)<0.01 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ATAC | 10 | 1,760 | 0.01231 | 0.01892 | 70.68% | 4.489% | 0.398% | 0 | 29.32% | 27.73% |
| CAGE | 638 | 112,288 | 0.00270 | 0.00335 | 67.36% | 0.0258% | 0 | 0 | 32.64% | 76.31% |
| ChIP | 3,991 | 702,416 | 0.03127 | 0.03162 | 72.19% | 10.47% | 0.334% | 0.00940% | 27.81% | 12.63% |
| DNase | 674 | 118,624 | 0.04449 | 0.04453 | 82.18% | 11.80% | 0.161% | 0 | 17.82% | 12.01% |

Mammalian CAGE represents 12.01% of all pairs but 45.30% of the |r|<0.01 component. Mammalian ChIP supplies 83.91% of r>0.1 and 92.21% of r>0.2 pairs; DNase supplies 15.97% and 7.51%. Therefore the spike and tail are not homogeneous properties of every source output class.

## Sign asymmetry

| Threshold | Positive | Negative | Positive:negative count ratio |
|---|---:|---:|---:|
| r compared with 0 | 72.87% | 27.13% | 2.69 |
| ±0.05 | 33.14% | 5.51% | 6.01 |
| ±0.10 | 9.374% | 0.894% | 10.48 |
| ±0.20 | 0.2720% | 0.00471% | 57.80 |
| ±0.30 | 0.00706% | 0 | — |

The matched 99.9th-percentile magnitudes are +0.23643 and -0.14163; corresponding positive:negative magnitude ratios are 3.11 at the 90th, 2.25 at the 95th, 1.91 at the 97.5th, 1.66 at the 99th, and 1.67 at the 99.9th percentile. The asymmetry persists after the QC exclusions described above.

## Empirical genomic-alignment null

A deterministic seed-20260903 derangement permuted the 46 complete plant target windows relative to prediction windows while retaining all values and all 896-bin within-window patterns. This destroys locus correspondence without changing track marginals.

| Quantity | Real | Shuffled null |
|---|---:|---:|
| Median | 0.024855 | -0.000042 |
| SD | 0.052569 | 0.013322 |
| 95th percentile | 0.118793 | 0.022819 |
| 99th percentile | 0.161167 | 0.039030 |
| 99.9th percentile | 0.236431 | 0.068497 |
| Fraction r>0.1 | 9.3737% | 0.00941% |
| Fraction r>0.2 | 0.2720% | 0 |
| Fraction r>0.3 | 0.00706% | 0 |

The real distribution's positive tail is therefore alignment-dependent and far stronger than this marginal-preserving whole-window null. The null is narrower than the real central distribution, showing that the real data contain heterogeneous aligned relationships—not merely sampling noise around zero.

## Descriptive mixture assessment

The evidence is compatible with a large weak/null-like component plus a selective positive component: 61.3% of all pairs lie within |r|<0.05, yet 9.37% exceed 0.1 and the upper tail survives QC while disappearing under shuffling. Assay decompositions show sharply different central/tail propensities. A formal Gaussian mixture was deliberately not fitted because the bounded, assay-stratified, correlated all-pairs observations violate the simplest mixture assumptions and an arbitrary component count would overstate the result. The defensible statement is descriptive heterogeneity, not proof of two discrete biological populations.

## Connection to Figure 1b

The all-pairs median is 0.024855; selecting each plant target's best mammalian match raises the median to 0.196155, a difference of 0.171300 and a 7.89-fold ratio. Best-match values range from 0.02684 to 0.41199, with 10th/25th/75th/90th percentiles 0.09699/0.15188/0.22448/0.26802.

Of 176 plant targets:

* 157 (89.20%) have at least one mammalian track above 0.1;
* 85 (48.30%) exceed 0.2;
* 7 (3.98%) exceed 0.3;
* 1 (0.57%) exceeds 0.4.

This rejects the reading that every mammalian representation transfers uniformly. Most arbitrary pairings are weak, but many plant targets have a substantially better-matching subset of mammalian representations.

## Direct answer

**Yes, with qualification:** the sharp Figure 1a peak can defensibly be described as a large population of weak or null-like mammalian–plant pairings, with a right-hand tail representing selective transferable representations. The defensible evidence is that the central values are continuous and valid, are not zero-filled or constant-vector artifacts, persist after low-variance/sparsity QC, differ strongly by assay class, and coexist with a positive tail that is much larger than the negative tail and essentially disappears when genomic window alignment is destroyed. The audit cannot prove that every near-zero pair is biologically unrelated, and it cannot exactly remove the historical basewise 0.003 floor without regenerating upstream coverage, so those limitations should accompany any strong mechanistic wording.

## Audit artifacts and commands

Machine-readable results and audit-only plots are under `publication_audit/fig1a_zero_spike/`. The principal files are:

* `run_audit.py`
* `INPUT_PROVENANCE.json`
* `summary_statistics.json`
* `central_spike_counts.json`
* `invalid_variance_audit.json`
* `track_signal_statistics.tsv`
* `signal_properties_by_correlation_group.tsv`
* `assay_decomposition.tsv`
* `component_contributions.tsv`
* `sign_asymmetry.tsv`
* `empirical_null_summary.json` and `empirical_null_pearson_matrix.npy`
* `best_match_summary.json` and `best_matches_audit.tsv`
* `suppression_audit.json`
* `fig1a_zero_spike_diagnostics.png` and `.pdf`

Executed successfully:

```text
env MPLCONFIGDIR=/tmp/phytoformer_mplconfig /mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_audit/fig1a_zero_spike/run_audit.py
```

No publication figure, canonical TFR, prediction, or source table was modified or regenerated.

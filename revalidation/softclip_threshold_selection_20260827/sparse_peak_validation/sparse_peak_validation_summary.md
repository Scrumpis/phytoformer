# Sparse-peak validation of Phytoformer soft-clipping thresholds

Date: 2026-08-27  
Scope: prospective threshold selection from the canonical Arabidopsis **training split only** (473 windows, 896 128-bp bins/window, 176 tracks). No prediction, model metric, validation target, or test target is accepted by the analysis script. No canonical artifact was modified.

## Decision

**CAGE THRESHOLD REQUIRES REVISION**

Provisional training-signal-only recommendation:

| Assay | Previous raw estimate | Previous rounded value | Revised raw evidence | Revised multiple of 32 | Fraction all training bins affected | Fraction nonzero bins affected | Fraction signal mass above threshold | Interpretation |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| ATAC | 271.3345 | 256 | 271.3345 | **256** | 1.666% pooled (median track 0.889%) | 1.681% pooled | 30.35% pooled | Retain. It moves far less broad signal into the nonlinear region than 64 and is stable relative to 224/288. |
| ChIP | 1.71857 | 32 | Multiple robust estimators have assay median values that all round to 32 | **32** | 0.0258% pooled (median track 0.0198%) | 0.0260% pooled | 7.51% pooled (median track 3.51%) | Retain provisionally as rare-tail compression. One common value remains defensible, but a small number of extreme tracks carry substantial mass and should remain documented. |
| CAGE | 22.7116 | 32 | Peak-max log outer fence 58.1846; median track p99.9(nonzero) 66.0848 | **64** | 0.0160% pooled (median track 0.0168%) | 0.1072% pooled (median track 0.1087%) | 3.99% pooled (median track 4.03%) | Revise upward. The 32 tail is coherent, recurrent, promoter-proximal biological signal and 32 compresses too much of it. |

These are recommendations for review, not frozen preprocessing values. No targets were regenerated and no model was trained.

## Exact reproduction of the previous derivation

The previous algorithm was reproduced exactly before this follow-up proceeded:

> For every track, restrict to positive post-scale/post-128-bp-pooling training values, calculate `Q3 + 3*IQR` on `log1p(signal)`, transform with `expm1`, take the median track estimate within each assay, and round half-up to the nearest positive multiple of 32.

The reproduced raw/rounded results were ATAC 271.3345002717392 → 256, ChIP 1.7185668809994474 → 32, and CAGE 22.711603180710515 → 32. The exact comparison is enforced by the executable script and logged before further analysis. Per-track inputs are preserved in the parent `per_track_thresholds.tsv` and expanded in `per_track_sparse_thresholds.tsv`.

An important correction to the motivating hypothesis is that the original estimator already excluded exact zeros. CAGE=32 was therefore not directly produced by zeros entering its quartiles. The failure is subtler: a log-IQR fence on individual positive bins treats the sharp, high-amplitude component as a marginal tail without asking whether those bins form reproducible TSS peaks.

## Signal morphology

The three CAGE tracks are highly sparse: 84.37–85.62% of training bins are exactly zero, only 14.38–15.63% are nonzero, and 9.37–10.22% of all bins lie in the explicitly defined near-zero interval `0 < x <= 1`. Median nonzero signal is approximately 0.64, but p99(nonzero) is 29.34–31.57 and p99.9(nonzero) is 63.96–66.12. High-signal runs (`x > track p99(nonzero)`) have median width one 128-bp bin and p95 width two bins, while some coherent runs extend to 28 bins.

ChIP and ATAC are nearly dense in this pooled numerical representation (median nonzero fractions 99.97% and 99.99%, respectively). Their per-track p99-defined high runs also have median width one bin, so width alone is not an assay classifier; amplitude, sparsity, local support, recurrence, and annotation context are needed together. Full per-track morphology and top-tail signal concentration are included in the assay diagnostic TSVs.

## Why CAGE 32 is too low

Across all three CAGE tracks, soft clip 32 would affect 1,715 of 1,271,424 bins (0.1349% of all bins), but these are 0.9009% of nonzero bins and contain 16.274% of total signal mass. Per-track medians are 0.1442% of all bins, 0.9237% of nonzero bins, and 16.619% of signal mass. Thus the small all-bin fraction is misleading for this sparse assay.

The affected values have strong biological structure:

- 99.18% of bins above 32 are within 1 kb of an annotated gene TSS, compared with approximately 62.57% of deterministically sampled nonzero controls at or below 32.
- 98.50% have a positive immediate neighbor.
- 100% are positive at the same aligned training bin in another CAGE track, and approximately 90.60% exceed 32 in another CAGE track.
- The three tracks give very similar marginal estimates and nonzero quantiles, arguing against one aberrant experiment driving the result.

Annotation is used only as supporting evidence; no signal was discarded for lacking annotation. These results reject the interpretation that the tail above 32 is primarily a collection of isolated numerical anomalies. It is predominantly reproducible, localized TSS-associated signal.

## CAGE candidate comparison

| Soft threshold | All bins affected | Nonzero bins affected | Signal mass above threshold | Positive peaks affected | Median affected-bin retained fraction | Assessment |
|---:|---:|---:|---:|---:|---:|---|
| 32 | 0.1349% | 0.9009% | 16.274% | median track 1.573% | 0.837 | Compresses a substantial, structured portion of strong TSS signal. |
| 64 | 0.0160% | 0.1072% | 3.992% | median track 0.096% | 0.710 | Matches independent peak-max/p99.9 evidence and confines nonlinearity to the most extreme peak component. |
| 96 | 0.0084% | 0.0562% | 2.592% | median track 0.006% | 0.796 | More conservative; above the observed peak-aware transition. |
| 128 | 0.0031% | 0.0210% | 1.082% | median track 0.003% | 0.954 | Nearly no compression for the observed range. |
| 192, 256, 384 | 0% | 0% | 0% | 0% | 1.000 | Equivalent to no clipping in these training regions; maximum observed CAGE signal is 172.3002. |

The existing positive-bin fence gives 22.71, while the track-first peak-max fence gives 58.18 and the median track p99.9(nonzero) gives 66.08. Both latter, morphology-aware summaries independently round to **64**. Excluding low signal more aggressively illustrates estimator sensitivity: restricting to `x > 1` gives 386.85 and restricting to the upper 10% of positive values gives 188.93. Those rules are not adopted because their cutoff definitions are arbitrary, but their large shift proves that CAGE marginal-tail location is highly dependent on which biological component is modeled.

Historical hard clip 384 is exactly equivalent to no clipping for the observed training data because every value is below 384. This is statistically possible and biologically defensible if the objective is to retain all observed CAGE dynamic range. However, 64 is the simpler compromise supported by two training-signal summaries: it preserves all values through the p99.9 neighborhood, retains monotonic rank above the threshold, and limits high-tail leverage without flattening peaks. The audit does not establish that values above 64 are technical artifacts; in fact they remain strongly TSS-associated and recurrent.

The exact transformation table for values 8 through 1024 is in `cage_softclip_value_lookup.tsv`. For illustration, soft 32 maps 64/128/256/384 to 36.745/40.849/46.000/49.788, while soft 64 maps them to 64.000/71.062/76.892/80.916. This shows why 32 removes substantially more biologically meaningful amplitude separation.

## ChIP assessment

ChIP=32 affects 11,918 of 46,195,072 pooled bins (0.0258%; 0.0260% of nonzero bins). The median track affects 0.0198% of bins and 3.51% of its signal mass. All robust concepts evaluated—positive-bin fence, all-bin fence, signal-above-1 fence, upper-positive-tail fence, p99.9, and positive-peak-max fence—have an assay median that rounds to 32. This convergence does not occur for CAGE.

At 32, median affected fractions are small across every represented mark. Median all-bin fractions range from 0.0092% for H2A.Z to 0.0483% for H3K4me1. Median signal mass above 32 ranges from 1.27% for H3K27ac to 20.92% for H3K4me1; H3K36me3 is 10.11%. Therefore one numerical threshold remains defensible as a rare-bin rule, but the mass consequences are heterogeneous.

A small set of tracks deserves explicit provenance rather than a new threshold: the two most extreme H3K36me3 tracks place 44.0–51.2% of their signal mass above 32 despite affecting less than 0.10% of bins. Their maxima are around 6,000. This could reflect genuine concentrated signal, track-scale artifacts, or both; the present training tensor and annotation do not resolve technical origin. Because the alternative robust assay medians still round to 32 and there is no clean mark-level threshold regime, the evidence does not meet the burden for splitting ChIP by histone mark.

## ATAC sanity check

The earlier held-out clipping audit reported a median 7.67% of ATAC test bins above hard 64. The independent training-only calculation gives median 8.16% per track and 11.95% when every ATAC observation is pooled; the difference is expected because the split and aggregation units differ. At 256, the training fractions fall to median 0.889% per track and 1.666% pooled. Neighboring 224/288 values affect 2.019%/1.402% pooled, with no pathological discontinuity. ATAC=256 remains supported.

## Should every assay use the same estimator?

No. The same mathematical soft-clipping transform should be used after a threshold is selected, but the threshold estimator need not ignore known signal morphology. A positive-bin marginal outer fence behaves stably for dense ATAC and ChIP but is biased downward for sparse CAGE because it treats a coherent sharp-peak component as outlying individual bins.

A simple prospective specification is:

1. For broad/dense assays (ATAC and ChIP), retain the track-first positive-log outer-fence rule and assay median.
2. For sparse CAGE, identify contiguous positive runs within training windows, calculate the same log outer fence on per-peak maxima for each track, take the assay median, and round to the nearest multiple of 32.
3. Apply the common Basenji-style transform `f(x)=x` for `x<=T`; otherwise `f(x)=T-1+sqrt(x-T+1)`.

This is deterministic, training-only, rank-preserving, and explainable in Methods. It does not use test performance or predictions.

## Limitations

- The GFF analysis uses annotated gene TSSs, not a separately validated expressed-gene catalog or independent CAGE peak calls. Annotation overlap supports biological coherence but is not required for retaining signal.
- The three CAGE tracks are highly concordant at extreme bins, but their provenance may not represent fully independent biological replicates. Recurrence is evidence of structure, not proof against a shared technical artifact.
- ChIP technical anomaly diagnosis would require source-level QC (library depth, duplicate profiles, replicate concordance, and source-pipeline metadata). This analysis establishes threshold behavior, not the origin of every extreme value.
- No model prediction was inspected. Consequently, these recommendations are independent of model performance and make no claim about retrained accuracy.

## Reproduction

From the repository root:

```bash
bash revalidation/run_sparse_peak_validation.sh
```

The run takes approximately five minutes in the current environment and reads the existing audit-only training tensor. Commands, definitions, input hashes, split identity, and the fixed random seed are recorded in `sparse_peak_validation.log` and `sparse_peak_validation_provenance.json`.

# Phytoformer signal-clipping audit

Audit date: 2026-08-27  
Repository branch/commit: `publication-audit-hpc` / `14fda5419a33b608ee5b47c35f8cd53e0be32700`  
Assessment: **RED — full preprocessing/retraining should be considered before defending the Pearson-based headline results as threshold-insensitive.**

## Executive answer

The original preprocessing is reproducible, but the clipping thresholds are scientifically consequential rather than harmless implementation details. Existing Phytoformer predictions evaluated against targets reconstructed from the raw averaged BigWigs show that canonical clipping materially raises Pearson correlations, changes assay rankings, and changes human-to-plant best matches. The same is not true of Spearman: rank correlations are nearly invariant between canonical and unclipped targets.

Thus the current results can be defended as performance on a consistently defined, clipped prediction task, but **cannot be defended as insensitive to the exact clipping choices**, especially for Pearson magnitude, ATAC-versus-other-assay comparisons, or the identity/magnitude of human-to-plant best matches.

This finding does not establish that the thresholds are biologically wrong, nor that unclipped targets are preferable. It establishes sensitivity. Because the trained model learned the clipped task, evaluation against unclipped targets is deliberately a fixed-prediction stress test, not an estimate of how a model retrained on unclipped targets would perform.

## What the canonical pipeline does

For each averaged BigWig and target window, `basenji_data_read.py`:

1. reads base-resolution coverage as float32;
2. replaces NaNs, and values in supplied gap/blacklist intervals, with/capped to a window-specific median baseline;
3. multiplies by the manifest scale;
4. pools consecutive 128-bp bins;
5. applies a symmetric hard clip with `np.clip(x, -T, T)`;
6. casts to float16 and applies the reader's separate default 99.99999th-percentile safety clip over the complete per-track target array.

Canonical settings are:

| Assay | Scale | Pooling | Hard threshold |
|---|---:|---|---:|
| ATAC | 1 | 128-bp sum | 64 |
| CAGE | 1 | 128-bp sum | 384 |
| ChIP | 2 before pooling | 128-bp mean | 32 |

The assay-class clip is therefore **after scaling and after pooling**. It is not applied to base-resolution coverage. No `clip_soft` column exists in the canonical runtime manifest, and no log, `sum_sqrt`, `mean_sqrt`, or `peak` transform is selected. The available but unused Basenji soft clip is

`f_T(x) = x` for `x <= T`, and `f_T(x) = T - 1 + sqrt(x - T + 1)` for `x > T`.

The runtime manifest and the manifest copied into the corrected canonical dataset are hash-identical (`c7c8e41c54beb6626272133f44244f0bea21aed0ecebbea2985516d638d82543`). The similarly named repository manifest is not byte-identical because its descriptions differ; it was not treated as canonical.

## Data and validation scope

The sensitivity analysis uses all 46 corrected held-out test windows, 896 bins/window, and all 176 tracks: 41,216 values per track. This is the exact support used by the audited fine-tune and Figure 1 correlations, not a whole-genome sample. Ceiling occupancy was additionally read from all 565 canonical train/validation/test HDF5 windows.

Exact BigWig binning reconstructed canonical HDF5 values within one float16 unit in the last place for 175/176 tracks. The sole larger discrepancy is one maximum bin in track 16 (28.140625 reconstructed versus 28.0 canonical), explained by the global 99.99999th-percentile safety clip calculated over all 565 windows. The canonical target tensors stored independently with the fine-tuned predictions and Figure 1 predictions are exactly equal to the HDF5 test rows.

Tested alternatives preserve scaling, pooling, resolution, geometry, track order, and float16 behavior: no assay-class clipping; half and double each canonical threshold; the explicit Basenji soft clip at each current threshold; and fixed hard thresholds 32, 64, 128, 256, and 384. These are sensitivity conditions, not claims of biological correctness.

## Principal findings

### Clipping severity and assay confounding

Across tracks, the median fraction of held-out bins above the threshold is 0.0728%, but this global median conceals strong assay confounding:

| Assay | Tracks | Median affected | Range affected |
|---|---:|---:|---:|
| ATAC | 64 | 7.672% | 0.267%–57.813% |
| ChIP | 109 | 0.0582% | 0%–0.223% |
| CAGE | 3 | 0% | 0% |

Seventy-two tracks exceed 0.1% affected, 55 exceed 1%, 41 exceed 5%, and 22 exceed 10%. The most saturated ATAC track has 57.8% of bins above 64. Several ATAC tracks lose 30%–57% of their total pre-clipping signal amount, and thousands of distinct high values per track collapse to one ceiling.

### Fine-tuned Arabidopsis model

The audit exactly confirms the canonical published-artifact values: mean Pearson 0.682242, median Pearson 0.706336, mean Spearman 0.683959, and median Spearman 0.699936.

With the same stored predictions:

| Target condition | Mean Pearson | Median Pearson | Mean Spearman | Median Spearman |
|---|---:|---:|---:|---:|
| Canonical | 0.6822 | 0.7063 | 0.6840 | 0.6999 |
| No assay-class clip | 0.3282 | 0.3033 | 0.6852 | 0.7006 |
| Double threshold | 0.6200 | 0.6508 | 0.6851 | 0.7006 |
| Soft clip at current threshold | 0.6533 | 0.6616 | 0.6852 | 0.7006 |
| Half threshold | 0.6895 | 0.6987 | 0.6684 | 0.6836 |

For canonical minus no-clipping Pearson, mean delta is +0.3540, median +0.3616, 5th/95th percentiles +0.0246/+0.6201, and maximum +0.6800. Clipping increases Pearson by more than 0.01/0.02/0.05/0.10 for 168/167/164/158 of 176 tracks; no track decreases by more than 0.01. Spearman correlation between fraction clipped and Pearson inflation is 0.781.

Even the less extreme double-threshold comparison changes mean Pearson by 0.0623; 101 tracks change by more than 0.05. This is not solely a no-clipping outlier comparison.

Median assay ordering changes from ATAC (0.734) > ChIP (0.676) > CAGE (0.561) under canonical processing to CAGE (0.561) > ChIP (0.360) > ATAC (0.199) without the assay-class clip. A half-threshold condition also reverses ATAC and ChIP. Pearson-based assay rankings are therefore confounded by target clipping. Rank-based performance is much more robust.

### Human to Arabidopsis / Figure 1

Canonical all-pairs Pearson mean/median are 0.03881/0.02085 and canonical best-match Pearson mean/median are 0.18534/0.17910. Without assay-class clipping these become -0.00388/-0.00432 and 0.05819/0.04121. Double thresholds give best-match mean/median 0.14447/0.14356; soft clipping gives 0.16100/0.15606.

Best human Pearson-match identity changes for 151/176 plant tracks without clipping, 75/176 with double thresholds, 77/176 with half thresholds, and 33/176 with soft clipping. Canonical best-match assay means are ATAC 0.2571, ChIP 0.1455, and CAGE 0.1029; without clipping they are ATAC 0.0571, ChIP 0.0576, and CAGE 0.1029. The apparent relative transferability of assay categories therefore changes materially.

Human-to-plant Spearman summaries remain essentially stable. This supports a narrower conclusion that broad rank concordance is robust, while Pearson magnitude and best-Pearson identities are not.

### Arabidopsis to A. lyrata

The canonical Figure 3 evaluator reads the two A. lyrata averaged BigWigs directly with 128-bp mean binning. Although their manifest contains `clip=32, scale=2`, the evaluator does not apply those columns. The reported best-per-target mean/median Pearson of 0.499986 is therefore already an evaluation against unscaled, unclipped A. lyrata observations and cannot have been inflated by evaluation-target clipping.

However, its 176 predictions came from the Arabidopsis model trained on clipped targets. Sensitivity of the learned representation to training-target clipping cannot be determined without retraining and remains unverified. No retraining was performed here.

## Scientific assessment and recommendation

**RED** is warranted under the requested rubric because Pearson changes are large, clipping severity is assay-confounded, assay ordering changes, Figure 1 best-match identities change, and high canonical performance is systematically associated with target clipping. The defensible statement is that Phytoformer performed well on its consistently clipped task and that Spearman/rank conclusions are robust. It is not defensible to claim that exact thresholds do not materially affect all reported conclusions.

Smallest next action: decide whether the manuscript can narrow claims to the explicitly clipped task and emphasize rank-based robustness. If absolute Pearson values, assay comparisons, and best-match identities remain central, run a predeclared retraining sensitivity experiment with at least canonical, soft-at-current, and one less-aggressive condition. Use identical corrected splits, model initialization policy, budget, checkpoint selection, and evaluation; do not select the preferred preprocessing by test performance.

## Files

- `clipping_provenance.tsv`: per-track canonical source and transformation provenance.
- `clipping_severity.tsv`: held-out pre-clipping distributions and saturation, plus all-window ceiling occupancy.
- `target_sensitivity.tsv`: profile similarity, dynamic-range, top-bin, and plateau diagnostics.
- `performance_sensitivity.tsv`: per-track fine-tuned and human best-match metrics under every condition.
- `headline_result_comparison.tsv`: compact canonical/alternative result summaries.
- `pearson_inflation_summary.tsv`: requested delta distribution and counts.
- `assay_class_sensitivity.tsv`: assay-confounding summary.
- `*.pdf` and `*.svg`: audit-only diagnostic plots.
- `preclip_targets_test.float32.npy`: reproducible audit-only pre-clipping tensor.
- `input_hashes.tsv`: sizes and hashes for principal finite inputs; large source BigWigs are path/size recorded and explicitly marked not hashed.
- `audit.log`: commands, implementation determination, validation, and observations.
- `run_clipping_audit.py`: reproducible analysis.

`INCOMPLETE_DO_NOT_USE_preclip_targets_all.float32.npy` is a preserved, interrupted exploratory artifact from an abandoned all-split extraction and is excluded from every result.

## Limitations

- Pre-clipping quantiles are exact for the 46 held-out windows, not the complete genome or all training windows. All-window canonical ceiling occupancy is included separately.
- Fixed-prediction sensitivity does not predict performance after retraining on alternative targets.
- The analysis cannot determine a biologically optimal threshold.
- A. lyrata training-target sensitivity requires retraining and was not tested.
- Large source BigWigs were not fully hashed because there are 176 files of hundreds of MB each; exact paths, sizes, and all smaller canonical artifact hashes are retained.

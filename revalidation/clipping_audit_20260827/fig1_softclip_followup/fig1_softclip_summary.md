# Figure 1 soft-clipping sensitivity follow-up

Date: 2026-08-27  
Mode: existing-prediction, evaluation-target sensitivity only; no inference or retraining  
Decision: **STORY MODIFIED BUT PRESERVED**

## Direct answers

1. **Same-threshold soft clipping:** mean best-match Pearson is **0.1610008671** and median is **0.1560550788**. Canonical hard clipping gives 0.1853353640 and 0.1790948884.
2. **Rank-1 identity:** **143/176 (81.25%)** plant tracks retain the identical best human track; 33 change.
3. **Top-3 stability:** **106/176 (60.23%)** retain exactly the same top-three candidates regardless of order. Among the 33 tracks whose rank 1 changes, **12** retain the same top-three set; all 33 retain at least one canonical top-three candidate. Across all tracks, 176/176 retain at least one canonical top-three candidate.
4. **Biological-category ordering:** yes. By mean best-match Pearson, both canonical hard and same-threshold soft clipping order the categories as **Accessibility > Active histone > Repressive histone > Transcription**.
5. **Canonical margin:** yes, identity changes are concentrated among close calls. Of the 33 changes, 27 (81.8%) have canonical best-minus-second-best margin at most 0.005. Median margin is 0.00179 for changed identities versus 0.00488 for stable identities. Change frequency is 38.6% in the smallest-margin quartile versus 6.8% in the largest-margin quartile.
6. **Transfer conclusion:** within the existing descriptive Figure 1 framework, yes. Same-threshold soft targets retain positive all-pairs and best-match distributions, a best-match median of 0.1561, a maximum of 0.5610, all canonical top-three neighborhoods, and the same biological-category ordering. This does not add a null/max-statistic control or establish statistical significance.
7. **Overall judgment:** **STORY MODIFIED BUT PRESERVED.** The qualitative cross-species signal and category hierarchy survive, but the headline Pearson magnitude is lower and 18.75% of exact rank-1 labels change. A soft-clipped revision would require new quantitative values and provenance-bound displayed examples; it would not require redesigning the conceptual Figure 1 story from scratch.

## Canonical reconstruction

The canonical inputs are the complete `46 × 896 × 5,313` human prediction tensor and `46 × 896 × 176` plant target tensor from the validated Figure 1 regeneration. The 46 corrected held-out intervals each provide 896 nonoverlapping 128-bp target bins after a 40,960-bp crop from the 196,608-bp sequence input. Each prediction and target channel is flattened to 41,216 observations.

The canonical evaluator requires finite values, converts each channel to float64, mean-centers it, divides by its Euclidean norm, and multiplies normalized prediction and target matrices in blocks. Constant channels are undefined; none occur here. There is no pairwise missing-value deletion, imputation, calibration, or filtering. Best match is `np.nanargmax` within each plant column, with the first index winning an exact tie.

The independently recomputed canonical matrix agrees with the stored float64 matrix to maximum absolute difference `1.7e-14`; all 176 argmax identities agree exactly. Exact canonical results are:

- all-pairs Pearson mean 0.0388135853, median 0.0208457511, SD 0.0723659, 5th/25th/75th/95th percentiles -0.049106/-0.003982/0.070574/0.181057, and maximum 0.618922;
- best-match mean 0.1853353640, median 0.1790948884, minimum 0.021200, and maximum 0.618922.

The complete canonical best identity for every track is retained in `fig1_softclip_per_track.tsv`.

## Transformation and conditions

Only plant evaluation targets change. Raw signal, scaling, 128-bp pooling, windows, crop, float16 behavior, human predictions, Pearson evaluator, and aggregation remain fixed.

For post-pooling value `x` and threshold `T`, the existing Basenji soft clip is:

`f_T(x) = x` for `x <= T`

`f_T(x) = T - 1 + sqrt(x - T + 1)` for `x > T`.

As in the parent audit, soft-clipped values undergo float16 range/serialization behavior and the per-track 99.99999th-percentile safety clip. Thresholds are track-specific canonical values: ATAC 64, ChIP 32 after scale ×2 and mean pooling, and CAGE 384.

| Condition | All-pairs mean | All-pairs median | Best mean | Best median | Best min | Best max |
|---|---:|---:|---:|---:|---:|---:|
| Canonical hard | 0.038814 | 0.020846 | 0.185335 | 0.179095 | 0.021200 | 0.618922 |
| Soft, same threshold | 0.032720 | 0.015318 | 0.161001 | 0.156055 | 0.018131 | 0.561003 |
| Soft, half threshold | 0.042923 | 0.021695 | 0.185438 | 0.182408 | 0.025988 | 0.500311 |
| Soft, double threshold | 0.022074 | 0.009046 | 0.132832 | 0.119258 | 0.013392 | 0.448145 |
| No clipping | -0.003884 | -0.004315 | 0.058191 | 0.041209 | 0.012507 | 0.238723 |

Population standard deviations and all requested quantiles are in `fig1_softclip_conditions.tsv`. These alternatives are sensitivity conditions, not claims that one threshold is biologically correct. The non-monotonic half/same/double result also shows that a threshold should not be selected post hoc from these test metrics.

## Identity stability

| Condition | Same rank 1 | Same top-3 set | At least one canonical top-3 retained |
|---|---:|---:|---:|
| Soft, same threshold | 143/176 (81.25%) | 106/176 (60.23%) | 176/176 (100%) |
| Soft, half threshold | 127/176 (72.16%) | 97/176 (55.11%) | 169/176 (96.02%) |
| Soft, double threshold | 82/176 (46.59%) | 41/176 (23.30%) | 149/176 (84.66%) |
| No clipping | 25/176 (14.20%) | 16/176 (9.09%) | 57/176 (32.39%) |

For primary same-threshold soft clipping, rank-1 retention is ATAC 59/64 (92.19%), ChIP 81/109 (74.31%), and CAGE 3/3. Active-histone identity is the least stable major category at 44/67 (65.67%); repressive histone retains 37/42 (88.10%). Per-mark results are reported where at least two tracks were identifiable; H3K4me3 is least stable at 15/27, whereas H3K27ac retains 5/5. These subclass counts describe metadata labels, not independent biological replicates.

Identity changes largely reflect near-ties, not wholesale candidate replacement. All primary-condition changed tracks retain at least one canonical top-three candidate. Canonical margin and every alternative top-three list are provided per track.

## Biological-category stability

| Category | Canonical mean (median) | Same-soft mean (median) | Canonical rank | Same-soft rank |
|---|---:|---:|---:|---:|
| Accessibility | 0.257098 (0.232258) | 0.239195 (0.218878) | 1 | 1 |
| Active histone | 0.163722 (0.165221) | 0.122467 (0.113955) | 2 | 2 |
| Repressive histone | 0.116348 (0.116715) | 0.107469 (0.097478) | 3 | 3 |
| Transcription | 0.102911 (0.102350) | 0.102910 (0.102349) | 4 | 4 |

The primary category ordering is preserved. Half-threshold soft clipping also preserves it. Double-threshold soft clipping moves the three transcription tracks to second place, while no clipping changes the ordering substantially. With only three CAGE tracks, their category rank should not be overinterpreted.

## Hard versus same-threshold soft clipping

For `R_best_soft - R_best_hard`, mean is -0.02433, median -0.01588, 5th/95th percentiles -0.08155/-0.00014, minimum -0.16331, and maximum +0.02828. Only three tracks increase; most decrease modestly.

Fraction canonically clipped versus delta R has Spearman -0.277. Fraction clipped versus identity-change status has point-biserial correlation -0.140: heavily clipped ATAC tracks are not the main source of rank-1 instability. The margin analysis is more explanatory than clipping fraction for identity changes.

## Representative audit-only examples

Five deterministic examples and plots are recorded in `fig1_softclip_representative_examples.tsv` and `representative_*.{svg,pdf}`:

- `SRR13866939_avg3` / `ENCFF614KES`: the strongest canonical match remains rank 1. Global R changes 0.6189 → 0.5610; a selected 16.384-kb segment retains hard/soft Pearson 0.8440/0.8410 and raw-target Spearman 0.8481. Peak locations remain aligned while dynamic range changes.
- `SRR5829240_avg2`: a high ATAC match changes identity with a tiny canonical margin of 0.00111. Global best R changes 0.3004 → 0.2782, while the displayed canonical-human segment has hard/soft Pearson 0.8632/0.8639. This is a near-tied identity change, not loss of visible alignment.
- `SRR13195594_avg2`: 57.81% of bins are canonically affected. In the selected segment 124/128 bins form the hard-ceiling plateau; soft clipping restores height variation and improves the global best R from 0.2449 to 0.2732. This demonstrates plateau creation by hard clipping.
- `SRR26589629_avg2`: only 0.0922% of bins are affected, yet global best R changes 0.2457 → 0.1366. A representative region with no clipped bins is visually/numerically unchanged (hard/soft Pearson both about 0.545), showing that rare extremes elsewhere can drive the global Pearson change.
- `SRR28617214_avg2`: global best R changes 0.1236 → 0.0802 and identity changes, but a representative segment retains raw-target Spearman 0.7094 and Pearson about 0.496 under raw, hard, and soft targets. The change is chiefly dynamic-range/outlier weighting rather than peak-location loss.

These plots are diagnostics only and do not replace any manuscript panel.

## Interpretation and next action

Soft clipping at the existing thresholds preserves the core descriptive observation that human Enformer channels contain signal aligned with Arabidopsis regulatory tracks. It also preserves the current four-category hierarchy and most exact rank-1 identities, with complete retention of at least one canonical top-three candidate.

The story is nevertheless modified: the headline best-match median decreases by 0.02304 (12.9% relative), active-histone correlations decrease appreciably, and 33 exact best labels change. Any revised Figure 1 must use values and selected examples generated from the final preprocessing choice, rather than carrying forward canonical labels.

These fixed-prediction results justify proceeding to a clean, predeclared preprocessing revision and retraining if soft clipping is chosen on scientific grounds. They do not predict the outcome of that retraining and must not be used to choose half-threshold soft clipping merely because its test metric is highest.

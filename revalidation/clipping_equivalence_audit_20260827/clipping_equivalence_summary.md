| Assay | Historical/reference regime | Statistical outlier threshold | Recommended training clip | Confidence | Reason |
| ----- | --------------------------- | ----------------------------: | ------------------------: | ---------- | ------ |
| ATAC | historical hard 64; current sum×1 | ≈256 (raw 271.3) | **256 as a controlled-training candidate, not frozen** | Moderate | 256 affects 1.666% of bins and compresses 19.16% of mass, but the affected signal is coherent and recurrent rather than selectively artifact-like. |
| ChIP | historical mean×2 hard32 = corrected hard2048; Enformer-style sum×1 reference 64 | ≈608 (raw 615.3) | **128 as the primary compromise; bracket with 64 and 608** | Moderate for the experiment; insufficient to freeze | 608 is a defensible tail boundary but expands variance/loss leverage; 128 preserves zero-shot magnitude much better while relaxing 64. |
| CAGE | historical hard384, effectively unclipped | generic 32 is biased; peak/TSS-aware evidence ≈64 | **64 prospective soft candidate; 384/unclipped remains a defensible high-clip reference** | Moderate | High values are sparse but coherent, recurrent, and TSS-associated. A marginal all-bin estimator is not suitable. |

# Outlier threshold is not a training clip

An outlier threshold asks where the marginal tail becomes statistically extreme. A training clip additionally controls task dynamic range, Poisson gradients, and cross-track weighting. ChIP demonstrates why these must be reported separately: 608 marks only 0.1905% of bins, but soft 608 produces 6.85 times the variance of soft 64 and preserves substantially more target mass. Biological coherence argues against calling the tail technical artifact; it does not prove that retaining its full leverage is helpful for multi-task optimization.

## ChIP: 64 versus 608

- **How many bins differ?** Soft 64 changes 5,397,829 of 46,195,072 training bins (11.685%); soft 608 changes 87,984 (0.1905%). There are 5,309,845 bins above 64 but not above 608. Every value above 64 has a different transformed amplitude between the two conditions.
- **How much target mass differs?** Soft 64 retains 1.0571×10^9 signal units; soft 608 retains 1.4964×10^9. The 608 condition preserves an additional 4.3936×10^8 units, 26.91% of raw ChIP mass and 41.56% of the post-64 mass. Soft 64 compresses 35.26% of raw mass versus 8.35% at 608.
- **Are >64 values biologically coherent?** Yes by available internal diagnostics. At 64, 99.9995% have a positive neighboring bin and 96.50% recur above threshold in another same-mark track. At 608, corresponding values are 99.9989% and 87.90%; isolated single-bin spikes are 0.00114%. H3K4me3 and H3K27me3 contribute most of the >608 bins. No independently mapped peak files were available, so coherence is supportive rather than proof of biological validity.
- **Does 608 materially alter target variance?** Yes. Variance rises from 504.17 at 64 to 3453.36 at 608 (6.85-fold). Mean rises from 22.88 to 32.39 (41.6%). Thus 608 is a fundamentally different dynamic-range regime, not a minor relaxation.
- **Does 608 alter ChIP's share of the multi-task loss?** Target-mass share rises from 54.42% at 64 to 62.83% at 608 with ATAC fixed at 256 and CAGE at 64. Using the historical model’s unchanged predictions, ChIP’s diagnostic Poisson-loss share rises from 92.43% to 95.04%, and mean ChIP loss rises from 69.94 to 109.91. This loss calculation is deliberately labeled diagnostic because the predictions are calibrated to historical mean×2 targets; it cannot predict the equilibrium of a retrained sum×1 model.
- **Does predictive correlation improve or worsen?** Evaluation-only mean ChIP Pearson rises from 0.6857 at 64 to 0.7265 at 608; it peaks slightly higher at 384 (0.7297). Median rises from 0.6805 to 0.7464. Spearman is invariant at 0.6856 because soft clipping is monotonic. This cannot select a training clip: the model was trained under the historical representation and no retraining occurred.
- **Does human zero-shot transfer change materially?** The qualitative positive-transfer signal remains, but quantitative and identity details change. ChIP best-match mean/median fall from 0.2314/0.2404 at 64 to 0.1995/0.2103 at 608; 70/109 rank-1 human identities change. At 128, mean/median are 0.2290/0.2305 and 33 identities change. Thus the broad story survives reasonable clipping, but exact strengths and matches are not robust across 64→608.
- **Is 608 actually a good training choice?** The audit does not justify freezing it. It is a defensible statistical tail boundary and preserves coherent signal, but its larger variance and loss leverage make it a hypothesis requiring controlled training. A conservative intermediate 128 is the primary compromise to test.

## Historical ChIP equivalence

`OLD mean/scale2/clip32 ≈ NEW sum/scale1/clip 1986–2048`.

The conversion is exact before clipping: `NEW = 64 × OLD` in every training bin. Therefore affected fraction, percentile/rank, peak-bin boundary, and exact hard-transform equivalence all give corrected hard 2048. A corrected soft threshold of 1985.8 matches the historical fraction of signal mass compressed, but cannot recreate a hard ceiling. The historical clip affected only 11,918 bins (0.0258%; 0.0260% of positive bins) and removed 6.01% of mass. Enformer-style 64 lies far below this historical-equivalence range; 608 also remains substantially more compressive than historical behavior.

## ChIP threshold interpretation

| Soft threshold | Bins affected | Positive bins affected | Mass compressed | Variance | ChIP target-mass share |
|---:|---:|---:|---:|---:|---:|
| 64 | 11.685% | 11.775% | 35.259% | 504 | 54.42% |
| 128 | 5.169% | 5.208% | 22.516% | 1,179 | 58.83% |
| 256 | 1.349% | 1.360% | 13.177% | 2,224 | 61.55% |
| 384 | 0.539% | 0.543% | 10.260% | 2,827 | 62.33% |
| 608 | 0.1905% | 0.1919% | 8.350% | 3,453 | 62.83% |
| Unclipped | 0 | 0 | 0 | 220,054 | 64.84% |

The unclipped variance shows that rare extremes have enormous leverage even though their contribution to the mean is modest. Sixty-four compresses ordinary strong peaks, not merely outliers. Six hundred eight compresses only the statistical tail. One hundred twenty-eight is a transparent middle regime: it limits variance, remains closer to Enformer precedent, improves evaluation-only Pearson over 64, and preserves Figure 1 headline magnitude better than 256–608.

## ATAC

The statistical procedure supports approximately 256, but the biological-artifact premise is not supported. Soft 256 affects 451,829 bins (1.666%), compresses 19.16% of mass, and affects all 64 tracks. Of affected bins, 99.987% have neighboring signal and 93.50% recur above 256 in another ATAC track; only 0.0133% are isolated. These are broad/recurrent accessibility features, not predominantly isolated spikes.

Existing-prediction Pearson favors stronger compression (mean 0.716 at 64, 0.667 at 128, 0.594 at 256), while Spearman is unchanged. This is expected positive-control behavior because the existing model was trained on historical hard-64 targets. It cannot establish that a new model trained with 256 would be worse. Classification: **PLAUSIBLE BUT REQUIRES CONTROLLED TRAINING TEST**. ATAC 256 is sufficiently supported as a candidate, not as a frozen optimum.

## CAGE

The training maximum is 172.30, so hard or soft thresholds 256 and 384 are exactly equivalent to no clipping. Generic 32 affects only 0.1349% of all bins but 0.9009% of nonzero bins and compresses 4.64% of mass under the soft function. Among bins above 32, 80.64% lie within 250 bp, 92.77% within 500 bp, and 99.18% within 1 kb of an annotated TSS; 98.48% have neighboring signal and 90.26% recur in another CAGE track. At 64, every affected bin has neighboring signal and lies within 1 kb of a TSS, and 92.65% recur in another CAGE track.

This reproduces the previous sparse-peak conclusion: **Generic distribution-based clipping is not appropriate for selecting the CAGE training cap.** The generic 32 result is driven by treating rare legitimate initiation peaks as marginal-tail outliers. A TSS/peak-aware soft 64 is a conservative candidate; historical 384 is effectively unclipped and remains a reasonable high-clip reference. Classification: **GENERIC CLIPPING METHOD NOT APPROPRIATE**.

## Human→Arabidopsis conclusion

Across ChIP targets, all-pairs mean Pearson is 0.02193 at 64, 0.02511 at 128, 0.02406 at 256, 0.01908 at 608, and −0.00661 unclipped. Best-match mean remains positive from 64 through 608 (0.231→0.200) but collapses to 0.0576 without clipping. The qualitative conclusion that human regulatory predictions contain transferable plant signal survives soft thresholds 64–608. Numerical strength, category details, and exact best-human identities are clipping-sensitive and should not be presented as invariant.

## Recommended next controlled model experiment

Run three otherwise identical full-training arms that vary **only the ChIP soft threshold**:

1. ChIP soft 64 — directly comparable Enformer-style reference and stronger dynamic compression.
2. ChIP soft 128 — primary conservative compromise.
3. ChIP soft 608 — data-derived statistical-tail condition.

Fix ATAC soft 256 and CAGE soft 64 in all three arms. Use the same corrected sum×1 targets, initialization/checkpoint, seed, split, optimizer, learning rate, batch/accumulation, augmentation, step budget, validation selection, and evaluation commands. Compare validation Poisson loss plus held-out Pearson/Spearman, per-assay loss share, gradient/overflow diagnostics, and per-track failures. Do not select on Figure 1/test performance.

This three-arm bracket distinguishes whether ChIP benefits from Enformer-like dynamic compression, an intermediate compromise, or tail-only compression. After selecting ChIP using validation-only criteria, ATAC uncertainty can be isolated with one additional arm changing ATAC 256→64 while holding the selected ChIP/CAGE settings fixed. A CAGE training sweep is lower priority because only three tracks are present and CAGE contributes little target mass; if required, compare 64 versus 384 as a final one-variable check.

## Conservative classifications

- ChIP: **PLAUSIBLE BUT REQUIRES CONTROLLED TRAINING TEST**.
- ATAC: **PLAUSIBLE BUT REQUIRES CONTROLLED TRAINING TEST**.
- CAGE: **GENERIC CLIPPING METHOD NOT APPROPRIATE**.

No new threshold is adopted by this audit.

# Effect of mammalian pretraining on A. thaliana regulatory prediction

A. thaliana; 176 tracks, 46 held-out windows × 896 bins. One seed-42 model per condition; track summaries are descriptive, not independent training or biological replicates. Random-initialization LR was selected using validation full Poisson NLL only. Both conditions use BF16 evaluation, forward/reverse-complement averaging and retained FP32 arrays.

Condition-summary rows contain no comparison value. Per-track delta rows contain no condition summaries. For each track i, delta_i = (mammalian pretrained → fine-tuned)_i − (random initialization)_i. Mean per-track delta = mean_i(delta_i); median per-track delta = median_i(delta_i). Difference between condition medians = median_i(mammalian pretrained → fine-tuned) − median_i(random initialization). These are separately labelled statistics: the median of per-track deltas must not be read as subtraction of the condition medians. Overall summaries use all 176 tracks; assay summaries use the indicated 64 ATAC, 109 ChIP or 3 CAGE tracks.

Positive delta r/rho and negative delta Poisson NLL favor pretraining. Poisson NLL includes the full term and is averaged over bins/windows per track before summarizing across tracks. No across-seed statistical test or error bar is reported. TSV and CSV preserve full source precision; displayed values are rounded to six decimals.

| Scope | Statistic | Tracks | Random initialization | Mammalian pretrained → fine-tuned | Comparison value | Count |
| --- | --- | --- | --- | --- | --- | --- |
| Overall | Mean Pearson's r | 176 | 0.622548 | 0.737283 |  |  |
| Overall | Median Pearson's r | 176 | 0.645315 | 0.748722 |  |  |
| Overall | Mean per-track delta r | 176 |  |  | 0.114735 |  |
| Overall | Median per-track delta r | 176 |  |  | 0.088320 |  |
| Overall | Difference between condition medians (Pearson's r) | 176 |  |  | 0.103407 |  |
| Overall | Mean Spearman's rho | 176 | 0.615733 | 0.706916 |  |  |
| Overall | Median Spearman's rho | 176 | 0.627057 | 0.721997 |  |  |
| Overall | Mean per-track delta rho | 176 |  |  | 0.091183 |  |
| Overall | Median per-track delta rho | 176 |  |  | 0.091879 |  |
| Overall | Difference between condition medians (Spearman's rho) | 176 |  |  | 0.094941 |  |
| Overall | Mean Poisson NLL | 176 | 9.789074 | 8.283587 |  |  |
| Overall | Median Poisson NLL | 176 | 8.927149 | 7.507359 |  |  |
| Overall | Mean per-track delta Poisson NLL | 176 |  |  | -1.505487 |  |
| Overall | Median per-track delta Poisson NLL | 176 |  |  | -1.315641 |  |
| Overall | Difference between condition medians (Poisson NLL) | 176 |  |  | -1.419790 |  |
| ATAC | Mean Pearson's r | 64 | 0.604581 | 0.706254 |  |  |
| ATAC | Median Pearson's r | 64 | 0.645250 | 0.725560 |  |  |
| ATAC | Mean per-track delta r | 64 |  |  | 0.101673 |  |
| ATAC | Median per-track delta r | 64 |  |  | 0.082681 |  |
| ATAC | Difference between condition medians (Pearson's r) | 64 |  |  | 0.080309 |  |
| ChIP | Mean Pearson's r | 109 | 0.635011 | 0.759214 |  |  |
| ChIP | Median Pearson's r | 109 | 0.646043 | 0.766896 |  |  |
| ChIP | Mean per-track delta r | 109 |  |  | 0.124203 |  |
| ChIP | Median per-track delta r | 109 |  |  | 0.090080 |  |
| ChIP | Difference between condition medians (Pearson's r) | 109 |  |  | 0.120853 |  |
| CAGE | Mean Pearson's r | 3 | 0.552990 | 0.602386 |  |  |
| CAGE | Median Pearson's r | 3 | 0.553003 | 0.599497 |  |  |
| CAGE | Mean per-track delta r | 3 |  |  | 0.049396 |  |
| CAGE | Median per-track delta r | 3 |  |  | 0.049650 |  |
| CAGE | Difference between condition medians (Pearson's r) | 3 |  |  | 0.046494 |  |
| Overall | Higher Pearson's r after mammalian pretraining | 176 |  |  |  | 176 |
| Overall | Equal Pearson's r | 176 |  |  |  | 0 |
| Overall | Lower Pearson's r after mammalian pretraining | 176 |  |  |  | 0 |

Rows: 33.

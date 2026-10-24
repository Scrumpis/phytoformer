# Figure 2 / A. thaliana fine-tuning Results data summary

Dataset: `dataset_403c3e65774b1253`

Figure 2c: `Chr4:14,310,000-14,325,000`; held-out test record 5; 119 displayed bins.

## Figure 2c displayed correlations

| Assay | Plant track | Human zero-shot track | Zero-shot local R | Fine-tuned local R | Fine-tuned whole-test R |
|---|---|---|---:|---:|---:|
| ATAC | `SRR12362023_avg4` | `ENCFF133IZI` | 0.077670344 | 0.960311368 | 0.790911853 |
| CAGE | `SRR10881981_avg3` | `ENCFF006FZE` | 0.108935276 | 0.739291171 | 0.609090149 |
| ChIP | `SRR31357470_avg2` | `ENCFF967TSR` | 0.195296035 | 0.831215964 | 0.830070794 |

## Full 176-track model

- Mean Pearson R: `0.737282922`
- Median Pearson R: `0.748722106`
- Mean Spearman rho: `0.706916298`
- Median Spearman rho: `0.721997370`
- Pearson range: `0.422479898-0.869599998`
- Figure 2a shows the per-track distribution and median; it has no error bar.

## Zero-shot to fine-tuned comparison

- Best-matched zero-shot median Pearson R: `0.196154904`
- Difference of global medians: `0.552567202`
- Mean paired improvement: `0.548011447`
- Median paired improvement: `0.540575172`
- Tracks improved: `176/176 (100%)`

## Full-model assay summaries

| Assay | Tracks | Mean Pearson R | Median Pearson R |
|---|---:|---:|---:|
| ATAC | 64 | 0.706254279 | 0.725559890 |
| CAGE | 3 | 0.602385859 | 0.599497020 |
| CHIP | 109 | 0.759214339 | 0.766895533 |

## Figure 2b plotted values

| Model | Total tracks | Mean replicate-median Pearson R | SE |
|---|---:|---:|---:|
| finetuned | 2 | 0.669086367 | 0.064026657 |
| finetuned | 4 | 0.725756407 | 0.028701370 |
| finetuned | 8 | 0.729035834 | 0.009191509 |
| finetuned | 16 | 0.731261134 | 0.003782309 |
| finetuned | 32 | 0.697971344 | 0.005889918 |
| finetuned | 64 | 0.691994488 | 0.016787716 |
| finetuned | 128 | 0.697280765 | 0.010093797 |
| linear_probe | 2 | 0.443045934 | 0.038395052 |
| linear_probe | 4 | 0.519991358 | 0.011496030 |
| linear_probe | 8 | 0.533876777 | 0.018216201 |
| linear_probe | 16 | 0.519087831 | 0.005259182 |
| linear_probe | 32 | 0.511026263 | 0.003077333 |
| linear_probe | 64 | 0.504950782 | 0.002083997 |
| linear_probe | 128 | 0.509089510 | 0.000076679 |

Figure 2b error bars are SE across three independently selected target subsets; each run contributes its median per-track held-out Pearson R.

Sources are recorded in `figure2_source_manifest.json`; the machine-readable values are in `FIG2_RESULTS_DATA_SUMMARY.tsv`.

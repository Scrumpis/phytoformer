# Paired regulatory prediction performance for all A. thaliana targets

A. thaliana; 176 tracks, 46 held-out windows × 896 bins. One model per condition, each seed 42; tracks are descriptive summary units, not independent training or biological replicates. Random-initialization LR was selected using validation full Poisson NLL only. Both conditions use BF16 evaluation, forward/reverse-complement averaging and retained FP32 arrays. Difference = mammalian pretrained → fine-tuned minus random initialization, computed per track before aggregation. A median paired difference is NOT the difference between condition medians. Positive correlation differences and negative Poisson NLL differences favor pretraining. Poisson NLL includes the full term and is averaged over bins/windows per track, then summarized across tracks; its median is across tracks. No across-seed statistical test or error bar is reported. All 176 Pearson differences are positive. Original metric strings are preserved without rounding in TSV/CSV.

| target_index | identifier | assay | random_initialization_pearson_r | mammalian_pretrained_fine_tuned_pearson_r | delta_pearson_r |
| --- | --- | --- | --- | --- | --- |
| 0 | SRR31357441_avg2 | ChIP | 0.757701 | 0.820111 | 0.062409 |
| 1 | SRR31357461_avg2 | ChIP | 0.758460 | 0.820562 | 0.062102 |
| 2 | SRR31357470_avg2 | ChIP | 0.775437 | 0.830071 | 0.054633 |
| 3 | SRR28566021_avg2 | ChIP | 0.496534 | 0.824667 | 0.328133 |
| 4 | SRR27441436_avg2 | ATAC | 0.609247 | 0.693848 | 0.084601 |
| 5 | SRR24717967_avg3 | ChIP | 0.654821 | 0.749222 | 0.094401 |
| 6 | SRR23350414_avg2 | ChIP | 0.719289 | 0.776138 | 0.056848 |
| 7 | SRR22253154_avg2 | ChIP | 0.611125 | 0.785767 | 0.174642 |
| 8 | SRR21449906_avg3 | ChIP | 0.581378 | 0.855805 | 0.274427 |
| 9 | SRR21449910_avg3 | ChIP | 0.520473 | 0.833025 | 0.312552 |

Rows: 176. Complete, unrounded data are in the adjacent TSV and CSV.

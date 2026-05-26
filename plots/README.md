# Scripts for plots used in the paper
Pull container image:
```
singularity pull tidyverse_4.3.3.sif dockerhub://rocker/tidyverse:4.3.3
```

## Fig. 1:
Panels a and b, and Supp. Fig.  1?:
```
singularity exec tidyverse_4.3.3.sif Rscript plot_zero_shot_transfer_panels_v2.R pairwise_metrics.csv zero_shot_transfer_plots
```

b.
```
singularity exec tidyverse_4.3.3.sif Rscript fig1b_plot_best_match_biological_category_heatmap_v2.R pairwise_metrics_updated_targets.csv fig1
```

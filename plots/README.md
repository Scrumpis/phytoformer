# Scripts for plots used in the paper
Pull container image:
```
singularity pull tidyverse_4.3.3.sif dockerhub://rocker/tidyverse:4.3.3
```

## Fig. 1:
a.
```
singularity exec tidyverse_4.3.3.sif Rscript \
fig1a_overall_distribution_histogram.R pairwise_metrics.csv fig1
```

b.
```
singularity exec tidyverse_4.3.3.sif Rscript fig1b_plot_best_match_biological_category_heatmap_v2.R pairwise_metrics_updated_targets.csv fig1
```

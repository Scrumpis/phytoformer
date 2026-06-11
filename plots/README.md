# Scripts for plots used in the paper
**Pull container image:**
```
singularity pull tidyverse_4.3.3.sif dockerhub://rocker/tidyverse:4.3.3
```

## Fig. 1:
**a.**
```
singularity exec tidyverse_4.3.3.sif Rscript \
fig1a_overall_distribution_histogram.R pairwise_metrics.csv fig1
```

**b.**
```
singularity exec tidyverse_4.3.3.sif Rscript \
fig1b_biological_category_heatmap.R pairwise_metrics_updated_targets.csv fig1
```
  
**c.**
```
singularity exec tidyverse_4.3.3.sif Rscript \
fig1c_best_match_histogram.R pairwise_metrics_updated_targets.csv fig1
```

**d.**
```
Rscript fig1d_genomic_tracks.R
```


## Fig. 2:
**a.**
```
```

**b.**
```
singularity exec ../../../../Chenopod_repeats/tidyverse_4.3.3.sif Rscript fig2b_subset_track_count_performance.R overall_compare_subsets.csv .
```

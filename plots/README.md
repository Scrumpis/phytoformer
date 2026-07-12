# Scripts for plots used in the paper
**Pull container image:**
```
singularity pull phytoformer-plots.sif docker://scrumpis/phytoformer-plots:0.0.1
```

## Figure 1: Human and mouse zero-shot into A. thaliana
**a. Overall histogram**
```
singularity exec tidyverse_4.3.3.sif Rscript \
fig1a_overall_distribution_histogram.R pairwise_metrics.csv fig1
```

**b. Biological category heatmap**
```
singularity exec tidyverse_4.3.3.sif Rscript \
fig1b_biological_category_heatmap.R pairwise_metrics_updated_targets.csv fig1
```
  
**c. Best-match histogram**
```
singularity exec tidyverse_4.3.3.sif Rscript \
fig1c_best_match_histogram.R pairwise_metrics_updated_targets.csv fig1
```

**d. Genomic tracks**
```
Rscript fig1d_genomic_tracks.R
```

**Assemble Figure 1**
```
Rscript assemble_fig1.R
```

## Figure 2: A. thaliana Fine-tuning
**a. Histogram**
```
singularity exec ../../../../Chenopod_repeats/tidyverse_4.3.3.sif \
Rscript fig2a_track_correlation_histogram.R ../eval_out_finetuned/per_track_metrics.csv .
```

**b. Dataset size line plot**
```
singularity exec ../../../../Chenopod_repeats/tidyverse_4.3.3.sif \
Rscript fig2b_subset_track_count_performance.R overall_compare_subsets.csv .
```

**c. Genomic tracks**
```
singularity exec phytoformer-plots.sif Rscript fig2c_genomic_tracks.R
```
**Assemble Figure 2**
```
Rscript assemble_fig2.R fig2 fig2
```

## Figure 3: A. lyrata Zero-shot and Annotation
**a. Violin plot**
```
singularity exec phytoformer-plots.sif \
Rscript fig3a_alyrata_transfer_violin.R \
--metadata=athaliana_tair10_targets.txt --rankings-h3k4me3=alyrata_h3k4me3_track1_rankings.tsv \
--rankings-h3k27me3=alyrata_h3k27me3_track0_rankings.tsv --focal-h3k4me3=CHIP:H3K4ME3 --focal-h3k27me3=CHIP:H3K27ME3
```
**b. Genomic tracks**
```
singularity exec phytoformer-plots.sif Rscript fig3b_genomic_tracks.R
```
**c. Annotation**
```
singularity exec phytoformer-plots.sif Rscript fig3c_threshold_recovery.R --input-dir .
```
**Assemble Figure 3**
```
singularity exec phytoformer-plots.sif Rscript assemble_fig3_vector.R --input-dir=. --outdir=fig3
```

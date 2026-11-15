> Current manuscript routing: [reproduction guide](../docs/MANUSCRIPT_REPRODUCTION.md) and [scientific status](../docs/SCIENTIFIC_STATUS.md). Examples below include historical protocols; the hash-bound panel registry and executed provenance take priority over these defaults.

# Scripts for plots used in the paper

For new public plots, use `Rscript plots/run_public_plot.R histogram INPUT NEW_OUTPUT_DIR`
or `subset-comparison INPUT NEW_OUTPUT_DIR`; see [font requirements](../docs/MANUSCRIPT_REPRODUCTION.md#font-requirements).
The historical manuscript commands below remain unchanged.

> **Container status (2026-10-24):** The retained plots SIF starts and R 4.3.3
> loads `rtracklayer`, `Rsamtools`, and `GenomicAlignments`. The current wrappers
> still execute preparation/validation stages outside the plotting container, so
> this does not certify Figures 1–3 as container-first reproducible workflows.
> See [container execution](../docs/CONTAINER_EXECUTION.md) for the exact tested
> image and current workflow boundaries.

**Pull container image:**
```
singularity pull phytoformer-plots.sif docker://scrumpis/phytoformer-plots:0.0.1
```

## Figure 1: canonical human zero-shot into A. thaliana

Figure 1 must be built from the complete 46-window canonical revalidation,
not the archived restricted-Chr4 BigWig analysis. The collision-protected
driver prepares all source tables, renders PDF/SVG/PNG, and independently
validates the plotted statistics:

```
FIG1_FINAL_ROOT=/new/output/directory \
bash revalidation/run_fig1_canonical_figure.sh
```

Panels are: (a) all 5,313 x 176 correlations, (b) maximum human match per
plant track, (c) best matches by plant biological category in the Figure 3A
style, and (d) one canonical prediction with high, intermediate, and near-zero
plant matches. `assemble_fig1.R` is only a raster compatibility assembler for
generated canonical panel PNGs; `assemble_fig1_vector.R` is authoritative.

## Figure 2: A. thaliana Fine-tuning

The authoritative publication-ready workflow uses the canonical revalidated
full model, frozen-preprocessing subset fine-tunes, and converged linear probes
and assembles actual plot objects into editable vector artwork:

```
bash revalidation/figure2_publication/run_figure2.sh
```

The final artifacts are `Fig2.svg` (preferred) and `Fig2.pdf`, built directly
at 183 mm width. `assemble_fig2_vector.R` is authoritative. The historical
`assemble_fig2.R` remains only as a raster compatibility script and must not be
used for publication output. Shared Figure 1--3 production rules are recorded
in `revalidation/FIGURE_PRODUCTION_STANDARD.md` and implemented by
`fig1_theme.R`.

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

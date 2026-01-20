# Enformer Used on Plants

IGNORE arabidopsis_enformer - OLD SCRIPTS I AM NOT SURE IF I WANT TO DELETE YET

## Directories
arabidopsis_enformer - Only _A. thaliana_ used to test base enformer and fine-tune

Must have at least scaffolds >198kbp to use this tool.

Only data needed pre-pipeline is a genome (we have scripts for these, should we just include them? probably)

## Setup
Docker containers

## Zero-Shot Usage
- run_zero_shot.py: Predict tracks from either base (human & mouse) or fine-tuned enformer (input checkpoint) on input genome
- eval_zero_shot.py: Compare predicted and true BigWigs for a new species, genotype, etc.

## Fine-Tuning Usage
### 1. Preprocessing
- entrez: Get NCBI species of interest ChIP and ATAC metadata
- geo_metadata.R: Append GEO growth protocol, genotype, and other biological metadata
- filter_metadata: Filter for features of interest (genotype, tissue, etc.)
- sra_download: Download SRRs of interest
- trim/qc: Fastp trim and QC (optional FastQC)
- align_dedup.sh: Regulomic data bwa-mem2 alignment to genome with loose multimapping
- bam_cov.py: Normalization and conversion of bams into BigWigs
- average_bws: Collapses replicates into a single BigWig for increased coverage and more generalizable values
- create_targets: Create targets.txt file containing data for each track to be used for fine-tuning
- basenji_data.py: Generate TensorFlowRecord files from BigWigs

### 2. Fine-tuning
- enformer_finetune: Takes input TFRs

### Annotation

# DL_CRE
Deep learning annotation of cis-regulatory elements in plants

## Repo Structure
Needs updating. Will likely change repo structure to only contain the enformer stuff since it's extensive and we want it packaged as a tool and the repo to not be cluttered with things users won't use. If we include any of the DeepCRE or Evo2 stuff in the paper we can have a separate repo for that. I may rename this repo as well.
```
├── annotation/
    ├── README.md
    ├── scripts/
        ├── annotate.sh
├── docker/
   ├── README.md
   ├── enformer/
      ├── Dockerfile
   ├── preprocess/
      ├── Dockerfile
   |── annotation/
       ├── Dockerfile
├── evaluation/ - this dir only contains evaluation of training size on in-domain prediction accuracy
   ├── README.md
   ├── scripts/
       ├── subset.sh
├── finetune/
    ├── README.md
    ├── scripts/
        ├── eval_enformer.py
        ├── finetune_enformer.py
├── preprocess/
    ├── README.md
    ├── scripts/
        ├── align_dedup.sh
├── README.md
├── zeroshot/
    ├── README.md
    ├── scripts/
        ├── eval_zeroshot.py
        ├── run_zeroshot.py

```

## Install scripts
Clone repo
```
git clone https://github.com/Scrumpis/DL_CRE
```
Update scripts to current repo version (if needed). From within DL_CRE directory...
```
git pull
```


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

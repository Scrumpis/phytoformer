# Containerized, End-to-End, Species-Agnostic Enformer Workflow
An Enformer-based workflow for predicting and analyzing cis-regulatory patterns in plants. Although this research is focused on plants, this workflow is species-agnostic and useful for any eukaryotic data.
<p align="center">
    <img width="365" height="512" alt="image" src="https://github.com/user-attachments/assets/2bf850ed-e70e-46f5-a45b-892b345d4bd3" />
</p>
  
IGNORE arabidopsis_enformer - OLD SCRIPTS I AM NOT SURE IF I WANT TO DELETE YET

## Repo Structure
```
├── annotation/ - experimental, not ready for public use
    ├── README.md
    ├── scripts/
        ├── annotate.sh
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
├── reproducibility/ (GPU and container info)
├── README.md
├── zeroshot/
    ├── README.md
    ├── scripts/
        ├── eval_zeroshot.py
        ├── run_zeroshot.py
```

## Setup
Clone repo
```
git clone https://github.com/Scrumpis/phytoformer
```
Update scripts to current repo version (if needed). From within phytoformer directory...
```
git pull
```
- Follow README instructions within each task's subdirectory to set them up.
- If using _A. thaliana_ fine-tuned model or wanting access to any other data used with this publication, download from Zenodo DOI:[10.5281/zenodo.20388787](https://zenodo.org/uploads/20388787).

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

### Run notes
- Must have at least scaffolds >198kbp to use this tool.

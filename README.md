> Publication artifacts and scientific lineage: see [CANONICAL_SCIENTIFIC_MANIFEST.md](CANONICAL_SCIENTIFIC_MANIFEST.md) and its JSON authority. Use those exact files for the Nature Genetics submission.

> Current reviewed additional analyses (H2A.Z, full-model seed repeats, Fig1 donor structure, runtimes): [CURRENT_ANALYSIS_RESULTS.md](CURRENT_ANALYSIS_RESULTS.md). Includes Git-tracked numerical records, provenance, final HPC output paths, and explicit manuscript-selection status.

> Figure 2: frozen approved scratch-overlay artwork in `manuscript/figure2_canonical_20261012/`. Figure 3: active v15 heatmap candidate, **unfrozen**. Follow the manifest; preserve historical packages.

# Containerized Enformer Workflow
An end-to-end Enformer workflow for predicting and analyzing cis-regulatory patterns in any eukaryotic data.
<p align="center">
    <img width="365" height="512" alt="image" src="https://github.com/user-attachments/assets/2bf850ed-e70e-46f5-a45b-892b345d4bd3" />
</p>
  
## Repo Structure
```
├── annotation/ - experimental analysis for paper
    ├── README.md
    ├── scripts
├── evaluation/ (move within finetuning)
   ├── README.md
   ├── scripts
├── finetune/
    ├── README.md
    ├── scripts
├── preprocess/
    ├── README.md
    ├── scripts
├── reproducibility/
    ├── GPU and container info
├── README.md
├── zeroshot/
    ├── README.md
    ├── scripts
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
- Must have scaffolds >198kbp to use this tool.

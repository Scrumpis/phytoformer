# Evaluation
This directory contains scripts for evaluating the effect of different sized subsets of training data on correlation of in-domain predictions and targets.

## Subset the full 176 Athaliana target.txt file for evaluation of r value correlation with track number for fine-tuning
Ran from within ```data``` directory.
```python3 subset_targets.py tair10_targets.txt -o ../evaluation/subsets --replicates 3```

Within the new ../evaluation/subsets directory, mv finetune_subsets.sb into it (should adjust these paths so things can be run assuming they will git pull repo) run ```./finetune_subsets_submitter.sh```. finetune_subsets_all_local.sh is for non-slurm usage.

Notes:
- Slurm script for subsets expects the name of the file to contain the number of ATAC and ChIP seq tracks used. Currently, our files are named as 1, meaning 1 ATAC and 1 ChIP, 2, 2 ATAC and 2 ChIP, etc., so the slurm script when detecting track number multiplies this value by 2 to get the total number of tracks in the TFR. This is important to note for further validation, that naming of files will affect the expected track size and could cause size mismatch errors during evaluation, for instance if you renamed them so the number was the total number of tracks for 1, then it would be 2, the slurm script would multply this by 2 and expect 4 total tracks. If you want to change track number, change track modality to 1, multiplier will then be 1 and expect the number in the file name to be total track number.
- The slurm script also uses a regex specific to our tair10 naming convention which will fail during rice and combined rice/athaliana eval since they will be named differently.


## Zero-shot prediictions
We will use these scripts to compare the predicted and true bws to see how much they overlap.  
  
### make_windows.sh
Create pseudo or real tss centered windows. Default is 2000bp upstream of the gene (strand aware), create a 4096bp window. You can use real TSS bed for windows too.  
By using smaller windows centered around genes, we can get a computationally faster and less resource-intensive, more relevant evaluation of zero-shot performance.  
```
singularity exec ../../athaliana/singularity/basenji-preprocess.sif ./make_windows.sh \
-G Alyrata_384_v2.1.gene.gff3 \
-F Alyrata_384_v1_scaffolds1_15.fa \
-R '^scaffold_([1-8])$' -D greedy -O alyrata
```
  
### 

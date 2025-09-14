# Subset the full 176 Athaliana target.txt file for evaluation of r value correlation with track number for fine-tuning
Ran from within ```data``` directory.
```python3 subset_targets.py tair10_targets.txt -o ../evaluation/subsets --replicates 3```

Within the new ../evaluation/subsets directory, mv finetune_subsets.sb into it (should adjust these paths so things can be run assuming they will git pull repo) run ```./finetune_subsets_submitter.sh```. finetune_subsets_all_local.sh is for non-slurm usage.



# Frozen-preprocessing subset fine-tuning

This workflow reproduces the verified manuscript subset identities while using
only the frozen corrected 176-track TFRecords (ATAC soft-256, ChIP soft-608,
CAGE soft-64; sum x1; corrected no-overlap windows). It does not create subset
TFRecords: the pinned trainer decodes 176 channels and slices the ordered parent
indices explicitly.

The historical series contains seven nominal per-assay sizes (1, 2, 4, 8, 16,
32, 64) and three fixed replicate selections, giving 21 fine-tuned models with
2, 4, 8, 16, 32, 64, and 128 total tracks. Each subset contains ATAC and ChIP;
CAGE was not part of this manuscript subset series. A separate 21-cell linear
probe series existed historically and is not launched here.

Historical subset membership and ordering are recovered by exact unique target
identifier. Some legacy subset descriptions predate the curated frozen parent
descriptions. Generated subset manifests therefore preserve historical ordered
identifiers but take descriptions and preprocessing fields from the frozen
parent; `subset_tracks.tsv` records both strings and labels every such update.

Trainer policy is `current_verified`: exact content exported from commit
`8cf4e01d1d01b22d02d05e1a54641085d541a2ab`, SHA-256
`732596f91eb22f9358487286a4475db190d197e5461256ae3d5b751663d9ad67`,
with helper SHA-256 `6824c5b4852fd719090db2a06f7e3d449848307407f9b2623ed7615808cfbfbf`.
Successful production subset runs establish BF16, seed 42, Adam at 1e-4,
batch 2, accumulation 8, 60 epochs maximum, patience 8, warmup 625 optimizer
steps, reverse-complement augmentation, and +/-3 bp jitter. Dates in paths are
labels only and are never used for workflow selection.

Build/verify registry:

```bash
/mnt/home/john7932/anaconda3/envs/enformer/bin/python revalidation/subset_finetune_frozen_preprocessing/workflow.py --build
```

Preflight one or every subset (no writes outside this directory, no submit):

```bash
bash revalidation/subset_finetune_frozen_preprocessing/run_subset_finetune.sh --subset tair10_targets_1_rep1 --preflight-only
/mnt/home/john7932/anaconda3/envs/enformer/bin/python revalidation/subset_finetune_frozen_preprocessing/workflow.py --all
```

Submit only after reviewing PASS:

```bash
bash revalidation/subset_finetune_frozen_preprocessing/run_subset_finetune.sh --subset tair10_targets_1_rep1 --seed 42 --submit
```

Evaluate a completed run directly on a GPU node:

```bash
bash revalidation/subset_finetune_frozen_preprocessing/evaluate_subset.sh /absolute/run/directory
```

`dataset_manifest.json`, `subset_registry.tsv`, `subset_tracks.tsv`, each subset
manifest, and every external `run_manifest.json` provide content-derived
dataset/subset/run identities. Output paths fail if already present.

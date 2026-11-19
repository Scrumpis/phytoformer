#!/usr/bin/env bash
set -euo pipefail

experiment=/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100
data=/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap

printf '%s  %s\n' 52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4 "$experiment/seed42/model.pth" | sha256sum -c
printf '%s  %s\n' 61e72f9fed604224a9f424e8e3cb7871981a778353d6c64a0ee7fa75cba1da0a "$experiment/seed42.training.20260828T082502-0400.log" | sha256sum -c
printf '%s  %s\n' b5e726248b593571cd983ecf11d2c041966a509ae5a4bc515e1c6d8318babfde "$experiment/historical_code/finetune_enformer.py" | sha256sum -c
printf '%s  %s\n' 90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d "$data/targets.txt" | sha256sum -c
printf '%s  %s\n' ddacc644a52006574df2d0182c13079e28d15b76b5721b9b37151c816fd682a0 "$data/sequences.bed" | sha256sum -c
printf '%s  %s\n' d56584cf1c28dff4ac283c20a056d86e2c666d40443b6dfcabadf6e5722b09f5 "$data/statistics.json" | sha256sum -c
echo 'STATUS: PASS — canonical FP16/2e-4 checkpoint and provenance are preserved'

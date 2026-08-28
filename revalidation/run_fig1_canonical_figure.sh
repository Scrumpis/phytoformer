#!/usr/bin/env bash
set -euo pipefail
repo=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer
canonical=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826
dataset=/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap
container=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer-plots.sif
root=${FIG1_FINAL_ROOT:?Set FIG1_FINAL_ROOT to a new output directory}
[[ ! -e "$root" ]] || { echo "Refusing collision: $root already exists" >&2; exit 2; }
python_bin=/mnt/home/john7932/anaconda3/envs/enformer/bin/python
"$python_bin" "$repo/revalidation/prepare_fig1_canonical_panels.py" \
  --canonical-root "$canonical" --human-targets "$repo/preprocess/targets_human.txt" \
  --plant-targets "$dataset/targets.txt" --sequences-bed "$dataset/sequences.bed" \
  --outdir "$root/source_data"
singularity exec --bind /mnt/gs21,/mnt/home "$container" Rscript \
  "$repo/plots/assemble_fig1_vector.R" --source-dir="$root/source_data" \
  --outdir="$root" --pairwise="$canonical/pairwise_metrics.tsv"
"$python_bin" "$repo/revalidation/validate_fig1_canonical_figure.py" \
  --canonical-root "$canonical" --figure-root "$root"

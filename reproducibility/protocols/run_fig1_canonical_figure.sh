#!/usr/bin/env bash
set -euo pipefail
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
canonical=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826
dataset=/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap
target_archive=/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100/test_evaluation_rc_tta.20260828T093011-0400/predictions_and_targets.npz
dataset_manifest="$repo/reproducibility/protocols/subset_finetune_frozen_preprocessing/dataset_manifest.json"
shuffled_null="$repo/publication_audit/fig1a_zero_spike/empirical_null_pearson_matrix.npy"
container=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer-plots.sif
root=${FIG1_FINAL_ROOT:?Set FIG1_FINAL_ROOT to a new output directory}
[[ ! -e "$root" ]] || { echo "Refusing collision: $root already exists" >&2; exit 2; }
python_bin=/mnt/home/john7932/anaconda3/envs/enformer/bin/python
"$python_bin" "$repo/reproducibility/protocols/prepare_fig1_canonical_panels.py" \
  --canonical-root "$canonical" --human-targets "$repo/preprocess/targets_human.txt" \
  --plant-targets "$dataset/targets.txt" --sequences-bed "$dataset/sequences.bed" \
  --canonical-target-archive "$target_archive" --dataset-manifest "$dataset_manifest" \
  --shuffled-null-matrix "$shuffled_null" \
  --outdir "$root/source_data"
mkdir -p /tmp/phytoformer-fontconfig-cache
singularity exec --bind /mnt/gs21,/mnt/home,/tmp "$container" env \
  FONTCONFIG_FILE="$repo/plots/fontconfig-phytoformer.conf" \
  R_LIBS=/mnt/home/john7932/R/x86_64-pc-linux-gnu-library/4.3 \
  Rscript "$repo/plots/assemble_fig1_vector.R" --source-dir="$root/source_data" \
  --outdir="$root" --pairwise="$root/source_data/fig1_pairwise_metrics.tsv" \
  --shuffled-pairwise="$root/source_data/fig1_shuffled_pairwise_metrics.tsv" \
  --shuffled-best="$root/source_data/fig1_shuffled_best_matches.tsv"
"$python_bin" "$repo/reproducibility/protocols/validate_fig1_canonical_figure.py" \
  --canonical-root "$canonical" --figure-root "$root"

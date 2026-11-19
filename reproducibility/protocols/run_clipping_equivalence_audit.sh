#!/usr/bin/env bash
set -euo pipefail
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
data=/mnt/gs21/scratch/john7932/enformer/athaliana
py="${PHYTOFORMER_PYTHON:-/mnt/home/john7932/anaconda3/envs/enformer/bin/python}"
export MPLCONFIGDIR="${MPLCONFIGDIR:-/tmp/phytoformer_clip_equivalence_mpl}"
export XDG_CACHE_HOME="${XDG_CACHE_HOME:-/tmp/phytoformer_clip_equivalence_cache}"
mkdir -p "$MPLCONFIGDIR" "$XDG_CACHE_HOME"
exec "$py" "$repo/reproducibility/protocols/run_clipping_equivalence_audit.py" \
 --new-manifest "$repo/reproducibility/protocols/sumstat_scale_audit_20260827/final_targets_candidate/targets_sum_scale1.with_curated_descriptions.txt" \
 --old-manifest "$data/preprocess/tair10_targets_no_overlap/targets.txt" \
 --training-new "$repo/reproducibility/protocols/softclip_threshold_selection_sum_scale1_20260827/training_preclip_signal.float32.npy" \
 --training-old "$repo/reproducibility/protocols/softclip_threshold_selection_20260827/training_preclip_signal.float32.npy" \
 --test-old-preclip "$repo/reproducibility/protocols/clipping_audit_20260827/preclip_targets_test.float32.npy" \
 --splits "$data/preprocess/tair10_targets_no_overlap/sequences.bed" \
 --gff "$data/data/GCF_000001735.4_TAIR10.1_genomic_clean.gff" \
 --finetune-npz "$data/finetune/publication_evaluation_no_overlap_epoch26_job13425368_20260723T204000/predictions_and_targets.npz" \
 --human-predictions "$data/revalidation/figure1_human_zero_shot_20260826/human_test_predictions.float32.npy" \
 --human-metadata "$repo/preprocess/targets_human.txt" \
 --outdir "$repo/reproducibility/protocols/clipping_equivalence_audit_20260827" "$@"

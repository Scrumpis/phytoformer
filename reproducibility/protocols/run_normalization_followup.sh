#!/usr/bin/env bash
set -euo pipefail
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
data=/mnt/gs21/scratch/john7932/enformer/athaliana
py="${PYTHON_BIN:-/mnt/home/john7932/anaconda3/envs/enformer/bin/python}"
exec "$py" "$repo/reproducibility/protocols/audit_normalization_followup.py" \
 --data-root "$data/preprocess" \
 --targets "$data/preprocess/tair10_targets_no_overlap/targets.txt" \
 --raw-metadata "$data/preprocess/entrez/test_filtered_metadata.tsv" \
 --averaged-metadata "$data/preprocess/averaged_bws/averaged_metadata.tsv" \
 --training-tensor "$repo/reproducibility/protocols/softclip_threshold_selection_20260827/training_preclip_signal.float32.npy" \
 --sif "$data/singularity/basenji-preprocess.sif" \
 --output-dir "$repo/reproducibility/protocols/sumstat_scale_audit_20260827/normalization_followup" "$@"

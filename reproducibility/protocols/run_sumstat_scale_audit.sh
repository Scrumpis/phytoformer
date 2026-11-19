#!/usr/bin/env bash
set -euo pipefail
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
data="/mnt/gs21/scratch/john7932/enformer/athaliana"
python_bin="${PYTHON_BIN:-/mnt/home/john7932/anaconda3/envs/enformer/bin/python}"
exec "$python_bin" "$repo/reproducibility/protocols/audit_sumstat_scale.py" \
 --training-tensor "$repo/reproducibility/protocols/softclip_threshold_selection_20260827/training_preclip_signal.float32.npy" \
 --targets "$data/preprocess/tair10_targets_no_overlap/targets.txt" \
 --splits "$data/preprocess/tair10_targets_no_overlap/sequences.bed" \
 --averaged-metadata "$data/preprocess/averaged_bws/averaged_metadata.tsv" \
 --human-targets "$repo/preprocess/targets_human.txt" \
 --output-dir "$repo/reproducibility/protocols/sumstat_scale_audit_20260827" "$@"

#!/usr/bin/env bash
set -euo pipefail
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
base="$repo/reproducibility/protocols/softclip_threshold_selection_20260827"
data="/mnt/gs21/scratch/john7932/enformer/athaliana"
python_bin="${PYTHON_BIN:-/mnt/home/john7932/anaconda3/envs/enformer/bin/python}"
export MPLCONFIGDIR="${MPLCONFIGDIR:-/tmp/phytoformer_sparse_peak_mpl}"
mkdir -p "$MPLCONFIGDIR"
exec "$python_bin" "$repo/reproducibility/protocols/validate_sparse_peak_thresholds.py" \
  --training-tensor "$base/training_preclip_signal.float32.npy" \
  --track-metadata "$data/preprocess/tair10_targets_no_overlap/targets.txt" \
  --split-definitions "$data/preprocess/tair10_targets_no_overlap/sequences.bed" \
  --prior-thresholds "$base/softclip_thresholds.tsv" \
  --prior-per-track "$base/per_track_thresholds.tsv" \
  --tair10-gff "$data/data/GCF_000001735.4_TAIR10.1_genomic_clean.gff" \
  --output-dir "$base/sparse_peak_validation" "$@"

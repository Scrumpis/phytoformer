#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
python_bin="${PHYTOFORMER_PYTHON:-/mnt/home/john7932/anaconda3/envs/enformer/bin/python}"
metadata="${PHYTOFORMER_TARGETS:-/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap/targets.txt}"
splits="${PHYTOFORMER_SPLITS:-/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap/sequences.bed}"
outdir="${PHYTOFORMER_SOFTCLIP_OUTDIR:-${repo_root}/reproducibility/protocols/softclip_threshold_selection_20260827}"

export MPLCONFIGDIR="${MPLCONFIGDIR:-/tmp/phytoformer_softclip_threshold_mpl}"
export XDG_CACHE_HOME="${XDG_CACHE_HOME:-/tmp/phytoformer_softclip_threshold_cache}"

exec "${python_bin}" "${repo_root}/reproducibility/protocols/determine_softclip_thresholds.py" \
  --track-metadata "${metadata}" \
  --split-definitions "${splits}" \
  --output-dir "${outdir}" \
  "$@"

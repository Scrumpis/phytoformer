#!/usr/bin/env bash
# Standalone native Python only. This wrapper executes ONLY the explicit stage.
set -euo pipefail
repo=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer
sif=/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif
plant_root=/mnt/gs21/scratch/john7932/enformer/athaliana
hf_cache=/mnt/home/john7932/.cache/huggingface
if command -v apptainer >/dev/null 2>&1; then
  runtime=apptainer
else
  runtime=singularity
fi
exec "$runtime" exec --containall --cleanenv --nv \
  --env "CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0}" \
  --bind "$repo:$repo" \
  --bind "$plant_root:$plant_root:ro" \
  --bind "$hf_cache:$hf_cache:ro" \
  --bind "$sif:$sif:ro" \
  --pwd "$repo" "$sif" \
  python "$repo/publication_controls/canonical_scratch_20260909/launch.py" "$@"

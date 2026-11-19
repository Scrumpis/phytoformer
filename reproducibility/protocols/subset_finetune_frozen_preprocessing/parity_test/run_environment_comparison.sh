#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$root/../../../.." && pwd)"
parity_root="${PHYTOFORMER_PARITY_ROOT:-/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/conda_vs_singularity_parity}"
conda_python="${PHYTOFORMER_CONDA_PYTHON:-/mnt/home/john7932/anaconda3/envs/enformer/bin/python}"
sif="${PHYTOFORMER_SIF:-$repo/../enformer-pytorch.sif}"
mkdir -p "$parity_root/environment"
for path in "$parity_root/environment/conda.json" "$parity_root/environment/singularity_no_nv.json" "$parity_root/environment/singularity_nv.json"; do
  test ! -e "$path" || { echo "Refusing existing report: $path" >&2; exit 4; }
done
"$conda_python" "$root/environment_report.py" > "$parity_root/environment/conda.json"
singularity exec "$sif" python "$root/environment_report.py" > "$parity_root/environment/singularity_no_nv.json"
singularity exec --nv "$sif" python "$root/environment_report.py" > "$parity_root/environment/singularity_nv.json"
sha256sum "$sif" > "$parity_root/environment/singularity_image.sha256"
printf 'ENVIRONMENT REPORTS COMPLETE\n%s\n' "$parity_root/environment"

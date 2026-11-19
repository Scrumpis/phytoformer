#!/usr/bin/env bash
#SBATCH --job-name=phyto_frozen_probe
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=20
#SBATCH --gres=gpu:h200:1
#SBATCH --mem=300G
#SBATCH --time=02:00:00
#SBATCH --array=0-20
#SBATCH --output=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/logs/frozen_probe.%A_%a.out
#SBATCH --error=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/logs/frozen_probe.%A_%a.err

set -euo pipefail
repo="${PHYTOFORMER_REPO_ROOT:-${SLURM_SUBMIT_DIR:?Submit from the checkout root or set PHYTOFORMER_REPO_ROOT}}"
sizes=(1 2 4 8 16 32 64)
task="${SLURM_ARRAY_TASK_ID:?}"
per_assay="${sizes[$((task / 3))]}"
replicate=$((task % 3 + 1))
subset="tair10_targets_${per_assay}_rep${replicate}"

cd "$repo"
singularity exec --nv \
  /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif \
  env \
    PYTHON_BIN=/usr/bin/python \
    PHYTOFORMER_LINEAR_PROBE_OUTPUT_ROOT=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_frozen_preprocessing_linear_probes \
  bash reproducibility/protocols/subset_finetune_frozen_preprocessing/run_linear_probe.sh \
    --subset "$subset" --run-direct

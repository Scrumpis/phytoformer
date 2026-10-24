#!/usr/bin/env bash
set -euo pipefail
CONTROL_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON=/mnt/home/john7932/anaconda3/envs/enformer/bin/python
export MPLCONFIGDIR="${CONTROL_ROOT}/runs/matplotlib"
mkdir -p "${MPLCONFIGDIR}"
"${PYTHON}" "${CONTROL_ROOT}/scripts/prepare_manifest.py"
"${PYTHON}" -m pytest -q "${CONTROL_ROOT}/tests" | tee "${CONTROL_ROOT}/logs/pytest.log"
"${PYTHON}" -u "${CONTROL_ROOT}/scripts/run_controls.py" --permutations 100 | tee "${CONTROL_ROOT}/logs/run_controls.log"
"${PYTHON}" -m pytest -q "${CONTROL_ROOT}/tests" | tee -a "${CONTROL_ROOT}/logs/pytest.log"

# GPU full-model random control (replicate 1; collision-protected):
# bash publication_controls_20260727/scripts/run_random_rep.sh 1
# The first evaluation attempt failed before reading test data because the
# output directory had been pre-created. The corrected evaluator command is
# recorded verbatim in runs/random_full_model_rep1/train/stdout_stderr.log and
# its output in runs/random_full_model_rep1/evaluation.log.

# ---------------------------------------------------------------------------
# Full 176-track pretrained-versus-random controls
# ---------------------------------------------------------------------------
# Run these commands from the repository root inside a GPU-enabled H200 srun.
# Each launcher uses:
#   singularity exec --nv
#   /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif
# The launchers record the fully expanded, shell-escaped container command in
# each run's train/stdout_stderr.log or evaluation.log.
#
# Completed seed-42 random run and evaluation:
# bash publication_controls_20260727/scripts/run_random_all_176_to_early_stop.sh --attempt 2
# bash publication_controls_20260727/scripts/evaluate_random_all_176_attempt2.sh
#
# Seed 43, random initialization:
# bash publication_controls_20260727/scripts/run_full176_seed_pair.sh random 43
# bash publication_controls_20260727/scripts/evaluate_full176_seed_pair.sh random 43
#
# Seed 43, mammalian-pretrained initialization:
# bash publication_controls_20260727/scripts/run_full176_seed_pair.sh pretrained 43
# bash publication_controls_20260727/scripts/evaluate_full176_seed_pair.sh pretrained 43
#
# Seed 44, random initialization:
# bash publication_controls_20260727/scripts/run_full176_seed_pair.sh random 44
# bash publication_controls_20260727/scripts/evaluate_full176_seed_pair.sh random 44
#
# Seed 44, mammalian-pretrained initialization:
# bash publication_controls_20260727/scripts/run_full176_seed_pair.sh pretrained 44
# bash publication_controls_20260727/scripts/evaluate_full176_seed_pair.sh pretrained 44

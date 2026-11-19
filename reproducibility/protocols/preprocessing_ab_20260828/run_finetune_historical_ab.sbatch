#!/usr/bin/bash --login
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=20
#SBATCH --gres=gpu:h200:1
#SBATCH --mem=300G
#SBATCH --time=72:00:00
#SBATCH --job-name=phyto_ft_sum1_softclip

set -euo pipefail
REPO_ROOT="${PHYTOFORMER_REPO_ROOT:-${SLURM_SUBMIT_DIR:?Submit from the checkout root or set PHYTOFORMER_REPO_ROOT}}"
DATA_ROOT="/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap"
EXPERIMENT_ROOT="/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap"
CHECKPOINT="${EXPERIMENT_ROOT}/seed42/model.pth"
LOG="${EXPERIMENT_ROOT}/seed42.training.${SLURM_JOB_ID:?}.log"
PROVENANCE="${EXPERIMENT_ROOT}/seed42.provenance.${SLURM_JOB_ID}.txt"
TRAINER="${EXPERIMENT_ROOT}/historical_code/finetune_enformer.py"
TRAINING_UTILS="${EXPERIMENT_ROOT}/historical_code/training_utils.py"
BASE_REV="affe5713ae9017460706a44108289b13c5fee16c"
BASE_DIR="/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/${BASE_REV}"

for path in "${DATA_ROOT}/sequences.bed" "${DATA_ROOT}/targets.txt" "${DATA_ROOT}/statistics.json" "${TRAINER}" "${TRAINING_UTILS}" "${BASE_DIR}/pytorch_model.bin"; do
  [[ -s "${path}" ]] || { echo "Missing input: ${path}" >&2; exit 2; }
done
[[ -d "${EXPERIMENT_ROOT}/seed42" ]] || { echo "Prepared seed output directory missing" >&2; exit 2; }
[[ -z "$(find "${EXPERIMENT_ROOT}/seed42" -mindepth 1 -maxdepth 1 -print -quit)" ]] || {
  echo "Seed output directory is not empty" >&2; exit 3;
}
compgen -G "${DATA_ROOT}/tfrecords/train-*.tfr" >/dev/null || exit 2
compgen -G "${DATA_ROOT}/tfrecords/valid-*.tfr" >/dev/null || exit 2
printf '%s  %s\n' 99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c "${BASE_DIR}/pytorch_model.bin" | sha256sum -c --status
printf '%s  %s\n' b5e726248b593571cd983ecf11d2c041966a509ae5a4bc515e1c6d8318babfde "${TRAINER}" | sha256sum -c --status
printf '%s  %s\n' 2d3b628b28c30093feecb0c328536ad490289fbc62ed4341dda661e6f01c24a1 "${TRAINING_UTILS}" | sha256sum -c --status

module purge
module load Conda/3
eval "$(conda shell.bash hook)"
conda activate enformer
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONHASHSEED=42
python "${REPO_ROOT}/reproducibility/protocols/preprocessing_ab_20260828/validate_dataset.py" \
  --reference-root "/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap" \
  --data-root "${DATA_ROOT}" \
  --source-manifest "${REPO_ROOT}/reproducibility/protocols/sumstat_scale_audit_20260827/final_targets_candidate/targets_sum_scale1.with_curated_descriptions.txt" \
  --candidate-manifest "${REPO_ROOT}/reproducibility/protocols/preprocessing_ab_20260828/targets_sum_scale1_softclip_atac256_cage64_chip608.txt" \
  --records --fasta "/mnt/gs21/scratch/john7932/enformer/athaliana/data/GCF_000001735.4_TAIR10.1_genomic_clean.fa"
CMD=(python -u "${TRAINER}" --base_model "${BASE_DIR}"
  --train_glob "${DATA_ROOT}/tfrecords/train-*.tfr"
  --valid_glob "${DATA_ROOT}/tfrecords/valid-*.tfr"
  --save_path "${CHECKPOINT}" --num_tracks 176 --batch_size 2 --accum_steps 8
  --epochs 60 --patience 8 --min_delta 0.001 --warmup_steps 625 --jitter_bp 3 --seed 42)
printf -v CMD_TEXT '%q ' "${CMD[@]}"
{
  echo "historical_comparator_commit=d79f90330b7f2d068ed7c90c2244b85543630f2a"
  echo "command=${CMD_TEXT}"
  echo "dataset_root=${DATA_ROOT}"
  sha256sum "${DATA_ROOT}/sequences.bed" "${DATA_ROOT}/targets.txt" "${DATA_ROOT}/statistics.json" "${BASE_DIR}/pytorch_model.bin" "${TRAINER}"
  cat "${DATA_ROOT}/statistics.json"
} > "${PROVENANCE}"
srun "${CMD[@]}" 2>&1 | tee "${LOG}"

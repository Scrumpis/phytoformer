#!/usr/bin/bash --login
#SBATCH --time=157:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=80
#SBATCH --mem=300G
#SBATCH --job-name=phyto_sum1_softclip

set -euo pipefail

REPO_ROOT="${PHYTOFORMER_REPO_ROOT:-${SLURM_SUBMIT_DIR:?Submit from the checkout root or set PHYTOFORMER_REPO_ROOT}}"
OUTDIR="/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap"
REFERENCE="/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap"
MANIFEST="${REPO_ROOT}/reproducibility/protocols/preprocessing_ab_20260828/targets_sum_scale1_softclip_atac256_cage64_chip608.txt"
FASTA="/mnt/gs21/scratch/john7932/enformer/athaliana/data/GCF_000001735.4_TAIR10.1_genomic_clean.fa"
GAPS="/mnt/gs21/scratch/john7932/enformer/athaliana/data/gaps_tair10_clean.bed"
SIF="/mnt/gs21/scratch/john7932/enformer/athaliana/singularity/basenji-preprocess.sif"
VALIDATOR="${REPO_ROOT}/reproducibility/protocols/preprocessing_ab_20260828/validate_dataset.py"
LOG="${OUTDIR}.basenji_data.${SLURM_JOB_ID:?}.log"

[[ -d "${OUTDIR}" ]] || { echo "Prepared output directory missing: ${OUTDIR}" >&2; exit 2; }
[[ "$(find "${OUTDIR}" -mindepth 1 -maxdepth 1 -printf '%f\n' | sort)" == "sequences.bed" ]] || {
  echo "Output directory must contain only sequences.bed before preprocessing" >&2; exit 2;
}
[[ ! -e "${LOG}" ]] || { echo "Refusing to overwrite ${LOG}" >&2; exit 3; }
"/mnt/home/john7932/anaconda3/envs/enformer/bin/python" "${VALIDATOR}" --reference-root "${REFERENCE}" --data-root "${OUTDIR}" \
  --source-manifest "${REPO_ROOT}/reproducibility/protocols/sumstat_scale_audit_20260827/final_targets_candidate/targets_sum_scale1.with_curated_descriptions.txt" \
  --candidate-manifest "${MANIFEST}"

singularity exec --env PATH="/opt/basenji_minimal:${PATH}" "${SIF}" \
  python3 /opt/basenji_minimal/basenji_data.py --restart \
  -g "${GAPS}" -l 196608 --snap 128 --stride_train 196608 --stride_test 196608 \
  --crop 40960 --local -o "${OUTDIR}" -p 80 -t .1 -v .1 -w 128 \
  "${FASTA}" "${MANIFEST}" 2>&1 | tee "${LOG}"

"/mnt/home/john7932/anaconda3/envs/enformer/bin/python" "${VALIDATOR}" --reference-root "${REFERENCE}" --data-root "${OUTDIR}" \
  --source-manifest "${REPO_ROOT}/reproducibility/protocols/sumstat_scale_audit_20260827/final_targets_candidate/targets_sum_scale1.with_curated_descriptions.txt" \
  --candidate-manifest "${MANIFEST}" --records --fasta "${FASTA}"
sha256sum "${OUTDIR}/sequences.bed" "${OUTDIR}/targets.txt" "${OUTDIR}/statistics.json" "${OUTDIR}"/tfrecords/*.tfr

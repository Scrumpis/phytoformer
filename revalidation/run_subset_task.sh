#!/usr/bin/env bash
# Run one canonical no-overlap subset training or evaluation task.
set -euo pipefail

usage() {
  echo "Usage: $0 --stage train|evaluate --task-id 0..41 [--runtime conda|sif] [--dry-run]" >&2
}

STAGE=""
TASK_ID=""
RUNTIME="${SUBSET_RUNTIME:-conda}"
DRY_RUN=0
while (($#)); do
  case "$1" in
    --stage) STAGE="$2"; shift 2 ;;
    --task-id) TASK_ID="$2"; shift 2 ;;
    --runtime) RUNTIME="$2"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    *) usage; exit 2 ;;
  esac
done
[[ "${STAGE}" == train || "${STAGE}" == evaluate ]] || { usage; exit 2; }
[[ "${TASK_ID}" =~ ^([0-9]|[1-3][0-9]|4[01])$ ]] || { usage; exit 2; }
[[ "${RUNTIME}" == conda || "${RUNTIME}" == sif ]] || { usage; exit 2; }

REPO_ROOT="/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer"
BASELINE_COMMIT="4677389e85fa81c9e790501621a7f16509819c28"
DATA_ROOT="/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap"
SUBSET_ROOT="/mnt/gs21/scratch/john7932/enformer/athaliana/evaluation/subsets"
OUTPUT_ROOT="${SUBSET_PUBLICATION_ROOT:-/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subsets_no_overlap_20260723}"
BASE_MODEL="/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c"
BASE_MODEL_WEIGHTS="${BASE_MODEL}/pytorch_model.bin"
BASE_MODEL_SHA256="99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c"
SIF="/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif"
SIF_SHA256="3a254569d46feb279a6f644aadfd2c5aec44904f10da51b24c3af3b9bf0ed948"
# The completed no-overlap full-model run used this Conda interpreter.  The SIF
# remains selectable for reproducibility audits, but the runtime smoke test is
# intentionally mandatory: the current image fails its tfrecord/protobuf import
# and must not be used for publication runs until it is rebuilt.
CONDA_PYTHON="/mnt/home/john7932/anaconda3/envs/enformer/bin/python"
DATA_PREFLIGHT="${REPO_ROOT}/revalidation/validate_subset_dataset.py"
SIZES=(1 2 4 8 16 32 64)

cell=$((TASK_ID % 21))
per_assay="${SIZES[$((cell / 3))]}"
replicate=$((cell % 3 + 1))
model_type=finetuned
((TASK_ID >= 21)) && model_type=linear_probe
tracks=$((per_assay * 2))
name="tair10_targets_${per_assay}_rep${replicate}"
selected="${SUBSET_ROOT}/${name}.txt"
run_dir="${OUTPUT_ROOT}/${name}"
checkpoint="${run_dir}/${name}_${model_type}.pth"
checkpoint_hash="${checkpoint}.sha256"
status_dir="${OUTPUT_ROOT}/task_status"
task_stem="${STAGE}_task${TASK_ID}_${model_type}_${name}"
log="${status_dir}/${task_stem}.log"
provenance="${status_dir}/${task_stem}.provenance.tsv"
complete="${status_dir}/${task_stem}.complete"

for path in "${selected}" "${DATA_ROOT}/targets.txt" "${DATA_ROOT}/statistics.json" \
            "${DATA_ROOT}/sequences.bed" "${BASE_MODEL_WEIGHTS}" "${DATA_PREFLIGHT}"; do
  [[ -r "${path}" && -s "${path}" ]] || { echo "Missing input: ${path}" >&2; exit 3; }
done
if ((!DRY_RUN)); then
  "${CONDA_PYTHON}" "${DATA_PREFLIGHT}" \
    --data-root "${DATA_ROOT}" --subset-root "${SUBSET_ROOT}" \
    --expected-data-root "${DATA_ROOT}"
fi
if ((!DRY_RUN)); then
  printf '%s  %s\n' "${BASE_MODEL_SHA256}" "${BASE_MODEL_WEIGHTS}" |
    sha256sum --check --status || { echo "Base-model hash mismatch" >&2; exit 4; }
fi
indices="$("${CONDA_PYTHON}" "${REPO_ROOT}/revalidation/resolve_target_indices.py" \
  --parent "${DATA_ROOT}/targets.txt" --selected "${selected}")"
[[ "$(awk 'END{print NR-1}' "${selected}")" == "${tracks}" ]] ||
  { echo "Selected target count mismatch" >&2; exit 5; }

if [[ "${RUNTIME}" == conda ]]; then
  [[ -x "${CONDA_PYTHON}" ]] || { echo "Missing Conda Python: ${CONDA_PYTHON}" >&2; exit 6; }
  EXEC=("${CONDA_PYTHON}")
else
  [[ -r "${SIF}" && -s "${SIF}" ]] || { echo "Missing SIF: ${SIF}" >&2; exit 6; }
  printf '%s  %s\n' "${SIF_SHA256}" "${SIF}" | sha256sum --check --status ||
    { echo "SIF hash mismatch" >&2; exit 6; }
  EXEC=(singularity exec --nv --cleanenv -B /mnt:/mnt --pwd "${REPO_ROOT}"
    --env HF_HUB_OFFLINE=1,TRANSFORMERS_OFFLINE=1,PYTHONHASHSEED=42
    "${SIF}" python3)
fi

if [[ "${STAGE}" == train ]]; then
  if [[ "${model_type}" == finetuned ]]; then
    COMMAND=("${EXEC[@]}" -u "${REPO_ROOT}/finetune/finetune_enformer.py"
      --base_model "${BASE_MODEL}"
      --train_glob "${DATA_ROOT}/tfrecords/train-*.tfr"
      --valid_glob "${DATA_ROOT}/tfrecords/valid-*.tfr"
      --save_path "${checkpoint}" --input_num_tracks 176
      --num_tracks "${tracks}" --target_indices "${indices}"
      --batch_size 2 --accum_steps 8 --epochs 60 --patience 8
      --min_delta 0.001 --warmup_steps 625 --jitter_bp 3 --seed 42)
  else
    COMMAND=("${EXEC[@]}" -u "${REPO_ROOT}/finetune/eval_enformer.py"
      --baseline linear_probe --probe-only --save-probe-ckpt "${checkpoint}"
      --num-tracks "${tracks}" --input-num-tracks 176
      --target-indices "${indices}" --batch-size 2
      --train-glob "${DATA_ROOT}/tfrecords/train-*.tfr"
      --valid-glob "${DATA_ROOT}/tfrecords/valid-*.tfr"
      --test-glob "${DATA_ROOT}/tfrecords/test-*.tfr"
      --probe-steps 5000 --probe-lr 3e-4 --probe-weight-decay 1e-4
      --seed 42 --outdir "${run_dir}/probe_training_scratch")
  fi
else
  if ((DRY_RUN)); then
    checkpoint_sha256="DRY_RUN_CHECKPOINT_SHA256"
  else
    [[ -r "${checkpoint}" && -s "${checkpoint}" && -r "${checkpoint_hash}" ]] ||
      { echo "Validated checkpoint inputs are missing for task ${TASK_ID}" >&2; exit 7; }
    sha256sum --check --status "${checkpoint_hash}" ||
      { echo "Checkpoint hash validation failed" >&2; exit 7; }
    checkpoint_sha256="$(cut -d' ' -f1 "${checkpoint_hash}")"
  fi
  eval_dir="${run_dir}/publication_eval_${model_type}"
  COMMAND=("${EXEC[@]}" -u "${REPO_ROOT}/revalidation/evaluate_publication_checkpoint.py"
    --checkpoint "${checkpoint}"
    --checkpoint-sha256 "${checkpoint_sha256}"
    --base-model-dir "${BASE_MODEL}" --base-model-sha256 "${BASE_MODEL_SHA256}"
    --test-glob "${DATA_ROOT}/tfrecords/test-*.tfr"
    --statistics "${DATA_ROOT}/statistics.json"
    --sequences-bed "${DATA_ROOT}/sequences.bed"
    --targets "${DATA_ROOT}/targets.txt" --selected-targets "${selected}"
    --model-type "${model_type}" --outdir "${eval_dir}"
    --repo-root "${REPO_ROOT}" --batch-size 2 --seed 42 --rc-tta)
fi

printf -v command_text '%q ' "${COMMAND[@]}"
if ((DRY_RUN)); then
  printf 'task_id=%s\tstage=%s\tmodel_type=%s\tsubset_size=%s\treplicate=%s\tseed=42\tindices=%s\toutput=%s\tlog=%s\truntime=%s\n' \
    "${TASK_ID}" "${STAGE}" "${model_type}" "${tracks}" "${replicate}" \
    "${indices}" "${run_dir}" "${log}" "${RUNTIME}"
  printf 'command=%s\n' "${command_text}"
  exit 0
fi

"${EXEC[@]}" -c \
  'import torch, enformer_pytorch, tfrecord; assert torch.cuda.is_available(); print("runtime_smoke_gpu=" + torch.cuda.get_device_name(0))'

if [[ -e "${complete}" ]]; then
  grep -qx $'final_exit_status\t0' "${provenance}" ||
    { echo "Completion marker without successful provenance: ${complete}" >&2; exit 8; }
  if [[ "${STAGE}" == train ]]; then
    [[ -s "${checkpoint}" && -s "${checkpoint_hash}" ]] &&
      sha256sum --check --status "${checkpoint_hash}" ||
      { echo "Completed checkpoint no longer validates" >&2; exit 8; }
  fi
  echo "Task ${TASK_ID} already completed and validated; refusing to rerun."
  exit 0
fi
for path in "${provenance}" "${log}"; do
  [[ ! -e "${path}" ]] || {
    echo "Incomplete prior task output exists without completion marker: ${path}" >&2
    exit 9
  }
done
if [[ "${STAGE}" == train && -e "${checkpoint}" ]]; then
  echo "Checkpoint exists without a valid completion record: ${checkpoint}" >&2
  exit 9
fi
if [[ "${STAGE}" == evaluate && -e "${eval_dir}" ]]; then
  echo "Evaluation directory exists without a valid completion record: ${eval_dir}" >&2
  exit 9
fi

mkdir -p "${run_dir}" "${status_dir}"
start_time="$(date --iso-8601=seconds)"
{
  printf 'record_type\tpublication_subset_task\n'
  printf 'stage\t%s\n' "${STAGE}"
  printf 'task_id\t%s\n' "${TASK_ID}"
  printf 'model_type\t%s\n' "${model_type}"
  printf 'subset_size\t%s\n' "${tracks}"
  printf 'replicate\t%s\n' "${replicate}"
  printf 'seed\t42\n'
  printf 'selected_indices_zero_based\t%s\n' "${indices}"
  printf 'git_commit\t%s\n' "$(git -C "${REPO_ROOT}" rev-parse HEAD)"
  printf 'baseline_training_code_commit\t%s\n' "${BASELINE_COMMIT}"
  printf 'git_status_short\t%s\n' "$(git -C "${REPO_ROOT}" status --short | tr '\n' ';')"
  printf 'runtime\t%s\n' "${RUNTIME}"
  printf 'sif_path\t%s\n' "${SIF}"
  printf 'sif_sha256\t%s\n' "${SIF_SHA256}"
  printf 'python_executable\t%s\n' "${EXEC[*]}"
  printf 'slurm_job_id\t%s\n' "${SLURM_JOB_ID:-none}"
  printf 'slurm_array_task_id\t%s\n' "${SLURM_ARRAY_TASK_ID:-none}"
  printf 'start_time\t%s\n' "${start_time}"
  printf 'checkpoint\t%s\n' "${checkpoint}"
  printf 'output_root\t%s\n' "${OUTPUT_ROOT}"
  printf 'log\t%s\n' "${log}"
  printf 'command\t%s\n' "${command_text}"
} > "${provenance}"

finalize() {
  status=$?
  trap - EXIT
  {
    printf 'completion_time\t%s\n' "$(date --iso-8601=seconds)"
    printf 'final_exit_status\t%s\n' "${status}"
    if ((status == 0)) && [[ "${STAGE}" == train ]]; then
      if [[ -r "${checkpoint}" && -s "${checkpoint}" ]]; then
        sha256sum "${checkpoint}" > "${checkpoint_hash}"
        printf 'checkpoint_sha256\t%s\n' "$(cut -d' ' -f1 "${checkpoint_hash}")"
      else
        status=10
        printf 'adjusted_final_exit_status\t%s\n' "${status}"
      fi
    fi
  } >> "${provenance}"
  if ((status == 0)); then
    printf 'completed_at\t%s\n' "$(date --iso-8601=seconds)" > "${complete}"
  fi
  exit "${status}"
}
trap finalize EXIT

"${COMMAND[@]}" 2>&1 | tee "${log}"

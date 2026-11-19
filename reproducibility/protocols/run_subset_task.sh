#!/usr/bin/env bash
# Run one corrected publication subset task directly in the current shell.
set -euo pipefail

usage() {
  cat >&2 <<'EOF'
Usage: reproducibility/protocols/run_subset_task.sh
  --stage train|evaluate --task-id 0..41
  [--runtime conda|sif] [--output-root PATH]
  [--nonfinite-policy fail|recover-last-good]
  [--seed N] [--attempt-number 1..3] [--dry-run]
  [--learning-rate FLOAT] [--gradient-clip-max-norm FLOAT]
  [--amp-mode fp16|bf16|off]
  [--gradient-diagnostics boundary|every-microbatch]
  [--future-checkpoint]  Dry-run evaluation placeholder; ignore old acceptance.
  [--preflight-only]  Validate prerequisites and CUDA without creating files.
EOF
}

STAGE=""
TASK_ID=""
RUNTIME="${SUBSET_RUNTIME:-conda}"
OUTPUT_ROOT="${SUBSET_PUBLICATION_ROOT:-/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/manual_subset_grid_v1}"
NONFINITE_POLICY="recover-last-good"
DRY_RUN=0
FUTURE_CHECKPOINT=0
PREFLIGHT_ONLY=0
SEED=42
ATTEMPT_NUMBER=1
LEARNING_RATE="0.0001"
GRADIENT_CLIP_MAX_NORM="0.2"
GRADIENT_DIAGNOSTICS="every-microbatch"
AMP_MODE="fp16"
while (($#)); do
  case "$1" in
    --stage) STAGE="$2"; shift 2 ;;
    --task-id) TASK_ID="$2"; shift 2 ;;
    --runtime) RUNTIME="$2"; shift 2 ;;
    --output-root) OUTPUT_ROOT="$2"; shift 2 ;;
    --nonfinite-policy) NONFINITE_POLICY="$2"; shift 2 ;;
    --seed) SEED="$2"; shift 2 ;;
    --attempt-number) ATTEMPT_NUMBER="$2"; shift 2 ;;
    --learning-rate) LEARNING_RATE="$2"; shift 2 ;;
    --gradient-clip-max-norm) GRADIENT_CLIP_MAX_NORM="$2"; shift 2 ;;
    --gradient-diagnostics) GRADIENT_DIAGNOSTICS="$2"; shift 2 ;;
    --amp-mode) AMP_MODE="$2"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    --future-checkpoint) FUTURE_CHECKPOINT=1; shift ;;
    --preflight-only) PREFLIGHT_ONLY=1; shift ;;
    *) usage; exit 2 ;;
  esac
done
[[ "${STAGE}" == train || "${STAGE}" == evaluate ]] || { usage; exit 2; }
[[ "${TASK_ID}" =~ ^([0-9]|[1-3][0-9]|4[01])$ ]] || { usage; exit 2; }
[[ "${RUNTIME}" == conda || "${RUNTIME}" == sif ]] || { usage; exit 2; }
[[ "${NONFINITE_POLICY}" == fail || "${NONFINITE_POLICY}" == recover-last-good ]] ||
  { usage; exit 2; }
[[ "${SEED}" =~ ^[0-9]+$ ]] || { usage; exit 2; }
[[ "${ATTEMPT_NUMBER}" =~ ^[1-3]$ ]] || { usage; exit 2; }
[[ "${LEARNING_RATE}" =~ ^0?\.[0-9]+([eE]-?[0-9]+)?$ ]] ||
  { echo "Invalid learning rate: ${LEARNING_RATE}" >&2; exit 2; }
[[ "${GRADIENT_CLIP_MAX_NORM}" =~ ^[0-9]+(\.[0-9]+)?([eE]-?[0-9]+)?$ ]] ||
  { echo "Invalid gradient clip max norm: ${GRADIENT_CLIP_MAX_NORM}" >&2; exit 2; }
[[ "${GRADIENT_DIAGNOSTICS}" == boundary ||
   "${GRADIENT_DIAGNOSTICS}" == every-microbatch ]] ||
  { echo "Invalid gradient diagnostics mode: ${GRADIENT_DIAGNOSTICS}" >&2; exit 2; }
[[ "${AMP_MODE}" == fp16 || "${AMP_MODE}" == bf16 || "${AMP_MODE}" == off ]] ||
  { echo "Invalid AMP mode: ${AMP_MODE}; expected fp16, bf16, or off" >&2; exit 2; }
if ((FUTURE_CHECKPOINT)) &&
   { ((DRY_RUN == 0)) || [[ "${STAGE}" != "evaluate" ]]; }; then
  echo "--future-checkpoint requires --stage evaluate --dry-run" >&2
  exit 2
fi
if ((PREFLIGHT_ONLY)) && [[ "${STAGE}" != "train" ]]; then
  echo "--preflight-only requires --stage train" >&2
  exit 2
fi

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
BASELINE_COMMIT="4677389e85fa81c9e790501621a7f16509819c28"
DATA_ROOT="/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap"
SUBSET_ROOT="/mnt/gs21/scratch/john7932/enformer/athaliana/evaluation/subsets"
BASE_MODEL="/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c"
BASE_MODEL_WEIGHTS="${BASE_MODEL}/pytorch_model.bin"
BASE_MODEL_SHA256="99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c"
SIF="/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif"
SIF_SHA256="3a254569d46feb279a6f644aadfd2c5aec44904f10da51b24c3af3b9bf0ed948"
CONDA_PYTHON="/mnt/home/john7932/anaconda3/envs/enformer/bin/python"
DATA_PREFLIGHT="${REPO_ROOT}/reproducibility/protocols/validate_subset_dataset.py"
SIZES=(1 2 4 8 16 32 64)

cell=$((TASK_ID % 21))
per_assay="${SIZES[$((cell / 3))]}"
replicate=$((cell % 3 + 1))
model_type="finetuned"
((TASK_ID >= 21)) && model_type="linear_probe"
tracks=$((per_assay * 2))
name="tair10_targets_${per_assay}_rep${replicate}"
selected="${SUBSET_ROOT}/${name}.txt"
cell_dir="${OUTPUT_ROOT}/${name}/${model_type}"
if [[ "${STAGE}" == "train" ]]; then
  run_dir="${cell_dir}/attempts/attempt_${ATTEMPT_NUMBER}_seed${SEED}"
else
  accepted_manifest="${cell_dir}/accepted_attempt.tsv"
  if ((FUTURE_CHECKPOINT)) ||
     { ((DRY_RUN)) && [[ ! -s "${accepted_manifest}" ]]; }; then
    run_dir="${cell_dir}/attempts/ACCEPTED_ATTEMPT"
  else
    [[ -s "${accepted_manifest}" ]] ||
      { echo "No accepted attempt manifest: ${accepted_manifest}" >&2; exit 7; }
    run_dir="$(awk -F '\t' '$1=="attempt_dir"{print $2}' "${accepted_manifest}")"
    accepted_seed="$(awk -F '\t' '$1=="seed"{print $2}' "${accepted_manifest}")"
    accepted_attempt="$(awk -F '\t' '$1=="attempt_number"{print $2}' \
      "${accepted_manifest}")"
    [[ "${run_dir}" == "${cell_dir}/attempts/"* && -d "${run_dir}" ]] ||
      { echo "Invalid accepted attempt directory: ${run_dir}" >&2; exit 7; }
    [[ "${accepted_seed}" =~ ^[0-9]+$ &&
       "${accepted_attempt}" =~ ^[1-3]$ ]] ||
      { echo "Invalid accepted seed or attempt: ${accepted_manifest}" >&2; exit 7; }
    [[ "${SEED}" == "${accepted_seed}" &&
       "${ATTEMPT_NUMBER}" == "${accepted_attempt}" ]] ||
      { echo "Requested evaluation identity differs from accepted attempt" >&2; exit 7; }
  fi
fi
checkpoint="${run_dir}/${name}_${model_type}.pth"
checkpoint_hash="${checkpoint}.sha256"
checkpoint_metadata="${run_dir}/checkpoint_metadata.json"
training_summary="${run_dir}/training_summary.json"
diagnostics="${run_dir}/numerical_diagnostics.jsonl"
stage_dir="${run_dir}/${STAGE}"
log_stdout="${stage_dir}/stdout.log"
log_stderr="${stage_dir}/stderr.log"
provenance="${stage_dir}/provenance.tsv"
command_file="${stage_dir}/resolved_command.sh"
complete="${stage_dir}/complete.tsv"
recovered="${stage_dir}/recovered_from_nonfinite.tsv"
failed="${stage_dir}/failure.tsv"
lock="${stage_dir}.lock"
eval_dir="${cell_dir}/accepted_plotting_outputs"

required=(
  "${selected}" "${DATA_ROOT}/targets.txt" "${DATA_ROOT}/statistics.json"
  "${DATA_ROOT}/sequences.bed" "${BASE_MODEL_WEIGHTS}" "${DATA_PREFLIGHT}"
)
for path in "${required[@]}"; do
  [[ -r "${path}" && -s "${path}" ]] ||
    { echo "Missing or empty prerequisite: ${path}" >&2; exit 3; }
done
[[ -x "${CONDA_PYTHON}" ]] ||
  { echo "Missing canonical Conda Python: ${CONDA_PYTHON}" >&2; exit 3; }

indices="$("${CONDA_PYTHON}" "${REPO_ROOT}/reproducibility/protocols/resolve_target_indices.py" \
  --parent "${DATA_ROOT}/targets.txt" --selected "${selected}")"
[[ "$(awk 'END{print NR-1}' "${selected}")" == "${tracks}" ]] ||
  { echo "Selected target count mismatch" >&2; exit 4; }

if [[ "${RUNTIME}" == "conda" ]]; then
  EXEC=("${CONDA_PYTHON}")
else
  [[ -r "${SIF}" && -s "${SIF}" ]] ||
    { echo "Missing SIF: ${SIF}" >&2; exit 4; }
  EXEC=(singularity exec --nv --cleanenv -B /mnt:/mnt --pwd "${REPO_ROOT}"
    --env HF_HUB_OFFLINE=1,TRANSFORMERS_OFFLINE=1,PYTHONHASHSEED=42
    "${SIF}" python3)
fi

effective_amp_mode="${AMP_MODE}"
[[ "${model_type}" == linear_probe ]] && effective_amp_mode="not_applicable"
CUBLAS_WORKSPACE_CONFIG_VALUE="not_applicable"
PROCESS_EXEC=("${EXEC[@]}")
RUNTIME_CHECK_CODE='import torch, enformer_pytorch, tfrecord
assert torch.cuda.is_available()
print(torch.cuda.get_device_name(0))'
if [[ "${STAGE}" == "train" && "${model_type}" == "linear_probe" ]]; then
  CUBLAS_WORKSPACE_CONFIG_VALUE=":4096:8"
  if [[ "${RUNTIME}" == "conda" ]]; then
    PROCESS_EXEC=(env
      "CUBLAS_WORKSPACE_CONFIG=${CUBLAS_WORKSPACE_CONFIG_VALUE}"
      "${EXEC[@]}")
  else
    PROCESS_EXEC=(env
      "SINGULARITYENV_CUBLAS_WORKSPACE_CONFIG=${CUBLAS_WORKSPACE_CONFIG_VALUE}"
      "${EXEC[@]}")
  fi
  RUNTIME_CHECK_CODE='import os, torch, enformer_pytorch, tfrecord
assert torch.cuda.is_available()
assert os.environ.get("CUBLAS_WORKSPACE_CONFIG") in (":4096:8", ":16:8")
print(torch.cuda.get_device_name(0))'
fi

if [[ "${STAGE}" == "train" && "${model_type}" == "finetuned" ]]; then
  COMMAND=("${EXEC[@]}" -u "${REPO_ROOT}/finetune/finetune_enformer.py"
    --base_model "${BASE_MODEL}"
    --train_glob "${DATA_ROOT}/tfrecords/train-*.tfr"
    --valid_glob "${DATA_ROOT}/tfrecords/valid-*.tfr"
    --save_path "${checkpoint}" --input_num_tracks 176
    --num_tracks "${tracks}" --target_indices "${indices}"
    --batch_size 2 --accum_steps 8 --epochs 60 --patience 8
    --min_delta 0.001 --warmup_steps 625 --jitter_bp 3 --seed "${SEED}"
    --learning-rate "${LEARNING_RATE}"
    --gradient-clip-max-norm "${GRADIENT_CLIP_MAX_NORM}"
    --amp-mode "${AMP_MODE}" --amp-init-scale 65536 --amp-growth-factor 2
    --amp-backoff-factor 0.5 --amp-growth-interval 2000
    --amp-min-scale 1 --amp-max-consecutive-overflows 8
    --gradient-diagnostics "${GRADIENT_DIAGNOSTICS}"
    --diagnostics_path "${diagnostics}"
    --checkpoint_metadata_path "${checkpoint_metadata}"
    --training_summary_path "${training_summary}"
    --nonfinite-policy "${NONFINITE_POLICY}")
elif [[ "${STAGE}" == "train" ]]; then
  # Linear probes freeze the trunk, fail closed on nonfinite values, and save
  # the lowest finite validation-loss head within the fixed step budget.
  COMMAND=("${PROCESS_EXEC[@]}" -u "${REPO_ROOT}/finetune/eval_enformer.py"
    --baseline linear_probe --probe-only --save-probe-ckpt "${checkpoint}"
    --probe-metadata-path "${checkpoint_metadata}"
    --base-model "${BASE_MODEL}"
    --num-tracks "${tracks}" --input-num-tracks 176
    --target-indices "${indices}" --batch-size 2
    --train-glob "${DATA_ROOT}/tfrecords/train-*.tfr"
    --valid-glob "${DATA_ROOT}/tfrecords/valid-*.tfr"
    --test-glob "${DATA_ROOT}/tfrecords/test-*.tfr"
    --probe-steps 5000 --probe-lr 3e-4 --probe-weight-decay 1e-4
    --probe-validation-interval 200 --probe-shuffle-buffer 128
    --probe-train-reverse-complement
    --deterministic
    --seed "${SEED}" --outdir "${run_dir}/probe_training_scratch")
else
  if ((DRY_RUN)); then
    if ((FUTURE_CHECKPOINT)); then
      checkpoint_sha256="DRY_RUN_CHECKPOINT_SHA256"
    elif [[ -s "${checkpoint}" && -s "${checkpoint_hash}" ]] &&
       sha256sum --check --status "${checkpoint_hash}"; then
      checkpoint_sha256="$(cut -d' ' -f1 "${checkpoint_hash}")"
    else
      checkpoint_sha256="DRY_RUN_CHECKPOINT_SHA256"
    fi
  else
    [[ -s "${checkpoint}" && -s "${checkpoint_hash}" ]] ||
      { echo "No usable checkpoint for task ${TASK_ID}: ${checkpoint}" >&2; exit 7; }
    sha256sum --check --status "${checkpoint_hash}" ||
      { echo "Checkpoint hash verification failed: ${checkpoint}" >&2; exit 7; }
    checkpoint_sha256="$(cut -d' ' -f1 "${checkpoint_hash}")"
  fi
  COMMAND=("${EXEC[@]}" -u "${REPO_ROOT}/reproducibility/protocols/evaluate_publication_checkpoint.py"
    --checkpoint "${checkpoint}" --checkpoint-sha256 "${checkpoint_sha256}"
    --base-model-dir "${BASE_MODEL}" --base-model-sha256 "${BASE_MODEL_SHA256}"
    --test-glob "${DATA_ROOT}/tfrecords/test-*.tfr"
    --statistics "${DATA_ROOT}/statistics.json"
    --sequences-bed "${DATA_ROOT}/sequences.bed"
    --targets "${DATA_ROOT}/targets.txt" --selected-targets "${selected}"
    --model-type "${model_type}" --outdir "${eval_dir}"
    --repo-root "${REPO_ROOT}" --batch-size 2 --seed "${SEED}" --rc-tta
    --training-amp-mode "${effective_amp_mode}"
    --model-selection-statement
    "Checkpoint selected using training/validation information only; test metrics were not used for selection, tuning, early stopping, or training.")
fi

printf -v command_text '%q ' "${COMMAND[@]}"
amp_identity_matches() {
  local marker="$1"
  [[ "${model_type}" == linear_probe ]] ||
    grep -qx $'amp_mode\t'"${effective_amp_mode}" "${marker}"
}
if ((PREFLIGHT_ONLY)); then
  "${CONDA_PYTHON}" "${DATA_PREFLIGHT}" \
    --data-root "${DATA_ROOT}" --subset-root "${SUBSET_ROOT}" \
    --expected-data-root "${DATA_ROOT}" >/dev/null
  printf '%s  %s\n' "${BASE_MODEL_SHA256}" "${BASE_MODEL_WEIGHTS}" |
    sha256sum --check --status ||
    { echo "Base-model hash mismatch" >&2; exit 4; }
  if [[ "${RUNTIME}" == "sif" ]]; then
    printf '%s  %s\n' "${SIF_SHA256}" "${SIF}" |
      sha256sum --check --status ||
      { echo "SIF hash mismatch" >&2; exit 4; }
  fi
  "${PROCESS_EXEC[@]}" -c "${RUNTIME_CHECK_CODE}"
  printf 'Preflight passed: task=%s model_type=%s command=%s\n' \
    "${TASK_ID}" "${model_type}" "${command_text}"
  exit 0
fi
if ((DRY_RUN)); then
  printf 'task_id=%s\tstage=%s\tmodel_type=%s\ttracks=%s\treplicate=%s\tseed=%s\tattempt=%s\tindices=%s\toutput=%s\tcell_output=%s\toutput_root=%s\truntime=%s\tnonfinite_policy=%s\tamp_mode=%s' \
    "${TASK_ID}" "${STAGE}" "${model_type}" "${tracks}" "${replicate}" \
    "${SEED}" "${ATTEMPT_NUMBER}" "${indices}" "${run_dir}" "${cell_dir}" \
    "${OUTPUT_ROOT}" "${RUNTIME}" "${NONFINITE_POLICY}" "${effective_amp_mode}"
  if [[ "${model_type}" == "finetuned" ]]; then
    printf '\tlearning_rate=%s\tgradient_clip_max_norm=%s' \
      "${LEARNING_RATE}" "${GRADIENT_CLIP_MAX_NORM}"
  else
    printf '\tprobe_learning_rate=0.0003\tprobe_weight_decay=0.0001'
    printf '\tprobe_steps_maximum=5000\tprobe_validation_interval=200'
  printf '\tprobe_gradient_clip_max_norm=1.0'
  printf '\tcublas_workspace_config=%s' "${CUBLAS_WORKSPACE_CONFIG_VALUE}"
  fi
  printf '\n'
  printf 'command=%s\n' "${command_text}"
  exit 0
fi

if [[ -s "${complete}" ]] &&
   grep -qx $'status\tcomplete' "${complete}" &&
   grep -qx $'final_exit_status\t0' "${complete}" &&
   amp_identity_matches "${complete}"; then
  if [[ "${STAGE}" == "train" ]]; then
    [[ -s "${checkpoint}" && -s "${checkpoint_hash}" ]] &&
      sha256sum --check --status "${checkpoint_hash}" ||
      { echo "Completion marker has no verified checkpoint" >&2; exit 8; }
  else
    [[ -s "${eval_dir}/summary.json" && -s "${eval_dir}/provenance.json" ]] ||
      { echo "Evaluation completion marker has missing outputs" >&2; exit 8; }
  fi
  echo "Verified completed task; skipping: ${TASK_ID} ${STAGE}"
  exit 0
fi
if [[ "${STAGE}" == "train" && -s "${recovered}" ]] &&
   grep -qx $'status\trecovered_from_nonfinite' "${recovered}" &&
   grep -qx $'final_exit_status\t20' "${recovered}" &&
   grep -qx $'amp_mode\t'"${effective_amp_mode}" "${recovered}" &&
   [[ -s "${checkpoint}" && -s "${checkpoint_hash}" ]] &&
   sha256sum --check --status "${checkpoint_hash}"; then
  echo "Verified recovered training task; preserving and returning status 20."
  exit 20
fi
if [[ -e "${stage_dir}" || -e "${lock}" ]]; then
  echo "Partial or concurrent stage exists; refusing reuse: ${stage_dir}" >&2
  exit 9
fi
mkdir -p "${run_dir}"
if ! mkdir "${lock}" 2>/dev/null; then
  echo "Could not acquire exclusive output lock: ${lock}" >&2
  exit 9
fi
release_lock() { rmdir "${lock}" 2>/dev/null || true; }
terminal_marker_written=0
finalize_unexpected_exit() {
  local status=$?
  if ((terminal_marker_written == 0)); then
    {
      printf 'status\tfailure\n'
      printf 'final_exit_status\t%s\n' "${status}"
      printf 'completed_at\t%s\n' "$(date --iso-8601=seconds)"
      printf 'reason\tunexpected_exit_before_terminal_classification\n'
      printf 'amp_mode\t%s\n' "${effective_amp_mode}"
    } > "${failed}"
    if [[ -e "${provenance}" ]]; then
      {
        printf 'completion_time\t%s\n' "$(date --iso-8601=seconds)"
        printf 'final_exit_status\t%s\n' "${status}"
      } >> "${provenance}"
    fi
  fi
  release_lock
}
trap finalize_unexpected_exit EXIT

mkdir -p "${stage_dir}"
cp "${selected}" "${stage_dir}/selected_targets.tsv"
git -C "${REPO_ROOT}" diff --binary > "${stage_dir}/git_worktree.patch"
git -C "${REPO_ROOT}" ls-files --others --exclude-standard \
  > "${stage_dir}/git_untracked_files.txt"
printf '#!/usr/bin/env bash\n' > "${command_file}"
printf '%q ' "${COMMAND[@]}" >> "${command_file}"
printf '\n' >> "${command_file}"
chmod 0444 "${command_file}"

"${CONDA_PYTHON}" "${DATA_PREFLIGHT}" \
  --data-root "${DATA_ROOT}" --subset-root "${SUBSET_ROOT}" \
  --expected-data-root "${DATA_ROOT}" > "${stage_dir}/dataset_validation.json"
printf '%s  %s\n' "${BASE_MODEL_SHA256}" "${BASE_MODEL_WEIGHTS}" |
  sha256sum --check --status || { echo "Base-model hash mismatch" >&2; exit 4; }
if [[ "${RUNTIME}" == "sif" ]]; then
  printf '%s  %s\n' "${SIF_SHA256}" "${SIF}" |
    sha256sum --check --status || { echo "SIF hash mismatch" >&2; exit 4; }
fi
"${PROCESS_EXEC[@]}" -c "${RUNTIME_CHECK_CODE}" \
  > "${stage_dir}/gpu_runtime_check.txt"

{
  printf 'record_type\tpublication_subset_local_task\n'
  printf 'stage\t%s\n' "${STAGE}"
  printf 'task_id\t%s\n' "${TASK_ID}"
  printf 'model_type\t%s\n' "${model_type}"
  printf 'subset_size\t%s\n' "${tracks}"
  printf 'replicate\t%s\n' "${replicate}"
  printf 'seed\t%s\n' "${SEED}"
  printf 'attempt_number\t%s\n' "${ATTEMPT_NUMBER}"
  printf 'selected_indices_zero_based\t%s\n' "${indices}"
  printf 'selected_targets_path\t%s\n' "${selected}"
  printf 'data_root\t%s\n' "${DATA_ROOT}"
  printf 'output_root\t%s\n' "${OUTPUT_ROOT}"
  printf 'run_dir\t%s\n' "${run_dir}"
  printf 'git_branch\t%s\n' "$(git -C "${REPO_ROOT}" branch --show-current)"
  printf 'git_commit\t%s\n' "$(git -C "${REPO_ROOT}" rev-parse HEAD)"
  printf 'baseline_training_code_commit\t%s\n' "${BASELINE_COMMIT}"
  printf 'git_status_short\t%s\n' "$(git -C "${REPO_ROOT}" status --short | tr '\n' ';')"
  printf 'runtime\t%s\n' "${RUNTIME}"
  printf 'python_executable\t%s\n' "${PROCESS_EXEC[*]}"
  printf 'slurm_job_id_optional\t%s\n' "${SLURM_JOB_ID:-none}"
  printf 'slurm_array_task_id_optional\t%s\n' "${SLURM_ARRAY_TASK_ID:-none}"
  printf 'nonfinite_policy\t%s\n' "${NONFINITE_POLICY}"
  if [[ "${model_type}" == "finetuned" ]]; then
    printf 'learning_rate\t%s\n' "${LEARNING_RATE}"
    printf 'gradient_clip_max_norm\t%s\n' "${GRADIENT_CLIP_MAX_NORM}"
  fi
  printf 'gradient_diagnostics\t%s\n' "${GRADIENT_DIAGNOSTICS}"
  printf 'amp_mode\t%s\n' "${effective_amp_mode}"
  if [[ "${model_type}" == "linear_probe" ]]; then
    printf 'probe_steps_maximum\t5000\n'
    printf 'probe_validation_interval\t200\n'
    printf 'probe_learning_rate\t0.0003\n'
    printf 'probe_weight_decay\t0.0001\n'
    printf 'probe_gradient_clip_max_norm\t1.0\n'
    printf 'cublas_workspace_config\t%s\n' \
      "${CUBLAS_WORKSPACE_CONFIG_VALUE}"
    printf 'probe_shuffle_buffer\t128\n'
    printf 'probe_train_reverse_complement\ttrue\n'
    printf 'probe_deterministic_requested\ttrue\n'
    printf 'probe_selection_split\tvalidation\n'
    printf 'probe_selection_metric\tpoisson_nll\n'
  fi
  printf 'start_time\t%s\n' "$(date --iso-8601=seconds)"
  printf 'checkpoint\t%s\n' "${checkpoint}"
  printf 'resolved_command_file\t%s\n' "${command_file}"
  printf 'command\t%s\n' "${command_text}"
  sha256sum "${DATA_ROOT}/statistics.json" "${DATA_ROOT}/sequences.bed" \
    "${DATA_ROOT}/targets.txt" "${selected}" "${DATA_ROOT}"/tfrecords/*.tfr |
    sed 's/^/input_sha256\t/'
  sha256sum "${REPO_ROOT}/finetune/finetune_enformer.py" \
    "${REPO_ROOT}/finetune/eval_enformer.py" \
    "${REPO_ROOT}/reproducibility/protocols/evaluate_publication_checkpoint.py" \
    "${REPO_ROOT}/reproducibility/protocols/run_subset_task.sh" |
    sed 's/^/code_sha256\t/'
} > "${provenance}"
{
  uname -a
  "${EXEC[@]}" --version
  "${EXEC[@]}" -m pip freeze
} > "${stage_dir}/environment_packages.txt" 2>&1
if command -v nvidia-smi >/dev/null; then
  nvidia-smi -q > "${stage_dir}/nvidia_smi_q.txt"
fi

set +e
"${COMMAND[@]}" > >(tee "${log_stdout}") 2> >(tee "${log_stderr}" >&2)
status=$?
set -e

{
  printf 'completion_time\t%s\n' "$(date --iso-8601=seconds)"
  printf 'command_exit_status\t%s\n' "${status}"
} >> "${provenance}"

if [[ "${STAGE}" == "train" && ( "${status}" -eq 0 || "${status}" -eq 20 ) ]]; then
  [[ -s "${checkpoint}" ]] ||
    { echo "Training returned ${status} without a checkpoint" >&2; status=10; }
  if [[ -s "${checkpoint}" ]]; then
    sha256sum "${checkpoint}" > "${checkpoint_hash}"
    printf 'checkpoint_sha256\t%s\n' "$(cut -d' ' -f1 "${checkpoint_hash}")" \
      >> "${provenance}"
  fi
fi
if [[ "${STAGE}" == "train" && "${model_type}" == "linear_probe" &&
      "${status}" -eq 0 ]]; then
  if [[ ! -s "${checkpoint_metadata}" ]] ||
     ! "${CONDA_PYTHON}" - "${checkpoint_metadata}" "${checkpoint}" <<'PY'
import hashlib
import json
import math
import sys
from pathlib import Path

metadata_path, checkpoint_path = Path(sys.argv[1]), Path(sys.argv[2])
metadata = json.loads(metadata_path.read_text())
digest = hashlib.sha256(checkpoint_path.read_bytes()).hexdigest()
valid = (
    metadata.get("record_type") == "validation_selected_linear_probe_checkpoint"
    and isinstance(metadata.get("selected_optimizer_step"), int)
    and 1 <= metadata["selected_optimizer_step"] <= 5000
    and math.isfinite(metadata.get("validation_poisson_nll", float("nan")))
    and metadata.get("seed") == 42
    and metadata.get("probe_steps_maximum") == 5000
    and metadata.get("probe_validation_interval") == 200
    and metadata.get("probe_learning_rate") == 3e-4
    and metadata.get("probe_weight_decay") == 1e-4
    and metadata.get("probe_reverse_complement") is True
    and metadata.get("probe_shuffle_buffer") == 128
    and metadata.get("test_used_for_selection") is False
    and metadata.get("checkpoint_sha256") == digest
)
raise SystemExit(0 if valid else 1)
PY
  then
    echo "Linear-probe validation-selection metadata is missing or invalid" >&2
    status=13
  fi
fi
if [[ "${STAGE}" == "train" && "${model_type}" == "finetuned" &&
      "${status}" -eq 0 ]] &&
   { [[ ! -s "${training_summary}" ]] ||
     ! grep -q '"status": "clean_complete"' "${training_summary}"; }; then
  echo "Fine-tuning exited zero without a clean training summary" >&2
  status=12
fi

if ((status == 0)); then
  {
    printf 'status\tcomplete\n'
    printf 'final_exit_status\t0\n'
    printf 'completed_at\t%s\n' "$(date --iso-8601=seconds)"
    printf 'amp_mode\t%s\n' "${effective_amp_mode}"
  } > "${complete}"
elif [[ "${STAGE}" == "train" && "${status}" -eq 20 &&
        -s "${training_summary}" ]] &&
     grep -q '"status": "recovered_from_nonfinite"' "${training_summary}"; then
  {
    printf 'status\trecovered_from_nonfinite\n'
    printf 'final_exit_status\t20\n'
    printf 'completed_at\t%s\n' "$(date --iso-8601=seconds)"
    printf 'amp_mode\t%s\n' "${effective_amp_mode}"
  } > "${recovered}"
else
  {
    printf 'status\tfailure\n'
    printf 'final_exit_status\t%s\n' "${status}"
    printf 'completed_at\t%s\n' "$(date --iso-8601=seconds)"
    printf 'amp_mode\t%s\n' "${effective_amp_mode}"
  } > "${failed}"
fi

printf 'final_exit_status\t%s\n' "${status}" >> "${provenance}"
terminal_marker_written=1
exit "${status}"

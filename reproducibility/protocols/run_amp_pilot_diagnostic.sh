#!/usr/bin/env bash
# Run one short numerical diagnostic for the fixed two-track pilot.
set -euo pipefail

usage() {
  cat >&2 <<'EOF'
Usage: reproducibility/protocols/run_amp_pilot_diagnostic.sh --variant NAME [--plan]

Variants:
  fp16-current-reproduce   Same first 8 micro-batches, initial scale 65536
  fp16-low-fixed           FP16, initial scale 1024, no growth during short run
  fp16-low-dynamic         FP16, initial scale 1024, eight optimizer updates
  fp32                     Autocast and GradScaler disabled, one update
  bf16                     BF16 autocast without GradScaler, one update
  fp16-current-reordered   Scale 65536, reverse TFRecord file order, one update
EOF
}

VARIANT=""
PLAN=0
while (($#)); do
  case "$1" in
    --variant) VARIANT="$2"; shift 2 ;;
    --plan|--dry-run) PLAN=1; shift ;;
    *) usage; exit 2 ;;
  esac
done

case "${VARIANT}" in
  fp16-current-reproduce)
    AMP_ARGS=(--amp-mode fp16 --amp-init-scale 65536
      --amp-growth-interval 2000 --max-optimizer-steps 1
      --train-order sequential)
    ;;
  fp16-low-fixed)
    AMP_ARGS=(--amp-mode fp16 --amp-init-scale 1024
      --amp-growth-interval 1000000000 --max-optimizer-steps 1
      --train-order sequential)
    ;;
  fp16-low-dynamic)
    AMP_ARGS=(--amp-mode fp16 --amp-init-scale 1024
      --amp-growth-interval 2000 --max-optimizer-steps 8
      --train-order sequential)
    ;;
  fp32)
    AMP_ARGS=(--amp-mode off --max-optimizer-steps 1
      --train-order sequential)
    ;;
  bf16)
    AMP_ARGS=(--amp-mode bf16 --max-optimizer-steps 1
      --train-order sequential)
    ;;
  fp16-current-reordered)
    AMP_ARGS=(--amp-mode fp16 --amp-init-scale 65536
      --amp-growth-interval 2000 --max-optimizer-steps 1
      --train-order reverse-files)
    ;;
  *) usage; exit 2 ;;
esac

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PYTHON="/mnt/home/john7932/anaconda3/envs/enformer/bin/python"
DATA_ROOT="/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap"
SUBSET_ROOT="/mnt/gs21/scratch/john7932/enformer/athaliana/evaluation/subsets"
BASE_MODEL="/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c"
BASE_WEIGHTS="${BASE_MODEL}/pytorch_model.bin"
BASE_SHA256="99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c"
OUTPUT_ROOT="/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/pilot_amp_diagnostics_20260724"
OUTDIR="${OUTPUT_ROOT}/${VARIANT}"
SELECTED="${SUBSET_ROOT}/tair10_targets_1_rep1.txt"

COMMAND=("${PYTHON}" -u "${REPO_ROOT}/finetune/finetune_enformer.py"
  --base_model "${BASE_MODEL}"
  --train_glob "${DATA_ROOT}/tfrecords/train-*.tfr"
  --valid_glob "${DATA_ROOT}/tfrecords/valid-*.tfr"
  --save_path "${OUTDIR}/diagnostic_only_unused_checkpoint.pth"
  --input_num_tracks 176 --num_tracks 2 --target_indices 105,32
  --batch_size 2 --accum_steps 8 --epochs 60 --patience 8
  --min_delta 0.001 --warmup_steps 625 --jitter_bp 3 --seed 42
  --gradient-diagnostics every-microbatch
  --diagnostics_path "${OUTDIR}/numerical_diagnostics.jsonl"
  --checkpoint_metadata_path "${OUTDIR}/checkpoint_metadata.json"
  --training_summary_path "${OUTDIR}/training_summary.json"
  --nonfinite-policy fail
  "${AMP_ARGS[@]}")

printf -v command_text '%q ' "${COMMAND[@]}"
if ((PLAN)); then
  printf 'variant=%s\noutput=%s\ncommand=%s\n' \
    "${VARIANT}" "${OUTDIR}" "${command_text}"
  exit 0
fi

required=(
  "${PYTHON}" "${BASE_WEIGHTS}" "${DATA_ROOT}/statistics.json"
  "${DATA_ROOT}/sequences.bed" "${DATA_ROOT}/targets.txt" "${SELECTED}"
  "${REPO_ROOT}/finetune/finetune_enformer.py"
)
for path in "${required[@]}"; do
  [[ -e "${path}" && -r "${path}" ]] ||
    { echo "Missing prerequisite: ${path}" >&2; exit 3; }
done
[[ ! -e "${OUTDIR}" ]] ||
  { echo "Refusing to overwrite diagnostic output: ${OUTDIR}" >&2; exit 4; }
mkdir -p "${OUTDIR}"

printf '%s  %s\n' "${BASE_SHA256}" "${BASE_WEIGHTS}" |
  sha256sum --check --status || { echo "Base-model hash mismatch" >&2; exit 5; }
"${PYTHON}" "${REPO_ROOT}/reproducibility/protocols/validate_subset_dataset.py" \
  --data-root "${DATA_ROOT}" --subset-root "${SUBSET_ROOT}" \
  --expected-data-root "${DATA_ROOT}" > "${OUTDIR}/dataset_validation.json"
"${PYTHON}" -c \
  'import torch; assert torch.cuda.is_available(); print(torch.cuda.get_device_name(0))' \
  > "${OUTDIR}/gpu_runtime_check.txt"

printf '#!/usr/bin/env bash\n' > "${OUTDIR}/resolved_command.sh"
printf '%q ' "${COMMAND[@]}" >> "${OUTDIR}/resolved_command.sh"
printf '\n' >> "${OUTDIR}/resolved_command.sh"
chmod 0444 "${OUTDIR}/resolved_command.sh"
{
  printf 'record_type\tpublication_amp_diagnostic\n'
  printf 'variant\t%s\n' "${VARIANT}"
  printf 'seed\t42\n'
  printf 'selected_indices_zero_based\t105,32\n'
  printf 'effective_batch_size\t16\n'
  printf 'git_branch\t%s\n' "$(git -C "${REPO_ROOT}" branch --show-current)"
  printf 'git_commit\t%s\n' "$(git -C "${REPO_ROOT}" rev-parse HEAD)"
  printf 'git_status_short\t%s\n' "$(git -C "${REPO_ROOT}" status --short | tr '\n' ';')"
  printf 'start_time\t%s\n' "$(date --iso-8601=seconds)"
  printf 'output_directory\t%s\n' "${OUTDIR}"
  printf 'command\t%s\n' "${command_text}"
  sha256sum "${DATA_ROOT}/statistics.json" "${DATA_ROOT}/sequences.bed" \
    "${DATA_ROOT}/targets.txt" "${SELECTED}" \
    "${DATA_ROOT}"/tfrecords/train-*.tfr |
    sed 's/^/input_sha256\t/'
  sha256sum "${REPO_ROOT}/finetune/finetune_enformer.py" |
    sed 's/^/code_sha256\t/'
} > "${OUTDIR}/provenance.tsv"
{
  uname -a
  "${PYTHON}" --version
  "${PYTHON}" -m pip freeze
} > "${OUTDIR}/environment_packages.txt" 2>&1
if command -v nvidia-smi >/dev/null; then
  nvidia-smi -q > "${OUTDIR}/nvidia_smi_q.txt"
fi

set +e
"${COMMAND[@]}" > >(tee "${OUTDIR}/stdout.log") \
  2> >(tee "${OUTDIR}/stderr.log" >&2)
status=$?
set -e
{
  printf 'completion_time\t%s\n' "$(date --iso-8601=seconds)"
  printf 'final_exit_status\t%s\n' "${status}"
} >> "${OUTDIR}/provenance.tsv"
{
  printf 'status\t%s\n' "$([[ "${status}" -eq 0 ]] && echo diagnostic_complete || echo diagnostic_failure)"
  printf 'final_exit_status\t%s\n' "${status}"
  printf 'completed_at\t%s\n' "$(date --iso-8601=seconds)"
} > "${OUTDIR}/terminal_status.tsv"

echo "Diagnostic output directory:"
echo "${OUTDIR}"
exit "${status}"

#!/usr/bin/env bash
set -euo pipefail
trap 'status=$?; echo "ERROR: ${BASH_SOURCE[0]} failed at line ${LINENO} with exit ${status}" >&2; exit "${status}"' ERR

repo=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer
  new_data=/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap
  experiment="${PHYTOFORMER_EXPERIMENT:-/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100}"
  max_epochs="${PHYTOFORMER_EPOCHS:-100}"
  base_revision=affe5713ae9017460706a44108289b13c5fee16c
  base_model=/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/$base_revision
  reference=/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap
  fasta=/mnt/gs21/scratch/john7932/enformer/athaliana/data/GCF_000001735.4_TAIR10.1_genomic_clean.fa
  source_manifest="$repo/revalidation/sumstat_scale_audit_20260827/final_targets_candidate/targets_sum_scale1.with_curated_descriptions.txt"
  candidate_manifest="$repo/revalidation/preprocessing_ab_20260828/targets_sum_scale1_softclip_atac256_cage64_chip608.txt"
  validator="$repo/revalidation/preprocessing_ab_20260828/validate_dataset.py"

  if [[ ! "$max_epochs" =~ ^[1-9][0-9]*$ ]]; then
    echo "ERROR: PHYTOFORMER_EPOCHS must be a positive integer, got: $max_epochs" >&2
    exit 2
  fi

  cd "$repo"

  echo "Checking GPU allocation..."
  nvidia-smi
  test -n "${CUDA_VISIBLE_DEVICES:-}"
  echo "CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES"

  echo "Checking validated dataset inputs..."
  test -s "$new_data/sequences.bed"
  test -s "$new_data/targets.txt"
  test -s "$new_data/statistics.json"
  test -s "$new_data/tfrecords/train-0.tfr"
  test -s "$new_data/tfrecords/train-1.tfr"
  test -s "$new_data/tfrecords/valid-0.tfr"
  test -s "$new_data/tfrecords/test-0.tfr"

  printf '%s  %s\n' \
    ddacc644a52006574df2d0182c13079e28d15b76b5721b9b37151c816fd682a0 \
    "$new_data/sequences.bed" |
    sha256sum -c

  printf '%s  %s\n' \
    90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d \
    "$new_data/targets.txt" |
    sha256sum -c

  printf '%s  %s\n' \
    d56584cf1c28dff4ac283c20a056d86e2c666d40443b6dfcabadf6e5722b09f5 \
    "$new_data/statistics.json" |
    sha256sum -c

  printf '%s  %s\n' \
    71940734112e766331da17cfb9e92b01ee493d4eec81ec8c4bc97c30640509b1 \
    "$new_data/tfrecords/train-0.tfr" |
    sha256sum -c

  printf '%s  %s\n' \
    8c4cab4fbd7551a31cd06a62fa0e6e639e50ccc5a863b469cf03c17eb211977e \
    "$new_data/tfrecords/train-1.tfr" |
    sha256sum -c

  printf '%s  %s\n' \
    66eb87b0e11cb93822b2c70931a5af2bd65fa52b3a084cd0b8fdc443363c1600 \
    "$new_data/tfrecords/valid-0.tfr" |
    sha256sum -c

  printf '%s  %s\n' \
    04f30a43dad957dff541cb68055a4a637db653c5f70bfd9d96e4edf6d8f7bfc0 \
    "$new_data/tfrecords/test-0.tfr" |
    sha256sum -c

  echo "Preparing isolated experiment directory..."
  if [[ ! -e "$experiment" ]]; then
    mkdir "$experiment"
  elif [[ ! -d "$experiment" ]]; then
    echo "ERROR: experiment path exists but is not a directory: $experiment" >&2
    exit 3
  fi

  mkdir -p "$experiment/historical_code" "$experiment/seed42"

  # A prior preflight is safely resumable only if no training output exists.
  if find "$experiment/seed42" -mindepth 1 -maxdepth 1 -print -quit | grep -q .; then
    echo "ERROR: seed42 already contains output; refusing to overwrite or resume training" >&2
    find "$experiment/seed42" -mindepth 1 -maxdepth 1 -printf '  %f\n' >&2
    exit 3
  fi
  if compgen -G "$experiment/seed42.training.*.log" >/dev/null || \
     compgen -G "$experiment/seed42.provenance.*.txt" >/dev/null; then
    echo "ERROR: prior log/provenance exists; refusing to overwrite or mix runs" >&2
    exit 3
  fi

  if [[ ! -e "$experiment/historical_code/finetune_enformer.py" ]]; then
    git show \
      d79f90330b7f2d068ed7c90c2244b85543630f2a:finetune/finetune_enformer.py \
      > "$experiment/historical_code/finetune_enformer.py"
  fi

  if [[ ! -e "$experiment/historical_code/training_utils.py" ]]; then
    git show \
      d79f90330b7f2d068ed7c90c2244b85543630f2a:finetune/training_utils.py \
      > "$experiment/historical_code/training_utils.py"
  fi

  printf '%s  %s\n' \
    b5e726248b593571cd983ecf11d2c041966a509ae5a4bc515e1c6d8318babfde \
    "$experiment/historical_code/finetune_enformer.py" |
    sha256sum -c

  printf '%s  %s\n' \
    2d3b628b28c30093feecb0c328536ad490289fbc62ed4341dda661e6f01c24a1 \
    "$experiment/historical_code/training_utils.py" |
    sha256sum -c

  printf '%s  %s\n' \
    99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c \
    "$base_model/pytorch_model.bin" |
    sha256sum -c

  echo "Activating Enformer environment..."
  module purge
  module load Conda/3
  eval "$(conda shell.bash hook)"
  conda activate enformer

  export HF_HUB_OFFLINE=1
  export TRANSFORMERS_OFFLINE=1
  export PYTHONHASHSEED=42

  python - <<'PY'
import torch
print(f"PyTorch: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA devices: {torch.cuda.device_count()}")
if not torch.cuda.is_available():
    raise SystemExit("ERROR: CUDA is not available")
print(f"GPU: {torch.cuda.get_device_name(0)}")
PY

  echo "Running final leakage and TFRecord validation..."
  python "$validator" \
    --reference-root "$reference" \
    --data-root "$new_data" \
    --source-manifest "$source_manifest" \
    --candidate-manifest "$candidate_manifest" \
    --records \
    --fasta "$fasta"

  if [[ "${PHYTOFORMER_PREFLIGHT_ONLY:-0}" == "1" ]]; then
    echo "Running exact historical-trainer zero-epoch GPU smoke test..."
    smoke_dir="$(mktemp -d /tmp/phytoformer-newpreprocess-smoke.XXXXXX)"
    smoke_checkpoint="$smoke_dir/model.pth"
    python -u "$experiment/historical_code/finetune_enformer.py" \
      --base_model "$base_model" \
      --train_glob "$new_data/tfrecords/train-*.tfr" \
      --valid_glob "$new_data/tfrecords/valid-*.tfr" \
      --save_path "$smoke_checkpoint" \
      --num_tracks 176 \
      --batch_size 2 \
      --accum_steps 8 \
      --epochs 0 \
      --patience 8 \
      --min_delta 0.001 \
      --warmup_steps 625 \
      --jitter_bp 3 \
      --seed 42
    if [[ -e "$smoke_checkpoint" ]]; then
      echo "ERROR: zero-epoch smoke test unexpectedly wrote a checkpoint: $smoke_checkpoint" >&2
      exit 4
    fi
    rmdir "$smoke_dir"
    echo "PREFLIGHT COMPLETE: dataset, code, environment, GPU, model load, TFRecord decode, and first forward pass succeeded"
    exit 0
  fi

  trainer="$experiment/historical_code/finetune_enformer.py"
  checkpoint="$experiment/seed42/model.pth"
  run_stamp="$(date +%Y%m%dT%H%M%S%z)"
  training_log="$experiment/seed42.training.${run_stamp}.log"
  provenance="$experiment/seed42.provenance.${run_stamp}.txt"

  test ! -e "$checkpoint"
  test ! -e "$training_log"
  test ! -e "$provenance"

  {
    echo "started_at=$(date --iso-8601=seconds)"
    echo "hostname=$(hostname)"
    echo "slurm_job_id=${SLURM_JOB_ID:-NONE}"
    echo "cuda_visible_devices=${CUDA_VISIBLE_DEVICES:-UNSET}"
    echo "repository=$repo"
    echo "git_branch=$(git branch --show-current)"
    echo "git_commit=$(git rev-parse HEAD)"
    echo "historical_trainer_commit=d79f90330b7f2d068ed7c90c2244b85543630f2a"
    echo "dataset=$new_data"
    echo "train_glob=$new_data/tfrecords/train-*.tfr"
    echo "valid_glob=$new_data/tfrecords/valid-*.tfr"
    echo "num_tracks=176"
    echo "max_epochs=$max_epochs"
    echo "base_model=$base_model"
    sha256sum \
      "$trainer" \
      "$experiment/historical_code/training_utils.py" \
      "$base_model/pytorch_model.bin" \
      "$new_data/sequences.bed" \
      "$new_data/targets.txt" \
      "$new_data/statistics.json" \
      "$new_data"/tfrecords/*.tfr
    cat "$new_data/statistics.json"
  } > "$provenance"

  echo "Starting fine-tuning..."
  echo "Training log: $training_log"
  echo "Checkpoint: $checkpoint"

  python -u "$trainer" \
    --base_model "$base_model" \
    --train_glob "$new_data/tfrecords/train-*.tfr" \
    --valid_glob "$new_data/tfrecords/valid-*.tfr" \
    --save_path "$checkpoint" \
    --num_tracks 176 \
    --batch_size 2 \
    --accum_steps 8 \
    --epochs "$max_epochs" \
    --patience 8 \
    --min_delta 0.001 \
    --warmup_steps 625 \
    --jitter_bp 3 \
    --seed 42 2>&1 |
    tee "$training_log"

  test -s "$checkpoint"

  {
    echo "completed_at=$(date --iso-8601=seconds)"
    sha256sum "$checkpoint" "$training_log"
  } >> "$provenance"

  echo
  echo "FINE-TUNING COMPLETED"
  echo "Checkpoint: $checkpoint"
  echo "Training log: $training_log"
  echo "Provenance: $provenance"
  sha256sum "$checkpoint"

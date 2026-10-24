#!/usr/bin/env bash
set -euo pipefail
umask 002

[[ $# -eq 2 ]] || { echo "usage: $0 random|pretrained 43|44" >&2; exit 2; }
initialization="$1"
seed="$2"
[[ "$initialization" == "random" || "$initialization" == "pretrained" ]] || {
  echo "initialization must be random or pretrained" >&2; exit 2;
}
[[ "$seed" == "43" || "$seed" == "44" ]] || {
  echo "seed must be 43 or 44" >&2; exit 2;
}

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd "$root/.." && pwd)"
run="$root/runs/${initialization}_full_model_all_176_seed${seed}"
checkpoint="$run/train/${initialization}_all_176_seed${seed}.pth"
outdir="$run/evaluation"
log="$run/evaluation.log"
image="/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif"
python_bin="/mnt/home/john7932/anaconda3/envs/enformer/bin/python"
base="/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c"
data="/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap"

[[ -s "$checkpoint" ]] || { echo "missing checkpoint: $checkpoint" >&2; exit 3; }
[[ ! -e "$outdir" ]] || { echo "refusing existing output: $outdir" >&2; exit 4; }
[[ ! -e "$log" ]] || { echo "refusing existing log: $log" >&2; exit 4; }
checkpoint_sha="$(sha256sum "$checkpoint" | cut -d' ' -f1)"
grep -Fq "[INFO] Early stopping triggered." "$run/train/stdout_stderr.log" || {
  echo "training log does not prove genuine early stopping" >&2; exit 5;
}

if [[ "$initialization" == "random" ]]; then
  selection_statement="Random initialization; all 176 Arabidopsis tracks; seed ${seed}; validation-selected checkpoint; early stopping triggered; held-out test excluded from training and model selection."
else
  selection_statement="Mammalian-pretrained initialization; all 176 Arabidopsis tracks; seed ${seed}; validation-selected checkpoint; early stopping triggered; held-out test excluded from training and model selection."
fi

command=(singularity exec --nv
  --bind "$repo:$repo"
  --bind "/mnt/gs21/scratch/john7932/enformer/athaliana:/mnt/gs21/scratch/john7932/enformer/athaliana"
  --bind "/mnt/home/john7932/.cache/huggingface:/mnt/home/john7932/.cache/huggingface"
  --bind "/mnt/home/john7932/anaconda3/envs/enformer:/mnt/home/john7932/anaconda3/envs/enformer"
  "$image" "$python_bin" -u
  "$repo/revalidation/evaluate_publication_checkpoint.py"
  --checkpoint "$checkpoint"
  --checkpoint-sha256 "$checkpoint_sha"
  --base-model-dir "$base"
  --base-model-sha256 "99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c"
  --test-glob "$data/tfrecords/test-*.tfr"
  --statistics "$data/statistics.json"
  --sequences-bed "$data/sequences.bed"
  --targets "$data/targets.txt"
  --model-type finetuned
  --outdir "$outdir"
  --repo-root "$repo"
  --batch-size 2 --seed "$seed" --rc-tta
  --training-amp-mode bf16
  --model-selection-statement "$selection_statement")

{
  echo "start_utc=$(date -u +%FT%TZ)"
  echo "checkpoint_sha256=$checkpoint_sha"
  printf 'command='; printf '%q ' "${command[@]}"; echo
} | tee "$log"
"${command[@]}" 2>&1 | tee -a "$log"
echo "completion_utc=$(date -u +%FT%TZ)" | tee -a "$log"

#!/usr/bin/env bash
set -euo pipefail
trap 'status=$?; echo "ERROR: ${BASH_SOURCE[0]} failed at line ${LINENO} with exit ${status}" >&2; exit "${status}"' ERR

repo=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer
data=/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap
reference=/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap
experiment=/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100
checkpoint="$experiment/seed42/model.pth"
checkpoint_sha=52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4
base_revision=affe5713ae9017460706a44108289b13c5fee16c
base_model=/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/$base_revision
base_sha=99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c
source_manifest="$repo/revalidation/sumstat_scale_audit_20260827/final_targets_candidate/targets_sum_scale1.with_curated_descriptions.txt"
candidate_manifest="$repo/revalidation/preprocessing_ab_20260828/targets_sum_scale1_softclip_atac256_cage64_chip608.txt"
fasta=/mnt/gs21/scratch/john7932/enformer/athaliana/data/GCF_000001735.4_TAIR10.1_genomic_clean.fa
validator="$repo/revalidation/preprocessing_ab_20260828/validate_dataset.py"
evaluator="$repo/revalidation/evaluate_publication_checkpoint.py"
preflight="$repo/revalidation/preflight_publication_checkpoint.py"
output_root="$experiment/test_evaluation_rc_tta"

case "${1:-}" in
  "") ;;
  --preflight) export PHYTOFORMER_PREFLIGHT_ONLY=1 ;;
  *) echo "Usage: $0 [--preflight]" >&2; exit 2 ;;
esac
if (( $# > 1 )); then
  echo "Usage: $0 [--preflight]" >&2
  exit 2
fi

cd "$repo"

module purge
module load Conda/3
eval "$(conda shell.bash hook)"
conda activate enformer
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export PYTHONHASHSEED=42

printf '%s  %s\n' "$checkpoint_sha" "$checkpoint" | sha256sum -c
printf '%s  %s\n' "$base_sha" "$base_model/pytorch_model.bin" | sha256sum -c
printf '%s  %s\n' 90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d "$data/targets.txt" | sha256sum -c
printf '%s  %s\n' d56584cf1c28dff4ac283c20a056d86e2c666d40443b6dfcabadf6e5722b09f5 "$data/statistics.json" | sha256sum -c
printf '%s  %s\n' ddacc644a52006574df2d0182c13079e28d15b76b5721b9b37151c816fd682a0 "$data/sequences.bed" | sha256sum -c
printf '%s  %s\n' 04f30a43dad957dff541cb68055a4a637db653c5f70bfd9d96e4edf6d8f7bfc0 "$data/tfrecords/test-0.tfr" | sha256sum -c

python "$validator" \
  --reference-root "$reference" \
  --data-root "$data" \
  --source-manifest "$source_manifest" \
  --candidate-manifest "$candidate_manifest" \
  --records \
  --fasta "$fasta"

if [[ "${PHYTOFORMER_PREFLIGHT_ONLY:-0}" == "1" ]]; then
  python -u "$preflight" \
    --checkpoint "$checkpoint" \
    --checkpoint-sha256 "$checkpoint_sha" \
    --base-model-dir "$base_model" \
    --base-model-sha256 "$base_sha" \
    --test-glob "$data/tfrecords/test-*.tfr" \
    --targets "$data/targets.txt" \
    --batch-size 2
  exit 0
fi

run_stamp="$(date +%Y%m%dT%H%M%S%z)"
outdir="${output_root}.${run_stamp}"
evaluation_log="${outdir}.log"
test ! -e "$outdir"
test ! -e "$evaluation_log"

python -u "$evaluator" \
  --checkpoint "$checkpoint" \
  --checkpoint-sha256 "$checkpoint_sha" \
  --base-model-dir "$base_model" \
  --base-model-sha256 "$base_sha" \
  --test-glob "$data/tfrecords/test-*.tfr" \
  --statistics "$data/statistics.json" \
  --sequences-bed "$data/sequences.bed" \
  --targets "$data/targets.txt" \
  --model-type finetuned \
  --outdir "$outdir" \
  --repo-root "$repo" \
  --batch-size 2 \
  --seed 42 \
  --rc-tta \
  --training-amp-mode fp16 \
  --model-selection-statement \
  "Checkpoint selected at epoch 66 solely by validation Poisson loss 8.3791 with min_delta=0.001; training stopped at epoch 74 after patience=8; test metrics were not used for selection, tuning, early stopping, or training." 2>&1 | tee "$evaluation_log"

test -s "$outdir/summary.json"
test -s "$outdir/summary.tsv"
test -s "$outdir/per_track_metrics.tsv"
test -s "$outdir/predictions_and_targets.npz"
test -s "$outdir/provenance.json"
python - "$outdir" <<'PY'
import csv, json, sys
from pathlib import Path
root = Path(sys.argv[1])
summary = json.load(open(root / "summary.json"))
assert summary["test_examples"] == 46
assert summary["target_bins"] == 896
assert summary["tracks"] == 176
assert summary["finite_pearson_tracks"] == 176
assert summary["finite_spearman_tracks"] == 176
rows = list(csv.DictReader(open(root / "per_track_metrics.tsv"), delimiter="\t"))
assert len(rows) == 176
provenance = json.load(open(root / "provenance.json"))
assert provenance["final_exit_status"] == 0
assert provenance["checkpoint_sha256"] == "52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4"
assert provenance["dataset"]["targets"]["sha256"] == "90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d"
print(json.dumps(summary, indent=2))
print("EVALUATION OUTPUT VALIDATION: PASS")
PY

sha256sum "$outdir"/* "$evaluation_log"
echo "EVALUATION COMPLETE"
echo "Output: $outdir"
echo "Log: $evaluation_log"

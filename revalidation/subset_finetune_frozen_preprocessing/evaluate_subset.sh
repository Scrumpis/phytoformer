#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; repo="$(cd "$root/../.." && pwd)"
python=/mnt/home/john7932/anaconda3/envs/enformer/bin/python
run_dir="${1:?Usage: $0 RUN_DIRECTORY}"
manifest="$run_dir/run_manifest.json"; test -s "$manifest"; test -s "$run_dir/model.pth"; test ! -e "$run_dir/evaluation"
readarray -t v < <($python - "$manifest" <<'PY'
import json,sys
x=json.load(open(sys.argv[1]));print(x['subset']);print(x['manifest']);print(x['config']['seed'])
PY
)
$python "$root/workflow.py" --subset "${v[0]}" --seed "${v[2]}" --allow-existing-output
checkpoint_sha=$(sha256sum "$run_dir/model.pth"|cut -d' ' -f1)
$python -u "$repo/revalidation/evaluate_publication_checkpoint.py" \
 --checkpoint "$run_dir/model.pth" --checkpoint-sha256 "$checkpoint_sha" \
 --base-model-dir /mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c \
 --base-model-sha256 99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c \
 --test-glob '/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap/tfrecords/test-*.tfr' \
 --statistics /mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap/statistics.json \
 --sequences-bed /mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap/sequences.bed \
 --targets /mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap/targets.txt \
 --selected-targets "$repo/${v[1]}" --model-type finetuned --outdir "$run_dir/evaluation" --repo-root "$repo" \
 --batch-size 2 --seed "${v[2]}" --rc-tta --training-amp-mode bf16 \
 --model-selection-statement 'Checkpoint selected using training/validation information only; test metrics were not used for selection, tuning, early stopping, or training.'

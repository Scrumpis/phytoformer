#!/usr/bin/env bash
# Ordinary command-line worker for a prepared subset run.
# The caller supplies RUN_MANIFEST. Resource allocation and environment choice
# are intentionally outside this script.
set -euo pipefail
test -n "${RUN_MANIFEST:-}" && test -s "$RUN_MANIFEST"
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python="${PYTHON_BIN:-python3}"
readarray -t v < <("$python" - "$RUN_MANIFEST" <<'PY'
import json,sys
x=json.load(open(sys.argv[1])); print(x['subset']);print(x['output']);print(','.join(map(str,x['indices'])));print(x['tracks']);print(x['config']['seed'])
PY
)
subset=${v[0]}; run_dir=${v[1]}; indices=${v[2]}; tracks=${v[3]}; seed=${v[4]}
"$python" "$root/workflow.py" --subset "$subset" --seed "$seed" --allow-existing-output
test ! -e "$run_dir/model.pth"
test ! -e "$run_dir/training.log" || {
 echo "Refusing to overwrite existing training log: $run_dir/training.log" >&2
 exit 4
}
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONHASHSEED="$seed"
"$python" -u "$run_dir/code/finetune_enformer.py" \
 --base_model "${PHYTOFORMER_BASE_MODEL:-/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c}" \
 --train_glob "${PHYTOFORMER_DATA_ROOT:-/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap}/tfrecords/train-*.tfr" \
 --valid_glob "${PHYTOFORMER_DATA_ROOT:-/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap}/tfrecords/valid-*.tfr" \
 --save_path "$run_dir/model.pth" --input_num_tracks 176 --num_tracks "$tracks" --target_indices "$indices" \
 --batch_size 2 --accum_steps 8 --epochs 100 --patience 8 --min_delta 0.001 --warmup_steps 625 --jitter_bp 3 --seed "$seed" \
 --learning-rate 0.0001 --gradient-clip-max-norm 0.2 --amp-mode bf16 --amp-init-scale 65536 --amp-growth-factor 2 \
 --amp-backoff-factor 0.5 --amp-growth-interval 2000 --amp-min-scale 1 --amp-max-consecutive-overflows 8 \
 --gradient-diagnostics every-microbatch --diagnostics_path "$run_dir/numerical_diagnostics.jsonl" \
 --checkpoint_metadata_path "$run_dir/checkpoint_metadata.json" --training_summary_path "$run_dir/training_summary.json" \
 --nonfinite-policy recover-last-good 2>&1 | tee "$run_dir/training.log"
test -s "$run_dir/model.pth"; sha256sum "$run_dir/model.pth" > "$run_dir/model.pth.sha256"

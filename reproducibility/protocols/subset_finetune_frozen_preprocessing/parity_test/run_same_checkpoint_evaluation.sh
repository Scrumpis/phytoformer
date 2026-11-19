#!/usr/bin/env bash
set -euo pipefail
runtime="${1:?Usage: $0 conda|singularity}"
[[ "$runtime" == conda || "$runtime" == singularity ]] || exit 2
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$root/../../../.." && pwd)"
parity_root="${PHYTOFORMER_PARITY_ROOT:-/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/conda_vs_singularity_parity}"
run_dir="/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_frozen_preprocessing/tair10_targets_1_rep1/run_f6c8c815e811ecdc"
conda_python="${PHYTOFORMER_CONDA_PYTHON:-/mnt/home/john7932/anaconda3/envs/enformer/bin/python}"
sif="${PHYTOFORMER_SIF:-$repo/../enformer-pytorch.sif}"
out="$parity_root/same_checkpoint_$runtime"
log="$parity_root/same_checkpoint_$runtime.log"
timing="$parity_root/same_checkpoint_$runtime.timing.json"
mkdir -p "$parity_root"
for path in "$out" "$log" "$timing"; do
  test ! -e "$path" || { echo "Refusing existing parity output: $path" >&2; exit 4; }
done
test "$(sha256sum "$run_dir/model.pth" | cut -d' ' -f1)" = "fca6ce50b7fbc795360159d8f32f7956b393af7690d06fe1f181c8e4aac6b174"
start_ns="$(date +%s%N)"
if [[ "$runtime" == conda ]]; then
  env PYTHON_BIN="$conda_python" PHYTOFORMER_EVAL_OUTDIR="$out" \
    bash "$repo/reproducibility/protocols/subset_finetune_frozen_preprocessing/evaluate_subset.sh" "$run_dir" 2>&1 | tee "$log"
else
  singularity exec --nv "$sif" env PYTHON_BIN=/usr/bin/python PHYTOFORMER_EVAL_OUTDIR="$out" \
    bash "$repo/reproducibility/protocols/subset_finetune_frozen_preprocessing/evaluate_subset.sh" "$run_dir" 2>&1 | tee "$log"
fi
end_ns="$(date +%s%N)"
"$conda_python" - "$runtime" "$start_ns" "$end_ns" "$timing" <<'PY'
import json, pathlib, sys
runtime, start, end, output = sys.argv[1:]
pathlib.Path(output).write_text(json.dumps({
    "runtime": runtime,
    "start_time_unix_ns": int(start),
    "end_time_unix_ns": int(end),
    "wall_seconds": (int(end) - int(start)) / 1e9,
}, indent=2, sort_keys=True) + "\n")
PY
printf 'SAME-CHECKPOINT %s EVALUATION COMPLETE\noutput: %s\nlog: %s\ntiming: %s\n' "$runtime" "$out" "$log" "$timing"

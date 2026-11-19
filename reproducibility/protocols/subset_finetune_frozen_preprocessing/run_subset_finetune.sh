#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$root/../../.." && pwd)"
python="${PYTHON_BIN:-python3}"
mode=preflight; subset=""; seed=42
while (($#)); do case "$1" in
 --subset) subset="$2"; shift 2;; --seed) seed="$2"; shift 2;;
 --preflight-only) mode=preflight; shift;; --run|--run-direct) mode=run; shift;;
 *) echo "Usage: $0 --subset NAME [--seed 42] [--preflight-only|--run]" >&2; exit 2;; esac; done
[[ -n "$subset" && "$seed" =~ ^[0-9]+$ ]] || exit 2
resolved="$($python "$root/workflow.py" --subset "$subset" --seed "$seed" --json)"
$python "$root/workflow.py" --subset "$subset" --seed "$seed"
[[ "$mode" != preflight ]] || { echo "PREFLIGHT ONLY: no directory created and no job submitted"; exit 0; }
run_dir="$($python -c 'import json,sys;print(json.loads(sys.argv[1])["output"])' "$resolved")"
run_id="$($python -c 'import json,sys;print(json.loads(sys.argv[1])["run_id"])' "$resolved")"
test ! -e "$run_dir" || { echo "Refusing existing output: $run_dir" >&2; exit 4; }
mkdir -p "$run_dir/code"
trap 'test -f "$run_dir/run_manifest.json" || rmdir "$run_dir/code" "$run_dir" 2>/dev/null || true' ERR
$python - "$resolved" "$run_dir/run_manifest.json" <<'PY'
import json,sys
x=json.loads(sys.argv[1]);open(sys.argv[2],"x").write(json.dumps(x,indent=2,sort_keys=True)+"\n")
PY
git -C "$repo" show 8cf4e01d1d01b22d02d05e1a54641085d541a2ab:finetune/finetune_enformer.py > "$run_dir/code/finetune_enformer.py"
git -C "$repo" show 8cf4e01d1d01b22d02d05e1a54641085d541a2ab:finetune/training_utils.py > "$run_dir/code/training_utils.py"
printf '%s  %s\n' 732596f91eb22f9358487286a4475db190d197e5461256ae3d5b751663d9ad67 "$run_dir/code/finetune_enformer.py" | sha256sum -c
printf '%s  %s\n' 6824c5b4852fd719090db2a06f7e3d449848307407f9b2623ed7615808cfbfbf "$run_dir/code/training_utils.py" | sha256sum -c
export RUN_MANIFEST="$run_dir/run_manifest.json"
echo "RUNNING run_id=$run_id output=$run_dir"
bash "$root/train_subset.sh"

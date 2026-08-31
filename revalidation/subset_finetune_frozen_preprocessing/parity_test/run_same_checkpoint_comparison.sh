#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
parity_root="${PHYTOFORMER_PARITY_ROOT:-/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/conda_vs_singularity_parity}"
python="${PHYTOFORMER_CONDA_PYTHON:-/mnt/home/john7932/anaconda3/envs/enformer/bin/python}"
"$python" "$root/compare_evaluations.py" \
  --left "$parity_root/same_checkpoint_conda" \
  --right "$parity_root/same_checkpoint_singularity" \
  --output-json "$parity_root/same_checkpoint_comparison.json" \
  --output-md "$parity_root/same_checkpoint_comparison.md"
"$python" - "$parity_root" <<'PY'
import json, pathlib, sys
root=pathlib.Path(sys.argv[1])
left=json.loads((root/'same_checkpoint_conda.timing.json').read_text())['wall_seconds']
right=json.loads((root/'same_checkpoint_singularity.timing.json').read_text())['wall_seconds']
report={'conda_wall_seconds':left,'singularity_wall_seconds':right,'singularity_over_conda_ratio':right/left}
(root/'same_checkpoint_timing_comparison.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(json.dumps(report,indent=2,sort_keys=True))
PY

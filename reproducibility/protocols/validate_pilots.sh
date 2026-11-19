#!/usr/bin/env bash
# CPU-only definition validation. Does not invoke Slurm or model code.
set -euo pipefail
repo_root="$(cd "$(dirname "$0")/../.." && pwd)"
cd "${repo_root}"
pilot="${repo_root}/reproducibility/protocols/slurm/pilot_single_softplus_array.sb"
bash -n "${pilot}" "${repo_root}/reproducibility/protocols/record_provenance.sh"

required=(
  "/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets/targets.txt"
  "/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets/statistics.json"
  "/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets/sequences.bed"
  "/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/fine_tuned_enformer.pth"
  "${repo_root}/docs/publication_readiness/test_not_overlapping_train.tsv"
  "${repo_root}/docs/publication_readiness/test_overlapping_train.tsv"
)
for size in 1 8 64; do
  root="/mnt/gs21/scratch/john7932/enformer/athaliana/evaluation/subsets/tair10_targets_${size}_rep1"
  required+=("${root}/targets.txt" "${root}/statistics.json" "${root}/sequences.bed" "${root}/tair10_targets_${size}_rep1_finetuned_enformer.pth")
done
for path in "${required[@]}"; do [[ -s "${path}" ]] || { echo "missing: ${path}" >&2; exit 1; }; done

python3 -B - <<'PY'
import csv
from pathlib import Path
root = Path("docs/publication_readiness")
clean = list(csv.DictReader((root / "test_not_overlapping_train.tsv").open(), delimiter="\t"))
dirty = list(csv.DictReader((root / "test_overlapping_train.tsv").open(), delimiter="\t"))
assert len(clean) == 38 and len(dirty) == 8
assert not ({r["sequence_id"] for r in clean} & {r["sequence_id"] for r in dirty})
assert len(clean) + len(dirty) == 46
print("pilot dry-run OK: 9 tasks; clean=38 contaminated=8; no command executed")
PY

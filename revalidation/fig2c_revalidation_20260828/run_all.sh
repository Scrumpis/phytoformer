#!/usr/bin/env bash
set -euo pipefail
trap 'status=$?; echo "ERROR: ${BASH_SOURCE[0]} line ${LINENO}, exit ${status}" >&2; exit "${status}"' ERR

repo=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer
script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
out="${PHYTOFORMER_FIG2C_AB_OUT:-$script_dir}"
historical_canonical=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/full_176_subset_protocol_bf16_lr1e-4_20260727/held_out_test_evaluation
historical_protocol="$script_dir/historical_fp16_matched_evaluation"
new_eval=/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100/test_evaluation_rc_tta.20260828T093011-0400
historical_targets=/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap/targets.txt
new_targets=/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap/targets.txt
sequences=/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap/sequences.bed
python=/mnt/home/john7932/anaconda3/envs/enformer/bin/python

cd "$repo"
test -d "$out"
for expected_absent in \
  "$out/joined_per_track_metrics.tsv" \
  "$out/fig2c_revalidated_checkpoint.svg" \
  "$out/provenance.json"; do
  test ! -e "$expected_absent" || { echo "Refusing existing output: $expected_absent" >&2; exit 2; }
done

run_stamp="$(date +%Y%m%dT%H%M%S%z)"
log="$out/revalidation.${run_stamp}.log"
test ! -e "$log"
"$python" "$script_dir/run_revalidation.py" \
  --historical-canonical-eval "$historical_canonical" \
  --historical-protocol-eval "$historical_protocol" \
  --new-eval "$new_eval" \
  --historical-targets "$historical_targets" \
  --new-targets "$new_targets" \
  --sequences-bed "$sequences" \
  --output-dir "$out" 2>&1 | tee "$log"

"$python" "$script_dir/validate_outputs.py" "$out"

find "$out" -type f ! -name SHA256SUMS ! -name SHA256SUMS.tmp -print0 |
  sort -z |
  xargs -0 sha256sum > "$out/SHA256SUMS.tmp"
mv "$out/SHA256SUMS.tmp" "$out/SHA256SUMS"
echo "STATUS: PASS"

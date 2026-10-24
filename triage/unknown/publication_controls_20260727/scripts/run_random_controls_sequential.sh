#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
image="/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif"
python_bin="/mnt/home/john7932/anaconda3/envs/enformer/bin/python"
status="$root/runs/sequential_random_status.tsv"
[[ ! -e "$status" ]] || { echo "refusing existing status file: $status" >&2; exit 3; }
printf 'replicate\tstart_utc\tend_utc\tstatus\n' > "$status"
for rep in 1 2 3; do
  start="$(date -u +%FT%TZ)"
  echo "[$start] preflight replicate $rep"
  singularity exec --nv \
    --bind "$root/..:$root/.." \
    --bind "/mnt/gs21/scratch/john7932/enformer/athaliana:/mnt/gs21/scratch/john7932/enformer/athaliana" \
    --bind "/mnt/home/john7932/anaconda3/envs/enformer:/mnt/home/john7932/anaconda3/envs/enformer" \
    "$image" "$python_bin" -c \
    'import torch; assert torch.cuda.is_available(); print(torch.cuda.get_device_name(0))'
  if bash "$root/scripts/run_random_fresh_to_early_stop.sh" "$rep"; then
    result=completed_early_stopping
  else
    result=failed
    printf '%s\t%s\t%s\t%s\n' "$rep" "$start" "$(date -u +%FT%TZ)" "$result" >> "$status"
    exit 1
  fi
  printf '%s\t%s\t%s\t%s\n' "$rep" "$start" "$(date -u +%FT%TZ)" "$result" >> "$status"
done
echo "[$(date -u +%FT%TZ)] all requested runs completed"

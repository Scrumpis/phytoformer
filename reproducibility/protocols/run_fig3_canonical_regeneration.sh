#!/usr/bin/env bash
set -euo pipefail
umask 002

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
root="${FIG3_REGEN_ROOT:-/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_canonical_20260826}"
image="/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif"
python_bin="/mnt/home/john7932/anaconda3/envs/enformer/bin/python"
base_model="/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c"
checkpoint="/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/full_176_subset_protocol_bf16_lr1e-4_20260727/full_176_finetuned.pth"
targets="${repo}/preprocess/athaliana_tair10_targets.txt"
alyrata_targets="${repo}/preprocess/alyrata_targets.txt"
fasta="/mnt/gs21/scratch/john7932/enformer/alyrata/preprocess/Alyrata_384_v1_scaffolds1_15.fa"
old_root="/mnt/gs21/scratch/john7932/enformer/alyrata/zero_shot"

usage() {
  echo "usage: $0 prepare|predict|evaluate|retrieve|compare" >&2
  exit 2
}

[[ $# -eq 1 ]] || usage
stage="$1"

require_absent() {
  [[ ! -e "$1" ]] || { echo "refusing existing stage output: $1" >&2; exit 3; }
}

case "$stage" in
  prepare)
    require_absent "$root"
    mkdir -p "$root/logs" "$root/provenance"
    commit="$(git -C "$repo" rev-parse HEAD)"
    branch="$(git -C "$repo" branch --show-current)"
    {
      printf 'field\tvalue\n'
      printf 'created_utc\t%s\n' "$(date -u +%FT%TZ)"
      printf 'root\t%s\n' "$root"
      printf 'git_branch\t%s\n' "$branch"
      printf 'git_commit\t%s\n' "$commit"
      printf 'checkpoint\t%s\n' "$checkpoint"
      printf 'base_model\t%s\n' "$base_model"
      printf 'fasta\t%s\n' "$fasta"
      printf 'targets\t%s\n' "$targets"
      printf 'alyrata_targets\t%s\n' "$alyrata_targets"
      printf 'container\t%s\n' "$image"
      printf 'old_artifact_root\t%s\n' "$old_root"
    } > "$root/provenance/run_identity.tsv"
    sha256sum \
      "$checkpoint" "$base_model/config.json" "$base_model/pytorch_model.bin" \
      "$fasta" "$targets" "$alyrata_targets" "$image" \
      "$repo/zero_shot/run_zero_shot.py" "$repo/zero_shot/eval_zero_shot.py" \
      "$repo/annotation/regulatory_retrieval_metrics.py" \
      > "$root/provenance/input_code_container_checksums.sha256"
    git -C "$repo" status --short > "$root/provenance/git_status_short.txt"
    git -C "$repo" diff --binary > "$root/provenance/uncommitted_code.diff"
    sha256sum "$root/provenance/uncommitted_code.diff" > "$root/provenance/uncommitted_code.diff.sha256"
    ;;
  predict)
    [[ -f "$root/provenance/input_code_container_checksums.sha256" ]] || { echo "prepare stage missing" >&2; exit 4; }
    require_absent "$root/prediction_stage"
    command=(singularity exec --nv "$image" "$python_bin" -u "$repo/zero_shot/run_zero_shot.py"
      --targets "$targets" --checkpoint "$checkpoint" --base-model "$base_model"
      --fasta "$fasta" --outdir "$root/prediction_stage"
      --device cuda --dtype bf16 --batch-windows 8 --genome-id 3)
    printf '%q ' "${command[@]}" > "$root/provenance/prediction_command.txt"; printf '\n' >> "$root/provenance/prediction_command.txt"
    "${command[@]}" 2>&1 | tee "$root/logs/prediction.log"
    sha256sum "$root/prediction_stage/preds_list.tsv" > "$root/provenance/prediction_manifest.sha256"
    ;;
  evaluate)
    [[ -f "$root/prediction_stage/preds_list.tsv" ]] || { echo "prediction stage missing" >&2; exit 4; }
    require_absent "$root/evaluation"
    require_absent "$root/evaluation_cache"
    command=("$python_bin" -u "$repo/zero_shot/eval_zero_shot.py"
      --pred-list "$root/prediction_stage/preds_list.tsv"
      --targ-list "$alyrata_targets" --whole-genome --bin 128
      --jobs 2 --intra-threads 40 --cache-dir "$root/evaluation_cache"
      --progress --flush-every 8 --skip-per-target-plots
      --use-target-sumstat-from-list --outdir "$root/evaluation")
    printf '%q ' "${command[@]}" > "$root/provenance/evaluation_command.txt"; printf '\n' >> "$root/provenance/evaluation_command.txt"
    "${command[@]}" 2>&1 | tee "$root/logs/evaluation.log"
    ;;
  retrieve)
    [[ -f "$root/prediction_stage/preds_list.tsv" ]] || { echo "prediction stage missing" >&2; exit 4; }
    contract_content=$'mark\tprediction_identifier\tprediction_index\ttarget_identifier\ttarget_index\nH3K4me3\tSRR29564189_avg2\t164\tSRR1162929_avg2\t1\nH3K27me3\tSRR18908798_avg2\t33\tSRR1162931_avg2\t0'
    if [[ -e "$root/retrieval" ]]; then
      [[ -f "$root/retrieval/track_contract.tsv" ]] || { echo "existing retrieval stage lacks track contract" >&2; exit 4; }
      [[ "$(<"$root/retrieval/track_contract.tsv")" == "$contract_content" ]] || { echo "existing retrieval track contract differs" >&2; exit 4; }
    else
      mkdir -p "$root/retrieval"
      printf '%s\n' "$contract_content" > "$root/retrieval/track_contract.tsv"
    fi
    percents=(0.1 0.25 0.5 1 2 2.5 5 7.5 10 15 20 30)
    for spec in \
      "H3K4me3|SRR29564189_avg2|SRR1162929_avg2" \
      "H3K27me3|SRR18908798_avg2|SRR1162931_avg2"; do
      IFS='|' read -r mark pred target <<< "$spec"
      pred_bw="$root/prediction_stage/predictions/${pred}.pred.bin128.bw"
      true_bw="/mnt/gs21/scratch/john7932/enformer/alyrata/preprocess/averaged_bws/${target}.dedup.bw"
      command=("$python_bin" "$repo/reproducibility/protocols/run_retrieval_threshold_grid.py"
        --pred-bw "$pred_bw" --true-bw "$true_bw" --outdir "$root/retrieval"
        --mark "$mark" --bin-size 128 --scale rank --write-bed
        --percents "${percents[@]}")
      printf '%q ' "${command[@]}" >> "$root/provenance/retrieval_commands.txt"; printf '\n' >> "$root/provenance/retrieval_commands.txt"
      "${command[@]}" >> "$root/logs/retrieval.log" 2>&1
    done
    ;;
  compare)
    [[ -f "$root/evaluation/pairwise_metrics.csv" ]] || { echo "evaluation stage missing" >&2; exit 4; }
    [[ -d "$root/retrieval" ]] || { echo "retrieval stage missing" >&2; exit 4; }
    require_absent "$root/comparison"
    "$python_bin" "$repo/reproducibility/protocols/compare_fig3_regeneration.py" \
      --new-root "$root" --old-root "$old_root" --outdir "$root/comparison" \
      2>&1 | tee "$root/logs/comparison.log"
    ;;
  *) usage ;;
esac

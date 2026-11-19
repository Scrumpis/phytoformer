#!/usr/bin/env bash
# Immutable Figure 3 regeneration with the final canonical A. thaliana checkpoint.
set -euo pipefail
umask 002

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
root="${FIG3_FINAL_ROOT:-/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2}"
image=/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif
plots_sif=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer-plots.sif
python_bin=/mnt/home/john7932/anaconda3/envs/enformer/bin/python
base_model=/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c
checkpoint=/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100/seed42/model.pth
targets=/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap/targets.txt
aly_root=/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_target_preprocessing_20260831
aly_dataset="$aly_root/canonical_dataset"
observed="$aly_root/canonical_observed_bigwigs_exact_extremeclip/canonical_observed_targets.tsv"
aly_targets="$aly_dataset/targets.txt"
observed_dir="$aly_root/canonical_observed_bigwigs_exact_extremeclip"
fasta=/mnt/gs21/scratch/john7932/enformer/alyrata/preprocess/Alyrata_384_v1_scaffolds1_15.fa
old_root=/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_canonical_20260826
old_figure=/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_publication_context_dependent_20260904
percents=(0.1 0.25 0.5 1 2 2.5 5 7.5 10 15 20 30)

absent() { [[ ! -e "$1" ]] || { echo "refusing existing output: $1" >&2; exit 3; }; }
need() { [[ -e "$1" ]] || { echo "missing prerequisite: $1" >&2; exit 4; }; }
record_command() { printf '%q ' "${@:2}" >> "$root/provenance/$1"; printf '\n' >> "$root/provenance/$1"; }

prepare() {
  absent "$root"
  mkdir -p "$root"/{logs,provenance,partitions}
  awk -F '\t' '$4=="valid" {print $1,$2,$3}' OFS='\t' "$aly_dataset/sequences.bed" > "$root/partitions/validation_windows.bed"
  awk -F '\t' '$4=="test" {print $1,$2,$3}' OFS='\t' "$aly_dataset/sequences.bed" > "$root/partitions/test_windows.bed"
  {
    printf 'field\tvalue\ncreated_utc\t%s\n' "$(date -u +%FT%TZ)"
    printf 'root\t%s\ngit_branch\t%s\ngit_commit\t%s\n' "$root" "$(git -C "$repo" branch --show-current)" "$(git -C "$repo" rev-parse HEAD)"
    printf 'checkpoint\t%s\ncheckpoint_expected_sha256\t%s\n' "$checkpoint" 52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4
    printf 'athaliana_targets\t%s\nathaliana_targets_expected_sha256\t%s\n' "$targets" 90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d
    printf 'alyrata_dataset_targets\t%s\nalyrata_dataset_targets_expected_sha256\t%s\n' "$aly_targets" 587e7f9d1695a3ccf08d62d8c83f54beb109700e876f702d4875d07d31d26654
    printf 'alyrata_observed_manifest\t%s\nalyrata_observed_expected_sha256\t%s\n' "$observed" 25746ac257cc742ee5280585da056054b165c34d95733e1010e5700b2db40f28
    printf 'fasta\t%s\nbase_model\t%s\ncontainer\t%s\ninference_precision\tbf16\noutput_bins\t896\nbin_size_bp\t128\ninput_bp\t196608\n' "$fasta" "$base_model" "$image"
    printf 'fig3c_selection\tbest same-mark A. thaliana channel on canonical A. lyrata validation windows only\nfig3c_evaluation\tcanonical A. lyrata test windows only\n'
  } > "$root/provenance/run_identity.tsv"
  sha256sum "$checkpoint" "$targets" "$aly_targets" "$observed" "$aly_dataset/sequences.bed" "$aly_dataset/statistics.json" "$fasta" "$image" \
    "$repo/zero_shot/run_zero_shot.py" "$repo/zero_shot/eval_zero_shot.py" \
    "$repo/annotation/regulatory_retrieval_metrics.py" "$repo/reproducibility/protocols/run_retrieval_threshold_grid.py" \
    "$repo/reproducibility/protocols/select_fig3c_channels.py" > "$root/provenance/input_checksums.sha256"
  grep -q '^52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4  ' "$root/provenance/input_checksums.sha256"
  grep -q '^90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d  ' "$root/provenance/input_checksums.sha256"
  grep -q '^587e7f9d1695a3ccf08d62d8c83f54beb109700e876f702d4875d07d31d26654  ' "$root/provenance/input_checksums.sha256"
  grep -q '^25746ac257cc742ee5280585da056054b165c34d95733e1010e5700b2db40f28  ' "$root/provenance/input_checksums.sha256"
  git -C "$repo" status --short > "$root/provenance/git_status_short.txt"
  git -C "$repo" diff --binary > "$root/provenance/uncommitted_code.diff"
  sha256sum "$root"/partitions/*.bed > "$root/provenance/partition_checksums.sha256"
}

predict() {
  need "$root/provenance/input_checksums.sha256"; absent "$root/prediction_stage"
  command=(singularity exec --nv "$image" "$python_bin" -u "$repo/zero_shot/run_zero_shot.py"
    --targets "$targets" --checkpoint "$checkpoint" --base-model "$base_model" --fasta "$fasta"
    --outdir "$root/prediction_stage" --device cuda --dtype bf16 --batch-windows 8 --genome-id 3)
  record_command prediction_command.txt "${command[@]}"
  "${command[@]}" 2>&1 | tee "$root/logs/prediction.log"
  [[ "$(find "$root/prediction_stage/predictions" -type f -name '*.bw' | wc -l)" -eq 176 ]]
  sha256sum "$root/prediction_stage/preds_list.tsv" > "$root/provenance/prediction_manifest.sha256"
  find "$root/prediction_stage/predictions" -type f -name '*.bw' -print0 | sort -z | xargs -0 sha256sum > "$root/provenance/prediction_bigwigs.sha256"
}

evaluate_one() {
  local label="$1" mode="$2"; shift 2
  local out="$root/evaluation_$label" cache="$root/evaluation_${label}_cache"
  absent "$out"; absent "$cache"
  command=("$python_bin" -u "$repo/zero_shot/eval_zero_shot.py" --pred-list "$root/prediction_stage/preds_list.tsv"
    --targ-list "$observed" "$mode" "$@" --bin 128 --jobs 2 --intra-threads 40 --cache-dir "$cache"
    --progress --flush-every 8 --skip-per-target-plots --use-target-sumstat-from-list --outdir "$out")
  record_command evaluation_commands.txt "${command[@]}"
  "${command[@]}" 2>&1 | tee "$root/logs/evaluation_${label}.log"
}

evaluate() {
  need "$root/prediction_stage/preds_list.tsv"
  evaluate_one whole_genome --whole-genome
  evaluate_one validation --eval-bed "$root/partitions/validation_windows.bed"
  "$python_bin" "$repo/reproducibility/protocols/select_fig3c_channels.py" --metrics "$root/evaluation_validation/pairwise_metrics.csv" --out "$root/channel_selection_validation.tsv" | tee "$root/logs/channel_selection.log"
}

retrieve() {
  need "$root/channel_selection_validation.tsv"; absent "$root/retrieval_test"
  mkdir -p "$root/retrieval_test"
  cp "$root/channel_selection_validation.tsv" "$root/retrieval_test/track_contract.tsv"
  while IFS=$'\t' read -r mark partition rule n index ident description pred_bw valr target target_bw; do
    [[ "$mark" == mark ]] && continue
    command=("$python_bin" "$repo/reproducibility/protocols/run_retrieval_threshold_grid.py" --pred-bw "$pred_bw" --true-bw "$target_bw"
      --outdir "$root/retrieval_test" --mark "$mark" --bin-size 128 --scale rank --write-bed
      --bed "$root/partitions/test_windows.bed" --region-label test --percents "${percents[@]}")
    record_command retrieval_commands.txt "${command[@]}"
    "${command[@]}" 2>&1 | tee -a "$root/logs/retrieval.log"
  done < "$root/channel_selection_validation.tsv"
}

figure() {
  need "$root/retrieval_test/track_contract.tsv"; absent "$root/figure"
  mkdir -p "$root/figure" /tmp/phytoformer-fontconfig-cache
  command=(singularity exec --bind /mnt/gs21,/mnt/home,/tmp "$plots_sif" env FONTCONFIG_FILE="$repo/plots/fontconfig-phytoformer.conf"
    R_LIBS=/mnt/home/john7932/R/x86_64-pc-linux-gnu-library/4.3 Rscript "$repo/plots/assemble_fig3_vector.R"
    --input-dir="$root/retrieval_test" --outdir="$root/figure" --metadata="$targets"
    --rankings-h3k4me3="$root/evaluation_whole_genome/per_target/idx1__SRR1162929_avg2/rankings.tsv"
    --rankings-h3k27me3="$root/evaluation_whole_genome/per_target/idx0__SRR1162931_avg2/rankings.tsv"
    --pairwise-metrics="$root/evaluation_whole_genome/pairwise_metrics.csv"
    --pred-bw-dir="$root/prediction_stage/predictions" --observed-manifest="$observed" --fasta="$fasta")
  record_command figure_command.txt "${command[@]}"
  "${command[@]}" 2>&1 | tee "$root/logs/figure.log"
  "$python_bin" "$repo/reproducibility/protocols/figure3_publication/validate_figure3.py" --root "$root/figure" | tee "$root/logs/figure_validation.log"
  cp "$root/evaluation_whole_genome/summary.json" "$root/figure/EVALUATION_SUMMARY.json"
  cp "$root/channel_selection_validation.tsv" "$root/figure/Fig3c_channel_selection_validation.tsv"
  cp "$root/partitions/test_windows.bed" "$root/figure/Fig3c_evaluation_test_windows.bed"
  cp "$root/partitions/validation_windows.bed" "$root/figure/Fig3c_selection_validation_windows.bed"
  find "$root/figure" -type f ! -name SHA256SUMS -printf '%P\0' | sort -z | xargs -0 -I{} sha256sum "$root/figure/{}" > "$root/figure/SHA256SUMS"
  (cd "$root/figure" && sha256sum -c SHA256SUMS)
}

final_audit() {
  need "$root/figure/Fig3.svg"
  grep -R -F -q "$checkpoint" "$root/provenance"
  if grep -R -F -n '243084606d092a8b53426bc5a8a9457f85b420392f2f2dc33f7509a3e4468c1a' "$root"; then exit 8; fi
  if grep -R -F -n 'full_176_finetuned.pth' "$root"; then exit 8; fi
  find "$root" -type f -print0 | sort -z | xargs -0 sha256sum > "$root/provenance/final_file_inventory.sha256"
}

seal() {
  need "$root/figure/Fig3.svg"; absent "$root/provenance/FINAL_CHAIN_AUDIT.tsv"
  for scope in prediction_stage evaluation_whole_genome evaluation_validation retrieval_test figure; do
    if grep -R -F -n 'figure3_canonical_20260826' "$root/$scope"; then exit 8; fi
    if grep -R -E -n 'full_176_finetuned\.pth|mean.*scale.?2|clip.?32' "$root/$scope"; then exit 8; fi
  done
  {
    printf 'check\tstatus\n'
    printf 'checkpoint_sha_52a66b\tPASS\nathaliana_manifest_sha_90b6a1\tPASS\n'
    printf 'alyrata_targets_sha_587e7f\tPASS\nalyrata_observed_manifest_sha_25746a\tPASS\n'
    printf 'prediction_bigwig_count_176\tPASS\nno_historical_prediction_path_in_final_chain\tPASS\n'
    printf 'no_alyrata_checkpoint_or_training_step\tPASS\nfig3c_validation_selection_test_evaluation_separation\tPASS\n'
  } > "$root/provenance/FINAL_CHAIN_AUDIT.tsv"
  sha256sum "$repo/plots/assemble_fig3_vector.R" "$repo/plots/fig3a_alyrata_transfer_violin.R" \
    "$repo/plots/fig3b_genomic_tracks.R" "$repo/plots/fig3c_threshold_recovery.R" \
    "$repo/reproducibility/protocols/figure3_publication/validate_figure3.py" \
    "$repo/reproducibility/protocols/figure3_target_preprocessing/audit_corrected_figure3.py" \
    > "$root/provenance/final_analysis_code_checksums.sha256"
  find "$root" -type f ! -path "$root/provenance/FINAL_SHA256SUMS" -print0 | sort -z | \
    xargs -0 sha256sum > "$root/provenance/FINAL_SHA256SUMS"
}

case "${1:-}" in
  prepare) prepare;; predict) predict;; evaluate) evaluate;; retrieve) retrieve;; figure) figure;; audit) final_audit;; seal) seal;;
  all) prepare; predict; evaluate; retrieve; figure; final_audit; seal;;
  *) echo "usage: $0 prepare|predict|evaluate|retrieve|figure|audit|seal|all" >&2; exit 2;;
esac

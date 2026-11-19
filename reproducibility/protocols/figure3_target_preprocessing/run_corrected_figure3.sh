#!/usr/bin/env bash
# Reproduce evaluation/retrieval/publication Figure 3 from canonical A. lyrata targets.
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
python_bin=/mnt/home/john7932/anaconda3/envs/enformer/bin/python
plots_sif=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer-plots.sif
old_root=/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_canonical_20260826
target_root=/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_target_preprocessing_20260831
result_root="${FIG3_RESULT_ROOT:-/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_canonical_targets_20260831}"
figure_out="${PHYTOFORMER_FIG3_OUTPUT_ROOT:-$repo/reproducibility/protocols/figure3_publication/canonical_figure3_sum1_softclip192_20260831}"
observed="$target_root/canonical_observed_bigwigs_exact_extremeclip/canonical_observed_targets.tsv"
preds="$old_root/prediction_stage/preds_list.tsv"
percents=(0.1 0.25 0.5 1 2 2.5 5 7.5 10 15 20 30)

stage="${1:-all}"
[[ "$stage" =~ ^(evaluate|retrieve|audit|figure|all)$ ]] || {
  echo "usage: $0 [evaluate|retrieve|audit|figure|all]" >&2; exit 2;
}

evaluate() {
  [[ ! -e "$result_root/evaluation" && ! -e "$result_root/evaluation_cache" ]] || {
    echo "Refusing cached/colliding evaluation output" >&2; exit 3;
  }
  mkdir -p "$result_root"
  "$python_bin" -u "$repo/zero_shot/eval_zero_shot.py" \
    --pred-list "$preds" --targ-list "$observed" --whole-genome --bin 128 \
    --jobs 2 --intra-threads 40 --cache-dir "$result_root/evaluation_cache" \
    --progress --flush-every 8 --skip-per-target-plots \
    --use-target-sumstat-from-list --outdir "$result_root/evaluation"
}

retrieve() {
  [[ ! -e "$result_root/retrieval" ]] || {
    echo "Refusing cached/colliding retrieval output" >&2; exit 3;
  }
  mkdir -p "$result_root/retrieval"
  "$python_bin" "$repo/reproducibility/protocols/run_retrieval_threshold_grid.py" \
    --pred-bw "$old_root/prediction_stage/predictions/SRR29564189_avg2.pred.bin128.bw" \
    --true-bw "$target_root/canonical_observed_bigwigs_exact_extremeclip/SRR1162929_avg2.sum1.softclip192.bin128.bw" \
    --outdir "$result_root/retrieval" --mark H3K4me3 --bin-size 128 \
    --scale rank --write-bed --percents "${percents[@]}"
  "$python_bin" "$repo/reproducibility/protocols/run_retrieval_threshold_grid.py" \
    --pred-bw "$old_root/prediction_stage/predictions/SRR18908798_avg2.pred.bin128.bw" \
    --true-bw "$target_root/canonical_observed_bigwigs_exact_extremeclip/SRR1162931_avg2.sum1.softclip192.bin128.bw" \
    --outdir "$result_root/retrieval" --mark H3K27me3 --bin-size 128 \
    --scale rank --write-bed --percents "${percents[@]}"
}

audit() {
  [[ ! -e "$result_root/numerical_audit_final" ]] || {
    echo "Refusing cached/colliding numerical audit output" >&2; exit 3;
  }
  "$python_bin" "$repo/reproducibility/protocols/figure3_target_preprocessing/audit_corrected_figure3.py" \
    --old-evaluation "$old_root/evaluation" --new-evaluation "$result_root/evaluation" \
    --metadata "$repo/preprocess/athaliana_tair10_targets.txt" \
    --old-retrieval "$old_root/retrieval" --retrieval "$result_root/retrieval" \
    --outdir "$result_root/numerical_audit_final"
}

figure() {
  [[ ! -e "$figure_out" ]] || { echo "Refusing existing figure output" >&2; exit 3; }
  mkdir -p "$figure_out" /tmp/phytoformer-fontconfig-cache
  singularity exec --bind /mnt/gs21,/mnt/home,/tmp "$plots_sif" env \
    FONTCONFIG_FILE="$repo/plots/fontconfig-phytoformer.conf" \
    R_LIBS=/mnt/home/john7932/R/x86_64-pc-linux-gnu-library/4.3 \
    Rscript "$repo/plots/assemble_fig3_vector.R" \
      --input-dir="$result_root/retrieval" --outdir="$figure_out" \
      --metadata="$repo/preprocess/athaliana_tair10_targets.txt" \
      --rankings-h3k4me3="$result_root/evaluation/per_target/idx1__SRR1162929_avg2/rankings.tsv" \
      --rankings-h3k27me3="$result_root/evaluation/per_target/idx0__SRR1162931_avg2/rankings.tsv" \
      --pairwise-metrics="$result_root/evaluation/pairwise_metrics.csv" \
      --pred-bw-dir="$old_root/prediction_stage/predictions" \
      --observed-manifest="$observed" \
      --fasta=/mnt/gs21/scratch/john7932/enformer/alyrata/preprocess/Alyrata_384_v1_scaffolds1_15.fa
  python3 "$repo/reproducibility/protocols/figure3_publication/validate_figure3.py" --root "$figure_out"
  cp "$target_root/TARGET_VALIDATION.json" "$figure_out/"
  cp "$target_root/threshold_selection/threshold_selection_provenance.json" "$figure_out/"
  cp "$target_root/canonical_observed_bigwigs_exact_extremeclip/observed_bigwig_provenance.json" "$figure_out/"
  cp "$result_root/evaluation/summary.json" "$figure_out/EVALUATION_SUMMARY.json"
  cp "$result_root/numerical_audit_final/"* "$figure_out/"
  (cd "$figure_out" && find . -type f ! -name SHA256SUMS -printf '%P\n' |
    sort | xargs sha256sum > SHA256SUMS && sha256sum -c SHA256SUMS)
}

case "$stage" in
  evaluate) evaluate ;;
  retrieve) retrieve ;;
  audit) audit ;;
  figure) figure ;;
  all) evaluate; retrieve; audit; figure ;;
esac

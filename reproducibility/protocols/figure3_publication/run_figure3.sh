#!/usr/bin/env bash
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
plots_sif=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer-plots.sif
canonical=/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_canonical_20260826
out=${PHYTOFORMER_FIG3_OUTPUT_ROOT:-$repo/reproducibility/protocols/figure3_publication/canonical_figure3_20260831}

[[ ! -e "$out" ]] || { echo "Refusing collision: $out" >&2; exit 2; }
mkdir -p "$out" /tmp/phytoformer-fontconfig-cache

singularity exec --bind /mnt/gs21,/mnt/home,/tmp "$plots_sif" env \
  FONTCONFIG_FILE="$repo/plots/fontconfig-phytoformer.conf" \
  R_LIBS=/mnt/home/john7932/R/x86_64-pc-linux-gnu-library/4.3 \
  Rscript "$repo/plots/assemble_fig3_vector.R" \
    --input-dir="$canonical/retrieval" \
    --outdir="$out" \
    --metadata="$repo/preprocess/athaliana_tair10_targets.txt" \
    --rankings-h3k4me3="$canonical/evaluation/per_target/idx1__SRR1162929_avg2/rankings.tsv" \
    --rankings-h3k27me3="$canonical/evaluation/per_target/idx0__SRR1162931_avg2/rankings.tsv" \
    --pairwise-metrics="$canonical/evaluation/pairwise_metrics.csv" \
    --pred-bw-dir="$canonical/prediction_stage/predictions"

python3 "$repo/reproducibility/protocols/figure3_publication/validate_figure3.py" --root "$out"
cp "$canonical/provenance/run_identity.tsv" "$out/CANONICAL_RESULT_IDENTITY.tsv"
cp "$canonical/comparison/comparison_summary.json" "$out/HISTORICAL_COMPARISON_SUMMARY.json"
(
  cd "$out"
  find . -type f ! -name SHA256SUMS -printf '%P\n' | sort | xargs sha256sum > SHA256SUMS
  sha256sum -c SHA256SUMS
)
echo "FIGURE 3 COMPLETE: $out"

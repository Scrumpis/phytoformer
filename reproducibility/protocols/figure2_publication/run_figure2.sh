#!/usr/bin/env bash
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
plots_sif=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer-plots.sif
python_bin=${PYTHON_BIN:-/mnt/home/john7932/anaconda3/envs/enformer/bin/python}
out=${PHYTOFORMER_FIG2_OUTPUT_ROOT:-/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3}
full_run=/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100
full_eval="$full_run/test_evaluation_rc_tta.20260828T093011-0400"
checkpoint="$full_run/seed42/model.pth"
subset_fig=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_frozen_preprocessing/figure2b_converged_probes_20260830
fig2c_revalidation="$repo/reproducibility/protocols/fig2c_revalidation_20260828"
fig2c_canonical="$repo/reproducibility/protocols/figure2_publication/canonical_fig2c_20260831"
dataset_manifest="$repo/reproducibility/protocols/subset_finetune_frozen_preprocessing/dataset_manifest.json"

[[ ! -e "$out" ]] || { echo "Refusing collision: $out" >&2; exit 2; }

"$python_bin" "$repo/reproducibility/protocols/figure2_publication/prepare_figure2.py" \
  --full-eval "$full_eval" --checkpoint "$checkpoint" \
  --subset-figure-root "$subset_fig" --fig2c-revalidation "$fig2c_revalidation" \
  --fig2c-canonical "$fig2c_canonical" \
  --dataset-manifest "$dataset_manifest" \
  --output "$out"

mkdir -p /tmp/phytoformer-fontconfig-cache
singularity exec --bind /mnt/gs21,/mnt/home,/tmp "$plots_sif" env \
  FONTCONFIG_FILE="$repo/plots/fontconfig-phytoformer.conf" \
  R_LIBS=/mnt/home/john7932/R/x86_64-pc-linux-gnu-library/4.3 \
  Rscript "$repo/plots/assemble_fig2_vector.R" \
    --source-dir="$out/source_data" --outdir="$out"

"$python_bin" "$repo/reproducibility/protocols/figure2_publication/validate_figure2.py" --root "$out"
(
  cd "$out"
  find . -type f ! -name SHA256SUMS -printf '%P\n' | sort | xargs sha256sum > SHA256SUMS
  sha256sum -c SHA256SUMS
)
echo "FIGURE 2 COMPLETE: $out"

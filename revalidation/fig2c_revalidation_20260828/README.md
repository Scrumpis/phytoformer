# Figure 2C and full-176 preprocessing A/B revalidation

Date: 2026-08-28

## Purpose and status

This isolated analysis remakes the canonical Figure 2C locus with the
revalidated sum-x1/soft-clipped checkpoint and compares the historical and new
176-track evaluations. No model was trained, and no canonical checkpoint,
dataset, evaluation, figure, script, or README was modified.

Status: **PASS**. The output validator passed exact track-identity, delta
arithmetic, summary, figure, clipping-diagnostic, and provenance checks.

## Inputs

- Current canonical historical checkpoint (BF16 training):
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/full_176_subset_protocol_bf16_lr1e-4_20260727/full_176_finetuned.pth`
  (`243084606d092a8b53426bc5a8a9457f85b420392f2f2dc33f7509a3e4468c1a`)
- Closest protocol-matched historical checkpoint (FP16 historical trainer):
  `/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/tair10_targets_no_overlap_finetuned_enformer.pth`
  (`e33c316aca26430ba46af786ee19bc2997e317014de83caa33418e2c39b7c720`)
- Revalidated checkpoint:
  `/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100/seed42/model.pth`
  (`52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`)
- Canonical historical evaluation:
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/full_176_subset_protocol_bf16_lr1e-4_20260727/held_out_test_evaluation`
- Newly matched FP16 historical evaluation:
  `historical_fp16_matched_evaluation/`
- Revalidated evaluation:
  `/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100/test_evaluation_rc_tta.20260828T093011-0400`

All three evaluations use the same strict 176-track adapter, 46 leakage-safe
test windows, RC-TTA, CUDA BF16 evaluation autocast, FP32 predictions and
metrics, and per-track correlation definitions. The historical FP16 checkpoint
was re-evaluated because its older output did not explicitly record the current
precision contract. The matched rerun completed successfully and closely
reproduced its earlier metrics.

Track indices, identifiers, and BigWig paths match one-to-one across the old and
new manifests. Descriptions differ because the new manifest retains the later
curated descriptions; joins therefore use the exact index + identifier + file
identity, not description text or row position alone.

## Figure 2C provenance

The current canonical workflow is `plots/fig2c_genomic_tracks.R`, fed by
`revalidation/extract_fig2c_heldout_tracks.py`. Its fixed contract is:

- locus: `Chr4:14,310,000-14,325,000`;
- corrected held-out test example: zero-based example 5, target window
  `Chr4:14,210,432-14,325,120`;
- ATAC: index 21, `SRR12362023_avg4`;
- CAGE: index 142, `SRR10881981_avg3`;
- ChIP: index 2, `SRR31357470_avg2` (H3K36me3);
- panel order: ATAC, CAGE, ChIP;
- trace order: zero-shot, fine-tuned, true data;
- model/target bins: 128 bp; display bins: 25 bp;
- each displayed trace is visually capped at its own 99.5th percentile;
- dimensions: 10.2 by 3.9 inches;
- colors: zero-shot `#3B6C8E`, fine-tuned `#D989A6`, truth `#f28e1c`.

`run_revalidation.py` is a revalidation-local adaptation, not a modification of
the canonical R script. It preserves those locus, track, order, binning,
quantile, dimensions, labels, and colors, and adds SVG output. The intentional
difference is that “True data” now comes from the decoded evaluation target
array. The canonical R panel used the raw BigWig, which cannot show the actual
training/evaluation clipping transformation. Correlation labels are calculated
from the plotted 25-bp representation rather than entered manually.

The canonical H3K36me3 display region is below both clipping thresholds and is
therefore not a useful clipping stress test. The supplemental panel uses a
deterministically selected coherent high-signal H3K4me1 region:
`SRR15853528_avg2`, test example 21, `Chr3:13,589,000-13,604,000`.

## Visual findings

- The canonical displayed ChIP target has no hard-clip or soft-clip-region bins.
  Its maximum is 1.356 in historical units (86.812 in corrected equivalent
  units) and 86.812 in the new target. The old and new truth shapes therefore
  agree at this locus after accounting for the exact 64-fold representation
  change.
- At the strong H3K4me1 locus, 27.97% of historical target bins equal the hard
  ceiling of 32 and the longest ceiling run is 31 consecutive 128-bp bins. The
  historical truth is visibly flat-topped.
- Under new soft clipping, 45.76% of bins in that deliberately extreme locus
  are in the nonlinear region above 608, but the maximum value is unique and
  the longest maximum run is one bin. The new truth retains graded peak heights
  rather than forming a clipping plateau.
- Across all 4,492,544 test ChIP observations, 0.2154% are above the new
  soft-clipping threshold. Soft clipping uses
  `f(x)=x` for `x<=T` and `f(x)=T+sqrt(x-T)` above `T`; it compresses without a
  ceiling, so post-threshold values remain ordered. Apparent plateaus can still
  arise from float16 quantization or the plot's visualization-only 99.5th
  percentile cap, but not from the mathematical soft clip itself.
- The new prediction follows the ordinary Figure 2C H3K36me3 locus better
  (`R=0.834` versus historical `R=0.739`). At the deliberately extreme H3K4me1
  locus, the new prediction is smooth and under-resolves the newly exposed
  amplitude structure (`R=0.398` versus historical `R=0.705` against the old
  hard-clipped truth). This is local model underfitting, not evidence that the
  new truth remains clipped flat.

## Formal A/B findings

The primary requested comparison uses the currently canonical historical BF16
model versus the new FP16 model:

- Pearson improved for 121/176 tracks and worsened for 55/176; mean delta
  `+0.02994`, median delta `+0.02717`.
- Spearman improved for 120/176 and worsened for 56/176; mean delta `+0.03110`,
  median delta `+0.03686`.
- ChIP drove the overall gain: mean Pearson `0.70831 -> 0.75921`, 88/109 tracks
  improved; mean Spearman `0.67476 -> 0.73407`, all 109 tracks improved.
- All three CAGE tracks improved: mean Pearson `0.53658 -> 0.60239`; mean
  Spearman `0.41066 -> 0.44205`.
- ATAC did not broadly improve: mean Pearson `0.71370 -> 0.70625` with 30/64
  improving; mean Spearman `0.69004 -> 0.67309` with only 8/64 improving.

The FP16-to-FP16 sensitivity comparison strengthens the same assay-specific
pattern: ChIP mean Pearson rises by `0.09809` with 98/109 tracks improved,
whereas ATAC mean Pearson falls by `0.01766`.

These are descriptive preprocessing/run comparisons, not a pure causal
one-variable experiment. The primary comparison differs in training
implementation and precision (historical BF16 versus new FP16). The closer
FP16 comparison uses the same historical trainer and seed, but the historical
run had a 60-epoch maximum and selected epoch 26, whereas the new run had a
100-epoch maximum and selected epoch 66. Consequently, improvements cannot be
attributed exclusively to clipping/sum/scale without a fully controlled
training replicate.

## Outputs

- `fig2c_revalidated_checkpoint.{svg,png,pdf}`
- `fig2c_old_vs_new_comparison.{svg,png,pdf}`
- `strong_chip_old_vs_new_comparison.{svg,png,pdf}`
- `ab_metric_summary.{svg,png,pdf}`
- `joined_per_track_metrics.tsv`
- `joined_per_track_metrics_protocol_matched.tsv`
- `overall_summary.tsv`
- `assay_summary.tsv`
- `metric_extremes.tsv`
- `fig2c_track_values.tsv`
- `fig2c_displayed_region_correlations.tsv`
- `chip_target_diagnostics.tsv`
- `provenance.json`
- `SHA256SUMS`

## Reproduction

The original output directory is intentionally collision-protected. To perform
a clean reproduction into a new directory:

```bash
set -euo pipefail
repo=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer
rerun="$repo/revalidation/fig2c_revalidation_20260828_rerun"
test ! -e "$rerun"
mkdir "$rerun"
PHYTOFORMER_FIG2C_AB_OUT="$rerun" \
  bash "$repo/revalidation/fig2c_revalidation_20260828/run_all.sh"
```

Success ends with `OUTPUT VALIDATION: PASS` and `STATUS: PASS`.

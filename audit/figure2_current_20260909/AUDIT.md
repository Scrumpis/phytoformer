# Current Figure 2 provenance audit — 2026-09-09

Verdict: FIGURE 2 FULLY CANONICAL (matches the frozen Figure-2 contract).

No figure, canonical source table, prediction, checkpoint, or production script was modified or regenerated. Only new audit evidence and PUBLICATION_STATUS.md were written.

## Current artifact and pipeline

Current root: `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3`.
Final SVG: `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3/Fig2.svg`.
Final PDF: `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3/Fig2.pdf`.

- `Fig2.svg` SHA-256 `b29e937c156d7452ed8c7f1dc46a08770626d258b18f9ecebdcd58ae3a068a8a` (verified).
- `Fig2.pdf` SHA-256 `9f5ff85001e579e5f65e807e6ae356ecabc966f53dfbebe9628230b1dacfeca2` (verified).
- `Fig2.png` SHA-256 `6b7b9ba494e9ae38c69a59be69bbcfef5e12e16d015f51d1afc9e50585713237` (verified).
- `source_data/fig2a_per_track_metrics.tsv` SHA-256 `d47975ebc7cfb50c7a4d1197296f24339467dae570f7a5b755130f073e8e23ea` (verified).
- `source_data/fig2b_subset_aggregate_metrics.tsv` SHA-256 `03861a43c41249f7f7186952f4174b7519cc9266e4c2b8a1efe21a6a97e4d34a` (verified).
- `source_data/fig2b_subset_cell_metrics.tsv` SHA-256 `40d324344a6d10451b4a69b4395e26721dc4e3b6c3d6df354ef3e221dc026148` (verified).
- `source_data/fig2c_track_values.tsv` SHA-256 `a275595b73ce4548ff95759435b97cf7c957b25cdc57bbc43631d6f574bd9c97` (verified).
- `FIG2_RESULTS_DATA_SUMMARY.tsv` SHA-256 `7ed04343af55e7a66b5af110e8262761257e3ae90026f41756fa39f87454a4ab` (verified).
- `FIG2_RESULTS_DATA_SUMMARY.md` SHA-256 `5fc1037da3694ca40379689095b00a6cc96f547024b0cd428f10d43402c3861f` (verified).
- `figure2_source_manifest.json` SHA-256 `4a4f2bb7af929b1480d1d528fd5b1b701e1f08343647922be0c9526e00011460` (verified).
- `artwork_validation.json` SHA-256 `38763a849a943aba6eb8b4a2bd57438ae56223569b0aad263d75caf5fb6ad30c` (verified).

Generating scripts (all frozen code hashes verified):

- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/assemble_fig2_vector.R`: `22b2011f0759229e74e4dee81e47f8ff30647f0b6e2e313c8bd6fbf09fe3b7a4`.
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/revalidation/figure2_publication/prepare_figure2.py`: `17562d48f6c433079e9980f7d8de8f4fd16beb52e64ac2d727be3cae737cc41d`.
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/revalidation/figure2_publication/validate_figure2.py`: `2b20ba5185a899bdd4e1400ad53c82b02ddbce16f6e6a938178a7474d1c28269`.
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/revalidation/figure2_publication/run_figure2.sh`: `9a3ad9cfb991115b1f10200cf8d81ee719bc253a879a00ef7a128d91b8154db7`.
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/revalidation/figure2_publication/write_figure2_results_summary.py`: `ce71f2b26e3376f6dcdbcd32f343baeb84040b35e8dfcbbaf37d94f95de24da8`.

Actual canonical evaluation: `/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100/test_evaluation_rc_tta.20260828T093011-0400`. It is a sibling of `seed42`, **not inside seed42**. Checkpoint: `/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100/seed42/model.pth`; recomputed SHA-256 matches `52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`.

## Panel a

The plot reads source_data/fig2a_per_track_metrics.tsv, retains finite pearson_r values, asserts 176 rows, draws 32 histogram bins and calculates median directly. No rows were filtered here. Preparation copies the canonical table verbatim. The SVG text explicitly says median = 0.749.

```json
{
  "plotted": {
    "n": 176,
    "mean": 0.7372829224914312,
    "median": 0.748722106218338,
    "min": 0.42247989773750305,
    "max": 0.8695999979972839,
    "sha256_float64_little_endian": "5e0c34e3403029bbcdbd935754ca44a27b81ca9c5bc800a9b255bf274f764896"
  },
  "canonical": {
    "n": 176,
    "mean": 0.7372829224914312,
    "median": 0.748722106218338,
    "min": 0.42247989773750305,
    "max": 0.8695999979972839,
    "sha256_float64_little_endian": "5e0c34e3403029bbcdbd935754ca44a27b81ca9c5bc800a9b255bf274f764896"
  },
  "identical": true,
  "max_absolute_difference": 0.0,
  "differing_tracks": 0,
  "files_byte_identical": true,
  "table_sha256": "d47975ebc7cfb50c7a4d1197296f24339467dae570f7a5b755130f073e8e23ea"
}
```

All 176 Pearson values were also recomputed independently from retained FP32 prediction/target arrays with scipy.stats.pearsonr over 46 × 896 bins per track: exact equality to the canonical TSV. See panel_a_176_row_comparison.tsv for every track, in output order.

## Panel b

Source: `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_frozen_preprocessing/figure2b_converged_probes_20260830`.
The source_data aggregate and cell tables are byte-bound to the frozen figure. All 42 cells were traced to their individual evaluation files, subset manifests, identifiers and parent output indices; all 14 means and SEs recomputed. Complete exact paths, track lists and checkpoint identities are in panel_b_42_cell_trace.tsv.

The seven sizes use 1/2/4/8/16/32/64 ATAC plus the same number of ChIP tracks; CAGE is intentionally absent. For each size there are three independently sampled target subsets, each trained with seed 42 in both conditions. These are not three training seeds or biological replicates.

Both conditions use dataset_403c3e65774b1253, unchanged canonical target preprocessing, ordering from the same selected manifest, and all 46 canonical test windows with BF16/RC-TTA and FP32 metrics. Probe cached test targets were compared against the full-model target archive and are exactly equal. Its train/valid cache manifest is hash-linked to the canonical dataset and pretrained snapshot (probe_cache_source_contract.json).

Fine-tuning updates the trunk and selected head; the converged linear probe uses a frozen mammalian trunk, FP32 head optimization, LR 0.001, AdamW, 120000 updates, validation every 500, best validation Poisson NLL. Subset fine-tuning is a separate BF16-trained experiment, not the full-176 FP16 checkpoint. These intentional protocol differences do not mix target preprocessing.

Statistic: arithmetic mean of three run-specific median held-out per-track Pearsons; error bars are sample SD / sqrt(3). The varying target composition means the curve does not isolate the effect of track count alone.

| Tracks | Fine-tuned mean | SE | Probe mean | SE |
|---|---|---|---|---|
| 2 | 0.669086366891861 | 0.06402665742016815 | 0.4430459340413411 | 0.03839505226184827 |
| 4 | 0.7257564067840576 | 0.028701370047512543 | 0.5199913581212362 | 0.011496030079415328 |
| 8 | 0.7290358344713846 | 0.009191508697028214 | 0.5338767766952515 | 0.018216201011928727 |
| 16 | 0.731261134147644 | 0.0037823090315697193 | 0.5190878311793009 | 0.005259181540068829 |
| 32 | 0.6979713439941406 | 0.005889917760449497 | 0.5110262632369995 | 0.003077333083552172 |
| 64 | 0.6919944882392883 | 0.016787716282791583 | 0.5049507816632589 | 0.0020839971277591724 |
| 128 | 0.697280764579773 | 0.010093797197441905 | 0.5090895096460978 | 7.667876227010087e-05 |

## Panel c

Current source table: /mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3/source_data/fig2c_track_values.tsv
Plant prediction/truth intermediate: /mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/revalidation/fig2c_revalidation_20260828/fig2c_track_values.tsv (only plot=canonical_fig2c, regime=New, prediction/truth rows).
Zero-shot intermediate: /mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/revalidation/figure2_publication/canonical_fig2c_20260831/fig2c_zero_shot_tracks.tsv.

All 1071 plotted source scores (3 assays × 3 signals × 119 bins) are exactly equal to their retained source arrays. Canonical test record 5 was decoded afresh, and its complete 896 × 176 target matrix equals the evaluator target matrix. Its encoded sequence equals the historical record used for zero-shot prediction byte-for-byte. This justifies reusing sequence-only zero-shot predictions while replacing observed targets with canonical preprocessing.

Display Chr4:14310000–14325000; target interval 14210432–14325120; input interval 14169472–14366080. All 119 overlapping 128-bp bins are included in correlations, including the edge bins clipped visually at the display bounds.

Zero-shot source: `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826/human_test_predictions.float32.npy`, SHA `7d7c35cfb8e8e11aee84d407e1520514057e83b2835f9cfa1af4ffc1426a45ee` verified. Mammalian human head, revision affe5713ae9017460706a44108289b13c5fee16c, BF16 inference. Fine-tuned and observed sources are the canonical evaluation predictions_and_targets.npz (SHA verified in additional_provenance_checks.json).

| Assay | Plant index / identifier | Human index / identifier | Zero-shot r | Fine-tuned r |
|---|---|---|---|---|
| ATAC | 21 / SRR12362023_avg4 | 917 / ENCFF133IZI | 0.0776703437014085 | 0.9603113683760413 |
| CAGE | 142 / SRR10881981_avg3 | 1076 / ENCFF006FZE | 0.10893527622141921 | 0.7392911714580331 |
| ChIP | 2 / SRR31357470_avg2 | 829 / ENCFF967TSR | 0.1952960348411336 | 0.8312159637299038 |

Observed preprocessing: sum, scale1; ATAC clip256, CAGE clip64, ChIP clip608. Correlations use original scores, not display-normalized heights. Browser heights are independently capped at each trace’s 99.5th percentile and divided by that cap; no smoothing. Thus the browser is a normalized shape comparison, not shared absolute signal units.

The frozen zero-shot pairings are illustrative preserved channels, **not current global best matches**: ATAC human USF1:H1-hESC, CAGE human MYC:MCF-7, ChIP human EZH2:HeLa-S3. Their recorded current whole-test ranks are 2, 650 and 1572. Do not describe this panel as best-matched zero-shot performance. This distinction is intentional in the frozen contract, not a preprocessing mismatch.

## Numerical search

Full repository text hits are retained in repository_numeric_hits.txt; additional external training/revalidation summary hits in external_summary_numeric_hits.txt. Searches covered the six requested prefixes; no inference about experiment identity was made from numeric similarity. Thousands of incidental per-track, per-window, Figure-1/Figure-3 and historical values are present; the hit inventory preserves file and line context.

- 0.7373 / 0.737: canonical full-176 test **mean** 0.7372829224914312, RC-TTA, final preprocessing. Sources include canonical summary.json, current FIG2_RESULTS_DATA_SUMMARY.md line 17 and results_numbers_audit_20260831/full_176_overall_summary.tsv.
- 0.7487 / 0.749: canonical full-176 test **median** 0.748722106218338. Current summary line 18 and SVG median annotation. No mean/median swap.
- A concrete source that rounds to 0.7313 is panel-b **16-track fine-tuned mean of subset medians**, 0.731261134147644, SE 0.0037823090315697193. Three input medians: 0.7376990914344788, 0.7314819395542145, 0.7246023714542389. Current summary line 47 and subset aggregate table. This is not a full-176 mean, validation result or alternate TTA evaluation.
- Another distinct literal 0.7313-prefix match is **ChIP-only median** 0.731372207403183 in subset_frozen_preprocessing/tair10_targets_8_rep1/run_1d50d34fed129895/evaluation/summary.json. It is not the full subset median or the 176-track median.
- Incidental 0.7313/0.7373 values also occur in superseded shared-locus search tables and individual-track signal statistics; they do not feed current Figure 2.
- Historical full-model evaluations are separately inventoried in historical_full_summaries.json. The July BF16 old-preprocessing full-176 comparator has mean/median 0.7073465898971666 / 0.7245913743972778; the FP16 historical matched evaluation has 0.6822951199825514 / 0.706779807806015. Both report RC-TTA. Neither supplies current panel a. No evidence ties 0.7313 to a canonical no-TTA result; its documented Figure-2 aggregate source is the 16-track point.

## Validation executed

- `python3 revalidation/figure2_publication/verify_canonical_nature_plants_fig2.py`: PASS, 11 frozen artifacts plus pinned generation code and Results audit sources.
- `/mnt/home/john7932/anaconda3/envs/enformer/bin/python audit/figure2_current_20260909/check_values.py`: PASS; all panel-a values, 12 input hashes, six panel-c correlations, 42 subset cells, 14 aggregates, canonical TFRecord equality.
- Same Python on `audit/figure2_current_20260909/check_provenance.py`: PASS; actual data/archive/zero-shot hashes and all 176 Pearson calculations from stored arrays.
- Read-only rg searches, SVG text inspection and probe cache provenance checks. One initial cache lookup used manifest.json and found no file; recovered authoritative cache_manifest.json and verified its hash.

No model inference or retraining was needed. Historical execution itself is established from preserved provenance rather than rerun; the 21 fine-tuned subset checkpoint binaries were not all rehashed in this pass (their recorded hashes, evaluator outputs and source tables were traced). Canonical full checkpoint and probe heads were rehashed.

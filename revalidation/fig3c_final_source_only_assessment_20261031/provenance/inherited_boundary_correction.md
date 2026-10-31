# Figure 3 terminal-boundary correction: completed numerical impact report

**Branch / HEAD:** `main` / `00baa99d33ef09fa1a83aefb3d42f383e2eb998c` (unchanged)  
**Scope:** isolated corrected terminal inference on the September 4 v2 A. lyrata reference; full fixed-mask Figure 3c enrichment comparison; full Figure 3a pairwise-correlation/ranking comparison. Frozen artwork, manuscript claims, September 4 v2 source results, and historical predictions were not modified.

## Execution and identity

Slurm job `19829222` ran on H200 node `nfh-003`, partition `general-short`, 20 CPUs, 160 GiB, elapsed `00:22:09`, exit `0`. The job re-ran the six synthetic boundary tests (all passed) and a new synthetic BigWig merge test (passed). The model was strictly loaded as a single head with 176 outputs. The inference command used the authoritative checkpoint, A. lyrata MN47 FASTA, target channel manifest, local pinned Enformer base snapshot, `--dtype bf16`, and `--batch-windows 8`; it selected only the 14 affected scaffolds and emitted the terminal-only contribution after the prior regular-window endpoint.

Key identities: Enformer SIF SHA256 `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`; September 4 v2 checkpoint `52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`; A. thaliana target manifest `90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d`; A. lyrata FASTA `b5875028bc45727df0fd9755c1d9c8228a30b5caf10d5515eed563f39ee551a5`; pinned Enformer base weights `99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c`. Full command inputs and hashes are in the run's `provenance/inputs.sha256`.

Output root (external, isolated): `/mnt/gs21/scratch/john7932/phytoformer_fig3_boundary_corrected_20261025/`. It contains 176 terminal-only BigWigs, 176 merged full corrected BigWigs, merge-coordinate/value hashes, complete corrected whole-genome pairwise results, both 17-threshold Figure 3c tables, 352 per-channel Figure 3a comparisons, and an SHA256 manifest. The job verified all listed files and printed `FIG3_BOUNDARY_CORRECTED_INFERENCE_AND_COMPARISONS=PASS`.

The merged corrected BigWigs contain exactly 5,840 newly inferred 128-bp bins per output track on 14 scaffolds. Coordinates (0-based, half-open):

| Scaffold | Corrected first start | Corrected final end | Bins/track |
|---|---:|---:|---:|
| scaffold_1 | 33,071,104 | 33,091,456 | 159 |
| scaffold_2 | 19,193,856 | 19,279,872 | 672 |
| scaffold_3 | 24,354,816 | 24,423,552 | 537 |
| scaffold_4 | 23,207,936 | 23,287,296 | 620 |
| scaffold_5 | 21,143,552 | 21,180,928 | 292 |
| scaffold_6 | 25,042,944 | 25,072,512 | 231 |
| scaffold_7 | 24,584,192 | 24,608,128 | 187 |
| scaffold_8 | 22,863,872 | 22,910,208 | 362 |
| scaffold_9 | 1,761,280 | 1,865,728 | 816 |
| scaffold_10 | 385,024 | 420,864 | 280 |
| scaffold_11 | 385,024 | 399,616 | 114 |
| scaffold_13 | 155,648 | 233,472 | 608 |
| scaffold_14 | 270,336 | 320,256 | 390 |
| scaffold_15 | 155,648 | 228,864 | 572 |

The authoritative old prediction manifest and all 176 original BigWigs were SHA256-hashed before and after the run; the before/after checksum manifests compare byte-for-byte equal. New outputs are separate files. The merged-output coordinate contract confirms the old values before each seam are numerically unchanged, terminal bins are full-width and contiguous with the prior coverage, and corrected coordinates match across all 176 tracks. Per-track source, overlay, and merged hashes are in `corrected_full/merge_report.json`.

## Figure 3c: fixed 95-window held-out population

The same 95 BED windows, 85,120 128-bp bins, selected channels (H3K4me3 channel 42; H3K27me3 channel 81), measured tracks, rank scaling, inclusive quantile cutoffs, missing-value handling, and analytical random-overlap definition were used. The test BED intersects exactly 320 affected bins on scaffold_14 (`270,336–311,296`). The historical calculation was recomputed first and validated against all 17 v22 source-table rows for overlap counts, expected overlap, and fold; it matched.

The complete 34-row table, including old/corrected true/predicted/overlap counts, expected random overlaps, folds, absolute and relative deltas, and selected-bin-set overlap/Jaccard, is `fig3c_all_17_thresholds_old_vs_corrected_20261025.tsv` in this audit directory. Mark-specific original comparison files are in the external output root at `fig3c_H3K4me3_old_vs_corrected.tsv` and `fig3c_H3K27me3_old_vs_corrected.tsv`.

| Mark | Top % | Overlap old → corrected | Expected overlap old → corrected | Fold old → corrected |
|---|---:|---:|---:|---:|
| H3K4me3 | 0.1 | 0 → 0 | 0.087899 → 0.086889 | 0 → 0 |
| H3K4me3 | 0.5 | 13 → 11 | 2.132002 → 2.242105 | 6.097556 → 4.906103 |
| H3K4me3 | 1 | 110 → 109 | 8.548026 → 8.538017 | 12.868468 → 12.766431 |
| H3K4me3 | 2 | 459 → 461 | 34.092011 → 34.552173 | 13.463565 → 13.342142 |
| H3K27me3 | 0.1 | 0 → 0 | 0.088922 → 0.088922 | 0 → 0 |
| H3K27me3 | 0.5 | 15 → 15 | 2.152021 → 2.162030 | 6.970193 → 6.937924 |
| H3K27me3 | 1 | 115 → 112 | 8.608083 → 8.548026 | 13.359537 → 13.102440 |
| H3K27me3 | 2 | 377 → 374 | 34.572180 → 34.512159 | 10.904722 → 10.836760 |

Across all thresholds both marks retain the same qualitative profile: zero overlaps at the top 0.1% (and 0.2%), increasing recovery at broader cutoffs, and enrichment above random where overlaps occur. The most noticeable relative change is H3K4me3 at 0.5% (two fewer overlaps; fold 6.10× to 4.91×); at the manuscript's 1% point the shifts are one H3K4me3 overlap and three H3K27me3 overlaps. These are real numerical differences, but do not change the interpretation or the absence of stringent top-0.1% recovery.

A separate extraction contains the exact measured and predicted values plus within-test rank percentiles for each of the 320 affected coordinates and both marks: `fig3c_affected_bins/scaffold14_320_test_bins_old_vs_corrected.tsv` in the external output root. H3K4me3 predictions differ at 320/320 bins (mean absolute delta 10.1423, max 91.9844); H3K27me3 differs at 318/320 bins (mean absolute delta 7.2296, max 57.9180). Full-test prediction-rank Spearman is 0.999942 and 0.999986, respectively. The extraction run `19830325` completed the value calculation but exited 1 at its self-including checksum-manifest step. The original manifest was preserved; a corrected separate `SHA256SUMS.verified` now validates the TSV and summary (`sha256sum -c` PASS). This checksum-script issue did not alter or invalidate the numerical outputs.

## Figure 3a: whole-genome correlations, ranks, and categories

The original whole-genome evaluator was rerun on all 176 merged tracks and the unchanged measured target tracks using its recorded covered-overlap masks, missing-value rules, binning, and target order. It produced 352 pairwise rows. The historical evaluation reproduces the frozen v22 heatmap's 352 values to `1e-12` before comparing corrected values.

- All 352 Pearson cells shift numerically; the maximum absolute per-cell change is `0.00032370` for the H3K27me3 target and `0.00027713` for the H3K4me3 target.
- 18/352 channels change global rank (8 for H3K27me3, 10 for H3K4me3); the observed changes are adjacent one-place swaps. The top channel remains 81 for H3K27me3 and 48 for H3K4me3.
- Across all 176 outputs, H3K27me3-target median Pearson changes `-0.01083805 → -0.01093182` (Δ `-0.00009377`), and maximum `0.46642561 → 0.46637748`. H3K4me3-target median changes `0.03004775 → 0.03005530` (Δ `+0.00000755`), and maximum `0.62978523 → 0.62984018`.
- The six manuscript category medians (H2A.Z, H3K27me3, H3K4me3 crossed with the two measured targets) move by at most `0.00012158`; their order and the broad active/repressive comparisons remain unchanged. Exact old/corrected medians for all plot groups are in `fig3a_category_medians.tsv`.
- The complete 176×2 per-channel old/corrected correlation and rank table is `fig3a_per_channel_old_vs_corrected.tsv`; the full 176-row heatmap matrix comparison is `fig3a_heatmap_matrix_old_vs_corrected.tsv`; the concise aggregate is `fig3a_summary.json`.

## Scientific decision

No evidence supports an interpretive or manuscript-claim change from this correction. Figure 3c's 1% values shift slightly, with a larger relative but two-bin absolute difference at H3K4me3 0.5%. Figure 3a's correlations/category medians barely move, although 18 channel ranks swap by one place and exact heatmap values change. The top-ranked channel for each target and category ordering are stable.

Keep Figure 3 v22 artwork and the September 4 v2 authority byte-for-byte unchanged. If manuscript production adopts corrected-coordinate values, make a separately approved successor artwork/source-data package; do not overwrite v22. The historical August 31 genome-wide ~84× result remains a separate model/population lineage and is not explained by this boundary correction.

## Job and validation record

- Main computation: Slurm job `19829222`, exit 0, 22:09, H200 node `nfh-003`; output logs `logs/phytoformer-public-release-audit-20261024/slurm/fig3-boundary-19829222.{out,err,status}`.
- Exact-bin detail extraction: Slurm job `19830325`, node `skl-136`; data calculation completed, then the checksum self-inclusion defect caused exit1. The independent corrected manifest `fig3c_affected_bins/SHA256SUMS.verified` passes. The job script now excludes `SHA256SUMS` from its own file list.
- No frozen figure, September 4 v2 output, manuscript claim, or historical prediction was edited. No commit or push.
- Remaining release blockers in this scope: user review/approval before any successor manuscript artwork or authority update; updated Enformer Dockerfile/build remains a separate pending release item. No further boundary computation is pending.

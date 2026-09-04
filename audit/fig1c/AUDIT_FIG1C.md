# Figure 1c publication audit

## Verdict

The numerical best-match calculation is complete and directionally correct, but the current biological grouping requires one correction before publication: 11 H2A.Z tracks are presently included in “Active histone”. They should be displayed as the separate recipient class **H2A.Z**, described as a context-dependent histone variant. The single generic total-H3 track is the sole omitted point and its exclusion from an active/repressive comparison is defensible only when disclosed.

| Audit item | Verdict |
|---|---|
| Data completeness | **PASS** |
| Plant metadata classification | **PASS WITH REQUIRED CATEGORY CORRECTIONS** |
| Human metadata classification | **PASS** for this independent, conservative audit ontology; it is not used by the production violin |
| Best-match directionality | **PASS** |
| Fig1c biological interpretation | **PASS WITH REQUIRED CATEGORY CORRECTIONS** |
| H2A.Z handling | **FAIL / RECOMPUTATION REQUIRED** for category summaries and plotting only; correlations do not require recomputation |
| Null/max-statistic handling | **PASS** for this audit; the production violin does not itself show a max-selected null |
| Fig1/Fig3 category consistency | **PASS WITH REQUIRED CATEGORY CORRECTIONS** |

## 1. Exact production data lineage

The current evidence root is `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v3`. Its data path is:

1. `revalidation/run_fig1_canonical_figure.sh` supplies the immutable human prediction tensor, canonical plant target archive, human metadata, and canonical plant manifest.
2. `revalidation/prepare_fig1_canonical_panels.py` independently computes Pearson correlations after flattening 46 held-out windows × 896 bins (41,216 bins per track), producing a 5,313 × 176 matrix.
3. The script writes `source_data/fig1_pearson_matrix.npy`, the row-complete `fig1_pairwise_metrics.tsv`, and `fig1_best_matches_by_plant_category.tsv` using `argmax` over the 5,313 human channels separately for every plant target.
4. `plots/assemble_fig1_vector.R` calls `plots/fig1c_best_match_categories.R`.
5. The panel-c R code groups by `plant_category`, filters `Other ChIP`, and draws the violin/points/median.

The canonical plant manifest is `/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap/targets.txt`, SHA-256 `90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d`. The matrix SHA-256 is `e524509eef98c8cd914196cd189f5fb3e4ea5e81f332d5d3ef0ac1376598b04e`.

`pred_*` fields refer to human Enformer predictions and human metadata. `targ_*` fields refer to observed *A. thaliana* targets. The current panel is grouped by the **plant recipient**, not by the human donor.

One plotted point is the maximum Pearson correlation, across all 5,313 human output channels, for one observed plant target, calculated over all 41,216 held-out genomic bins. It is not a window median, a donor-category mean, or a correlation grouped by human assay.

## 2. Completeness and best-match assertions

The actual files contain 5,313 unique human indices, 176 unique plant indices, and 935,088 finite correlations (`5,313 × 176`). Every Cartesian pair appears exactly once; there are no duplicates, missing pairs, or nonfinite values. TSV row order equals the matrix row-major order. Decimal TSV values agree with the binary matrix within `5 × 10^-16` absolute tolerance.

The stored winner table has exactly one row for each of 176 plant targets. Every human index and score equals an independent column-wise maximum of the binary matrix. There are no tied maxima at `10^-15` tolerance; the smallest first-versus-second winner margin is `4.2638 × 10^-5`.

## 3. Plant recipient ontology

The manifest contains exactly 109 ChIP, 64 ATAC, and 3 CAGE tracks. Exact marks are recorded in [plant_mark_frequency.tsv](plant_mark_frequency.tsv), and every manifest row is audited in [plant_track_category_audit.tsv](plant_track_category_audit.tsv).

| Proposed recipient class | Exact contents | n | Median best *r* |
|---|---|---:|---:|
| Active-associated histone marks | H3K4me3 27; H3K36me3 11; H3K4me1 8; H3K27ac 5; H3K9ac 5 | 56 | 0.2262 |
| H2A.Z | H2A.Z 11 | 11 | 0.2099 |
| Accessibility | ATAC 64 | 64 | 0.1717 |
| Repressive-associated histone marks | H3K27me3 41 | 41 | 0.1635 |
| Transcription | CAGE 3 | 3 | 0.1023 |
| Total H3 / nucleosome occupancy | H3 1 | 1 | 0.1641 |

The hypotheses are confirmed exactly:

- `SRR9119433_avg2`, index 27, `CHIP:H3:rosette_leaf (33d)` is the only current `Other ChIP`, the only generic total-H3 track, and the only row filtered from the production violin. Its winner is human `ENCFF146IXR`, `CHIP:H3K79me2:DND-41`, *r* = 0.164089.
- There are exactly 11 H2A.Z targets; all identities are explicitly listed in the plant audit TSV.
- Current code assigns all 11 to `Active histone` by substring matching. Thus current n=67 is exactly 56 active-associated PTM tracks plus 11 H2A.Z tracks.
- All 41 current `Repressive histone` tracks are H3K27me3. No other repressive plant mark occurs.
- No plant mark is unrecognized by the proposed exact ontology.

Recommended publication names are **Active-associated histone marks**, **Accessibility**, **H2A.Z**, **Repressive-associated histone marks**, and **Transcription**. The caption should state: “One total-H3 ChIP track was excluded from the biological-class comparison.”

## 4. Human donor ontology

All 5,313 channels are independently classified in [human_track_category_audit.tsv](human_track_category_audit.tsv): 1,362 active-associated histone PTM; 1,125 TF/cofactor; 684 accessibility; 638 transcription/CAGE; 528 repressive-associated histone PTM; 269 chromatin remodeler/epigenetic regulator; 230 architectural/cohesin; 178 RNA polymerase/transcription machinery; 175 other/unclassified; 63 RNA-binding/splicing; and 61 histone variant.

The classifier parses the exact ChIP target field before applying exact histone-PTM allow-lists. Consequently EZH2, RNF2, HDACs, SMARCA proteins, CTCF/cohesin, and Pol II cannot be labeled as histone PTMs merely because of biological function. Tagged names have only an `eGFP-`/`3xFLAG-` prefix removed. Remaining non-histone protein ChIPs default to TF/cofactor after explicit exclusions.

Every human Other/unclassified row and raw description is printed in [human_other_unclassified.tsv](human_other_unclassified.tsv). They comprise 120 `.` targets, H4K20me1 (36), H4K91ac (6), `abcam` (4), `active` (4), H3K23me2 (2), H3K9me1 (2), and H3T11ph (1). These are deliberately not forced into active/repressive categories. This category ontology is a reproducible audit classification, not a claim that all heterogeneous ENCODE protein targets have one uniquely correct biological role.

## 5. Which human classes win for which plant recipients?

The full retained donor identity for each eligible recipient is in [best_match_winners.tsv](best_match_winners.tsv); the disclosed total-H3 row is retained in [best_match_winners_all_176.tsv](best_match_winners_all_176.tsv). Raw counts and within-recipient percentages are in [best_match_donor_recipient_crosstab.tsv](best_match_donor_recipient_crosstab.tsv), and availability-normalized results are in [human_category_winner_enrichment.tsv](human_category_winner_enrichment.tsv).

- Plant ATAC does **not** usually choose human accessibility: only 3/64 winners are human ATAC/DNase. Active-associated human histone PTMs win 49/64 (76.6%), dominated by H3K4me1 (40 winners). This is 2.99-fold enriched relative to their 25.6% availability; accessibility winners are depleted (0.36-fold).
- Active-associated plant marks choose human active-associated PTMs in 24/56 cases (42.9%), but chromatin remodeler/epigenetic-regulator ChIPs win 30/56 (53.6%), principally RNF2 (19) and SMARCA4 (11). The latter class is strongly enriched because it is only 5.1% of available outputs.
- Plant H3K27me3 does not most often choose a repressive PTM. Human histone variants, overwhelmingly H2AFZ, win 24/41 (58.5%); exact repressive PTMs win 3/41. The histone-variant winner frequency is 50.98-fold its 1.15% channel availability. This is a strong but top-1/max-selection result, not evidence that H2A.Z is intrinsically “repressive”.
- Plant H2A.Z winners are heterogeneous: chromatin remodeler/regulators 5/11, TF/cofactor 3/11, accessibility 2/11, active PTM 1/11; no human histone-variant channel wins.
- Plant CAGE does **not** choose human CAGE at top 1. All three choose the same human RNF2 ChIP, with *r* = 0.105846, 0.102350, and 0.100538. Their best human CAGE correlations are approximately 0.051. With n=3 this cannot support a general claim that transcription transfers best into transcription.

## 6. Same-class test and top-k robustness

[same_class_vs_best_overall.tsv](same_class_vs_best_overall.tsv) compares each winner with the best available meaningful same-class human channel. Median overall versus same-class *r*, respectively, is: accessibility 0.1717 vs 0.1275; active marks 0.2262 vs 0.1735; H2A.Z 0.2099 vs histone-variant 0.1362; H3K27me3 0.1635 vs repressive PTM 0.1526; transcription 0.1023 vs CAGE 0.0511. Same-class is the overall winner for 3/64, 24/56, 0/11, 3/41, and 0/3 targets, respectively.

Top-k results in [topk_donor_category_composition.tsv](topk_donor_category_composition.tsv) show that conclusions are not reducible to one isolated winner, but composition changes with k:

- Active-associated PTMs remain the largest plant-ATAC donor class at k=5, 10, and 25 (40.6%, 36.3%, 33.6%).
- Active-associated plant marks increasingly favor active PTMs across their top sets (46.8%, 49.5%, 50.3% at k=5, 10, 25), while the extreme top-1 excess of regulator ChIPs attenuates.
- H2A.Z remains heterogeneous; accessibility is the largest category at k=10 and k=25.
- H3K27me3’s human histone-variant enrichment persists (24.4%, 18.0% at k=5,10, versus 1.15% availability), though active/repressive PTMs and TFs become more numerous by k=25.
- Plant CAGE top sets remain dominated by active-associated histone PTMs (60.0%, 63.3%, 64.0% at k=5,10,25); human CAGE is absent from the leading reported categories.

Thus the defensible conclusion is not “like always transfers to like.” The zero-shot representation often selects cross-assay chromatin features, with some same-class persistence for active histone marks but not for CAGE, H2A.Z, or ATAC top-1 winners.

## 7. Max-selection null

The available empirical null matrix was generated independently in the Figure 1a audit with seed 20260903 by a nonidentity permutation of the 46 whole target windows, preserving within-window structure and all marginal values while destroying aligned locus correspondence. It has the required 5,313 × 176 shape, is entirely finite, and has SHA-256 `c32afceee7c0ce1337684c6fb99255c1c2d2bccdbbe4423cb1dc4d65c3752fb7`.

This audit applied exactly the same maximum-over-5,313 operation to the null. Across all 176 recipients, observed median maximum *r* is 0.1962 versus null 0.0531; observed exceeds its paired null for 93.2% of targets. By proposed class, observed/null medians are: accessibility 0.1717/0.0333; active marks 0.2262/0.0838; H2A.Z 0.2099/0.0840; H3K27me3 0.1635/0.0527; transcription 0.1023/0.0105. Full values are in [max_selected_empirical_null_summary.tsv](max_selected_empirical_null_summary.tsv).

This resolves the main max-statistic concern: the observed best-match distribution was compared with a best-match null, not an all-pairs null. It is a diagnostic based on one deterministic whole-window permutation, not a formal multi-permutation p-value analysis.

## 8. Visualization recommendation

Retain the recipient violin as the main panel after separating H2A.Z and explicitly disclosing exclusion of total H3. It directly answers how best-match transfer varies among plant recipient classes. For CAGE, show all three points but do not draw or interpret a KDE shape. Add the donor→recipient raw-proportion and availability-normalized matrices as supplementary/Extended Data because they answer a distinct and biologically important question that the recipient violin cannot show.

Audit-only candidates are under [plots](plots): candidate A is the revised recipient display; candidate B contains raw winner percentages and availability-normalized enrichment; candidate C shows exact plant marks. None replaces or modifies production artwork.

## 9. Figure 3 consistency

Figure 3’s assay-level data labels already use `ChIP:H2A.Z`, and its browser rows explicitly compare H2A.Z with active and repressive marks; it does not silently merge H2A.Z into an “Active histone” violin class. However, `plots/fig3b_genomic_tracks.R` labels its H2A.Z browser group `Dual-role`, and the validator requires that wording. To align manuscript terminology, consider changing only that descriptive bracket to **Context-dependent** (preferred) or **Histone variant** after approval. Figure 1’s current assignment of H2A.Z to `Active histone` is the substantive cross-figure inconsistency.

## 10. Minimal changes after approval

1. Replace substring-based plant category matching with exact assay/mark parsing and assertions over all 176 targets.
2. Split H2A.Z from active-associated PTMs; retain the 56/64/11/41/3 categories ordered by recomputed median.
3. Keep total H3 out of the biological-class violin but add an explicit caption/source-data exclusion record.
4. Suppress the violin density for CAGE n=3 while retaining all points and its median.
5. Preserve both plant recipient and human donor metadata in the production source table.
6. Optionally add the donor→recipient matrix as supplementary material and revise Figure 3 `Dual-role` terminology in a separate, reviewed presentation change.

No correlation, target, production table, or production figure was changed during this audit.

## Commands executed

- Read the required publication status/audit/path controls and inspected the current Figure 1 and Figure 3 code with `sed` and `rg`.
- Ran `/mnt/home/john7932/anaconda3/envs/enformer/bin/python audit/fig1c/run_audit.py`.
- Queried generated TSVs with independent pandas summaries and checked winner ties directly from the binary matrix.

The first attempt with system `python3` failed before reading data because NumPy was unavailable; the repository’s existing Enformer environment completed successfully. All fail-closed assertions in `audit_manifest.json` pass. No model inference, GPU, container, network access, or cluster job was used.

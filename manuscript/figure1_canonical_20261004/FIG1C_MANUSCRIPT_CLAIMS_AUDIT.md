# Frozen Figure 1c manuscript-claims audit

Frozen 2026-10-04 by explicit user request, preserving the findings of the preceding read-only audit. That audit modified no files. This document and the canonical package were subsequently authorized. All relative paths below are relative to the repository root `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer`.

## Claim 1: category permutation P = 5.0 × 10^-5

Original script: `audit/fig1c_stats/run_statistics.py`, especially lines 80–91. Git history: commit `72bbb14`, September 4, 2026. Original result: `audit/fig1c_stats/recipient_median_omnibus.tsv`. Inputs: `audit/fig1c/best_match_winners_all_176.tsv` and `audit/fig1c/plant_track_category_audit.tsv`; derived analysis table: `audit/fig1c_stats/target_level_transfer.tsv`.

The test uses one observed maximum over 5,313 human outputs per Arabidopsis target. Eligible groups: Active-associated histone marks 56; H2A.Z 11; Accessibility 64; H3K27me3 41; Transcription 3. One Total H3 target is excluded; N=175. Categories are recipient classes, not identities of winning human outputs.

Statistic: T = sum_g n_g × (median(r_g) − median(r_all))². Stored T=0.16306288322852397. Category labels are permuted across the 175 fixed observed maxima, preserving class counts. There are 100,000 permutations, seed 20260904. The historical RNG first consumes 50,000 within-category bootstrap draws for each of the five groups; reproducing that state is required for exact Monte Carlo reproduction.

The read-only audit independently reconstructed the procedure from the canonical v7 best-match table and matrix. Recomputed T=0.16306288322852433, differing by about 4e-16 from stored T due to floating-point parsing. Four permutations equaled or exceeded T. Plus-one correction: (4+1)/(100000+1)=0.000049999500005, which rounds to 5.0 × 10^-5. All 176 winner indices and values matched canonical v7; no historical correlation table was substituted.

Canonical source origin: `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/source_data/fig1_best_matches_by_plant_category.tsv` and `fig1_pearson_matrix.npy`. The TSV is copied unchanged into this package. Correlations pool 46 held-out windows × 896 bins per target.

Interpretation: the test supports differences in raw observed best-match correlations across classes. It does NOT test observed-versus-shuffled separation, category differences in null-adjusted effects, or independent biological effects of class. Target-level exchangeability is assumed; defensible study clusters were not recoverable. The existing adjusted analysis (`audit/fig1c_stats/finetuned_predictability_model.txt`) reports Freedman–Lane P=0.56313437 for category after adjustment for fine-tuned predictability and shuffled maxima. That model was inspected, not rerun in this audit.

Recommended wording: “Observed best-match correlations differed among regulatory classes (category-label permutation P = 5.0 × 10^-5; Fig. 1c).”

## Claim 2: best-match assay identity

Original script: `audit/fig1c/run_audit.py`. Per-target results: `audit/fig1c/best_match_winners_all_176.tsv` (all targets), `audit/fig1c/best_match_winners.tsv` (175 eligible). Classification records: `audit/fig1c/human_track_category_audit.tsv`, `audit/fig1c/plant_track_category_audit.tsv`. Summaries: `best_match_donor_recipient_crosstab.tsv`, `same_class_vs_best_overall_summary.tsv`, `human_category_winner_enrichment.tsv`, and `topk_donor_category_composition.tsv` in the same directory.

Metadata: `preprocess/targets_human.txt` and `/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap/targets.txt`. The audit verified all 5,313 human and 176 plant descriptions/identifiers against these metadata and reproduced the existing classifier. Exact assay/target fields and existing allow-lists were used; no new class was inferred from free-text names. The historical audit's H2A.Z category-correction recommendation has already been implemented in v7 and the frozen artwork.

Definitions must remain distinct:
- Technology: ATAC, DNase, ChIP or CAGE. ChIP→ChIP counts as same technology regardless of target.
- Broad biological class: existing mapping Accessibility→Accessibility; Active-associated histone marks→Active-associated histone PTM; H2A.Z→Histone variant; Repressive-associated histone marks→Repressive-associated histone PTM; Transcription→Transcription/CAGE. ATAC→DNase counts as same broad class, not same technology.
- Exact target/assay: identical parsed target/assay identities; only two ATAC→ATAC matches were identified. No identical ChIP mark/target or CAGE→CAGE match was identified. Two human ChIP targets remain unresolved.

| Plant class | N | Same technology | Different technology | Same broad class | Known different broad class | Unresolved broad class |
|---|---:|---:|---:|---:|---:|---:|
| Active histone | 56 | 55 | 1 | 24 | 32 | 0 |
| H2A.Z | 11 | 9 | 2 | 0 | 11 | 0 |
| Accessibility | 64 | 2 | 62 | 3 | 59 | 2 |
| Repressive histone | 41 | 38 | 3 | 3 | 38 | 0 |
| Transcription | 3 | 0 | 3 | 0 | 3 | 0 |
| Eligible total | 175 | 104 | 71 | 30 | 143 | 2 |

Across all 176 targets: same technology 105/176 (59.7%), different 71/176 (40.3%). Among 175 eligible targets: same technology 104/175 (59.4%), different 71/175 (40.6%); same broad class 30/175 (17.1%), known different class 143/175 (81.7%), unresolved 2/175 (1.1%). The Total H3 target is not assigned an equivalent broad class in the existing mapping.

Unresolved winners: plant SRR22881553_avg2 (index 98) and SRR21456840_avg2 (index 105) both select GSM1208631, whose structured target field is `CHIP:.:...`. We retain these as unresolved rather than infer a protein from the remaining description. Their ChIP technology is known.

Common cross-assay/class winners:
- 61/64 ATAC recipients select human ChIP; 40/64 select H3K4me1.
- Active histone recipients: 19/56 select RNF2 and 11/56 SMARCA4; together 30/56 chromatin-regulator ChIPs.
- 24/41 H3K27me3 recipients select H2AFZ.
- All three CAGE recipients select the RNF2 ChIP output ENCFF394UYP.

Recommended strongest direct technology wording: “Best-matching human outputs differed in assay technology from their Arabidopsis targets for 71 of 176 datasets (40.3%); notably, 61 of 64 accessibility datasets matched human ChIP outputs.”

Broad-class alternative: “Among the 175 classified targets, only 30 (17.1%) selected a human output from the corresponding broad regulatory class; 143 selected a different class and two had unresolved donor annotations.”

These counts support saying best matches were not restricted to equivalent assays. They do not establish conserved mechanisms.

## Enrichment evidence and limits

The canonical-data audit computes winner fraction divided by available-output fraction, without a formal chance test. Ratios include 1.671806 for active-histone recipients selecting active human histone PTMs, 2.986612 for accessibility recipients selecting active PTMs, and 50.984406 for H3K27me3 recipients selecting histone variants. These are descriptive availability ratios, not selection-aware significance tests; human outputs are correlated and not equally likely to win.

An older analysis exists at `publication_controls_20260727/scripts/run_controls.py:110`, result `publication_controls_20260727/results/zero_shot_null_metrics.json`. It permuted human assay labels 100 times, seed 20260727, testing all-pair matched-minus-mismatched mean correlations (0.010178734700422801 observed; null mean 0.00783024643539638; P=0.009900990099009901). Its source was the historical `/mnt/gs21/scratch/john7932/enformer/athaliana/zeroshot/eval_zero_shot/pairwise_metrics_updated_targets.tsv`. It does not establish enrichment among current v7 best-match winners and is not substituted for current-data inference.

## Execution and freeze

The read-only audit inspected scripts/results and Git history, then ran inline Python with `PYTHONDONTWRITEBYTECODE=1` and `python -B` in the existing Enformer environment. It independently checked the winner matrix, metadata and existing classifications, summarized counts, and replayed only the historical omnibus RNG/test. No original analysis script main function was executed; those mains write outputs. The audit did not modify files or rerun unrelated fine-tuned analyses.

This authorized freeze retains the exact approved v8 SVG/PDF/PNG, plotting inputs/scripts, derived audit counts, provenance and checksums. Figure c shows observed and max-selected shuffled best matches by class; the category P value concerns observed maxima across classes, not the gray-versus-colored contrast. Earlier all-pair mean/variance summaries remain pertinent to panel a, not the revised c statistic.

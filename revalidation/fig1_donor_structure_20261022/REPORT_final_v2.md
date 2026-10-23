# Mammalian-to-plant donor structure: Fig. 1 supplementary analysis

Completed saved-data analysis, 22 October 2026. No training, neural inference, source-data changes, manuscript edits, or cluster jobs were required. Main Fig. 1 is preserved.

## Answer

Transfer has descriptive structure in **both recipient and donor classes**, but it is **not predominantly equivalent-class correspondence**. Equalizing human output counts leaves donor differences and specific cross-class patterns. Human H2A.Z→plant H3K27me3 is the clearest small-donor-class signature; human accessibility→plant H2A.Z is also supported across windows. Neither is established here as a statistically significant class-specific enrichment: there is only one genomic shuffle, related targets are not independent replicates, and candidate-subsampling intervals are not genomic confidence intervals.

The result supports transferable sequence-associated regulatory information with heterogeneous, often cross-class associations. It does not establish conserved regulatory mechanisms, uniform donor specificity across plant marks, or significant global same-class enrichment or depletion.

## Inputs, lineage, and genomic definition

- Authority: `CANONICAL_SCIENTIFIC_MANIFEST.json`, frozen `manuscript/figure1_canonical_20261004/`, and its `source_data/figure1_source_manifest.json`.
- Full observed and shuffled matrices: frozen `fig1_pairwise_metrics.tsv` and `fig1_shuffled_pairwise_metrics.tsv`; indexed **human output × plant target**, 5,313×176, all 935,088 cells finite, no filtering or rounded correlations. Independent index-based reconstruction checks complete coverage and uniqueness.
- Observed binary matrix: `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/source_data/fig1_pearson_matrix.npy`. Shuffled binary matrix: `publication_audit/fig1a_zero_spike/empirical_null_pearson_matrix.npy`. Frozen TSVs agree with these arrays within 5×10⁻¹⁶.
- Human metadata: `preprocess/targets_human.txt`, all 5,313 identifiers and descriptions. Plant metadata: `/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap/targets.txt`. Exact order/identity checked against `audit/fig1c/{human,plant}_track_category_audit.tsv`; winner identifiers independently checked against the frozen tables.
- Original inference code: `revalidation/regenerate_fig1_human_zero_shot.py`; canonical correlation preparation: `revalidation/prepare_fig1_canonical_panels.py`; genomic null: `publication_audit/fig1a_zero_spike/run_audit.py`. Original mammalian checkpoint identity is recorded in the original inference provenance; no plant adaptation contributes to these human-head predictions.
- Saved predictions: `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826/human_test_predictions.float32.npy`, shape46×896×5,313. Current canonical target archive: `/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100/test_evaluation_rc_tta.20260828T093011-0400/predictions_and_targets.npz`, targets46×896×176.
- Exact ordered46 held-out TAIR10 windows: `test_window_inventory.tsv` extracted from `/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap/sequences.bed`. BED coordinates are zero-based half-open; output length114,688bp,128bp bins;196,608bp sequence context extends40,960bp either side. The existing473/46/46 no-input-overlap split is reused. Correlations pool all 41,216 test bins per track; zero signals retained; no per-window normalization, peak threshold or bin permutation is introduced.
- Canonical plant processing:128bp sum, scale1, soft-clipping ATAC256/CAGE64/ChIP608. Human outputs remain the saved original human-head signals. Different assays have distinct signal-processing characteristics; Pearson correlation does not remove all such effects.
- Genomic null: NumPy default_rng20260903, repeatedly draw a permutation of 46 until no window maps to itself; permute whole **target** windows identically for all 176 tracks. Preserve all 896 bins in each window and inter-track relationships. This is global across chromosomes, not a chromosome-stratified null, and assumes windows can be reassigned under the alignment-null hypothesis. The exact permutation is in `results_v2/provenance.json`. It preserves local dependence but cannot prove exchangeability across genomic contexts.

**Source discrepancy caught:** the original inference-directory `pearson_matrix.npy` has median 0.020846, maximum cell difference0.323098 from the frozen matrix. Its provenance names older `tair10_targets_no_overlap` targets. Canonical preparation explicitly reuses the same predictions while recomputing correlations against current targets. The initial identity guard rejected that matrix; `results_v1/` remains the empty failed attempt. No obsolete target matrix was used for this report. The frozen shuffled TSV agrees with the retained binary null. Independent SciPy calculations for 48 selected observed/shuffled pairs from the current target archive agree within 5×10⁻¹³ (`independent_correlation_checks.tsv`).

## Assay ontology

| class | human_outputs | plant_targets |
| --- | --- | --- |
| Active histone | 1362 | 56 |
| H2A.Z | 45 | 11 |
| H3.3 | 16 | 0 |
| Accessibility | 684 | 64 |
| Repressive histone | 528 | 41 |
| CAGE | 638 | 3 |
| Chromatin regulators | 269 | 0 |
| Architectural | 230 | 0 |
| Transcription machinery | 178 | 0 |
| RNA processing | 63 | 0 |
| Other protein ChIP | 1125 | 0 |
| Unclassified ChIP | 175 | 0 |
| Total H3 | 0 | 1 |

Plant active marks are H3K4me3/H3K36me3/H3K27ac/H3K9ac; all 41 repressive targets are H3K27me3. ATAC is accessibility, CAGE is transcription-related, H2A.Z is separate from histone PTMs; Total H3 is retained as a descriptive row but excluded from 175-target class correspondence and H1 tests. Plant exact-mark counts and descriptions are retained in `plant_annotations.tsv` and `robustness_v1/fine_plant_mark_sensitivity.tsv`.

Human exact active-assay targets present: **H2AK5ac, H2AK9ac, H2BK120ac, H2BK12ac, H2BK15ac, H2BK20ac, H2BK5ac, H3K14ac, H3K18ac, H3K23ac, H3K27Ac, H3K27ac, H3K36me3, H3K4ac, H3K4me1, H3K4me2, H3K4me3, H3K56ac, H3K79me1, H3K79me2, H3K9ac, H4K12ac, H4K5ac, H4K8ac**. Human repressive targets: **H3K27me3, H3K9me2, H3K9me3**. H2A.Z comprises 45 H2AFZ outputs; H3.3 comprises 16 H3F3A outputs. They are deliberately separated; pooling H3.3 with H2A.Z would not test histone-variant identity. Accessibility combines DNase and ATAC at the broad level, while exact technology is preserved. CAGE is kept separate from polymerase/transcription machinery and RNA-processing ChIP; RNF2/SMARCA4 are chromatin-regulator ChIPs, not repressive histone marks.

The existing conservative exact/PTM/prefix ontology in `audit/fig1c/run_audit.py` supplies fine annotations (data reused, script main not executed). Architectural/cohesin, transcription machinery, RNA processing and chromatin-regulator assignments retain their existing allow-list/prefix rules. **Other protein ChIP** is the residual protein-target category; this label avoids claiming all residual proteins are validated transcription factors. **Unclassified ChIP** contains **., H3K23me2, H3K9me1, H3T11ph, H4K20me1, H4K91ac, abcam, active**. Of175 outputs,120 have target `.`; other entries include36 H4K20me1 and several ambiguous/out-of-allow-list histone marks. These are not silently declared active/repressive. Two observed accessibility winners select GSM1208631 with target `.`, hence remain unresolved rather than known mismatches.

Every exact human target/technology/fine-class/broad-class mapping and output count is in `results_v2/exact_assay_mapping.tsv`. All5,313 biosample strings and raw descriptions are in `human_annotations.tsv`; repeated biosamples and correlated heads remain distinct model outputs, not independent experiments. Same-class comparisons are meaningful only at the broad annotation level for active histone, H2A.Z, accessibility, repressive histone and CAGE. There is no comparable plant class for H3.3, protein-target ChIP subclasses or unresolved targets. Broad active/repressive labels are coarse; human repressive marks include H3K9 methylation, whereas the plant set is exclusively H3K27me3.

## Reproduction of Fig. 1

- All pairs:935,088; median Pearson r=0.024854637.
- Best human output per plant target: median r=0.196154904; same maximum-selection shuffled median=0.053064571.
- Recipient category medians: active histone0.226193, H2A.Z0.209893, accessibility0.171720, H3K27me30.163528, CAGE0.102350.
- H1 category test: T=0.163062883228524,4 exceedances in 100,000 permutations; plus-one P=0.000049999500. Exact replay preserves the original RNG consumption of 50,000 target-bootstrap draws within each class before the permutation draws. This tests target-class dependence of observed maxima only, and assumes exchangeable target labels. Related tracks can weaken this assumption; the P is not reused as donor-specificity evidence.
- Different technologies:71/176. Same broad class:30/175 (17.14%); known different143/175; unresolved2/175. ATAC↔DNase is same broad class but different technology. ChIP↔ChIP is same technology regardless of biological target. All winner indices and stored correlations reproduced.

## Human-to-plant matrices

For each plant target j and human class c, compute max r over **only** outputs in c. First summarize observed and shuffled maxima separately by recipient-class median. Then subtract the two maxima **within each plant target**, and summarize the paired differences by median. A difference of medians is not substituted for the median of differences. No NaNs, targets or donor classes are removed. Row/column sample counts are shown in S1.

### A. Observed within-class maximum r (median across plant targets)

| plant_class | Active histone | H2A.Z | H3.3 | Accessibility | Repressive histone | CAGE | Chromatin regulators | Architectural | Transcription machinery | RNA processing | Other protein ChIP | Unclassified ChIP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Active histone | 0.173 | 0.042 | 0.069 | 0.123 | 0.113 | 0.072 | 0.17 | 0.081 | 0.13 | 0.115 | 0.144 | 0.15 |
| H2A.Z | 0.195 | 0.136 | 0.128 | 0.187 | 0.184 | 0.065 | 0.199 | 0.14 | 0.167 | 0.155 | 0.207 | 0.154 |
| Accessibility | 0.172 | 0.096 | 0.086 | 0.128 | 0.16 | 0.04 | 0.145 | 0.114 | 0.133 | 0.128 | 0.156 | 0.112 |
| Repressive histone | 0.144 | 0.152 | 0.101 | 0.139 | 0.153 | 0.034 | 0.108 | 0.096 | 0.105 | 0.084 | 0.158 | 0.098 |
| CAGE | 0.098 | 0.074 | 0.029 | 0.076 | 0.077 | 0.051 | 0.102 | 0.067 | 0.072 | 0.093 | 0.09 | 0.076 |
| Total H3 | 0.164 | -0.025 | -0.001 | 0.06 | 0.076 | 0.019 | 0.067 | 0.039 | 0.046 | 0.067 | 0.072 | 0.078 |

### B. Paired observed−shuffled maximum Δr (median across plant targets)

| plant_class | Active histone | H2A.Z | H3.3 | Accessibility | Repressive histone | CAGE | Chromatin regulators | Architectural | Transcription machinery | RNA processing | Other protein ChIP | Unclassified ChIP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Active histone | 0.114 | 0.028 | 0.042 | 0.08 | 0.053 | 0.06 | 0.138 | 0.061 | 0.101 | 0.092 | 0.118 | 0.112 |
| H2A.Z | 0.103 | 0.117 | 0.099 | 0.159 | 0.131 | 0.064 | 0.16 | 0.11 | 0.131 | 0.128 | 0.176 | 0.104 |
| Accessibility | 0.14 | 0.095 | 0.08 | 0.12 | 0.138 | 0.033 | 0.133 | 0.112 | 0.12 | 0.124 | 0.144 | 0.096 |
| Repressive histone | 0.103 | 0.114 | 0.072 | 0.117 | 0.1 | 0.027 | 0.06 | 0.075 | 0.076 | 0.056 | 0.124 | 0.075 |
| CAGE | 0.088 | 0.076 | 0.036 | 0.072 | 0.074 | 0.051 | 0.097 | 0.065 | 0.067 | 0.09 | 0.081 | 0.072 |
| Total H3 | 0.039 | -0.048 | -0.071 | -0.01 | 0.006 | -0.013 | 0.021 | -0.003 | -0.003 | 0.031 | 0.022 | 0.016 |

`transfer_matrices.tsv` also contains all shuffled medians, positive-target fractions and target effect quartiles. `per_target_donor_class.tsv` preserves every176×12 paired value. Empirical and adjusted P columns are explicitly unavailable, with the reason recorded. There is no valid P or FDR estimate from a single shuffled realization; treating related target tracks, cells or donor subsamples as independent null replicates would be incorrect.

## Equal candidate counts

Primary analysis: **K=16**, the largest feasible common set across all 12 classes. For1,000 draws per K, sample K outputs **without replacement** per human class. The exact same sampled indices are used for observed and shuffled correlations, shared across all plant targets. Seed=20261022+K. Compute targetwise within-class maxima and paired differences, then recipient medians; summaries below are the **mean across draws of these medians**. Output sampling does not make related outputs independent or guarantee equal effective candidate diversity.

Sensitivity K=1,10,16 retains all 12 classes. K=45 excludes H3.3 only; K=64 excludes H3.3, H2A.Z and RNA processing. At K=64,11 plant H2A.Z targets are also excluded from correspondence because their equivalent human class is unavailable; do not compare this changed population directly with the 175-target primary result. All exclusions are explicit in the tables. Candidate-subsampling2.5–97.5 percentiles are variation across candidate sets, **not** confidence intervals across biological tracks/windows and **not** P values.

### Equal-count paired Δr at K=16

| plant_class | Active histone | H2A.Z | H3.3 | Accessibility | Repressive histone | CAGE | Chromatin regulators | Architectural | Transcription machinery | RNA processing | Other protein ChIP | Unclassified ChIP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Active histone | 0.07 | 0.021 | 0.042 | 0.049 | 0.021 | 0.032 | 0.088 | 0.039 | 0.061 | 0.08 | 0.084 | 0.087 |
| H2A.Z | 0.102 | 0.115 | 0.099 | 0.136 | 0.119 | 0.037 | 0.129 | 0.093 | 0.115 | 0.115 | 0.124 | 0.106 |
| Accessibility | 0.098 | 0.089 | 0.08 | 0.094 | 0.107 | 0.015 | 0.114 | 0.101 | 0.105 | 0.105 | 0.115 | 0.085 |
| Repressive histone | 0.065 | 0.106 | 0.072 | 0.08 | 0.078 | 0.005 | 0.047 | 0.046 | 0.047 | 0.048 | 0.056 | 0.057 |
| CAGE | 0.069 | 0.067 | 0.036 | 0.062 | 0.066 | 0.028 | 0.062 | 0.054 | 0.057 | 0.077 | 0.054 | 0.056 |
| Total H3 | -0.008 | -0.042 | -0.071 | -0.029 | -0.026 | -0.011 | 0.003 | -0.005 | -0.015 | 0.011 | 0.009 | 0.009 |

Donor differences persist descriptively after count control: CAGE donors tend to perform weakly for accessibility/H2A.Z/H3K27me3, while several protein-ChIP classes give broad positive associations. Among plant H3K27me3 targets, human H2A.Z gives mean paired Δr0.106 versus0.078 from human repressive histone heads and 0.080 from accessibility heads. H2A.Z exceeds repressive histone in 86.7% of candidate draws, but its paired-difference subsampling range overlaps zero (−0.023 to0.071). This is suggestive, not decisive class superiority. H2A.Z is the strongest mean donor for plant H3K27me3 at K=1,10,16,45. K64 cannot test that class because it has only 45 heads.

For plant H2A.Z, accessibility has the highest K16 mean paired Δr0.136, followed by chromatin regulators0.129; H2A.Z→H2A.Z gives0.115. Accessibility beats H2A.Z in 97.1% of candidate draws, but the 2.5–97.5% range of the opposite contrast reaches approximately zero. For active plant histones, chromatin regulators0.088, unresolved ChIP0.087, other protein ChIP0.084 and RNA processing0.080 exceed active histone0.070 on average; this is not a clean matched-active advantage. Unresolved ChIP is not assigned a biological mechanism. Plant accessibility is predicted comparably by many donor classes (approximately 0.080–0.115 paired Δr at K16, excluding weak CAGE); a unique donor class is not supported.

## Correspondence, selection bias and influential outputs

Observed same-class winners30/175 (17.14%) compare with **56/175 (32%) in the single selection-aware shuffle**. A count-weighted output-availability calculation gives15.50%, not an arbitrary uniform-class expectation; however, that availability value is not a maximum-selection null and ignores correlated heads and differential predictability. Neither17.14%>15.50% nor17.14%<32% establishes enrichment/depletion. The latter is a descriptive downward difference relative to one realized genomic null.

| K | source | eligible_targets | donor_classes | mean_same_class_fraction | q025 | q975 | excluded_target_classes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | observed | 175 | 12 | 0.0984 | 0.0 | 0.3143 | nan |
| 1 | shuffled | 175 | 12 | 0.1018 | 0.0 | 0.3257 | nan |
| 10 | observed | 175 | 12 | 0.1125 | 0.0114 | 0.28 | nan |
| 10 | shuffled | 175 | 12 | 0.1362 | 0.0057 | 0.3144 | nan |
| 16 | observed | 175 | 12 | 0.115 | 0.0171 | 0.2686 | nan |
| 16 | shuffled | 175 | 12 | 0.152 | 0.0057 | 0.3314 | nan |
| 45 | observed | 175 | 11 | 0.1176 | 0.0343 | 0.2114 | nan |
| 45 | shuffled | 175 | 11 | 0.1794 | 0.0229 | 0.3657 | nan |
| 64 | observed | 164 | 9 | 0.2297 | 0.0854 | 0.372 | H2A.Z |
| 64 | shuffled | 164 | 9 | 0.2111 | 0.0366 | 0.427 | H2A.Z |

At K16 the mean equivalent-class winner fraction is11.50% observed versus15.20% shuffled; the candidate-set ranges are broad and overlapping. At K1 the means are9.84% and 10.18%. K64 reverses the mean direction for a different donor/target population. There is **no robust basis for claiming global matched-class enrichment, significant depletion, or that identity is irrelevant**. The frequencies show that winning matches are often cross-class; statistical enrichment of cross-class selection remains undetermined.

Observed donor output concentration: **39 unique human outputs win at least once; the top five win 119/176 (67.6%) targets**. These five are:

| identifier | exact_target | biosample | observed_wins |
| --- | --- | --- | --- |
| ENCFF662IZN | H3K4me1 | foreskin melanocyte male newborn | 39 |
| ENCFF494WCA | H2AFZ | K562 | 23 |
| ENCFF394UYP | RNF2 | K562 | 22 |
| ENCFF146IXR | H3K79me2 | DND-41 | 20 |
| ENCFF745GLK | SMARCA4 | K562 | 15 |

The strongest relationships are not purely singleton artifacts. Removing all five influential outputs leaves active-histone→plant-accessibility median r0.155 (original0.172), paired Δr0.124 (original0.140); human H2A.Z→plant-H3K27me3 remains r0.141 (original0.152), paired Δr0.108 (original0.114). This exclusion is a post hoc influence sensitivity, not an independent validation set or alternative primary analysis.

At top1/5/10/50, human H2A.Z accounts for 58.5/24.4/18.0/11.9% of candidates for plant H3K27me3; its prevalence among available heads is0.85%. These availability ratios remain descriptive, not enrichment P values. Active histone contributes76.6/40.6/36.3/32.5% for plant accessibility (25.63% of all heads). Accessibility contributes18.2/29.1/29.1/33.6% for plant H2A.Z (12.87% of heads): human accessibility is not the majority of H2A.Z global winners, despite performing well in balanced comparisons. Complete observed and shuffled top-k tables are retained. Winner-level specificity weakens among additional candidates, particularly for plant accessibility.

Fine recipient-mark sensitivity shows heterogeneity inside broad active histones. For example, H2A.Z→H3K36me3 paired median Δr is approximately−0.00038, despite positive H2A.Z associations with other plant contexts. Broad categories should not imply uniform transfer across all marks or tissues. `fine_plant_mark_sensitivity.tsv`, targetwise values, fractions and quartiles preserve this variation rather than relying on category medians alone.

## Genomic sensitivity, rather than selected loci

Class-specific pooled winners were held fixed while removing each entire test window in turn. These analyses condition on pooled winner selection; they are not a reselected held-out test and produce no inferential CI. Within-window correlations are computed independently; constant pairs remain undefined with finite counts recorded. No896-bin block is treated as896 independent samples.

| human_class | plant_class | targets | pooled_median_r | min_leave_one_window_out_median_r | max_leave_one_window_out_median_r | median_target_positive_window_fraction |
| --- | --- | --- | --- | --- | --- | --- |
| H2A.Z | Repressive histone | 41 | 0.152 | 0.144 | 0.189 | 0.891 |
| Accessibility | H2A.Z | 11 | 0.187 | 0.181 | 0.268 | 0.978 |
| Active histone | Accessibility | 64 | 0.172 | 0.167 | 0.18 | 0.978 |
| Chromatin regulators | Active histone | 56 | 0.17 | 0.167 | 0.198 | 0.957 |

Human H2A.Z→plant H3K27me3 has median positive-window fraction89.1%, and its pooled target-median r remains0.144–0.189 under single-window omission. Human accessibility→plant H2A.Z is positive in a median 97.8% of finite windows, with omission median r0.181–0.268. The associations therefore extend across the held-out genome windows and are not evidence from a selected locus alone. This does not exclude confounding by shared sequence properties, gene density, GC content, promoter proximity or assay processing. It is not an experiment measuring human or plant biological causation.

## H1, H2 and H3

**H1, recipient dependence:** reproduced. Different plant feature classes have different raw best-match strengths. Existing target-label P=5×10⁻⁵ must retain its target-exchangeability qualification. It does not establish H2/H3. The prior adjusted Fig1c analysis also reported weak residual category evidence after fine-tuned predictability/shuffled-max adjustment; no intrinsic categorical mechanism is inferred.

**H2, donor specificity:** descriptive evidence survives candidate-count control. Human CAGE is weak for several chromatin targets; H2A.Z performs well for plant H3K27me3; other donor classes carry broadly shared information. Candidate ranges often overlap and assay-defined classes contain correlated outputs and biosample imbalance. No new formal specificity P value is claimed.

**H3, equivalent or specific cross-class correspondence:** no established global equivalent-class enrichment. Specific cross-class associations, especially H2A.Z→H3K27me3 and accessibility→H2A.Z, have count-controlled and whole-window support but lack replicated genomic-null significance. Human active histones do not uniquely dominate active plant histones; active-mark subtypes differ. It would overstate the evidence to claim regulatory-state identity, assay fidelity, or conserved mechanisms from these results.

A weighted additive decomposition of the **unbalanced mean paired-delta cell matrix**, excluding Total H3, assigns25.1% of the descriptive sum of squares to recipient-class differences,48.0% to donor-class differences, and 26.9% to interaction. These percentages depend on the chosen ontology, cell statistic, equal donor-class weighting and unequal recipient counts; they are not a causal or generalizable variance partition and do not establish that donor biology dominates recipient biology. The direct interpretation is that both dimensions visibly vary; the study does not provide an inferential ranking of their importance.

## Figure files and legends

- **S1**, `figures_v4/Figure_S1_transfer_matrices.{svg,pdf,png}`: observed within-class maximum correlations and median paired observed−shuffled differences. All176 targets shown with counts, including descriptive Total H3 row. One color scale within each panel; raw correlations and differences have separately labelled scales. Columns show actual human counts. No P stars.
- **S2**, `figures_v4/Figure_S2_balanced_candidates.{svg,pdf,png}`: K16,1,000 paired candidate-set draws; points are means of recipient-class median correlations; bars are central95% candidate-subsampling ranges. Gray=the identical subsets evaluated against the one shuffled matrix. They are not genomic confidence intervals. K sensitivities and paired contrasts are machine-readable.
- **S3**, `figures_v4/Figure_S3_winners_specificity.{svg,pdf,png}`: observed/shuffled global-winner class composition; most influential tracks; equal-count same-class winner fractions/ranges. Legend entries are annotation classes, not measured causal states.

All figures use repository Arial, vector SVG and embedded-font PDF, with PNG previews. Main Fig.1 and its source artifacts are unchanged. Exact fonts, inputs, scripts and hashes are in figure provenance.

## Suggested manuscript replacement text (not applied)

**Results, replacing a general “biologically structured transfer” claim:**

“Observed best-match correlations differed among Arabidopsis regulatory classes (category-label permutation P=5.0×10⁻⁵; Fig.1c). Donor-class analyses using equal numbers of human outputs revealed heterogeneous, frequently cross-class transfer, including associations of human H2A.Z outputs with Arabidopsis H3K27me3 and human accessibility outputs with Arabidopsis H2A.Z (Supplementary Figs.S1–S3). These analyses did not establish preferential correspondence between equivalent regulatory classes.”

**Optional quantitative Results sentence:**

“With16 human outputs sampled per class, the mean across subsamples of median observed-minus-shuffled correlations was0.106 for human H2A.Z→Arabidopsis H3K27me3 and 0.136 for human accessibility→Arabidopsis H2A.Z; these comparisons are descriptive because only one genomic-shuffling realization was available.”

**Discussion replacement:**

“Mammalian outputs contain sequence-associated information predictive of diverse plant regulatory measurements, but the strongest matches frequently cross assay and regulatory-class boundaries. Donor-class differences persisted after equalizing candidate counts, suggesting heterogeneous transfer rather than simple assay equivalence; these correlations alone do not establish conservation of regulatory mechanisms. Replicated genomic nulls and independent biological datasets would be needed to test specific class enrichments formally.”

Avoid “conserved active/repressive states,” “human H2A.Z directly predicts plant H3K27me3 biology,” “cross-class transfer is significantly enriched,” or “no biological correspondence exists.” Nonsignificance was not tested here and would not demonstrate absence.

## Plain answers

1. **How biologically structured?** Feature-dependent and donor-dependent descriptive structure, with prominent cross-class signals; not a clean conserved-class map.
2. **Plant, human, or both?** Both vary after donor-count control; no defensible inferential ranking of their biological importance.
3. **Does identity matter?** Some matched classes retain predictive information, but equivalent classes seldom uniquely dominate. Most global winners are known cross-class, with two unresolved.
4. **Are cross-class associations statistically meaningful after controls?** They retain positive effect sizes and descriptive stability after controls; formal selection-aware significance is unestablished with one genomic null. Candidate-draw frequencies must not be reported as P values.
5. **Any strong particular relationship?** H2A.Z→H3K27me3 is a strong descriptive candidate with only 45 donor heads and genome-window support; accessibility→H2A.Z also persists. Superiority over every competing donor class is not established.
6. **Accurate Nature Genetics claim?** Data-efficient cross-species sequence-associated prediction with heterogeneous, often cross-class associations. Conserved mechanisms, significant correspondence/enrichment and donor-state discrimination would overstate these analyses.

## Reproducibility, validation and limits

Inputs/source hashes and software versions: `results_v2/provenance.json`; plotting provenance in `figures_v4/figure_provenance.json`; robustness provenance in `robustness_v1/provenance.json`. Seed 20261022+K;1,000 draws; no data-dependent thresholds or hyperparameters.7 CPU tests passed: matrix index/orientation/duplicate rejection; metadata permutation rejection; within-class versus global selection; identical observed/null balanced candidates; independent analytic Pearson; leave-one-window moment calculation against independent SciPy; undefined constant-window handling.48 real observed/null correlation pairs reproduced; all 935,088 indexed cells and 176 winners checked against canonical saved outputs; historical100,000-permutation category test reproduced exactly.

Executed commands are in `COMMANDS.md`; failures/partial attempts are preserved (`results_v1/` empty after source guard, `figures_v1/` partial before correcting percentile drawing, `figures_v2/` complete prior color-scale correction). Rendering uses separate interval segments and mean points because a subsampling mean need not lie inside central percentile limits. Negative raw correlations are included in the final color scale. No output or backup was deleted.

Remaining limits: one genomic null; selection and evaluation use the same46 windows; related plant tracks and correlated human heads; unresolved human annotations; coarse heterogeneous active/repressive classes; tissue/biosample imbalance; three CAGE targets and one Total H3; no covariate matching or independent plant validation for these new specificity analyses. Equal output counts do not equalize effective independence. Whole-window omission is sensitivity, not an estimate of independent genome sampling error. There is no new cross-species mechanistic or causal evidence. The smallest optional follow-up for formal class enrichment would be prespecified repeated whole-window genomic permutations from the saved arrays, preserving identical class-wise selection and appropriate spatial restrictions; it was not required for the present descriptive matrices and was not launched.

Final rendering validation caught raster heatmap/colorbar objects in v3 SVGs. Final v4 uses vector quadrilaterals and vector colorbar cells; no scientific values changed. Earlier renderings are preserved but superseded.

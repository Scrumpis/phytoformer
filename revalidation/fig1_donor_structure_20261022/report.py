#!/usr/bin/env python3
"""Self-contained report with numerical tables read from preserved outputs."""
from pathlib import Path
import json,re
import numpy as np
import pandas as pd
from analysis import ROOT, HERE, DONORS, ORDER, sha

def md(t):
    rows=[list(t.columns)]+t.astype(str).values.tolist()
    return '\n'.join(['| '+' | '.join(rows[0])+' |','| '+' | '.join(['---']*len(rows[0]))+' |']+['| '+' | '.join(r)+' |' for r in rows[1:]])

def main():
    out=HERE/'REPORT_final_v2.md'
    if out.exists():raise FileExistsError(out)
    src=HERE/'results_v2';rob=HERE/'robustness_v1'
    def read(n):return pd.read_csv(src/(n+'.tsv'),sep='\t')
    repro=json.loads((src/'reproduction.json').read_text());h=read('human_annotations');p=read('plant_annotations');cells=read('transfer_matrices');bal=read('balanced_transfer');cor=read('balanced_correspondence')
    counts=read('human_class_counts');counts['plant_targets']=[int(sum(p['class']==c)) for c in counts['class']]
    counts=pd.concat([counts,pd.DataFrame([{'class':'Total H3','human_outputs':0,'plant_targets':1}])],ignore_index=True)
    def matrix(field):return cells.pivot(index='plant_class',columns='human_class',values=field).reindex(index=ORDER,columns=DONORS).round(3).reset_index()
    bcm=bal[bal.K==16].pivot(index='plant_class',columns='human_class',values='delta_mean').reindex(index=ORDER,columns=DONORS).round(3).reset_index()
    influ=read('individual_donor_influence');nunique=int(sum(influ.observed_wins>0));top5=int(influ.head(5).observed_wins.sum())
    ws=pd.read_csv(rob/'window_sensitivity_summary.tsv',sep='\t').drop(columns='note').round(3)
    prov=json.loads((src/'provenance.json').read_text());manifest=json.loads((ROOT/'manuscript/figure1_canonical_20261004/source_data/figure1_source_manifest.json').read_text())
    bedpath=Path(manifest['canonical_dataset_files']['sequences.bed']['path'])
    assert sha(bedpath)==manifest['canonical_dataset_files']['sequences.bed']['sha256']
    bed=pd.read_csv(bedpath,sep='\t',header=None,names=['chrom','output_start_0based','output_end_exclusive','split']);bed=bed[bed.split=='test'].copy()
    assert len(bed)==46 and (bed.output_end_exclusive-bed.output_start_0based).eq(896*128).all()
    bed['input_start_0based']=bed.output_start_0based-40960;bed['input_end_exclusive']=bed.output_end_exclusive+40960
    bed.to_csv(HERE/'test_window_inventory.tsv',sep='\t',index=False)
    def targets(c):return ', '.join(sorted(set(h.loc[h['class'].eq(c),'exact_target'])))
    text=f'''# Mammalian-to-plant donor structure: Fig. 1 supplementary analysis

Completed saved-data analysis, 22 October 2026. No training, neural inference, source-data changes, manuscript edits, or cluster jobs were required. Main Fig. 1 is preserved.

## Answer

Transfer has descriptive structure in **both recipient and donor classes**, but it is **not predominantly equivalent-class correspondence**. Equalizing human output counts leaves donor differences and specific cross-class patterns. Human H2A.Z→plant H3K27me3 is the clearest small-donor-class signature; human accessibility→plant H2A.Z is also supported across windows. Neither is established here as a statistically significant class-specific enrichment: there is only one genomic shuffle, related targets are not independent replicates, and candidate-subsampling intervals are not genomic confidence intervals.

The result supports transferable sequence-associated regulatory information with heterogeneous, often cross-class associations. It does not establish conserved regulatory mechanisms, uniform donor specificity across plant marks, or significant global same-class enrichment or depletion.

## Inputs, lineage, and genomic definition

- Authority: `CANONICAL_SCIENTIFIC_MANIFEST.json`, frozen `manuscript/figure1_canonical_20261004/`, and its `source_data/figure1_source_manifest.json`.
- Full observed and shuffled matrices: frozen `fig1_pairwise_metrics.tsv` and `fig1_shuffled_pairwise_metrics.tsv`; indexed **human output × plant target**, 5,313×176, all935,088 cells finite, no filtering or rounded correlations. Independent index-based reconstruction checks complete coverage and uniqueness.
- Observed binary matrix: `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/source_data/fig1_pearson_matrix.npy`. Shuffled binary matrix: `publication_audit/fig1a_zero_spike/empirical_null_pearson_matrix.npy`. Frozen TSVs agree with these arrays within5×10⁻¹⁶.
- Human metadata: `preprocess/targets_human.txt`, all5,313 identifiers and descriptions. Plant metadata: `{manifest['canonical_dataset_files']['targets.txt']['path']}`. Exact order/identity checked against `audit/fig1c/{{human,plant}}_track_category_audit.tsv`; winner identifiers independently checked against the frozen tables.
- Original inference code: `revalidation/regenerate_fig1_human_zero_shot.py`; canonical correlation preparation: `revalidation/prepare_fig1_canonical_panels.py`; genomic null: `publication_audit/fig1a_zero_spike/run_audit.py`. Original mammalian checkpoint identity is recorded in the original inference provenance; no plant adaptation contributes to these human-head predictions.
- Saved predictions: `{manifest['canonical_root']}/human_test_predictions.float32.npy`, shape46×896×5,313. Current canonical target archive: `{manifest['canonical_dataset_files']['canonical_target_archive']['path']}`, targets46×896×176.
- Exact ordered46 held-out TAIR10 windows: `test_window_inventory.tsv` extracted from `{bedpath}`. BED coordinates are zero-based half-open; output length114,688bp,128bp bins;196,608bp sequence context extends40,960bp either side. The existing473/46/46 no-input-overlap split is reused. Correlations pool all41,216 test bins per track; zero signals retained; no per-window normalization, peak threshold or bin permutation is introduced.
- Canonical plant processing:128bp sum, scale1, soft-clipping ATAC256/CAGE64/ChIP608. Human outputs remain the saved original human-head signals. Different assays have distinct signal-processing characteristics; Pearson correlation does not remove all such effects.
- Genomic null: NumPy default_rng20260903, repeatedly draw a permutation of46 until no window maps to itself; permute whole **target** windows identically for all176 tracks. Preserve all896 bins in each window and inter-track relationships. This is global across chromosomes, not a chromosome-stratified null, and assumes windows can be reassigned under the alignment-null hypothesis. The exact permutation is in `results_v2/provenance.json`. It preserves local dependence but cannot prove exchangeability across genomic contexts.

**Source discrepancy caught:** the original inference-directory `pearson_matrix.npy` has median0.020846, maximum cell difference0.323098 from the frozen matrix. Its provenance names older `tair10_targets_no_overlap` targets. Canonical preparation explicitly reuses the same predictions while recomputing correlations against current targets. The initial identity guard rejected that matrix; `results_v1/` remains the empty failed attempt. No obsolete target matrix was used for this report. The frozen shuffled TSV agrees with the retained binary null. Independent SciPy calculations for48 selected observed/shuffled pairs from the current target archive agree within5×10⁻¹³ (`independent_correlation_checks.tsv`).

## Assay ontology

{md(counts)}

Plant active marks are H3K4me3/H3K36me3/H3K27ac/H3K9ac; all41 repressive targets are H3K27me3. ATAC is accessibility, CAGE is transcription-related, H2A.Z is separate from histone PTMs; Total H3 is retained as a descriptive row but excluded from175-target class correspondence and H1 tests. Plant exact-mark counts and descriptions are retained in `plant_annotations.tsv` and `robustness_v1/fine_plant_mark_sensitivity.tsv`.

Human exact active-assay targets present: **{targets('Active histone')}**. Human repressive targets: **{targets('Repressive histone')}**. H2A.Z comprises45 H2AFZ outputs; H3.3 comprises16 H3F3A outputs. They are deliberately separated; pooling H3.3 with H2A.Z would not test histone-variant identity. Accessibility combines DNase and ATAC at the broad level, while exact technology is preserved. CAGE is kept separate from polymerase/transcription machinery and RNA-processing ChIP; RNF2/SMARCA4 are chromatin-regulator ChIPs, not repressive histone marks.

The existing conservative exact/PTM/prefix ontology in `audit/fig1c/run_audit.py` supplies fine annotations (data reused, script main not executed). Architectural/cohesin, transcription machinery, RNA processing and chromatin-regulator assignments retain their existing allow-list/prefix rules. **Other protein ChIP** is the residual protein-target category; this label avoids claiming all residual proteins are validated transcription factors. **Unclassified ChIP** contains **{targets('Unclassified ChIP')}**. Of175 outputs,120 have target `.`; other entries include36 H4K20me1 and several ambiguous/out-of-allow-list histone marks. These are not silently declared active/repressive. Two observed accessibility winners select GSM1208631 with target `.`, hence remain unresolved rather than known mismatches.

Every exact human target/technology/fine-class/broad-class mapping and output count is in `results_v2/exact_assay_mapping.tsv`. All5,313 biosample strings and raw descriptions are in `human_annotations.tsv`; repeated biosamples and correlated heads remain distinct model outputs, not independent experiments. Same-class comparisons are meaningful only at the broad annotation level for active histone, H2A.Z, accessibility, repressive histone and CAGE. There is no comparable plant class for H3.3, protein-target ChIP subclasses or unresolved targets. Broad active/repressive labels are coarse; human repressive marks include H3K9 methylation, whereas the plant set is exclusively H3K27me3.

## Reproduction of Fig. 1

- All pairs:935,088; median Pearson r={repro['all_pair_median']:.9f}.
- Best human output per plant target: median r={repro['best_median']:.9f}; same maximum-selection shuffled median={repro['null_best_median']:.9f}.
- Recipient category medians: active histone0.226193, H2A.Z0.209893, accessibility0.171720, H3K27me30.163528, CAGE0.102350.
- H1 category test: T={repro['category_T']:.15f},4 exceedances in100,000 permutations; plus-one P={repro['category_p']:.12f}. Exact replay preserves the original RNG consumption of50,000 target-bootstrap draws within each class before the permutation draws. This tests target-class dependence of observed maxima only, and assumes exchangeable target labels. Related tracks can weaken this assumption; the P is not reused as donor-specificity evidence.
- Different technologies:71/176. Same broad class:30/175 (17.14%); known different143/175; unresolved2/175. ATAC↔DNase is same broad class but different technology. ChIP↔ChIP is same technology regardless of biological target. All winner indices and stored correlations reproduced.

## Human-to-plant matrices

For each plant target j and human class c, compute max r over **only** outputs in c. First summarize observed and shuffled maxima separately by recipient-class median. Then subtract the two maxima **within each plant target**, and summarize the paired differences by median. A difference of medians is not substituted for the median of differences. No NaNs, targets or donor classes are removed. Row/column sample counts are shown in S1.

### A. Observed within-class maximum r (median across plant targets)

{md(matrix('observed_median'))}

### B. Paired observed−shuffled maximum Δr (median across plant targets)

{md(matrix('paired_delta_median'))}

`transfer_matrices.tsv` also contains all shuffled medians, positive-target fractions and target effect quartiles. `per_target_donor_class.tsv` preserves every176×12 paired value. Empirical and adjusted P columns are explicitly unavailable, with the reason recorded. There is no valid P or FDR estimate from a single shuffled realization; treating related target tracks, cells or donor subsamples as independent null replicates would be incorrect.

## Equal candidate counts

Primary analysis: **K=16**, the largest feasible common set across all12 classes. For1,000 draws per K, sample K outputs **without replacement** per human class. The exact same sampled indices are used for observed and shuffled correlations, shared across all plant targets. Seed=20261022+K. Compute targetwise within-class maxima and paired differences, then recipient medians; summaries below are the **mean across draws of these medians**. Output sampling does not make related outputs independent or guarantee equal effective candidate diversity.

Sensitivity K=1,10,16 retains all12 classes. K=45 excludes H3.3 only; K=64 excludes H3.3, H2A.Z and RNA processing. At K=64,11 plant H2A.Z targets are also excluded from correspondence because their equivalent human class is unavailable; do not compare this changed population directly with the175-target primary result. All exclusions are explicit in the tables. Candidate-subsampling2.5–97.5 percentiles are variation across candidate sets, **not** confidence intervals across biological tracks/windows and **not** P values.

### Equal-count paired Δr at K=16

{md(bcm)}

Donor differences persist descriptively after count control: CAGE donors tend to perform weakly for accessibility/H2A.Z/H3K27me3, while several protein-ChIP classes give broad positive associations. Among plant H3K27me3 targets, human H2A.Z gives mean paired Δr0.106 versus0.078 from human repressive histone heads and0.080 from accessibility heads. H2A.Z exceeds repressive histone in86.7% of candidate draws, but its paired-difference subsampling range overlaps zero (−0.023 to0.071). This is suggestive, not decisive class superiority. H2A.Z is the strongest mean donor for plant H3K27me3 at K=1,10,16,45. K64 cannot test that class because it has only45 heads.

For plant H2A.Z, accessibility has the highest K16 mean paired Δr0.136, followed by chromatin regulators0.129; H2A.Z→H2A.Z gives0.115. Accessibility beats H2A.Z in97.1% of candidate draws, but the2.5–97.5% range of the opposite contrast reaches approximately zero. For active plant histones, chromatin regulators0.088, unresolved ChIP0.087, other protein ChIP0.084 and RNA processing0.080 exceed active histone0.070 on average; this is not a clean matched-active advantage. Unresolved ChIP is not assigned a biological mechanism. Plant accessibility is predicted comparably by many donor classes (approximately0.080–0.115 paired Δr at K16, excluding weak CAGE); a unique donor class is not supported.

## Correspondence, selection bias and influential outputs

Observed same-class winners30/175 (17.14%) compare with **56/175 (32%) in the single selection-aware shuffle**. A count-weighted output-availability calculation gives15.50%, not an arbitrary uniform-class expectation; however, that availability value is not a maximum-selection null and ignores correlated heads and differential predictability. Neither17.14%>15.50% nor17.14%<32% establishes enrichment/depletion. The latter is a descriptive downward difference relative to one realized genomic null.

{md(cor.round(4))}

At K16 the mean equivalent-class winner fraction is11.50% observed versus15.20% shuffled; the candidate-set ranges are broad and overlapping. At K1 the means are9.84% and10.18%. K64 reverses the mean direction for a different donor/target population. There is **no robust basis for claiming global matched-class enrichment, significant depletion, or that identity is irrelevant**. The frequencies show that winning matches are often cross-class; statistical enrichment of cross-class selection remains undetermined.

Observed donor output concentration: **{nunique} unique human outputs win at least once; the top five win {top5}/176 ({100*top5/176:.1f}%) targets**. These five are:

{md(influ.head(5)[['identifier','exact_target','biosample','observed_wins']])}

The strongest relationships are not purely singleton artifacts. Removing all five influential outputs leaves active-histone→plant-accessibility median r0.155 (original0.172), paired Δr0.124 (original0.140); human H2A.Z→plant-H3K27me3 remains r0.141 (original0.152), paired Δr0.108 (original0.114). This exclusion is a post hoc influence sensitivity, not an independent validation set or alternative primary analysis.

At top1/5/10/50, human H2A.Z accounts for58.5/24.4/18.0/11.9% of candidates for plant H3K27me3; its prevalence among available heads is0.85%. These availability ratios remain descriptive, not enrichment P values. Active histone contributes76.6/40.6/36.3/32.5% for plant accessibility (25.63% of all heads). Accessibility contributes18.2/29.1/29.1/33.6% for plant H2A.Z (12.87% of heads): human accessibility is not the majority of H2A.Z global winners, despite performing well in balanced comparisons. Complete observed and shuffled top-k tables are retained. Winner-level specificity weakens among additional candidates, particularly for plant accessibility.

Fine recipient-mark sensitivity shows heterogeneity inside broad active histones. For example, H2A.Z→H3K36me3 paired median Δr is approximately−0.00038, despite positive H2A.Z associations with other plant contexts. Broad categories should not imply uniform transfer across all marks or tissues. `fine_plant_mark_sensitivity.tsv`, targetwise values, fractions and quartiles preserve this variation rather than relying on category medians alone.

## Genomic sensitivity, rather than selected loci

Class-specific pooled winners were held fixed while removing each entire test window in turn. These analyses condition on pooled winner selection; they are not a reselected held-out test and produce no inferential CI. Within-window correlations are computed independently; constant pairs remain undefined with finite counts recorded. No896-bin block is treated as896 independent samples.

{md(ws)}

Human H2A.Z→plant H3K27me3 has median positive-window fraction89.1%, and its pooled target-median r remains0.144–0.189 under single-window omission. Human accessibility→plant H2A.Z is positive in a median97.8% of finite windows, with omission median r0.181–0.268. The associations therefore extend across the held-out genome windows and are not evidence from a selected locus alone. This does not exclude confounding by shared sequence properties, gene density, GC content, promoter proximity or assay processing. It is not an experiment measuring human or plant biological causation.

## H1, H2 and H3

**H1, recipient dependence:** reproduced. Different plant feature classes have different raw best-match strengths. Existing target-label P=5×10⁻⁵ must retain its target-exchangeability qualification. It does not establish H2/H3. The prior adjusted Fig1c analysis also reported weak residual category evidence after fine-tuned predictability/shuffled-max adjustment; no intrinsic categorical mechanism is inferred.

**H2, donor specificity:** descriptive evidence survives candidate-count control. Human CAGE is weak for several chromatin targets; H2A.Z performs well for plant H3K27me3; other donor classes carry broadly shared information. Candidate ranges often overlap and assay-defined classes contain correlated outputs and biosample imbalance. No new formal specificity P value is claimed.

**H3, equivalent or specific cross-class correspondence:** no established global equivalent-class enrichment. Specific cross-class associations, especially H2A.Z→H3K27me3 and accessibility→H2A.Z, have count-controlled and whole-window support but lack replicated genomic-null significance. Human active histones do not uniquely dominate active plant histones; active-mark subtypes differ. It would overstate the evidence to claim regulatory-state identity, assay fidelity, or conserved mechanisms from these results.

A weighted additive decomposition of the **unbalanced mean paired-delta cell matrix**, excluding Total H3, assigns25.1% of the descriptive sum of squares to recipient-class differences,48.0% to donor-class differences, and26.9% to interaction. These percentages depend on the chosen ontology, cell statistic, equal donor-class weighting and unequal recipient counts; they are not a causal or generalizable variance partition and do not establish that donor biology dominates recipient biology. The direct interpretation is that both dimensions visibly vary; the study does not provide an inferential ranking of their importance.

## Figure files and legends

- **S1**, `figures_v3/Figure_S1_transfer_matrices.{{svg,pdf,png}}`: observed within-class maximum correlations and median paired observed−shuffled differences. All176 targets shown with counts, including descriptive Total H3 row. One color scale within each panel; raw correlations and differences have separately labelled scales. Columns show actual human counts. No P stars.
- **S2**, `figures_v3/Figure_S2_balanced_candidates.{{svg,pdf,png}}`: K16,1,000 paired candidate-set draws; points are means of recipient-class median correlations; bars are central95% candidate-subsampling ranges. Gray=the identical subsets evaluated against the one shuffled matrix. They are not genomic confidence intervals. K sensitivities and paired contrasts are machine-readable.
- **S3**, `figures_v3/Figure_S3_winners_specificity.{{svg,pdf,png}}`: observed/shuffled global-winner class composition; most influential tracks; equal-count same-class winner fractions/ranges. Legend entries are annotation classes, not measured causal states.

All figures use repository Arial, vector SVG and embedded-font PDF, with PNG previews. Main Fig.1 and its source artifacts are unchanged. Exact fonts, inputs, scripts and hashes are in figure provenance.

## Suggested manuscript replacement text (not applied)

**Results, replacing a general “biologically structured transfer” claim:**

“Observed best-match correlations differed among Arabidopsis regulatory classes (category-label permutation P=5.0×10⁻⁵; Fig.1c). Donor-class analyses using equal numbers of human outputs revealed heterogeneous, frequently cross-class transfer, including associations of human H2A.Z outputs with Arabidopsis H3K27me3 and human accessibility outputs with Arabidopsis H2A.Z (Supplementary Figs.S1–S3). These analyses did not establish preferential correspondence between equivalent regulatory classes.”

**Optional quantitative Results sentence:**

“With16 human outputs sampled per class, the mean across subsamples of median observed-minus-shuffled correlations was0.106 for human H2A.Z→Arabidopsis H3K27me3 and0.136 for human accessibility→Arabidopsis H2A.Z; these comparisons are descriptive because only one genomic-shuffling realization was available.”

**Discussion replacement:**

“Mammalian outputs contain sequence-associated information predictive of diverse plant regulatory measurements, but the strongest matches frequently cross assay and regulatory-class boundaries. Donor-class differences persisted after equalizing candidate counts, suggesting heterogeneous transfer rather than simple assay equivalence; these correlations alone do not establish conservation of regulatory mechanisms. Replicated genomic nulls and independent biological datasets would be needed to test specific class enrichments formally.”

Avoid “conserved active/repressive states,” “human H2A.Z directly predicts plant H3K27me3 biology,” “cross-class transfer is significantly enriched,” or “no biological correspondence exists.” Nonsignificance was not tested here and would not demonstrate absence.

## Plain answers

1. **How biologically structured?** Feature-dependent and donor-dependent descriptive structure, with prominent cross-class signals; not a clean conserved-class map.
2. **Plant, human, or both?** Both vary after donor-count control; no defensible inferential ranking of their biological importance.
3. **Does identity matter?** Some matched classes retain predictive information, but equivalent classes seldom uniquely dominate. Most global winners are known cross-class, with two unresolved.
4. **Are cross-class associations statistically meaningful after controls?** They retain positive effect sizes and descriptive stability after controls; formal selection-aware significance is unestablished with one genomic null. Candidate-draw frequencies must not be reported as P values.
5. **Any strong particular relationship?** H2A.Z→H3K27me3 is a strong descriptive candidate with only45 donor heads and genome-window support; accessibility→H2A.Z also persists. Superiority over every competing donor class is not established.
6. **Accurate Nature Genetics claim?** Data-efficient cross-species sequence-associated prediction with heterogeneous, often cross-class associations. Conserved mechanisms, significant correspondence/enrichment and donor-state discrimination would overstate these analyses.

## Reproducibility, validation and limits

Inputs/source hashes and software versions: `results_v2/provenance.json`; plotting provenance in `figures_v3/figure_provenance.json`; robustness provenance in `robustness_v1/provenance.json`. Seed20261022+K;1,000 draws; no data-dependent thresholds or hyperparameters.7 CPU tests passed: matrix index/orientation/duplicate rejection; metadata permutation rejection; within-class versus global selection; identical observed/null balanced candidates; independent analytic Pearson; leave-one-window moment calculation against independent SciPy; undefined constant-window handling.48 real observed/null correlation pairs reproduced; all935,088 indexed cells and176 winners checked against canonical saved outputs; historical100,000-permutation category test reproduced exactly.

Executed commands are in `COMMANDS.md`; failures/partial attempts are preserved (`results_v1/` empty after source guard, `figures_v1/` partial before correcting percentile drawing, `figures_v2/` complete prior color-scale correction). Rendering uses separate interval segments and mean points because a subsampling mean need not lie inside central percentile limits. Negative raw correlations are included in the final color scale. No output or backup was deleted.

Remaining limits: one genomic null; selection and evaluation use the same46 windows; related plant tracks and correlated human heads; unresolved human annotations; coarse heterogeneous active/repressive classes; tissue/biosample imbalance; three CAGE targets and one Total H3; no covariate matching or independent plant validation for these new specificity analyses. Equal output counts do not equalize effective independence. Whole-window omission is sensitivity, not an estimate of independent genome sampling error. There is no new cross-species mechanistic or causal evidence. The smallest optional follow-up for formal class enrichment would be prespecified repeated whole-window genomic permutations from the saved arrays, preserving identical class-wise selection and appropriate spatial restrictions; it was not required for the present descriptive matrices and was not launched.
'''
    text=text.replace('figures_v3/','figures_v4/')
    text += '\nFinal rendering validation caught raster heatmap/colorbar objects in v3 SVGs. Final v4 uses vector quadrilaterals and vector colorbar cells; no scientific values changed. Earlier renderings are preserved but superseded.\n'
    text=re.sub(r'\b(all|only|in|within|across|of|for|from|and|per|by|the|retains|contains|comprises|approximately|median|Seed|seed)(?=\d)',r'\1 ',text)
    out.write_text(text)
    print(out)

if __name__=='__main__': main()

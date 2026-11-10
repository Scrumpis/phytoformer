# Issues, decisions and minimum next actions

**Overall: QUALIFIED GO for the bounded transfer claim. No displayed numerical result failed.** None of the concerns below requires another exploratory analysis cycle. Existing figure/manuscript files remain unchanged.

## Required interpretation before publication

1. **H3K27me3 membership is a weak comparator — confirmed.** Maximum score equals1 for29,906/29,987 bodies, so AP0.2122 is effectively prevalence. Mean membership favors longer genes (Spearman0.8235 with eligible length), which are less often positive here, giving AP0.1781. Do not call these controls challenging or the best possible annotation model. Describe them as tested simple annotation controls; make maximum degeneracy explicit. Prefer keeping the useful H3K4me3 mean comparison and H3K27me3 prevalence reference prominent, with detailed membership sensitivities in supporting material. **This is an interpretive limitation, not a failed calculation.** Existing within-length/proxy strata support added model discrimination without a fitted replacement control.
2. **Any-overlap is partial localization — confirmed.** Top5% interval P/R66.8/73.0% and51.7/38.6% drop to28.0/35.8% and22.1/19.3% under reciprocal50. One experimental core can support multiple predicted fragments. Do not describe the bars as boundary accuracy, reconstructed domains or base-pair recovery. Keep strict/extent evidence accessible and referenced. Prefer moving the entire lower section together with those comparisons to Extended Data; retaining it is defensible with the supplied legend. No values need replacement.
3. **One recipient study and highly correlated outputs — confirmed.** All metrics use one label vector per mark, two IP libraries per mark and a shared input. Groups are donor-output cohorts sharing one trunk, not recipient replicates or independently trained models. Seven BioProjects contribute both marks (36unique overall). No inferential error bars or naïve significance tests; the present figure correctly omits them.
4. **Promoter neighborhoods overlap — confirmed.**74.16% of eligible4-kb promoters overlap another promoter. Peaks are not assigned exclusively to genes; AP evaluates marked neighborhoods. Do not claim individual promoter ownership. Bodies overlap much less (1.10%), but a128-bp positive label still does not indicate uniform full-gene modification.
5. **Retrospective evaluation — confirmed.** Historical recipient validation selected42/81; the current cohort instead includes all49 metadata-eligible outputs. Current windows/scoring/thresholds are fixed for this audit, but their emphasis followed earlier recipient-data examination. “Zero-shot model weights” is supported; “prospective,” “preregistered,” or entirely target-naïve evaluation is not.
6. **Experimental detectability — confirmed limitation, causal attribution uncertain.** IP/input aligner histories differ; IP filtering is MAPQ≥30 and short-read ambiguity is substantial. Unsupported predictions are enriched for nonunique40mer/MAPQ0 proxies. This does not prove biological falsity. Strata show the entire ranking gain is not just exclusion of difficult territory, but formal mappability, GC, expression and all detection covariates are not controlled. Avoid claiming that every confound has been excluded.

The items above are **claim/Methods requirements** if the current figure is circulated as scientific evidence. They do not require new data, refitting or recalculation; the supplied draft already handles them.

## Smaller labeling/provenance qualifications

- The line labeled “Random-ranking AP reference” is positive prevalence / constant-score AP, not the exact finite-permutation expected AP. The exact random expectations are0.6164497/0.2124850, modestly above the displayed0.6163233/0.2122253. Existing legend's “conventional” qualification is appropriate; the cleanest future label is “Positive prevalence (constant-score AP).” Do not silently replace the line with a new simulated baseline.
- Use **GSE54727 within SuperSeries GSE54728**, not the reversed hierarchy. This correction affects provenance prose, not any metric or actual plotted accession.
- Broad source tissue compatibility is not exact age/tissue matching. Retain all policy-selected poor groups and describe matching accurately.
- The exact bound training-launch CLI/environment is incomplete. Checkpoint, source TFRecord bytes, sequence identity, source-only paths and log epoch selection are verified. Settings only recorded in the canonical protocol (for example warmup625) should not be presented as independently reconstructed from the run log. Recover that launch record if a full retraining recipe is required; it does not block this checkpoint-to-metric result.
- Existing inputs are site-local. A public frozen data archive/input-acquisition contract and immutable container build/OCI linkage are needed before claiming complete portable end-to-end reproduction. Current SIF computation succeeds; no release validation is implied.

## What is verified versus still unverified

| Evidence | Classification |
|---|---|
|Displayed APs, prevalences, counts, interval percentages, mask and SVG encodings|**VERIFIED numerically** from sufficiently upstream retained sequence/annotation/score/peak inputs|
|H3K4me3 marked-neighborhood transfer|**VERIFIED WITH QUALIFICATIONS** concerning overlap, prevalence, retrospective/single-recipient scope|
|H3K27me3 marked-body ranking|**VERIFIED WITH QUALIFICATIONS** concerning weak controls, detection and incomplete domain extent|
|Any-overlap localization as permissive core detection|**VERIFIED WITH QUALIFICATIONS**; not precise boundary reconstruction|
|Source record sequences/shapes/hashes and source/recipient manifest context separation|**VERIFIED** within the checks stated|
|Full model-forward recreation, retraining, donor signal rebuild, raw recipient mapping/MACS rerun|**UNVERIFIED in this audit**; existing artifacts/execution records inspected, computations not re-executed|
|Formal mappability correction, independent recipient-study generalization, distal causality/CRE linking|**Not established** by this experiment; no such result should be claimed|
|Failed historical primary numerical results|**None identified**|

## Optional improvements; not conditions for the bounded claim

Display donor-group ranges/dots if useful, clearly descriptive. Use the existing maximum-score/coverage/scaffold/stratum and interval-reference sensitivities in supporting material. A new annotation classifier, new architecture, shuffled locus control, additional recipient dataset, re-mapping campaign or distal perturbation benchmark would address stronger claims; do not initiate them to improve this figure's effect size. If spatial resampling is later useful, use blocks/appropriate annotation matching rather than exchangeable individual bins, and distinguish genomic sampling uncertainty from biological replication.

## Decision and stopping rule

The numerical gate is passed. Publishable conclusion: **DNA-based predictions transferred without recipient model training prioritize experimentally marked gene-associated regions in A.lyrata young leaves beyond the tested simple position/length controls, with partial interval localization.** The current evidence justifies main-figure region AP with the stated qualifications. Prefer interval detail in Extended Data; that is editorial, not a numerical blocker. No additional optimization or independent experiment is required to conclude this audit. User approval remains necessary before editing/promoting any figure or manuscript.

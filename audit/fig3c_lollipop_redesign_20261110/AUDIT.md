# Scientific source and baseline audit — Fig.3c redesign

**Recommend layout A.** It shows region-mean model AP, both positional summaries, visible assay-specific prevalence references and a separate genome-wide interval P/R comparison. Layout B adds only the already validated model-maximum sensitivity on exactly the same regions. Neither changes the scientific evaluation. No browser locus, model execution, new peak calling, classifier fitting, threshold optimization or manuscript edit is included.

## Frozen sources and exact values

AP authority: `audit/fig3c_annotation_final_scientific_audit_20261109/results/PRIMARY_SUMMARY.tsv` and `PRIMARY_BY_GROUP.tsv`, validated in that package's REPORT/VALIDATION. Interval authority: `audit/fig3c_peak_precision_recall_20261108/results/PRIMARY_THRESHOLD_SUMMARY.tsv` and `PEAK_METRICS_BY_STUDY_GROUP.tsv`, primary `mapq30_controlled_cores`, top5%, `any`. Its values reproduce in the later annotation package's `INTERVAL_SUMMARY.tsv` for region=`all`, method=`phytoformer`; the later whole-window audit also verified their unchanged baseline. These are the latest validated protocol results, not a choice between favorable revisions.

Every source path, SHA256 and byte size is in `source_data/SOURCE_PROVENANCE.tsv`; copied input tables retain their exact bytes. `source_data/PLOT_DATA.tsv` contains full-precision values, populations and original row selectors; `FIGURE_SOURCE_VALUES.tsv` lists only actually plotted values for each layout. Selected group means are independently checked against the saved group rows; no performance is recomputed or selected.

| Metric | H3K4me3 | H3K27me3 |
| --- | ---: | ---: |
| Primary region | Gene TSS±2kb | Entire annotated gene body |
| Eligible regions / positives |29,994 /18,486|29,987 /6,364|
| Source channels / source-study groups |17 /15|32 /28|
| AP, region-mean model score |0.8755603027409202|0.624554187834082|
| AP, region-maximum model score; layout B only |0.8524269313640936|0.6253466387463475|
| AP, positional region mean |0.6852512900863096|0.17812582923494097|
| AP, positional region maximum |0.6382024323293348|0.21223173274991583|
| Positive prevalence |0.6163232646529306|0.21222529762897255|
| Genome-wide any-overlap precision |0.6683274617560678|0.5170894765415722|
| Genome-wide any-overlap recall |0.7304366053782118|0.3859236388529418|

AP labels use four decimals; interval bars use percentages with one decimal. AP is a ranking measure, not percent peak-recovery accuracy. Higher H3K4me3 AP must be interpreted against its much higher prevalence.

## Positional-control construction and legitimacy

Exact implementation: `audit/fig3c_annotation_aware_evaluation_20261109/code/prepare.py`, lines35–39, and `common.py::gene_summaries`. GFF **gene** features supply one strand-aware TSS per gene (BED start on plus/end−1 on minus). Transcript isoforms do not multiply units. Full gene spans include introns. Genomic intervals use the unchanged eligible128bp grid; AP units require≥128 eligible bp. No ChIP label, prediction amplitude, fitted parameter, model ranking or observed concordance constructs either positional profile.

For H3K4me3 each native-bin score is **negative distance from its midpoint to the nearest ANY annotated gene TSS**, not distance solely to the focal window's TSS. Gene scores are the covered-bp-weighted mean or maximum of that profile. Consequently identical requested window widths do not imply identical profiles:

- Neighboring TSSs change local nearest-TSS distances. For a fixed4000bp continuous window, the focal-only ideal mean is−1000bp; adding a neighboring TSS at+1000bp changes the same-window mean to−687.5bp. This label-independent mathematical check passes.
- Native128bp bin phase changes midpoint distances and weighted boundaries. The maximum usually reflects the closest bin midpoint to an annotated TSS, so it is particularly phase-sensitive, rather than a rich biological predictor.
- Eligibility gaps and scaffold boundaries change observed territory.29,132 eligible promoters have all4000bp represented;862 are partially observed. Some eligible windows do not have coverage of their focal TSS.

The targeted check independently rebuilds **all1,346,562 cached H3K4me3 positional-bin values exactly** using only the gene table/TSSs/grid, then summarizes four annotation-selected examples without using labels. `POSITIONAL_CONTROL_EXAMPLES.tsv` gives two isolated fully covered genes (means−999.72875/−999.749 and maxima−11.5/−12.5), a fully covered gene with three neighboring TSSs (mean−294.5125), and a partial window whose focal TSS is unscored. Thus variation and its construction are demonstrated. This is a legitimate **annotation-position/coverage control**, not an invariant focal-TSS template and not a fitted predictor of histone labels. Its performance reflects local annotation geometry plus grid/coverage effects. We retain and label both summaries while qualifying their interpretation; no baseline tuning is introduced.

For H3K27me3 the native-bin score is the fraction of that original128bp bin in the annotated **gene-body union**. Mean scores differ chiefly through edge fractions, length and overlapping annotation geometry. Maximum membership is nearly constant1 inside bodies; its AP0.2122317 is effectively prevalence0.2122253 after display rounding, not a strong independent classifier. Showing both controls avoids a headline comparison solely against the weaker0.1781 mean control. Model means can have higher AP than model maxima, and positional means can have higher AP than maxima: each summary creates a different ranking, despite pointwise mean≤maximum.

## AP units, labels, aggregation and null

One equally weighted observation is one eligible gene-associated region. Experimental positive means≥128 total eligible union bases overlap the existing input-controlled replicate-consensus peak cores. Multiple cores may contribute; peaks are not assigned exclusively to genes. Distinct overlapping genes remain observations, with no exact duplicate primary regions.74.16% of promoter windows overlap another evaluated promoter, so this is marked-neighborhood ranking, not unique promoter ownership. Model means weight the exact covered bases; maxima use all intersecting native bins. Missing territory is excluded rather than zero-imputed. All scores use identical units, labels and exclusions **within each assay**.

AP is calculated per channel at all distinct tied-score thresholds, then channel APs are averaged within frozen assay:BioProject groups, then groups receive equal weight. It is not AP of averaged model outputs or pooled gene-channel observations. The17/32 channels and15/28 groups share weights and one recipient study; source-group dispersion is not independent recipient biological uncertainty. No error bars or significance tests are plotted.

Dashed AP references are positive prevalence: the exact AP of a tied constant-score classifier and the **conventional random-ranking AP reference**. They are not newly simulated random rankings or an exact finite-permutation AP expectation. Each assay has its own line; no common null is transferred between different region populations. The previous audit's position/technical-proxy strata and≥80%-covered checks support added model information within comparable regions, without proving a causal sequence mechanism or complete mapping adjustment.

Existing alternative regions were reviewed, not optimized: H3K4me3±1kb and oriented−1/+2kb have model-mean AP0.8557/0.8559 with prevalence0.5449/0.5760; H3K27me3 body±1kb has AP0.6508 with prevalence0.2867. Their different region sets/labels prevent sharing the primary prevalence lines. They remain in `REGION_SENSITIVITY.tsv`; layout B instead uses mean/maximum scoring on unchanged units, with exactly the same null.

## Consistent genome-wide interval protocol

Use the same49 metadata-eligible outputs, fixed global inclusive top5% rule, touching-bin merging and **many-to-many any-overlap≥1bp** for both marks. No annotation filtering applies to these bars. Territory is1,346,562 finite ACGT128bp bins /172,359,936bp /2,011 runs on scaffolds1–8. Inclusive boundary ties give actual mean coverages about5.039%/5.022%, not exactly5%; thresholds are unchanged in `PREDICTION_THRESHOLDS.tsv`.

References are16,697 H3K4me3 /10,156 H3K27me3 original replicate-intersection cores touching eligible sequence. IP MAPQ≥30/-F3844 and the existing shared input feed MACS3v3.0.1, `--nomodel -q0.01`, effective genome200Mb. Assay-appropriate settings are preserved: H3K4me3 narrow/extension150bp; H3K27me3 broad/extension300bp and broad-cutoff0.1. Maximum-cardinality reciprocal≥50% **replicate pairing** constructs intersection cores; the subsequent prediction/reference evaluation is many-to-many. Different mark-specific peak-calling geometry is biologically justified, not an inconsistent selection protocol.

Precision counts predicted parent identities having a reference overlap divided by all predictions; recall counts experimental parent identities having a prediction overlap divided by all references. Their matched numerators need not be identical under many-to-many matching. Original identities/full widths survive masks; no clipping creates extra interval identities. Metrics are per channel→within-study mean→equal-study mean, as for AP. No inferential error bars are used.

Any-overlap demonstrates partial spatial localization, not extent reconstruction. The same top5% reciprocal50 precision/recall are27.95/35.77% for H3K4me3 and22.13/19.27% for H3K27me3; these remain in the source table/audits rather than being hidden. IP/input alignment histories differ, cores need not cover whole H3K27me3 domains, and mapping/detection limits remain. An unsupported prediction is not proven biological falsity.

## Why other interval results are not interchangeable

| Version | Population/cohort | Calls/reference/matching | Interpretation |
| --- | --- | --- | --- |
| Selected protocol;66.8/73.0% and51.7/38.6% |172.36Mb;17/32 metadata-defined channels;15/28 groups|Global top5% with ties; input-controlled original cores16,697/10,156;many-to-many any overlap|Same defensible protocol for both marks; plotted |
| Older82.7/64.6% and77.9/7.6% |196.75Mb,14 covered scaffold segments; target-validation-selected channels42/81|Top10% candidate caller plus target-label-trained ridge-logistic shape/context prioritization, nested scaffold-held-out rule selection; whole-covered cores16,755/10,242;maximum one-to-one matching|Target-informed downstream calibration; not source-only localization. Not substituted for the plotted protocol |
| Older63.8/63.5% and44.3/32.9% |10.77Mb/95 windows;three source-selected channels per mark|Predicted and processed experimental coverage each percentile-thresholded;1,210/967 measured high-signal intervals at5%;controlled cores separately secondary|Different truth definition and population; neither independent replication nor the current input-controlled interval metric |
| Current annotation-filtered conditional P/R |Promoter/body subsets of172.36Mb|Same fixed calls/cores but changed observable territory and denominators|Useful sensitivity, not genome-wide recovery; not used for these bars |

Historical sources are explicitly recorded in SOURCE_PROVENANCE.tsv. The82.7% result's classifier used height/width/contrast/prominence/sharpness/TSS-context features, experimental overlap outcomes, and nested precision-goal selection. Its underlying sequence weights were zero-shot, but the interval prioritizer was target-adapted. No such calibration is active in the selected49-output top5% protocol.

An existing **99-draw run-constrained rigid circular-shift** control preserves each channel's interval count/lengths/coverage and is valid as a conditional spatial-placement comparison: top5% mean any precision/recall12.23/14.78% for H3K4me3 and16.13/13.02% for H3K27me3. It is not a universal random-genome expectation, promoter-matched null, biological uncertainty estimate or independent replicate. We preserve the exact `INTERVAL_SHIFT_SUMMARY.tsv` but omit these additional bars for clarity. No interval P/R baseline is invented from AP prevalence.

## Figure decision and scope

A is183×132mm and presents the requested mean-model versus two positional summaries, each assay's visible prevalence, and the separate interval bars. B adds frozen model-maximum AP0.8524/0.6253 on the same units. A is recommended because the secondary summary is not needed to understand the two capabilities. Neither chooses more favorable region definitions or interval results.

The exact claim is useful zero-shot **weight transfer** for ranking gene-associated marked neighborhoods, plus measurable partial genomic localization in one recipient study. Historical target exploration makes this retrospective; the current cohort uses source metadata rather than target-selected winners. No independent biological replication, full peak-boundary reconstruction, comprehensive distal CRE prediction, enhancer–gene assignment or isolated pretraining benefit is established. Manuscript/current figure are not replaced or promoted. Image identity, execution and artifact validation are in COMMANDS.md and `verification/`; prior audit/figure seals are protected.

# Fig3c: independently reproduced PR/AP candidates

**Recommendation: Candidate B, the minimal AP comparison.** Both candidates are valid and retained; the main manuscript figure is not replaced. AP conveys the tested cross-species regional ranking advantage with fewer elements. The PR curves add no broad crossover that changes the conclusion, while requiring a careful explanation of multi-output aggregation and ties.

## Independently reproduced results

|Mark / region|Regions / positives|Outputs / groups|Model AP|Position mean|Position max|Displayed control|Prevalence|Absolute AP gain|
|---|---:|---:|---:|---:|---:|---|---:|---:|
|H3K4me3, TSS ±2 kb|29,994 / 18,486|17 / 15|0.8756|0.6853|0.6382|Mean|0.6163|0.1903|
|H3K27me3, Gene bodies|29,987 / 6,364|32 / 28|0.6246|0.1781|0.2122|Maximum|0.2122|0.4123|

All eight AP/prevalence comparisons reproduce the independent audit to within 2.2e-16 (tolerance2×10⁻¹²). Four-decimal display values are unchanged. No discrepancy beyond floating-point rounding was found. See results/METRIC_VERIFICATION.tsv, CHANNEL_RESULTS.tsv and GROUP_RESULTS.tsv.

Fresh calculations start from the independent audit’s saved per-region score matrices and binary labels, not its AP summary or plotting table. The new implementation imports no old metric functions, groups exact score ties, computes non-trapezoidal AP, and independently checks all raw PR points/AP/AUROC against scikit-learn. The ordered region coordinates, eligibility, positive-overlap labels and both positional vectors are rejoined against REGIONS.tsv; channels/groups match the complete audited inventory. This is an independent **region-score-level** reproduction. Upstream BigWig aggregation, experimental peak calling and genome/mask construction are inherited from the validated audit, not rerun or represented as newly verified from raw reads in this pass.

## Definitions and the reduced comparator

One equal-weight gene-associated annotation unit per row. H3K4me3 uses strand-derived TSS±2kb; H3K27me3 uses the complete annotated gene span. Keep≥128eligible bp. Positives have≥128eligible bp overlapping the union of independently called, input-controlled replicate-concordant experimental peak cores. Model scores are eligible-base-weighted regional means, with partial boundaries weighted exactly; no missing-value imputation or new exclusions. This is region classification/ranking, not binwise matching or predicted-interval localization.

The figure consistently labels the higher-AP of the previously evaluated positional mean and maximum as **Position-only control**. This selects TSS-proximity mean for H3K4me3 and gene-body-membership maximum for H3K27me3. Both use the exact same units, labels and coverage as the model. The choice is explicitly retrospective, using the prior test AP comparison; it does not fit a new score, select model outputs or alter populations. Choosing the stronger comparator raises the baseline and reduces the reported model advantage. It should not be described as preregistered.

H3K4me3 positional scores are negative native-bin midpoint distances to the nearest **any** annotated gene TSS, then summarized over each region. H3K27me3 positional scores are native-bin fractions within the union of gene bodies. Its maximum is nearly constant and effectively a prevalence null, not a comprehensive annotation-state predictor. The omitted mean/max results remain in the new results tables, unchanged original audits and copied source table; no additional supplementary figure is needed.

## What the PR curves show

Every per-output threshold PR curve is calculated from actual scores and labels and retained in results/*_FULL_THRESHOLD_PR.npz, including all score ties. AP is ΣΔrecall×precision at each distinct-score threshold, not trapezoidal PR area. The main curve is an exact descriptive donor-weighted mean of per-output AP-staircase precision functions, with the original within-BioProject then equal-group weights. It is not a pooled gene×output analysis, AP of averaged scores, or a single shared operating threshold.

For r>0, use the first threshold attaining recall≥r for each output; average these right-endpoint step values at the union of **all observed recall changes**. This is not a regular interpolated grid or precision envelope. Its integral exactly equals the original group-mean AP. Score-tie jumps and zero-width same-recall precision drops are not additional attainable recall levels; all raw operating points remain available. The conventional no-call endpoint(0,1) and all-region endpoint(1,prevalence) add no area. Rendering merges only exactly equal adjacent precision runs; the rendered functions and integrated areas were independently checked. No smoothing or linear interpolation changes the statistical quantity.

- H3K4me3: the mean model curve exceeds the control except a very narrow initial interval, recall 0.0054–0.0811%. The largest control precision advantage there is 0.243. This initial-recall exception could matter for the first handful of recovered positives; do not claim superiority at every cutoff. There is no broad crossover. The tiny interval is not resolved clearly at final print size; its full exact values are retained.
- H3K27me3: mean model precision is above the positional control over every positive-width recall interval. Both curves end at the population prevalence. The near-constant positional control practically coincides with prevalence, so the two reference traces contribute little separate visual information.

These comparisons describe precision functions along the recall axis; they are not new recall/recovery rates or significance tests. No operating-point recall statistic is added to the main figure.

## Robustness and interpretation

|Mark|Groups with positive AP gain|Minimum–maximum group AP gain|Model AUROC|Control AUROC|
|---|---:|---:|---:|---:|
|H3K4me3|15 / 15|0.1632–0.2037|0.8561|0.6000|
|H3K27me3|28 / 28|0.3094–0.4317|0.8666|0.5000|

AUROC was independently reproduced as a diagnostic and agrees with scikit-learn; it is not added to either figure. It confirms broad discrimination but adds little to the actual prioritization question. AP values across assays are not direct measures of biological difficulty: prevalence differs substantially, as do region definitions and mark distributions.

All group gains are positive, but these are descriptive donor-output summaries. The same model, genes/regions and recipient study(GSE54727) are reused; donor channels and projects can share samples or libraries. They are not15/28independent recipient biological validations. No inferential error bars, naïve tests or confidence from pseudoreplication are added. Strong AP does not imply exact peak boundaries, accurate individual-promoter ownership, causal regulation or distal CRE/enhancer–gene prediction. Existing audit qualifications concerning overlapping promoter neighborhoods, technical composition, retrospective design and the weak H3K27me3 baseline remain.

The defensible conclusion is that fixed transferred Phytoformer predictions prioritize experimentally marked gene-associated A.lyrata regions beyond the tested simple positional controls, without recipient-species retraining. No new inference or model selection is involved.

## Candidate comparison and recommendation

Candidate A(PR) provides useful full-curve documentation and exposes the small initial H3K4me3 exception. At publication size it shows broad separation but the tiny exception is invisible, while the H3K27me3 control and prevalence largely overlap. The multi-output curve needs the aggregation/tie explanation above. It is suitable as retained supporting/Extended Data material.

Candidate B(AP) removes those visual and methodological complications: two rows, colored model points, one gray control and an assay-specific labeled prevalence guide. Both biological regions are named in the rows. It makes the AP advantage and the very different prevalences immediate. Recommend B for main Fig3c, with the PR candidate and full per-channel/group data available for review. This recommendation is based on interpretability, not a different result or larger effect.

Both standalone panels are89mm wide with≥5pt Arial text and8pt c labels. Full composites preserve the original180×166mm canvas and every a/b object/pixel; it was not expanded to183mm because a/b were to remain fixed. The PR inset is stacked in the existing tall c space. The compact AP inset is centered within that right-column space rather than vertically stretching two rows or retaining the former schematic footprint. Only c placement changes in the AP composite; a/b positions/dimensions do not.

Outputs: figures/Fig3c_PR.{svg,pdf,png}, Fig3c_AP.{svg,pdf,png}; full composites Fig3_PR.* and Fig3_AP.*. Separate55mm composite-inset exports are retained as Fig3c_PR_inset.* and Fig3c_AP_inset.*; fonts are re-laid out at actual point sizes, not scaled below the minimum.

The separate global top5% interval precision/recall analysis remains in its existing fixed-peak audits(e.g.audit/fig3c_peak_precision_recall_20261108/) for Extended Data. Neither its thresholds, denominators nor overlap statistics enter these regional figures. No original approved figure or manuscript is replaced. No further parameter sweep or additional model evaluation is needed for this decision.

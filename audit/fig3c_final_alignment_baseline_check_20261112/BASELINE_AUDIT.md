# Random expectation and position-only control: targeted check

**PASS. No correction to the plotted values or statistical methodology is needed.** The H3K27me3 equality is **rounding of two distinct values**; their near equality arises from the control's almost constant construction. This report is separate from the artwork. No additional figure or caption clarification has been introduced pending author review.

## Random expectation

The displayed reference is positive-class prevalence, `π = positive eligible regions / all eligible regions`:

| Mark | Positive / eligible regions | Exact ratio used | Three-decimal display |
|---|---:|---:|---:|
| H3K4me3 | 18,486 / 29,994 | 0.6163232646529306 | 0.616 |
| H3K27me3 | 6,364 / 29,987 | 0.21222529762897255 | 0.212 |

It is the conventional chance AP reference and the **exact AP of a constant tied score**. No random simulation, model threshold or genomic-overlap null was used. Strictly, expected AP of a finite uniformly shuffled untied ranking is slightly above prevalence: 0.6164497282 and 0.2124850103, respectively, from `π + (N−P)/(N(N−1)) × (H_N−1)`. Both still round to the displayed references at three decimals. The figure retains the established prevalence definition; this mathematical distinction is not a change to the evaluation.

## Position-only construction and evaluation

The profiles use annotation and the existing eligible native-bin coverage, **not prediction values or experimental labels**:

- **H3K4me3:** each eligible 128-bp bin scores as the negative distance from its midpoint (`bin_start + 63.5`) to the nearest **any annotated gene TSS**. The control score for a TSS±2-kb region is the eligible-base-weighted **mean** of those scores, with exact partial-bin overlaps.
- **H3K27me3:** each native bin scores as the fraction of its 128 bases covered by the **union of annotated gene bodies**. The control score is the **maximum** membership among eligible bins touching the evaluated gene body. The fraction is computed on the entire native bin, not on a fragment first clipped to the gene.

Higher scores rank first; equal scores are grouped. AP is the sum of precision at each distinct-score threshold weighted by its recall increment. Regions, experimental labels and coverage are identical to the model's: ≥128 eligible bp per region; positives require ≥128 eligible bp overlapping independent input-controlled, replicate-concordant peak-core union. Each region has equal weight. AP is computed per output, averaged within donor source-study groups and then equally across groups. Controls/labels are identical across outputs of a mark, so this aggregation leaves control AP unchanged apart from machine precision. Donor groups are not independent recipient biological replicates.

These are the higher-AP of the two **previously evaluated** mean/max positional summaries: H3K4me3 mean rather than max (0.6382024); H3K27me3 max rather than mean (0.1781258). Selecting the stronger established comparator is retrospective, disclosed and unchanged; neither score was fitted to test labels.

## Why 0.616 versus 0.685 for H3K4me3?

Prevalence ignores ordering. Nearest-any-TSS mean is a variable annotation-geometry ranking, even for identically sized focal TSS windows: neighboring TSSs alter distances, and bin phase/eligible coverage also vary. The retained data have **22,005 distinct regional control scores**, ranging from −1603.715 to −218.864; 29,132 windows have full coverage and 862 partial coverage. The existing score-quartile check reproduced positive fractions of 50.8%, 57.0%, 67.4% and 71.3% from lowest to highest score. Thus the position-derived ordering contains label-associated information and AP exceeds prevalence. It does not mean a single invariant focal-TSS template distinguishes identical windows.

Fresh tied-score AP from the saved regional labels/scores is **0.6852512900863096**, matching the existing group summary (0.6852512900863097) to floating-point precision. No displayed value changes.

## Why 0.212 versus 0.212 for H3K27me3?

Maximum gene-body membership equals **1 in 29,906 of 29,987 regions (99.73%)**, including 6,347 positives. The remaining 81 regions contain 17 positives and have maxima below 1, reflecting native-bin geometry/observable coverage. A bin wholly within a gene body already gives maximum membership 1; this therefore supplies almost no ordering among eligible genes.

| Quantity | Unrounded value |
|---|---:|
| Prevalence | 0.21222529762897255 |
| Fresh control AP | 0.21223173274991575 |
| Difference | 0.00000643512094320 |

The original group summary is 0.21223173274991577, again matching at machine precision. **The equality is not exact.** Both round to 0.212 because the control is effectively a constant-score/prevalence null with a small boundary/coverage-dependent tail. It is a legitimate annotation-only comparator but **not a challenging predictor of which genes are marked**.

## Evidence and limits

`code/baseline_check.py` independently recalculated prevalence, constant-score AP and selected-control AP from the saved `y`, `position_mean`/`position_max` vectors in the independent audit's two `*_INDEPENDENT_SCORES.npz` files. It imports no prior metric function, agrees with scikit-learn within2×10⁻¹² and reproduces every row of the existing H3K27me3 maximum-score tie table. `verification/BASELINE_CHECK.json` records input paths/SHA256, values, tie counts and coverage; `H3K27me3_CONTROL_TIES.tsv` retains all32score groups. Native-bin baseline generation was inspected in the preserved independent reconstruction and Methods; genome-wide profile generation was not rerun in this targeted pass.

**Clarification decision:** the retained caption already describes H3K27me3 membership maximum as nearly constant and effectively a prevalence null. Keeping that statement and defining Random expectation as positive prevalence is sufficient; there is no numerical reason to alter the figure. Any stronger baseline or relabeling remains a separate author decision, not introduced here.

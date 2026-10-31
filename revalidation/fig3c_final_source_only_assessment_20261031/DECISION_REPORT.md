# Final Figure 3c assessment — DROP

**Recommendation: DROP the optional regulatory-annotation panel.** The frozen,
source-selected H3K4me3 output does not demonstrate a clear useful advantage over
a simple annotation-only promoter predictor in the specified 95 held-out windows.
No candidate figure was generated. Existing manuscript files and artwork remain unchanged.
This closes the bounded assessment; no further channel, caller or threshold search is proposed.

## Fixed comparison

All rows evaluate **844 input-controlled, replicate-concordant experimental cores**
on **10,772,480 callable bp / 84,160 original 128-bp bins**. P/R below uses maximum
one-to-one matching; TP is therefore both matched predictions and matched cores.

| Budget | Predictor | Actual bases selected | Intervals | Any-overlap TP | Any-overlap P / R | Reciprocal ≥50% TP | Reciprocal P / R |
|---|---|---:|---:|---:|---:|---:|---:|
| 1% | Phytoformer channel 11 | 1.0029% | 61 | 0 | 0.0% / 0.0% | 0 | 0.0% / 0.0% |
| 1% | Promoter, matched coverage | 0.9965% | 1,603 | 419 | 26.1% / 49.6% | 0 | 0.0% / 0.0% |
| 5% | Phytoformer channel 11 | 5.0143% | 1,151 | 479 | 41.6% / 56.8% | 64 | 5.6% / 7.6% |
| 5% | Promoter, matched coverage | 5.0163% | 1,544 | 665 | 43.1% / 78.8% | 23 | 1.5% / 2.7% |
| 10% | Phytoformer channel 11 | 10.0178% | 1,854 | 631 | 34.0% / 74.8% | 238 | 12.8% / 28.2% |
| 10% | Promoter, matched coverage | 10.0289% | 1,504 | 697 | 46.3% / 82.6% | 146 | 9.7% / 17.3% |

Channel 11 (`SRR19784279_avg5`) was fixed by the user and previous source metadata,
without new target-outcome selection. No aggregate, regression, fitting, smoothing,
peak extension, gap bridging, or experimental filter was used. Inclusive quantiles
and direct adjacency merging were fixed in `POLICY.json` before new evaluation.
The predictor uses sequence-model scores only; promoter annotation enters its comparator,
never model selection or calling. The promoter predictor uses all annotated gene TSSs,
with symmetric integer radii **33 / 171 / 349 bp** chosen only to match selected base
budgets. Radius choice does not access experimental peaks. The separate, fixed
±500-bp-radius baseline selects 14.14% of coverage and gives 47.8% / 82.2% any-overlap
P/R; its budget mismatch prevents using it as the principal comparator.

## Does the model add information beyond promoter proximity?

There is some localization information, but insufficient benefit for this optional
manuscript claim. At 5% and 10%, reciprocal matching favors the model; at 10%,
238 versus 146 pairs satisfy that rule. Its absolute reciprocal precision is still
only 12.8%, and the two predictors have different width and count distributions.
The 10% model median width is **256 bp** (IQR 128–512, maximum 59,264), versus
**699 bp** (IQR 699–699, maximum 1,393) for the promoter union. Reference cores
have median width **603 bp**. At 5%, median widths are 128 versus 343 bp; at 1%,
1,408 versus 67 bp. Equal base coverage does not equalize interval geometry, and
these differences directly influence matching. Thus reciprocal improvement alone
does not establish that the model identifies H3K4me3 regions more effectively overall.

Base-pair results do not reveal a meaningful compensating gain:

| Budget | Model BP precision / recall | Promoter BP precision / recall | Model / promoter uniform-base enrichment |
|---|---:|---:|---:|
| 1% | 0.0% / 0.0% | 17.0% / 3.4% | 0.00× / 3.44× |
| 5% | 20.5% / 20.8% | 19.0% / 19.3% | 4.14× / 3.85× |
| 10% | 21.5% / 43.6% | 21.1% / 42.9% | 4.35× / 4.28× |

Uniform-base enrichment is intersection BP divided by the expectation from the
two selected base fractions on the common mask; it is **not** interval enrichment
or a promoter-adjusted significance test. A within-callable-component expectation
is also tabulated (10% model 5.70×, promoter 3.22×), conditioning on each predictor's
allocation across windows. These different conditional nulls are descriptive and
do not replace the direct same-budget promoter comparison. One seed-fixed circular
shift yields 0 / 100 / 162 any-overlap pairs at 1% / 5% / 10%; model/shift BP overlap
at 10% is 231,733 / 44,789 bp. This supports association with chromatin locations
relative to random placement, not superiority to promoter annotation. No p-value,
null distribution or biological-replicate uncertainty is claimed.

Unrestricted any-overlap recovery gives **639 model versus 737 promoter cores**
at 10% (75.7% versus 87.3%). Of these, **596 are shared, 43 model-only, and 141
promoter-only**. Thus 93.3% of the model-recovered cores are also recovered by
promoter annotation. At 5% the corresponding counts are 482 versus 689, with
430 shared, 52 model-only and 259 promoter-only. These are reference-set overlaps,
not one-to-one TP counts or evidence that individual biological regions are false.

At 10%, **806/844 cores are within 2 kb of a TSS** and 1,478/1,854 predictions
are proximal. Same-stratum model matching yields 619 proximal pairs versus only
12 distal pairs (3.6% distal precision; 31.6% recall of 38 distal cores); reciprocal
distal matching gives five pairs (1.5% / 13.2%). Another 44 predictions lack TSS
annotation and are retained. Stratum matching is performed separately, so it need
not sum to global matching. The entire top-1% prediction set has zero overlap;
only two of its 61 intervals are proximal, 28 distal, and 31 have no annotated TSS.
These high-scoring difficult predictions were not excluded or re-ranked.

**Interpretation:** broad recovery at the 10% budget is largely promoter-associated.
Modest additional localization exists, but it does not deliver the requested clear
advantage, useful high-score prioritization, or convincing boundary agreement.
Neither KEEP nor QUALIFIED KEEP is warranted for this manuscript panel.

## Important reconciliation of the previous result

The prior 38.1% / 75.9% result evaluated **196,749,312 bp across represented
scaffolds**, not the 95 windows. We independently reproduce all **33,366 predicted
interval coordinates**, 16,755 references, and TP **12,715 / 5,085** for the two
rules. The genome-wide q90 cutoff is 78.0; ties select 15.295% of bases. On the
95-window prediction population, the prespecified q90 cutoff is 78.5, selecting
10.018%. This is the same quantile algorithm on a different explicitly requested
population, not a tuned threshold. Do not substitute the earlier genome-wide
numbers into a held-out-window claim. Channel-42 and regression-calibrated results
remain historical target-informed analyses and are ineligible to rescue this panel.

## Provenance, independence and limits

- Checkpoint, assembly FASTA, dictionary, target order, corrected channel-11 BigWig,
  GFF and observed coverage track identities were checked. Original inference logs
  show strict single-head loading with 176 outputs; bf16 cached predictions and
  terminal-grid corrections are retained. No new inference or weight change occurred.
- The 95 windows match the canonical test split. Expanded full 196,608-bp contexts
  have no train/validation/test cross-split overlap. This does not establish absence
  of cross-species homology leakage or independently validate serialized sequence bytes.
- Existing MACS3 narrowPeak inputs were hash-verified; the original reciprocal
  pairing algorithm reconstructs 16,841 replicate cores, 16,755 within the inherited
  callable mask, and 844 intersecting this evaluation population. IPs SRR1162929/30
  share input SRR1162935. Shared input, differing historical IP/input aligners,
  seedling-source/young-leaf-target mismatch and reference incompleteness remain.
- Both references and predictions are evaluated on the identical common mask.
  Of 10,895,360 requested bp, 122,880 lack eligible model bins; experimental
  coverage removes no further prediction bases. No prediction intervals are
  excluded or changed after calling. Eleven reference intervals are clipped at
  callable-window boundaries; their clipped widths are used for reciprocal overlap.
  Clipping and negative/missing coverage handling are explicit and symmetric.
- GFF coordinates and TSS strand conversion agree with the existing complete
  30,301-gene cache. The documented v1-sequence/v2.1-annotation pairing is reused;
  bounds/hash checks are not an independent public-sequence identity validation.
- This is a retrospectively specified, repeatedly examined population. The new
  procedure uses no target experimental outcomes for its computational choices;
  it is **not untouched prospective or independent biological validation**.

All seven targeted tests and the 26-test combined relevant suite passed in the
verified SIF. A separate production matcher agrees with all 20 metric rows;
an independent two-pointer calculation agrees on base overlap. The saved-input
replay is recorded separately. No full raw-read processing, new peak calling,
model inference, GPU validation or container release revalidation was attempted.

## Manuscript action

Omit this optional annotation panel and its positive annotation claim when producing
the next approved manuscript figure. Existing panels 3a/3b are outside this assessment;
their scientific reconciliation obligations remain. No candidate artwork or positive
insertion paragraph is supplied because inclusion is not supported. Archive this
negative assessment as the final decision evidence; do not initiate another rescue
analysis. `MANUSCRIPT_WORDING.md` provides optional negative-result wording only.

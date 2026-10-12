# Final scientific reconciliation — 12 October 2026

## Decision and freeze verdict

Retain Figure 3c and freeze the **September 4 v2 lineage for all Figure 3
panels/statistics**. The user has accepted recommendation B. Final Figure 2
and Figure 3 use the same final full A. thaliana model: checkpoint SHA-256
`52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`,
selected epoch66, stopped epoch74. August31 Figure3 and its distinct July
checkpoint remain historical. No scientific results or figures were changed.

The application claim is defensible as **zero-shot sequence prediction with
validation-guided channel selection**, demonstrating enrichment of measured
high-signal genomic bins within held-out windows. It does not establish
called-peak recovery, functional cis-regulatory activity, genome-wide
annotation accuracy, or monotonically improving recovery at higher confidence.
Accurate wording resolves these issues; a replacement analysis is unnecessary.

`CANONICAL_SCIENTIFIC_MANIFEST.json` is the single authority for ten main
panels. Its artifact inventory contains exact paths/hashes; existing component
contracts provide supporting evidence. Artwork remains the approved/frozen
October4 Figure1/2 and the sealed September4v2 Figure3 violin. The October5
heatmap is an unpromoted presentation candidate. The Nature Plants legacy
contract filename does not imply an alternate model or submission target.

**Writing limitation:** no current editable manuscript or current supplementary
text was found in the repository or adjacent test_phytoformer/enformer roots.
Only the already-declared-obsolete NP PDF was found. It is excluded as a
writing target. A path was requested while independent work continued.
The proposed corrections are precise ready-to-use text, not edits to an
unknown current manuscript. Thus a manuscript-wide freeze cannot be certified
yet. Existing analyses can freeze; prose/legend reconciliation remains the
submission dependency.

## Figure 3c: population and original rationale

Direct checks establish **95 distinct target windows**, each114,688bp
(896×128bp), totaling **10,895,360bp** without overlap, **85,120 bins** per
mark. Context inputs are196,608bp, extending40,960bp on either side; their
nonredundant span is18,677,760bp. All within/cross-split full-input overlap
counts were independently reconstructed as zero, including validation-test.
`test_window_coordinates.tsv` lists every genomic interval and context;
`test_coverage_by_scaffold.tsv` lists scaffold coverage.

| Scaffold | Test windows |
|---|---:|
| 1 | 9 |
| 2 | 12 |
| 3 | 16 |
| 5 | 9 |
| 6 | 12 |
| 7 | 12 |
| 8 | 20 |
| 9 | 2 |
| 13 | 1 |
| 14 | 2 |

There are no test windows on scaffold4 or on10–12/15. Coverage is about5.51%
of the197,897,279bp shared14-scaffold genome used in global correlations.
The scaffold4 browser example in3b is not an example from the3c test population.
It is an explicitly illustrative locus.

The canonical_dataset manifest contains761train/92valid/95test windows.
The initial_geometry manifest contains818train/94valid/95test. Exact tuple
comparison shows **every original test interval was retained unchanged**;
57train and2valid windows were removed. The leakage filter implements priority
test>valid>train and refuses to discard test windows. The September4 wrapper
extracts all rows labeled test with awk; it does not select a favorable subset.
Likewise, the92 validation windows are exactly all canonical valid rows.

Recovered reason for restricting retrieval: the wrapper/run identity explicitly
defines validation-only same-mark channel selection followed by test-only
retrieval. Therefore95 is the complete existing held-out test population of
that design, not a limit imposed by lack of observations or inference output.
Both selected predictions and measured tracks exist genome-wide. No recovered
author note establishes computational cost, an intentional95-window target,
or the human rationale for the original split proportions. Initial split
generation commands/random seed are not sealed here: the generic Basenji
wrapper uses10%valid/test, but a similarly named wrapper is not proof of the
exact A.lyrata generation command. Counts and genomic selections are sealed
by the actual manifests. The original personal rationale remains unknown.

Spatial separation supports an evaluation outside channel-selection regions;
it does not prove statistical independence of nearby bins or homologous
sequences, or representativeness of this sample. No sequence-homology test or
independent biological-replicate inference was performed. Ninety-five windows
are not85,120 independent biological samples. This is sufficient for a
descriptive proof of concept, with its population disclosed, not a comprehensive
genome-wide benchmark. No inferential P value is claimed for these curves.

Existing176 prediction BigWigs and two exact measured BigWigs could support
broader signal-retrieval calculations without model inference. Such a
calculation must keep validation-selection regions out of independent scoring
and declare its new population. It is optional, would create a new result,
and was deliberately not performed. It is not a submission blocker.

## Figure 3c: what the implementation computes

Source chain: `revalidation/run_fig3_final_canonical_checkpoint.sh` →
`select_fig3c_channels.py` → `run_retrieval_threshold_grid.py` →
`annotation/regulatory_retrieval_metrics.py` →
`plots/fig3c_threshold_recovery.R` → `plots/assemble_fig3_vector.R`.
The current sources match the sealed September4 analysis-code hashes. Commands,
checkpoint, targets, containers and inputs are recorded in the unchanged
`provenance/` directory. No peak-caller executable or independent observed-peak
BED is an input to this panel.

BED intervals are clipped to common chromosome extents, merged, and partitioned
into complete128bp bins starting at each interval start. Here the intervals
remain distinct and each contributes896 bins. Prediction and observation are
mean BigWig values at the **same exact genomic bin**. The observed BigWig already
contains transformed128bp sums; the mean reader averages that pretransformed
constant bin, not the original base-level assay coverage again. Extraction
errors produceNaN; fullyNaN bins become0; partially missing bins use nanmean;
nonfinite paired bins are dropped. All expected85,120 bins are retained in
every stored summary. This count check does not independently validate every
original assay's missing-data status.

Prediction and observation are separately ranked across the entire test-bin
population with pandas average-tie percentile ranks. For each cumulative top
fractionq, their respective1−q quantile cutoffs are calculated, and values
**greater than or equal** to the cutoff are selected. Ties can make set sizes
larger than nominalqN. This thresholds continuous signals; it does not find
local maxima, merge adjacent bins, call discrete peaks or use a distance-tolerant
interval overlap. The word"peak" in saved BED/column names means selected bins.

Define N=eligible paired bins, P=top predicted bins, T=top observed bins,
k=|P∩T|. Every formula was independently reconstructed from saved counts:

| Statistic | Exact definition |
|---|---|
| Bin precision | k/|P| |
| Bin recall; `fraction_peaks_recovered` | k/|T| |
| Analytical random expected overlap | |P|×|T|/N |
| **Plotted fold enrichment** | kN/(|P|×|T|) |
| Random precision baseline | |T|/N |
| False-positive/negative bins | |P|−k / |T|−k |

The baseline is analytical independence of selected sets with their actual
tie-inclusive sizes, not a sampled or shuffled genome, length-matched called
peaks, or a null preserving spatial correlation. The dashed1× line is correct
for this baseline; label it"random-set expectation" in the legend. This
baseline provides a descriptive fold ratio, not statistical significance.

The summaries additionally store AUROC against the observed top-q binary
labels; average precision (sklearn average_precision_score); trapezoidal PR
area; and full PR/ROC curves over predicted ranks. These are **not** the panel's
y-axis. Mean/median signal summaries are over percentile-ranked signals
conditional on membership/nonmembership in P or T, not physical assay
intensities. None should be substituted for the plotted overlap enrichment.

| Mark | q(%) | Observed bins | Predicted bins | Overlap | Precision | Recall | Fold |
|---|---:|---:|---:|---:|---:|---:|---:|
| H3K4me3 | 0.1 | 86 | 87 | 0 | 0 | 0 | 0 |
| H3K4me3 | 1 | 852 | 854 | 110 | 0.128806 | 0.129108 | 12.868468 |
| H3K4me3 | 2 | 1703 | 1704 | 459 | 0.269366 | 0.269524 | 13.463565 |
| H3K4me3 | 10 | 8512 | 8530 | 4947 | 0.579953 | 0.581180 | 5.799531 |
| H3K27me3 | 0.1 | 87 | 87 | 0 | 0 | 0 | 0 |
| H3K27me3 | 1 | 852 | 860 | 115 | 0.133721 | 0.134977 | 13.359537 |
| H3K27me3 | 2 | 1703 | 1728 | 377 | 0.218171 | 0.221374 | 10.904722 |
| H3K27me3 | 10 | 8512 | 8533 | 3530 | 0.413688 | 0.414709 | 4.136880 |

All24 summaries and their saved predicted/observed/overlap BED intersections
were verified; `retrieval_count_reconciliation.tsv` retains the full grid.
Thresholds are0.1/0.25/0.5/1/2/2.5/5/7.5/10/15/20/30%, not the logarithmic
axis tick values0.2/4/8/16/32. Curves connect actual computed thresholds.

At1%, H3K4me3 overlaps span50windows; H3K27me3 overlaps span13windows
(40of115 overlapping bins occur in one window). At2%, the corresponding
counts are84/49windows. These inexpensive counts use existing saved BEDs only;
they are diagnostics, not a replacement result or confidence interval.

Enrichment is above1 at many thresholds, with maxima13.463565× at2% for
H3K4me3 and13.359537× at1% forH3K27me3. Both have zero overlap at0.1%,
andH3K27me3 also at0.25%. Thus no monotonic"higher confidence preferentially
recovers peaks" claim is justified. Tighteningq also changes the observed
definition T; this is not a precision-recall curve against fixed experimental
peaks. At1% actual bin precision/recall are about13%, although enrichment
is about13×. Fold enrichment must not be described as13-fold accuracy or
13-fold recall.

The schematic is seeded synthetic signal with fixed illustrative cutoffs,
not a genomic example or an empirically calibrated percentile demonstration.
The current x-axis"Signal threshold (%)" is ambiguous but can be clarified
as"cumulative top fraction of predicted and measured128bp bins" in the legend.
Its colored horizontal bands are schematic; they are not disjoint percentile
bands used by the calculation. No figure change is required for this
clarification, and no figure was edited.

## Channel selection and zero-shot interpretation

Independent sorting of the actual validation metrics reproduces:

- H3K4me3: index42/SRR31283454_avg2, maximum validationPearson0.6589458454
  among27 same-mark A.thaliana outputs.
- H3K27me3: index81/SRR25249657_avg2, maximum validationPearson0.4682550652
  among41 same-mark outputs.

The observed A.lyrata datasets areSRR1162929_avg2/H3K4me3 and
SRR1162931_avg2/H3K27me3, MN47 young leaves. Selecting these assay types
because ground truth exists is distinct from selecting the exact prediction
channels by validation agreement. Both occurred; model training/fine-tuning
on A.lyrata did **not** occur in this chain. Weight transfer is zero-shot,
but output choice is target-species-informed. In addition, observed-target
softclip192 was derived from761 A.lyrata training-labeled regions, with
validation/test excluded. Those"training" regions are preprocessing
calibration regions, not a target-species model-training dataset.

The92 selection windows and95 evaluation windows have disjoint targets and
full sequence contexts. Test metrics are not inputs to the selector or
softclip estimator. No coordinate-overlap leakage was found. Whole-genome
panel3a includes selection and test regions and is descriptive; it must not
be called an independent held-out evaluation. Historical/manual influence
on choosing this demonstration and sequence homology are not independently
excluded by coordinate checks. Do not assert stronger absence-of-leakage
properties than were checked.

## Checkpoint reconciliation

Final model: Aug28 seed42 run under
`finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100/`.
Training log minimum validation epoch66 and termination74 were reconstructed
again; the previous choice audit also reconstructed the last saved epoch66.
Checkpoint bytes were rehashed and match finalFigure2 contract and September4
Figure3run_identity. FrozenFigure2a table is byte-identical to the designated
RC-TTA evaluation. The head is176-track HeadAdapterWrapper,
post_transformer_embed=False, Softplus; full fine-tuning of pinned mammalian
Enformer. No weights were deserialized or model inference rerun in this audit.

Actual final protocol: Adam2×10^-4, beta0.9/0.999, epsilon10^-8; microbatch2,
accumulation8 (effective16);625 optimizer warmup steps; norm clip0.2;
maximum100epochs; patience8/min_delta0.001; FP16 autocast+GradScaler;
seed42; reverse-complement/jitter augmentation. FinalA.thaliana targets:
sum128/scale1/procedural softclipsATAC256,CAGE64,ChIP608;473/46/46 split.
Do not describe the final model as stopped at66;66 is the selected epoch.

Epoch44 was found as the **stopping epoch** of two Aug29 subset runs:

| Run | Outputs | Selected epoch | Stopped epoch |
|---|---:|---:|---:|
| tair10_targets_16_rep1/run_d2ed4e90023e71d5 | 32 | 36 | 44 |
| tair10_targets_64_rep1/run_ee922fec5b1a2008 | 128 | 36 | 44 |
| final full176 seed42 | 176 | 66 | 74 |

Their checkpoint metadata and logs establish distinct identities, not a
full-model epoch44 checkpoint. The older Aug13,2025 full-model log instead
has minimum41/stopped49; an earlier full run has35/43. The July27 model
used by August31Figure3 is selected32/stopped40, SHA243084606d092a8b53426bc5a8a9457f85b420392f2f2dc33f7509a3e4468c1a,
using older mixed target semantics. None explains a final full-model
"early stopping44" claim. The exact historical manuscript source of that
claim remains unrecovered; do not invent the connection to the subset runs.
It does not block use of the unambiguously identified final66 checkpoint.

## Main-panel consistency and supplementary materials

The manifest gives exact per-panel scripts, inputs, statistics, outputs and
hashes. The following scientific scopes are verified:

| Panel | Population/statistic | Essential manuscript distinction |
|---|---|---|
| 1a |935,088=5313×176 correlations,46×896test bins; median0.0248546373 | All pairs, not best matches; pairs are dependent |
| 1b |176 observed/shuffled max-selected values; medians0.1961549043/0.0530645705 | Control must also maximize over human channels |
| 1c |175 best matches in five classes;56/11/64/41/3 | P=5/100001=4.99995e-5 is raw observed class-median omnibus, not observed-vs-null significance |
| 1d |Fixed human550, selected illustrative Chr1 locus/three plant targets;196bins | Local r0.840092/0.533384/0.035487, not global track r or representative accuracy |
| 2a |176 track correlations;46test windows;median0.7487221062,mean0.7372829225,range0.4224798977–0.8695999980 | Distribution over tracks; one final seed42 model |
| 2b |42runs;14cells;three subsets per cell;2–128total tracks | Mean of subset median per-track r; sample SD/sqrt3 SE; full fine-tunes vs frozen-trunk probes |
| 2c |119bins,Chr4:14310000–14325000,test record5 | Local ATAC/CAGE/ChIP fine-tunedr0.960311/0.739291/0.831216; whole-test values differ |
| 3a |176×2global correlations;14scaffolds,1,546,078bins;175tracks plotted per target | Violin excludes TotalH3n1 under minimum-group-n3; same-mark medians0.538720/0.395967; maxima0.629785/0.466426; not held-out3c selection scores |
| 3b |Selected scaffold4 locus;2001display bins | Seven local r values differ from global values; all independently recomputed |
| 3c |95windows,85120bins per mark | Enrichment of cumulative top-signal bin overlap; validation-guided output selection |

For Figure1c the frozen identity audit also verifies71/176 differing assay
technologies. Among175 classified targets:30 same broad class,143 known
different,2 unresolved. Technology, broad biological class and exact mark
are distinct. The raw category permutation is not an adjusted conservation
effect; existing adjusted analysis does not establish an independent class
effect. No new statistical test was added.

The3a source function can print one-sided Wilcoxon comparisons of a focal
same-mark group against other displayed outputs when verbose=True. The
canonical assembler calls it without that verbose summary; no such test is
reported in the sealed figure log or artwork. Do not import a historical
Wilcoxon P value as a current tested result. Existing plotted group summaries
are descriptive and their output tracks are not independent biological
replicates.

H2A.Z: current3a H3K27me3-group median0.2455030016/max0.3153539390;
H3K4me3-group median0.2812207198/max0.4259524630. Individual channel139
global correlations0.281221/0.315354 differ from local3b0.380491/0.637553.
Historical0.312099/0.330672 came from an older individual global table and
literal browser labels, not a current local/category statistic. They must
not migrate into current manuscript statements. Historical provenance of
those numbers is already recovered in the choice audit; its earliest
checkpoint identity remains unresolved and is not needed for current results.

Extended Data2: frozen176 paired rows all improve; mean paired Δr0.1147350486,
median paired Δr0.0883200169. Difference of condition medians is0.1034068465
and is not the median paired difference. This is one selected scratch model
(candidateB,seed42,LR1e-4,selected72/stopped80) versus the final pretrained
fine-tune, not an across-seed significance test. Existing supplementary
At176 scratch/pretrained, At target176 and A.lyrata target2 TSV/CSV row counts
and equality were checked; At metadata identities/descriptions match frozen
targets. Supplementary tables retain correct September4Figure3 lineage.
Other current supplementary writing/artwork cannot be certified because the
current submission package was not located.

The supplementary generation-time Figure2 contract fingerprint is an older
authority record, not a demand to restore older artwork. Its exact bytes/hash
`72c331b2…` survive in `manuscript/figure2_canonical_20261004/previous_canonical_manifest.json`
and were matched to `publication_tables_20260910/source_files.json`. The new
manifest binds that snapshot. Frozen supplementary source records were not
rewritten to pretend they were generated under today's authority metadata.

One reproducibility detail: current `plots/assemble_fig2_vector.R` differs
from the frozen generator (optional scratch overlay and later axis wording).
The exact original archived generator was located and its expected hash
verified; the manifest binds that file, preserving both versions. No panel
was regenerated from the changed working-tree generator.

## Ranked discrepancies and minimum corrections

1. **Scientific interpretation:** disclose3c's target-informed selection,
   top-bin definition, independent test population and analytical baseline.
   Remove monotonic confidence/validated peak/genome-wide accuracy claims
   if present. Existing data remain valid; prepared text preserves annotation
   usefulness as a proof of concept.
2. **Model/method identity:** final checkpoint66/stopped74 and actual625/100
   protocol replace any historical44/5000/60 full-model description if present.
   FinalFigure2/3 no longer draw from different models.
3. **Numerical/scope identity:** use final3a same-mark summaries and named
   H2A.Z group/global/local quantities; finalFigure2median0.748722/range
   0.422480–0.869600; keep1c P and assay definitions correct.
4. **Reproducibility authority:** old active local-path entries and target
   README pointed at old checkpoint/manuscript/August31downstream outputs.
   Corrected documentation/pointers now defer to the one manifest; old
   wrappers are explicitly historical reproduction tools.

Items1–3 are verified requirements from current artifacts and known historical
discrepancies, **not accusations about the missing current draft**. Only
reviewing that draft can determine which actual prose edits remain necessary.
Full context and minimal text are in `MANUSCRIPT_CORRECTIONS.md`.

## Commands, outcomes, preserved paths and limits

Successful commands:

```bash
/mnt/home/john7932/anaconda3/envs/enformer/bin/python -B audit/manuscript_freeze_20261012/collect.py
/mnt/home/john7932/anaconda3/envs/enformer/bin/python -B manuscript/figure1_canonical_20261004/verify_freeze.py
python3 -B manuscript/extended_data_figure2_canonical_20261004/code/verify_freeze.py
python3 -B audit/manuscript_freeze_20261012/verify_manifest.py
git diff --check
# From audit/manuscript_freeze_20261012/:
sha256sum -c SHA256SUMS
```

Also executed required-context/document/code reads; rg/rg--files searches;
git status/branch/rev-parse/diff; inline log reconstruction; metadata/count
calculations. `verification.json` records direct checks and exclusions.
The new collector's first passes found audit-code schema assumptions (probe
summary differs from fine-tune provenance; fixed human trace is stored only
once in1d; non-ChIP groups use technology rather than the description's second
token); these were corrected before its final successful run. They were not
production defects. Several guessed files were absent; no evidence was
invented. Final read-only manifest/whitespace checks are recorded in status.

No model execution, training, expensive genome analysis, cluster submission,
package installation, result-table/figure overwrite, commit or push. All
original data/models/history remain unchanged. Fresh checks cover the final
full checkpoint, plotted packages, used3b/cBigWigs, probe heads and per-run
provenance; full subset model weights and the mammalian base weights use
explicitly labeled prior hash/strict-load evidence rather than redundant
large-file reads. Neither hashing nor correlation reproduction establishes
biological validity independently of the defined experiment.

Branch `publication-audit-hpc`; starting/current commit
`a69088b7f81d1bbd3f5e78b30092ac2d95b20f46`; existing dirty worktree preserved.
Audit artifacts: this directory. Scientific outputs: unchanged paths in the
manifest. A current editable manuscript and current supplementary package
are the sole established submission dependency. Historic44 attribution,
homology testing, broader retrieval, extra nulls and method improvements
are not required new experiments. Smallest next action: apply/review the
prepared wording against the current draft, then freeze its exact source and
submission exports. No HPC job is needed.

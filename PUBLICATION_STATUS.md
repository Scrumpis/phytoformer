# Phytoformer publication-readiness status

Last updated: 2026-08-28

## Frozen-preprocessing subset revalidation workflow, 2026-08-28

- Preprocessing is frozen for subset revalidation: ATAC soft-256, ChIP
  soft-608, CAGE soft-64, `sum_stat=sum`, scale 1, 176 ordered targets, and the
  exact corrected 473/46/46 no-overlap windows. No threshold optimization was
  reopened.
- Recovered the verified manuscript subset identities from explicit historical
  manifests: seven per-assay sizes (1, 2, 4, 8, 16, 32, 64), three fixed
  replicate selections each, equal ATAC/ChIP membership, and total output
  widths 2, 4, 8, 16, 32, 64, and 128. CAGE was not in this subset series.
- The production subset trainer is content-pinned to commit `8cf4e01d...`,
  trainer SHA-256 `732596f9...`, helper SHA-256 `6824c5b4...`, and the successful
  BF16/seed-42/Adam-1e-4/60-epoch protocol. This is distinct from the historical
  FP16 preprocessing-control trainer and the later 100-epoch full-model default.
- Added `revalidation/subset_finetune_frozen_preprocessing/`: deterministic
  dataset/subset/run IDs, corrected subset manifests, a fail-closed preflight,
  one reusable Slurm launcher/worker, and a strict subset evaluator command.
  Dataset ID is `dataset_403c3e65774b1253`.
- Validation actually run: Python compilation; shell syntax; exact historical
  ordered-identifier mapping; frozen-parent description/settings mapping; all
  21 subset preflights (21/21 PASS); full 565-record FASTA/order/geometry/finite
  target validation; deterministic/run-content identity checks; `git diff
  --check`; and Slurm `sbatch --test-only` parsing (accepted, no job submitted).
- No subset training/evaluation job was submitted and no historical/canonical
  dataset, checkpoint, model output, or figure was modified.
- Smallest next action requiring the user/HPC: review one preflight and submit
  `tair10_targets_1_rep1`; after it completes and evaluates successfully, submit
  the remaining 20 fine-tuning cells with the same launcher.

## Isolated revalidated-target preprocessing/training plan, 2026-08-28

- Branch/commit inspected: `publication-audit-hpc` at
  `14fda5419a33b608ee5b47c35f8cd53e0be32700`; the existing dirty worktree was
  preserved.
- Prepared audit-only execution artifacts under
  `revalidation/preprocessing_ab_20260828/` for an A/B dataset using ATAC
  soft-256, ChIP soft-608, CAGE soft-64, and `sum_stat=sum, scale=1`.
- Generated and validated a 176-row noncanonical manifest. It preserves all
  track indices, identifiers, BigWig paths, and curated descriptions from the
  accession-validated sum-x1 candidate; it removes hard `clip` and adds
  `clip_soft`. SHA-256: `90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d`.
- Revalidated the preserved no-overlap `sequences.bed` at the actual
  196,608-bp input footprint: train/valid/test 473/46/46; all cross-fold and
  within-fold overlap counts zero; duplicate count zero; reference identity
  byte-exact (`ddacc644...`). Status: PASS.
- Traced local Basenji behavior: `--restart` consumes the prewritten BED;
  `clip_soft` is passed to `basenji_data_read.py`; operation order is scale,
  128-bp pooling, soft clip, then float16/safety clipping. The wrapper refuses
  partial output before invoking the expensive job.
- The preserved historical full-176 run used trainer commit `d79f9033...`.
  Current HEAD has later numerical/diagnostic changes, so the A/B launcher
  exports and hash-pins that historical trainer plus `training_utils.py`.
- Commands actually run: code/provenance inspection; `py_compile`; `bash -n`;
  manifest generation; window/manifest validation; `git diff --check`.
- Not run: BigWig extraction, HDF5/TFRecord generation, Slurm submission, GPU
  inference, or fine-tuning.
- Smallest next action requiring the user/HPC: execute Steps 1-8 in the new
  README; submit fine-tuning only after post-TFRecord `STATUS: PASS`.

### Preprocessing execution completed

- The isolated BigWig-to-HDF5-to-TFRecord run subsequently completed in Slurm
  allocation `16486390` on `nfh-005`; it did not modify the corrected reference
  dataset or any canonical path.
- Live-command audit: 176 readers exactly—64 ATAC soft-256, 109 ChIP soft-608,
  and 3 CAGE soft-64—all `sum`, scale 1; no hard clipping, reported NaNs,
  traceback, or command error.
- Outputs: 176 HDF5 files and four TFRecord shards. Independent record-level
  validation checked finite `896 x 176` targets and exact FASTA-derived
  196,608-bp sequence/order correspondence.
- Final validation: train/valid/test 473/46/46, all interval-overlap counts
  zero, reference window identity MATCH, `STATUS: PASS`.
- Full hashes and execution evidence are recorded in
  `revalidation/preprocessing_ab_20260828/EXECUTION_20260828.md`.
- Training remains unrun. Smallest next action is the one-seed historical-code
  A/B fine-tuning preflight and launch already documented in the experiment
  README.

### Direct fine-tuning launcher repair

- Inspected `run_finetune_newpreprocess.sh` after its first GPU invocation
  exited at the experiment-directory gate. The attempt had safely created only
  `historical_code/` and an empty `seed42/`; both historical source files match
  their pinned SHA-256 values, and no checkpoint, training log, or provenance
  exists.
- Repaired the launcher to accept only this exact safe preparatory state while
  continuing to refuse any prior training output. Existing historical source
  files are hash-validated and no longer overwritten.
- Fixed an invalid indented Python heredoc terminator, added an executable
  shebang and line-specific error trap, unified the run timestamp, and added
  `PHYTOFORMER_PREFLIGHT_ONLY=1` for a validation-only GPU check.
- Validation actually run: `bash -n`, pinned historical-code checksums, empty
  output-state inspection, and `git diff --check`. `shellcheck` was unavailable.
  The development host had no CUDA device, so two validation-only H200 `srun`
  allocations were used (jobs `16487632` and `16487644`). The second exercised
  the exact historical trainer with `--epochs 0`: pinned base-model loading,
  new-TFRecord decoding, 176-track head construction, and the first GPU forward
  pass all succeeded with input/target/prediction shapes `(2,196608,4)`,
  `(2,896,176)`, and `(2,896,176)`. No optimizer step, checkpoint, training log,
  or provenance output was produced. Full training remains unrun.

### Fine-tuning maximum raised to 100 epochs

- The isolated new-preprocessing run completed all 60 configured epochs rather
  than stopping early, confirming that 60 was an active maximum rather than an
  incidental early-stopping endpoint. Its checkpoint, log, and provenance were
  preserved unchanged.
- At user direction, the maintained `finetune/finetune_enformer.py` CLI now
  defaults to 100 maximum epochs. The A/B launcher also defaults to 100 via
  `PHYTOFORMER_EPOCHS`, records the resolved value in provenance, and continues
  to use patience-8 early stopping.
- To prevent collision with the completed 60-epoch run, the launcher's default
  destination is now a distinct `_epochs100` experiment directory. Both epoch
  count and experiment directory remain explicitly overridable by environment
  variables, with positive-integer validation for the epoch count.
- Validation actually run: `bash -n`, `git diff --check`, AST verification that
  the maintained CLI default is exactly 100, and filesystem checks proving the
  old checkpoint remains present and the new destination is absent. No new GPU
  run was launched.

### New-preprocessing checkpoint and held-out evaluation preflight

- The isolated 100-epoch-maximum fine-tuning run completed with patience-8
  early stopping at epoch 74. Its validation-selected checkpoint was last
  saved at epoch 66 (validation Poisson loss 8.3791) and has SHA-256
  `52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`.
- Added `run_evaluate_newpreprocess.sh`, which binds the strict publication
  evaluator to that checkpoint and the isolated sum-x1/soft-clip dataset. It
  verifies the checkpoint, base model, targets, statistics, windows, and test
  TFRecord hashes; reruns the leakage/record validator; refuses output
  collisions; evaluates only `test-*.tfr`; and records the validation-only
  checkpoint-selection statement.
- Added a one-batch GPU-only preflight helper. On H200 allocation `16490252`,
  the preflight passed strict 176-track checkpoint loading, decoding of a real
  held-out test batch, and forward/reverse-complement averaged prediction with
  matching `(2, 896, 176)` target and prediction shapes. Dataset validation
  also passed with 473/46/46 records, zero cross-fold input overlap, and exact
  window identity to the corrected no-overlap reference.
- Validation actually run: `bash -n`; Python compilation; the focused
  publication evaluator test suite (15/15 passed); invalid-argument fail-closed
  check; and the H200 one-batch evaluation preflight. The full 46-example test
  evaluation has not yet been run.
- Smallest next action requiring the user/HPC: run
  `./run_evaluate_newpreprocess.sh` in a one-H200 allocation. The launcher will
  create a unique timestamped evaluation directory and preserve predictions,
  targets, per-track metrics, summary, provenance, log, and hashes.

### Figure 2C and full-176 preprocessing A/B revalidation completed

- The new checkpoint completed held-out evaluation with 46 examples and 176
  finite tracks: mean/median Pearson 0.737283/0.748722 and mean/median Spearman
  0.706916/0.721997.
- Revalidation outputs are isolated under
  `revalidation/fig2c_revalidation_20260828/`. No canonical figure, plotting
  script, checkpoint, dataset, evaluation, or README was overwritten.
- The current canonical Figure 2C contract was recovered exactly: held-out
  example 5; `Chr4:14,310,000-14,325,000`; ATAC/CAGE/H3K36me3 indices
  21/142/2; 128-bp evaluation bins displayed at 25 bp; per-trace 99.5th
  percentile visual cap; ATAC/CAGE/ChIP columns and zero-shot/fine-tuned/truth
  rows. The revalidation adaptation changes truth from raw BigWig to the actual
  decoded transformed evaluation target and adds SVG output.
- The canonical H3K36me3 locus is below both clip regions. A supplemental
  coherent H3K4me1 locus (`SRR15853528_avg2`, test example 21,
  `Chr3:13,589,000-13,604,000`) shows the historical artifact clearly: 27.97%
  of displayed truth bins equal hard ceiling 32, including a 31-bin plateau.
  New soft-clipped truth has graded heights, a unique maximum, and no
  clip-created plateau. The new prediction under-resolves that deliberately
  extreme region (display R 0.398 versus historical 0.705), which is local
  model behavior rather than target flat-topping.
- Across all test ChIP observations, 0.2154% are above the new soft threshold
  608. Soft clipping is monotonic (`T + sqrt(x-T)` above T) and therefore does
  not create a ceiling; float16 quantization and the figure's visualization-only
  99.5th percentile cap remain separate considerations.
- Against the current canonical historical BF16 full model, the new model
  improves Pearson on 121/176 tracks (mean delta +0.02994) and Spearman on
  120/176 (+0.03110). This is assay-specific: ChIP mean Pearson increases
  0.70831 to 0.75921 (88/109 improved) and all 109 ChIP Spearman values improve;
  all three CAGE tracks improve; ATAC mean Pearson falls 0.71370 to 0.70625 and
  mean Spearman falls 0.69004 to 0.67309.
- The older FP16 historical checkpoint was re-evaluated using the exact current
  strict evaluator because its legacy evaluation lacked explicit precision
  provenance. Its matched rerun passed strict loading, all 46 test examples,
  RC-TTA, BF16 evaluation autocast, and FP32 metrics. The FP16-to-FP16
  sensitivity shows the same pattern, with ChIP mean Pearson +0.09809 and ATAC
  -0.01766.
- Neither comparison is a pure causal preprocessing experiment: the canonical
  comparison changes training implementation/precision, while the closer FP16
  comparison changes the maximum training budget and selected epoch (26 versus
  66). Results are therefore descriptive evidence, not proof that preprocessing
  alone caused the differences.
- Validation actually run: evaluator provenance/identity inspection; current
  strict GPU evaluation of the historical FP16 checkpoint on H200; Python and
  shell syntax checks; exact track-identity and arithmetic validation; visual
  inspection of four PNG panels; SHA-256 verification; and a complete clean
  regeneration into an isolated temporary directory. Both the original output
  and clean rerun ended `OUTPUT VALIDATION: PASS` / `STATUS: PASS`.
- Smallest next action: review the vector/PNG panels and the largest ATAC
  declines. A truly causal preprocessing claim would require a historical-target
  control trained with the identical new trainer, precision, budget, seed, and
  checkpoint-selection rule; no such retraining was performed here.

## Clipping equivalence and training-dynamic-range audit completed, 2026-08-27

An audit-only follow-up was completed on branch `publication-audit-hpc` at
commit `14fda5419a33b608ee5b47c35f8cd53e0be32700`. Outputs are confined to
`revalidation/clipping_equivalence_audit_20260827`. No canonical manifest,
preprocessing default, BigWig, TFRecord, checkpoint, prediction cache, result,
or manuscript figure was modified, and no model inference or training ran.

Across all 46,195,072 ChIP training observations, corrected sum x1 equals
exactly 64 times historical mean x2. Historical hard clip 32 is therefore
exactly corrected hard clip 2048; corrected soft 1985.8 matches its fractional
mass compression. It is not numerically comparable to corrected 64 without
this conversion.

The statistical ChIP threshold remains raw 615.3/rounded 608, but 608 is not
supported as a frozen training clip. Relative to soft 64, soft 608 preserves
26.91% more raw ChIP mass, raises target variance 6.85-fold, and changes ChIP
target-mass share from 54.42% to 62.83% with ATAC256/CAGE64 fixed. Values above
608 are coherent: 99.9989% have neighboring signal and 87.90% recur in another
same-mark track. Thus the rationale for compression is optimization control,
not demonstrated artifact removal. Cached-prediction Pearson is highest near
384 but is evaluation-only; cached human zero-shot best-match mean changes
from 0.2314 at 64 to 0.1995 at 608, with 70/109 identities changing. The broad
transfer conclusion survives, while quantitative strength and identities do
not remain invariant.

ATAC256 affects 1.666% of bins and compresses 19.16% of mass, but affected
values are highly neighboring/recurrent rather than isolated artifacts. It is
a plausible controlled-training candidate, not a proven optimum. Generic
CAGE32 is again rejected as sparse-assay biased: 99.18% of affected bins are
within 1 kb of a TSS, 98.48% have neighboring signal, and 90.26% recur across
CAGE tracks. CAGE64 remains the morphology-aware prospective candidate;
historical 384 is effectively unclipped because the maximum is 172.30.

The minimum recommended experiment is three ChIP-only arms at soft 64, 128,
and 608, fixing ATAC256/CAGE64 and every model/training/split parameter. Choose
using validation-only loss, optimization stability, and predefined per-assay
diagnostics, not Figure 1/test performance. ChIP128 is the primary compromise
hypothesis, not an adopted setting. Afterward, one additional ATAC64 arm can
isolate ATAC64 versus 256 while reusing the selected ChIP128-or-other arm.

Validation completed: dry run, full rerun after one documented read-only
memmap-copy defect, output invariant validator, Python compilation, shell
syntax, and focused tests (`10 passed`). No called-peak files with authoritative
averaged-track mapping were available; existing predictions are calibrated to
historical targets and all loss/performance calculations are explicitly
diagnostic. Smallest next action: review and preregister the 64/128/608 ChIP
validation-only experiment before generating any canonical targets or jobs.

## Prospective `sum x1` target candidate prepared, 2026-08-27

`preprocess/scripts/make_targets.py` now defaults to `sum_stat=sum, scale=1`
for ATAC, ChIP, and CAGE. Existing assay-specific clip constants were retained
only to permit candidate generation and are explicitly provisional. A new
noncanonical candidate and all provenance are confined to
`revalidation/sumstat_scale_audit_20260827/final_targets_candidate`. No
canonical target manifest, BigWig, split, HDF5 target, TFRecord, checkpoint,
prediction, result, or figure was replaced or regenerated, and no model ran.

The generator produced 176 rows with zero missing BigWigs. The repository
manifest `preprocess/athaliana_tair10_targets.txt` was established as the
authoritative curated-description source from its Git history and publication
documentation. The no-overlap runtime manifest has identical indices,
identifiers, files, clips, scales, and pooling fields, but different automated
descriptions. All descriptions were transferred using exact reconstructed full
constituent SRR accession sets, never row position. Validation found 176/176
exact description copies, zero ambiguous/missing/duplicated mappings, stable
indices 0--175, and unchanged genome, identifier, file, clip, and description
fields. Only the intended 109 ChIP rows changed: scale 2 to 1 and mean to sum.

Hashes are preserved in `validation_summary.json`; the description-preserved
candidate hash is
`7a9468fcf943c71e3b306076a34769bdbe4176e2154940c31d0625302a71a23c`.
The raw generator output hash is
`2ea0fc5489cfa3bb97369fc59448816398dbc87cbe461195226307c60942e7ec`.
The focused generator/default, prior sum/scale, and threshold-selection tests
passed (`8 passed`), both changed Python scripts compiled, and the clipping
selector dry-run accepted the explicit candidate with the corrected 473/46/46
split contract.

Clipping remains unvalidated. The old saved training tensor must not be reused
because its ChIP channels encode mean x2. Smallest next action: run
`run_determine_softclip_thresholds.sh` with `PHYTOFORMER_TARGETS` pointing at
the candidate and a new output directory, without `--resume-training-tensor`;
then parameterize/revalidate the sparse-peak follow-up against that new tensor
instead of its old-scale hard-coded expected values.

## Target normalization follow-up completed, 2026-08-27

A CPU-only forensic follow-up was completed on branch
`publication-audit-hpc` at commit
`14fda5419a33b608ee5b47c35f8cd53e0be32700`. Outputs are confined to
`revalidation/sumstat_scale_audit_20260827/normalization_followup`. No
canonical BigWig, target manifest, TFRecord, checkpoint, prediction, result,
or figure was modified, and no model was run.

The exact executed Basenji image and byte-identical local scripts were traced.
The BAM pipeline uses deduplicated alignments, ten-iteration multimapper EM,
GC correction, and event-coverage output, but no CPM/RPM/RPGC, total-tag
division, downsampling, or spike-in normalization. Replicates are combined by
an unweighted basewise `np.nanmean`. All 409 source-run memberships for the 176
final targets were reconstructed; 44 curated groups whose manifest did not
survive were recovered and checked arithmetically against the stored averages.

Read-only BAM-index counts show mapped-record ranges of 5.81--105.96 million
for ATAC (159 runs), 1.29--229.84 million for ChIP (241), and 0.302--0.444
million for CAGE (9). These are proxies, not exact usable-fragment counts.
Final-track mean source depth correlates with unclipped training target mass at
Pearson 0.996 (ATAC), 0.994 (ChIP), and 1.000 for only three CAGE tracks. Thus
count scale gives depth-dependent Poisson leverage, but lack of CPM is faithful
to the recovered Basenji raw-BAM paradigm rather than a hidden implementation
error.

The priority scientific issue is ChIP control treatment. All 109 final ChIP
targets are simple GC-corrected ChIP event coverage; no matched input,
subtraction, fold enrichment, log fold-change, or pseudocount is used. The
metadata contain 27 input-labelled runs, but exact target-control relationships
are not preserved and remain UNKNOWN. ATAC `sum x1` is retained at moderate
confidence and CAGE `sum x1` at moderate-high confidence. ChIP `sum x1`
remains coherent only if simple event coverage is deliberately retained; its
overall recommendation is low-to-moderate confidence pending matched-control
review. No evidence supports ChIP `scale=2`.

Validation completed: wrapper syntax, Python compilation, focused activation/
Poisson-contract tests (`5 passed`, two dependency deprecation warnings), complete required
schemas, 409 source rows, 176 final groups, 109 ChIP rows, 176 Poisson rows,
and nonmissing indexed mapped counts. Exact primary/proper-pair/usable counts,
original duplicate rates, matched ChIP controls, and CAGE source/mapping
semantics remain unresolved. Smallest next action: recover ChIP experiment-to-
input accession relationships and decide prospectively whether ChIP should be
event coverage or control-normalized enrichment. Clipping must then be
re-audited on the frozen numerical representation.

## Target `sum_stat` and `scale` audit completed, 2026-08-27

A training-only preprocessing-semantics audit was completed on branch
`publication-audit-hpc` at commit
`14fda5419a33b608ee5b47c35f8cd53e0be32700`. Outputs are confined to
`revalidation/sumstat_scale_audit_20260827`. No target manifest, BigWig,
TFRecord, checkpoint, prediction, result, or canonical figure was modified,
and no model was run or retrained.

The executed preprocessing image was inspected read-only from its SquashFS.
The canonical SIF hash is
`00f9543d5b1cd3df0529c6f7db3982a942dc972ec372f50b98063ed7f9058e3`;
its reader exactly matches `preprocess/scripts/basenji_data_read.py`. The
mathematical target order is BigWig base values -> NaN baseline replacement ->
basewise scale -> exact 128-base sum/mean -> soft clip if supplied -> hard clip
if supplied -> float16/extreme safety handling -> HDF5 -> TFRecord. No reader
blacklist changes the mean denominator in the canonical command.

Plant BigWigs were generated with `bam_cov.py -m 10 -s 32 -g -f FASTA` and
then basewise averaged across 2--5 run-level BigWigs. They represent
float16-quantized, GC-corrected fractional alignment-end-event weight per base,
averaged across runs. No CPM/RPM/RPGC/RPKM, fold enrichment, library-depth
normalization, output smoothing, read-span coverage, or fragment-center shift
was found. Paired mates contribute separately. Exact group membership was not
preserved beyond the first identifier and encoded avgN.

All 176 tracks were evaluated over all 473 x 896 training bins. Independent
direct BigWig checks over four deterministic training windows per track found
zero missing values and `sum/mean = 128` exactly with zero deviation. Thus the
choice changes numerical units and Poisson weighting but not spatial shape.
Current ChIP `mean x2` equals `sum x1/64`; no unit conversion, replicate-count,
fragment, depth, or normalization evidence supports the factor two. Replicate
counts vary from two to five while every ChIP track receives the same scale.

Prospective recommendations are ATAC `sum x1` (moderate confidence), ChIP
`sum x1` (moderate confidence), and CAGE `sum x1` (high confidence for the
aggregation/scale choice). The ChIP recommendation follows the event-weight
source units and integrated 128-bp Poisson target interpretation, not human
target magnitude. The local human manifest itself is heterogeneous: 3,832
ChIP tracks are mean x2 while 159 are sum x1, so assay identity alone does not
explain the convention.

**Clipping must be re-audited.** Proposed ChIP sum x1 is 64 times the current
mean x2 representation, invalidating the provisional ChIP soft threshold 32.
ATAC/CAGE representations remain unchanged, but their 256/64 thresholds should
be verified in the final v2 manifest. A separate upstream normalization review
is also warranted because the plant tracks lack library-depth normalization
and ChIP input/control normalization. CAGE is not proven to retain
strand-specific true 5-prime events; its exact molecular unit remains an
explicit uncertainty.

Validation completed successfully: wrapper syntax, Python compilation, focused
tests (`3 passed`), required schemas/row counts, direct-BigWig invariants, and
SHA-256 manifest verification. Smallest next action: review/approve the
prospective all-assay `sum x1` representation and decide whether upstream
depth/control normalization requires its own audit before re-estimating ChIP
clipping. Do not generate preprocessing v2 until those decisions are frozen.

## Sparse-peak threshold validation completed, 2026-08-27

A training-signal-only follow-up was completed on branch
`publication-audit-hpc` at commit
`14fda5419a33b608ee5b47c35f8cd53e0be32700`. New artifacts are confined to
`revalidation/softclip_threshold_selection_20260827/sparse_peak_validation`.
No canonical target, prediction, checkpoint, result table, or manuscript figure
was modified, and no model was run or retrained.

The prior track-first positive-log outer-fence result reproduced exactly before
the follow-up proceeded: raw ATAC/ChIP/CAGE estimates
`271.3345002717392/1.7185668809994474/22.711603180710515`, rounded to
`256/32/32`. The saved 473 x 896 x 176 pre-clipping training tensor was used;
validation and test windows were excluded by an enforced 473/46/46 split
contract. The follow-up script accepts no predictions, metrics, validation
targets, or test targets.

CAGE=32 is not supported after accounting for sparse-peak morphology. Although
it affects only 0.1349% of all CAGE bins, it affects 0.9009% of nonzero bins
and contains 16.274% of signal mass. Of bins above 32, 99.18% are within 1 kb
of an annotated gene TSS, 98.50% have an immediately positive neighbor, 100%
are positive in another aligned CAGE track, and approximately 90.60% exceed
32 in another CAGE track. A track-first positive-peak-max log outer fence gives
58.1846 and median track p99.9(nonzero) gives 66.0848; both round to 64.
The revised prospective recommendation is therefore CAGE soft clip 64, which
affects 0.1072% of nonzero bins and 3.992% of signal mass. Historical hard 384
is exactly no clipping in the training regions because the maximum is 172.3002.

ATAC 256 remains supported. It affects 1.666% of pooled training bins versus
11.95% at 64, and 224/288 neighbors show no discontinuity. One shared ChIP 32
remains provisionally defensible: it affects 0.0258% of pooled bins, and all
evaluated robust assay-median concepts round to 32. ChIP mass consequences are
heterogeneous, however; two H3K36me3 tracks place 44.0--51.2% of their mass
above 32 despite fewer than 0.10% of bins being affected. This is documented
as a source-QC limitation rather than used to create mark-specific thresholds.

Decision: **CAGE THRESHOLD REQUIRES REVISION.** Provisional recommendations are
ATAC 256, ChIP 32, CAGE 64. They are not frozen. The proposed simple Methods
rule retains the positive-bin track-first log outer fence for dense ATAC/ChIP
and uses the same fence on within-window positive-peak maxima for sparse CAGE;
all use the verified Basenji soft transformation afterward.

Commands executed successfully included `bash -n` on the wrapper, Python
compilation, focused tests (`3 passed`), a CAGE-only reduced run, two full runs
(the second added recurrence and ChIP locus diagnostics), schema/row-count
validation, and checksum verification. Required TSVs, summary, provenance,
log, and seven SVG/PDF plot pairs are preserved in the follow-up directory.
Smallest next action: review the proposed morphology-aware CAGE rule and the
documented extreme ChIP tracks, then explicitly approve or revise the
prospective 256/32/64 specification before generating preprocessing v2. Any
source-level ChIP technical-QC review is a separate, non-model task.

## Figure 1 soft-clipping follow-up completed, 2026-08-27

An evaluation-target-only follow-up was completed on branch
`publication-audit-hpc` at commit
`14fda5419a33b608ee5b47c35f8cd53e0be32700`. Outputs are confined to
`revalidation/clipping_audit_20260827/fig1_softclip_followup`. No model was run
or retrained, and no canonical artifact was modified.

The canonical 5,313 x 176 Pearson matrix was independently reproduced from the
46 x 896 prediction/target tensors to maximum absolute difference `1.7e-14`,
with all 176 best-human identities exact. The Basenji soft function
`x` below threshold and `T-1+sqrt(x-T+1)` above threshold was applied only to
the pre-clipping plant evaluation targets, retaining canonical scaling,
pooling, windows, float16 behavior, predictions, and evaluator.

Canonical hard best-match mean/median `0.185335/0.179095` becomes
`0.161001/0.156055` under same-threshold soft clipping. Half-threshold soft,
double-threshold soft, and no-clipping values are respectively
`0.185438/0.182408`, `0.132832/0.119258`, and `0.058191/0.041209`.
Same-threshold soft clipping retains rank 1 for 143/176 tracks, the identical
top-three set for 106/176, and at least one canonical top-three candidate for
176/176. Among 33 changed rank-1 identities, 12 retain the same top-three set.

The mean-based category ordering remains Accessibility > Active histone >
Repressive histone > Transcription. Identity changes are concentrated among
near ties: 27/33 have canonical best-minus-second margin <=0.005, and change
frequency is 38.6% in the smallest-margin quartile versus 6.8% in the largest.
Representative audit plots distinguish plateau/dynamic-range effects from
peak-location loss.

Decision: **STORY MODIFIED BUT PRESERVED.** Same-threshold soft clipping lowers
headline Pearson magnitude and changes 18.75% of exact rank-1 labels, but
preserves the descriptive transfer signal, category hierarchy, and candidate
neighborhoods. This supports a clean, predeclared preprocessing revision and
retraining if soft clipping is chosen scientifically; it does not predict the
retrained result or justify selecting thresholds by these test metrics.
Validation and checksum verification passed. Smallest next action: specify the
soft-clipping preprocessing revision and retraining design prospectively,
including fixed thresholds, corrected splits, seeds, budgets, and model-
selection rules, before launching any training.

## Signal-clipping sensitivity audit completed, 2026-08-27

Read-only scientific audit completed on branch `publication-audit-hpc` at
commit `14fda5419a33b608ee5b47c35f8cd53e0be32700`. New artifacts are confined to
`revalidation/clipping_audit_20260827`; no canonical dataset, checkpoint,
prediction, result table, or figure was modified.

The canonical reader scales base-resolution signal, performs 128-bp pooling,
then applies symmetric hard clipping. Settings are ATAC `scale=1, sum, clip=64`,
CAGE `scale=1, sum, clip=384`, and ChIP `scale=2, mean, clip=32`. No canonical
soft/log/sqrt transform is selected. A separate default 99.99999th-percentile
float16 safety clip follows.

Existing prediction tensors permitted evaluation without inference or
retraining. Exact raw-BigWig reconstruction covered all 46 held-out windows,
896 bins, and 176 tracks; 175/176 tracks agreed with HDF5 targets within one
float16 ULP, with one maximum-bin exception explained by the global safety
clip. The independently stored fine-tune and Figure 1 target tensors equal the
HDF5 test rows exactly.

Assessment is **RED** under the predeclared rubric. Median clipped fraction is
7.67% for ATAC, 0.058% for ChIP, and zero for CAGE; 22 tracks exceed 10%.
Fine-tuned mean/median Pearson changes from `0.6822/0.7063` canonically to
`0.3282/0.3033` without assay-class clipping, while mean Spearman is stable
(`0.6840` versus `0.6852`). Canonical-minus-unclipped Pearson has mean/median
`+0.3540/+0.3616`; 164/176 tracks exceed `+0.05`, and fraction clipped versus
inflation has Spearman `0.781`. Doubling thresholds still lowers mean Pearson
by `0.0623`, with 101 tracks changing by more than `0.05`. Median assay ranking
changes from ATAC > ChIP > CAGE to CAGE > ChIP > ATAC without clipping.

For Figure 1, best-match Pearson mean/median changes from `0.1853/0.1791` to
`0.0582/0.0412` without clipping; 151/176 best-human identities change. Double
thresholds change 75 identities and soft clipping changes 33. Spearman
summaries remain essentially stable. Canonical Figure 3 A. lyrata evaluation
already reads raw, unscaled, unclipped target BigWigs, so evaluation-target
clipping did not inflate its `0.499986` best-match mean; sensitivity to
Arabidopsis training-target clipping remains unverified without retraining.

Validation command
`/mnt/home/john7932/anaconda3/envs/enformer/bin/python revalidation/clipping_audit_20260827/validate_clipping_audit.py`
passed, both scripts compiled, and the output checksum manifest verified.
Smallest next action: either narrow manuscript claims to the explicitly clipped
task and rank-based robustness, or predeclare and run canonical/soft/less-
aggressive retraining sensitivity with identical splits, budgets, and model
selection. No retraining was launched by this audit.

Branch: `publication-audit-hpc`

Commit at task start: `526b4efc30d4a30346d9a705ee78d3e488bf871f`

## Figure 1 canonical publication figure completed, 2026-08-26

Work completed on branch `publication-audit-hpc` at commit
`14fda5419a33b608ee5b47c35f8cd53e0be32700`. The final validated figure root
is `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v5`;
earlier `_v2`--`_v4` roots preserve failed or superseded assembly attempts.

Figure 1 now uses only the canonical 46-window, 5,313-human-track by
176-plant-track revalidation. Panels a and b report medians `0.0208457511`
and `0.1790948884`. Panel c groups all 176 plant tracks as Accessibility
(64), Active histone (67), Repressive histone (42), and Transcription (3),
using the Figure 3A violin/point/median style. Panel d uses human EP300 track
`ENCFF614KES` over `Chr3:21,196,544-21,206,784`; displayed plant matches are
`SRR13866939_avg3` (R=`0.6415647200`), `SRR23719427_avg2`
(R=`0.2985200838`), and `SRR8367101_avg2` (R=`0.0027603346`).

The full build and independent validator exited zero. The validator recomputed
panel a/b medians, category counts, and every displayed panel-d correlation;
confirmed canonical dimensions and absence of known legacy paths; parsed the
SVG; and hashed all outputs. Visual inspection confirmed exactly four
lowercase panel tags. Focused tests passed 15/15 before the final build; exact
commands and hashes are recorded in `revalidation/FIG1_REVALIDATION_20260826.md`
and the output root. No Figure 1 scientific or plotting blocker remains.
Smallest next action: use the final PDF/SVG and source manifest for manuscript
and caption reconciliation; do not reuse restricted-Chr4 values.

## Figure 1 canonical human-to-Arabidopsis regeneration completed, 2026-08-26

Work completed on branch `publication-audit-hpc` at commit
`14fda5419a33b608ee5b47c35f8cd53e0be32700`. The canonical recovery root is
`/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826`.
No existing scientific result, checkpoint, source dataset, or remote resource
was overwritten.

The original run had completed indices 0--33 but failed at index 34 because
the validator rejected the canonical chromosome-boundary input
`Chr3:-40960-155648`; the dataset writer correctly represents its 40,960-bp
out-of-bounds flank with `N` bases. A later recovery attempt was also rejected
because the resume guard compared the recorded `/mnt/home/...` checkpoint
path with the physical `/mnt/ffs24/home/...` path returned by `Path.resolve()`.
Earlier launcher failures were caused by Transformers importing unused
TensorFlow before `tfrecord`, producing duplicate protobuf descriptors.

The runner now reproduces canonical boundary padding, validates resumable rows
against the TFRecord target and finite/nonzero predictions, compares normalized
provenance option paths, and records exception details and progressively
available input hashes on failure. The launcher disables the unused TensorFlow
backend and uses a hash-pinned protobuf 3.20.3 overlay for `tfrecord` 1.14.6.
The plotting scripts for panels A--C now recognize the canonical TSV by its
extension while preserving their existing CSV interface.

The H200 boundary smoke through indices 34 and 35 passed, including strict
checkpoint reload and canonical left padding. The full recovery command
`FIG1_REGEN_ROOT=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826 bash revalidation/run_fig1_human_zero_shot.sh --resume`
then exited zero. Provenance reports `final_exit_status: 0`, all nine input
hashes, strict reload with no missing/unexpected keys, 46 examples, 5,313
human tracks, 176 plant targets, and 935,088 finite Pearson and Spearman pairs.
All generated checksum entries verify.

Canonical held-out-test results are: all-pairs Pearson mean `0.0388135853`
and median `0.0208457511`; all-pairs Spearman mean `0.0733588669` and median
`0.0725220536`; per-plant best Pearson mean `0.1853353640` and median
`0.1790948884`; and per-plant best Spearman mean `0.2946523168` and median
`0.2819839196`. Best-Pearson means (medians) by plant assay are ChIP
`0.1454679066` (`0.1497500843`), ATAC `0.2570982634` (`0.2322577497`), and
CAGE `0.1029111291` (`0.1023498562`). Canonical Figure 2C best matches are
ATAC `ENCFF498IQF`, R=`0.2583828612`; CAGE `ENCFF394UYP`, R=`0.1023498562`;
and ChIP `ENCFF146IXR`, R=`0.3691105706`.

Panels A--C were regenerated under `figure1_panels`; panel A contains all
935,088 pairs, panel C contains all 176 targets, and panel B's category table
is derived directly from the canonical pair table and current metadata.
Independent SciPy checks on five dispersed pairs agreed with stored Pearson
values within `1.4e-8` and Spearman values within floating-point precision;
direct array/matrix aggregation reproduced every summary value exactly.

Figure 1 is now computationally canonical for the human head on the corrected
46-window held-out split, but the manuscript/figure is not fully reconciled.
The historical `0.026` all-pairs median and `0.201` best-match median differ
from the regenerated `0.020846` and `0.179095`. Panel D still uses an
unproven legacy `.fixed.bw`, an unevaluated display locus, and literal
`0.46/0.2/0` labels. On the canonical test split its fixed `ENCFF033QAN`
channel correlates `0.07545`, `0.15523`, and `0.04984` with the three displayed
plant targets. Mouse-head evidence remains absent. Do not publish the existing
panel D or describe multi-mammal replication without a separately specified
regeneration and selection rule.

Commands and detailed validation are recorded in
`revalidation/FIG1_REVALIDATION_20260826.md`. Targeted tests passed 12/12;
the complete publication-readiness suite passed 111/111 with three documented
dependency/CUDA warnings. Smallest next action: choose a provenance-bound
representative panel-D locus/tracks from the canonical test windows and update
manuscript/table/caption values from these outputs; a mouse-head run is a
separate experiment if the claim is to remain human-and-mouse.

## Figure 1 chromosome-boundary failure diagnosed and repaired, 2026-08-26

Work continued on branch `publication-audit-hpc` at commit
`14fda5419a33b608ee5b47c35f8cd53e0be32700`. The interrupted canonical root
is `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826`.

The failure at zero-based test interval 34 was caused by the regeneration
validator, not by an invalid corrected test interval. Interval 34 is
`Chr3:0-114688`; the 196,608-bp input is `Chr3:-40960-155648`. The canonical
Basenji writer's `fetch_dna` function intentionally emits 40,960 leading `N`
bases before fetching `Chr3:0-155648`. The regeneration script instead
rejected every negative input start. Interval 42 (`Chr1:0-114688`) has the
same required left padding. The other 44 test examples need no boundary
padding, and no test example needs right padding. The 114,688-bp target span,
40,960-bp flank on each side, 196,608-bp input, 128-bp pooling, and 896-bin
output geometry are mutually consistent.

An independent read-only pass decoded all 46 corrected canonical TFRecord
examples and reconstructed their sequence from the ordered test BED and
hashed TAIR10 FASTA using the original writer semantics. Every reconstructed
196,608-byte sequence matched its TFRecord exactly; the only padded examples
were indices 34 and 42. TAIR10 chromosome lengths observed in the FASTA were
Chr1 30,427,671; Chr2 19,698,289; Chr3 23,459,830; Chr4 18,585,056; and Chr5
26,975,502 bp.

`regenerate_fig1_human_zero_shot.py` now reproduces the canonical writer's
explicit `N` padding rather than rejecting boundary windows. The runner also
supports `--resume`, validates prior failed-run provenance and current input
hash identity, verifies every TFRecord/FASTA sequence, and reuses a row only
when its stored target exactly matches the canonical TFRecord and its
prediction is finite and nonzero. Normal launches retain new-root collision
protection. A controlled `--stop-after-index` option permits validation of a
small resumed segment without completing the analysis.

The interrupted arrays were inspected read-only. They have the exact expected
shapes; indices 0-33 have canonical target equality and finite nonzero
predictions, while indices 34-45 are entirely unwritten zeros in both arrays.
Therefore 0-33 are safe to reuse under the new resume checks.

Commands executed successfully:

- all-46 TFRecord/TAIR10 byte comparison in the existing `enformer` Conda
  environment: 46 records, zero mismatches;
- interrupted-array recovery check: exactly 0-33 complete and 34-45 empty;
- `bash -n revalidation/run_fig1_human_zero_shot.sh`;
- Python compilation of the canonical runner;
- focused tests: `10 passed in 1.07s`.

The requested real inference test through intervals 34 and 35 was attempted
with the host launcher but could not start in the current execution context:
there is no visible NVIDIA driver, and this context's unprivileged Singularity
cannot mount or extract the SIF. The launcher failed during container setup,
before opening or modifying the interrupted output root. Thus the extraction
and resume logic are CPU-validated, but actual H200 predictions for 34 and 35
remain to be run in the same GPU-capable host context used for intervals 0-33.

Smallest next action on that host:

`FIG1_REGEN_ROOT=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826 bash revalidation/run_fig1_human_zero_shot.sh --resume --stop-after-index 35`

After that succeeds, complete the same root with:

`FIG1_REGEN_ROOT=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826 bash revalidation/run_fig1_human_zero_shot.sh --resume`

## Figure 1 host launcher repaired and GPU smoke-tested, 2026-08-26

Work continued on branch `publication-audit-hpc` at commit
`526b4efc30d4a30346d9a705ee78d3e488bf871f`. The full Figure 1 regeneration
was not launched and its canonical output root remains absent.

The second launcher failure was not another protobuf-version incompatibility.
Importing `enformer_pytorch` reaches Hugging Face Transformers, whose optional
backend detection imported the SIF's unused TensorFlow 2.11.0. TensorFlow first
registered `tensorflow.BytesList` and related messages from
`tensorflow/core/example/feature.proto`; `tfrecord` 1.14.6 then tried to
register its vendored, protoc-5.26.1-generated copies under the same fully
qualified names from `example.proto`. Reversing import order only reversed
which package raised the conflict. The external protobuf 3.20.3 overlay is
still required because the SIF's protobuf 3.19.6 lacks the generated code's
`google.protobuf.internal.builder`.

The minimal runtime fix is `USE_TF=0` in both launcher processes. This disables
only Transformers' unused TensorFlow backend; the canonical PyTorch Enformer,
checkpoint, BF16 inference, dataset, FASTA validation, metrics, and output
schema are unchanged. The launcher preflight now imports Enformer and
`tfrecord` together and asserts that TensorFlow was not loaded. The canonical
runner has a separate `--smoke-test` mode that performs the same metadata and
hash checks, strict checkpoint reload, real first-record TFRecord/FASTA byte
comparison, target validation, and one real human-head prediction, then exits
before the full 46-record analysis. Runtime selection and package versions are
recorded in provenance.

Commands actually executed successfully:

- `bash -n revalidation/run_fig1_human_zero_shot.sh`;
- `/mnt/home/john7932/anaconda3/envs/enformer/bin/python -m py_compile revalidation/regenerate_fig1_human_zero_shot.py`;
- focused CPU-safe tests: `9 passed in 1.93s`;
- actual H200/Singularity smoke:
  `FIG1_REGEN_ROOT=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_launcher_smoke_20260826 bash revalidation/run_fig1_human_zero_shot.sh --smoke-test`.

The smoke exited zero on NVIDIA H200 with PyTorch 2.7.0+cu126/CUDA 12.6 and
BF16; strict checkpoint loading reported zero missing and unexpected keys;
the first real input matched the hashed FASTA and ordered test BED; and the
finite prediction and target shapes were 896 x 5,313 and 896 x 176. Preserved
provenance, the compressed smoke tensors, and their checksum manifest are at
`/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_launcher_smoke_20260826`.

Smallest next action: run the unchanged full host command documented at
handoff. That full run remains required before Figure 1 numerical results are
canonical.

## Canonical manuscript-results inventory, 2026-08-26

A read-only inventory of the current manuscript and publication artifacts was
completed on branch `publication-audit-hpc` at commit
`14fda5419a33b608ee5b47c35f8cd53e0be32700`. No model, evaluator, plot, or
figure was rerun and no scientific artifact was modified.

- **Figure 1 has no publication-valid canonical numerical source.** Its
  historical TAIR10 human-head predictions/evaluations lack a pinned model
  and reconciled evaluator provenance, and mouse-head evidence is absent.
  Manuscript values 0.026, 0.201, 0.46, all Table 1 values, Figure 1D labels,
  the four repeatedly selected human tracks, and claims based on human and
  mouse together remain ambiguous and must not be used as canonical results.
- **Figure 2A** is sourced from the strict post-cleanup 176-track checkpoint
  SHA-256 `243084606...` and its corrected 46-window held-out evaluation.
  Canonical Pearson values are mean `0.7073465899`, median `0.7245913744`,
  range `0.4753482938`--`0.8737261891`, and 10th/90th percentiles
  `0.6113147438`/`0.7770349681`. Assay means (medians) are ATAC
  `0.7137026209` (`0.7272534370`), ChIP `0.7083146936` (`0.7169156671`),
  and CAGE `0.5365768274` (`0.5339491367`). Manuscript median 0.69, range
  0.42--0.79, assay means 0.70/0.67/0.57, and Table 2 values are stale.
- **Figure 2B** is sourced from the 42-cell corrected-grid completion manifest
  SHA-256 `ae7c7249...`, which enumerates every accepted checkpoint. For
  2/4/8/16/32/64/128 tracks, canonical fine-tuned mean replicate-median
  Pearson +/- SE values are 0.6074+/-0.0112, 0.7116+/-0.0491,
  0.6748+/-0.0106, 0.6622+/-0.0370, 0.6993+/-0.0143,
  0.6936+/-0.0133, and 0.6967+/-0.0104. Linear-probe values are
  0.3800+/-0.0320, 0.4296+/-0.0323, 0.4767+/-0.0141,
  0.4515+/-0.0165, 0.4418+/-0.0084, 0.4381+/-0.0044, and
  0.4351+/-0.0037. Manuscript Table 3, the 0.70+/-0.04 two-track claim,
  the linear-probe R=0.31 claim, and the statement that peak accuracy occurs
  with one ATAC/one ChIP track are stale; the observed maximum is the
  four-track fine-tuned point, with only three subset replicates.
- **Figure 2C's fine-tuned traces** are sourced from the canonical held-out
  evaluation NPZ and provenance-bound extraction: ATAC `0.7863976722`, CAGE
  `0.4624606367`, and ChIP `0.6661485554`. The recalculated displayed
  zero-shot correlations are ATAC `0.1098684462`, CAGE `0.0682747675`, and
  ChIP `0.1579791619`, but their prediction inputs are legacy human-head
  BigWigs affected by Figure 1's unresolved model/provenance lineage. They are
  numerically reproducible from those files but are not yet publication-valid
  canonical replacements. Manuscript/panel values 0.18 -> 0.78 and ChIP 0.79
  are stale; historical Figure 2C prediction BigWigs and manually entered
  labels must not be used.
- **Figure 3** is sourced from the isolated canonical regeneration using the
  same checkpoint SHA-256 `243084606...`. Best whole-genome Pearson values
  are H3K4me3 `0.5694104037` (prediction index 48) and H3K27me3
  `0.4305610114` (index 149); mean best-target Pearson is `0.4999857076`.
  Matched-mark group medians are `0.5165012106` and `0.3427981238`.
  Figure 3B selected-track values and the complete 12-threshold retrieval
  series are recorded under `figure3_canonical_20260826`; at 0.1%, H3K4me3
  recovery is `0.0846800259` with `84.08525337`-fold enrichment, whereas
  H3K27me3 recovery and enrichment are both zero. Manuscript 0.67/0.55,
  Figure 3B literal 0.59/0.63/0.66/0.67/0.31/0.33/0.55 labels, >160-fold
  H3K4me3 enrichment, and later unproven whole-genome/TSS Pearson/Spearman
  summaries are stale. All outputs under the historical A. lyrata
  `zero_shot` root must not be used for canonical values.

The unresolved canonical ambiguity is Figure 1 and, transitively, the
zero-shot comparator traces in Figure 2C. Figure 3's regenerated numbers are
canonical, but its existing Wilcoxon tests retain the documented
related-track/pseudoreplication limitation and should not be presented as
independent biological replication. The smallest next action is manuscript
text/table/caption reconciliation using this inventory; figure regeneration
was intentionally deferred.

## Figure 3 A. lyrata canonical regeneration completed, 2026-08-26

Work resumed on branch `publication-audit-hpc` at commit
`14fda5419a33b608ee5b47c35f8cd53e0be32700`. The interrupted candidate root
`/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_canonical_20260826`
did not exist at inspection time, so it was created once with collision
protection. All historical Figure 3 artifacts remained read-only. No cluster
job, commit, push, source-data modification, or checkpoint modification was
performed.

The canonical predictions used the post-leakage-cleanup 176-track checkpoint
`full_176_subset_protocol_bf16_lr1e-4_20260727/full_176_finetuned.pth`.
Its recomputed SHA-256 is
`243084606d092a8b53426bc5a8a9457f85b420392f2f2dc33f7509a3e4468c1a`.
Training diagnostics directly identify
`tair10_targets_no_overlap/tfrecords/train-0.tfr`; held-out provenance binds
the same no-overlap dataset family, 46 test examples, and target-manifest
SHA-256 `c7c8e41c...`. Prediction strictly loaded the single 176-track head
with zero missing or unexpected keys from pinned base-model revision
`affe5713ae9017460706a44108289b13c5fee16c` on an NVIDIA H200 with BF16
support.

Pre-execution review found and repaired two launcher defects. The initial
launcher selected an eight-scaffold FASTA even though both historical
predictions and observed targets have identical 14-scaffold geometry, and its
retrieval grid substituted 0.05% for the historical 0.25% threshold. It now
uses `Alyrata_384_v1_scaffolds1_15.fa` and the exact historical grid
0.1, 0.25, 0.5, 1, 2, 2.5, 5, 7.5, 10, 15, 20, and 30%. A resumable batch
retrieval helper was added after the single-threshold wrapper proved to
rasterize the same 1,546,064 bins separately for every threshold. The helper
uses the same metric functions, refuses partial or wrong-quantile outputs,
preserved the already complete H3K4me3 0.1% result, and loaded/rank-scaled
each focal pair once for its missing thresholds.

Completed canonical outputs and validation:

- 176/176 prediction BigWigs are readable, finite, coordinate-monotonic,
  isolated under the new root, ordered exactly like the 176-row A. thaliana
  manifest, and share the exact expected 14-scaffold geometry. All 176 hashes
  verify; none equals its same-named historical prediction BigWig.
- The corrected evaluator produced the complete unique 176 x 2 grid (352
  rows). All Pearson, MSE, MAE, explained-variance, R2, and calibration values
  are finite. Each target ranking is a complete permutation of indices 0--175.
- H3K4me3 and H3K27me3 each have exactly 12 finite retrieval summaries, plus
  their precision-recall curves, ROC curves, and five BED output classes.
- The regenerated best correlation is `0.4305610114` for A. lyrata H3K27me3
  (A. thaliana prediction index 149, replacing historical top index 81) and
  `0.5694104037` for A. lyrata H3K4me3 (index 48 remains top). Mean best-target
  Pearson is `0.4999857076`, versus historical `0.6074782310`.
- Direct historical comparison found 341/352 absolute Pearson changes over
  0.01, median delta `+0.0691763779`, maximum absolute delta `0.4263628780`,
  and one changed top track. Rank Spearman correlations are 0.9494 for
  H3K27me3 and 0.9624 for H3K4me3, although 169/176 and 170/176 integer ranks
  changed, respectively.
- Figure 3A's qualitative matched-mark enrichment remains but weakens. The
  H3K27me3 focal-group median changes from `0.5050321250` to `0.3427981238`;
  H3K4me3 changes from `0.6288892658` to `0.5165012106`. One-sided Wilcoxon
  p-values remain small (`5.20e-15` and `2.08e-10`), but the existing
  track-dependence/pseudoreplication caveat still applies.
- Figure 3B's literal correlation labels are stale for regenerated whole-genome
  values. For displayed tracks H3K36me3/H3K9ac/H3K27ac/H3K4me3/H2A.Z/
  H3K27me3, the applicable matched-target regenerated correlations are
  0.4274/0.5360/0.5409/0.5694, H2A.Z 0.3168 (H3K4me3) and 0.2406
  (H3K27me3), and 0.3947, rather than the hard-coded 0.59/0.63/0.66/0.67,
  0.31/0.33, and 0.55. The plot labels must not be retained as regenerated
  whole-genome values.
- Figure 3C H3K4me3 retrieval generally weakens: at 0.1%, recovery changes
  0.1648 to 0.08468 and fold enrichment 164.74 to 84.09; most thresholds are
  lower, though recovery is slightly higher at 15% and 20%. H3K27me3 improves
  modestly from 0.25% through 10%, is nearly unchanged at 15%, and weakens at
  20--30%; AUROC is lower at every threshold for both marks. The broad
  above-random retrieval conclusion remains, but magnitudes and curves change.

The reconciled decomposition evaluated immutable historical predictions with
the corrected evaluator. Evaluator semantics account for the larger shift
(median pair delta `+0.1027180597`, 346/352 over 0.01). Holding the corrected
evaluator fixed, changing from historical predictions to the canonical
post-leakage-cleanup checkpoint gives median delta `-0.0245425461` (285/352
over 0.01). Corrected-evaluator mean best-target Pearson is `0.5282540699`
for historical predictions and `0.4999857076` for regenerated predictions.
Thus historical-to-new changes cannot be interpreted as a pure checkpoint
effect.

Commands actually executed successfully (site pytest packages were exposed by
preserving the existing `PYTHONPATH`):

- `nvidia-smi` and `singularity exec --nv enformer-pytorch.sif ...`: H200,
  PyTorch 2.7.0+cu126, CUDA available, compute capability 9.0, BF16 supported;
- `PYTHONPATH=.:${PYTHONPATH:-} .../python -m pytest -q tests/publication_readiness/test_zero_shot_evaluator.py tests/publication_readiness/test_fig3_regeneration_contract.py`:
  final focused result `8 passed`;
- `PYTHONPATH=.:${PYTHONPATH:-} .../python -m pytest -q tests/publication_readiness`:
  final result `103 passed, 3 warnings`;
- `bash revalidation/run_fig3_canonical_regeneration.sh prepare`, then
  `predict`, `evaluate`, resumed `retrieve`, and `compare`, with
  `FIG3_REGEN_ROOT` set to the canonical regeneration root;
- the corrected evaluator was additionally run on an isolated absolute-path
  copy of the historical prediction manifest to decompose evaluator and model
  effects.

Preserved provenance includes `run_identity.tsv`, input/container/code hashes,
the prepare-time and post-amendment dirty-worktree diffs, hashes for all new
and historical prediction BigWigs, evaluation/retrieval output manifests,
exact command logs, the raw pair/rank/retrieval difference tables, and
`evaluator_vs_prediction_decomposition.tsv` under the canonical root.

Unresolved issues: the checkpoint used for historical predictions remains
unproven, the historical evaluator semantics differ, Figure 3A inferential
tests do not account for related tracks, and Figure 3B labels are literal and
not tied to a declared metric scope. The smallest next action is manuscript
review: decide whether Figure 3 should be regenerated from these canonical
rankings/retrieval tables and replace Figure 3B labels with programmatically
computed, explicitly scoped correlations. No additional HPC computation is
required for that decision.

## Interrupted-session recovery: full-model controls and A. lyrata audit, 2026-08-26

Work resumed on branch `publication-audit-hpc` at commit
`14fda5419a33b608ee5b47c35f8cd53e0be32700`. No training, evaluation,
plotting, containerized scientific computation, or cluster job was launched.
Canonical publication artifacts outside the repository were inspected
read-only.

The apparent three-seed, full-176-track pretrained-versus-random control is
real rather than an incomplete aggregation artifact. For each of the six
seed/initialization combinations, the checkpoint SHA-256 was recomputed from
the approximately 1-GB checkpoint and matched both training and evaluation
provenance. Every evaluation records a strict checkpoint load with no missing
or unexpected keys, the same corrected held-out dataset hashes, 46 test
examples, 896 bins, 176 tracks, one internal Softplus, and no evaluator-side
activation. All 1,056 Pearson and 1,056 Spearman track metrics are finite and
defined. The six-row aggregate table exactly reproduces the six evaluation
summaries. Mean replicate median Pearson is `0.7104738255` for pretrained
initialization and `0.5379536847` for random initialization; the mean paired
advantage is `0.1725201408` across seeds 42, 43, and 44. This supersedes the
stale control README, `STATUS.json`, results narrative, and integrity report,
which still state that only one random replicate completed. Those documents
and their checksum manifest must be regenerated before the control is cited.

The persisted A. lyrata Figure 3 artifact set is substantially more complete
than the original repository-only audit could establish. The canonical
`zero_shot/predictions` directory contains 176/176 readable BigWigs with
identical 14-scaffold geometry. The evaluation table contains the complete
176-prediction by two-target grid (352 rows), all reported numeric metrics are
finite, both per-target rankings contain 176 unique prediction indices, and
the summary reports two targets and mean best-target Pearson
`0.6074782310`. H3K4me3 and H3K27me3 each have 12 structurally complete
retrieval-threshold summaries. Canonical prediction BigWigs tested by hash
are distinct from the corresponding `track0_finetuned` and
`track1_finetuned` outputs, so the three output families were not silently
aliased.

Figure 3 is nevertheless not yet provenance-complete. The canonical
prediction directory has no prediction manifest or launch log recording the
checkpoint path/hash, selected head, input FASTA hash, target-manifest hash,
command, code commit, or environment. Directory separation and distinct
BigWig hashes support, but do not prove, the intended A. thaliana-only model
lineage. The external evaluator that generated the artifacts parses, but its
SHA-256 (`8559bc2e...`) differs from the repository evaluator
(`ea93aafb...`) and the implementations differ materially in region and
missing-value handling. The current committed `zero_shot/eval_zero_shot.py`
still fails to parse at line 644. Therefore the persisted Figure 3 values are
structurally validated but cannot yet be regenerated from the committed
canonical code or bound cryptographically to the intended checkpoint.

Commands actually executed:

- initial combined `pytest` with the site-default Python: failed during
  collection because NumPy/Torch and repository imports were unavailable;
- recorded Enformer Conda Python `-m pytest`: failed because that environment
  did not expose `pytest` on its own import path;
- Enformer Conda Python with the site pytest package and `PYTHONPATH=.`:
  `109 passed`, with two dependency deprecation warnings and one expected
  CUDA-unavailable autocast warning;
- read-only six-run JSON/TSV/hash audit: passed for all six checkpoints,
  evaluations, metric tables, and aggregate rows;
- repository `zero_shot/eval_zero_shot.py` compilation: failed at the known
  line-644 syntax defect; repository prediction and retrieval scripts parsed;
- AST parsing of the external prediction and evaluation copies: passed;
- read-only pyBigWig/table/retrieval inspection of A. lyrata artifacts:
  passed with 176 BigWigs, 352 pair rows, two complete rankings, and 12
  thresholds for each focal mark.

Preserved artifact roots:

- `publication_controls_20260727/runs`
- `publication_controls_20260727/tables/full176_pretraining_vs_random_replicates.tsv`
- `/mnt/gs21/scratch/john7932/enformer/alyrata/zero_shot/predictions`
- `/mnt/gs21/scratch/john7932/enformer/alyrata/zero_shot/eval_zero_shot`

The smallest next action for the control experiment is to regenerate its
status, results, integrity, and checksum documents from the six accepted
runs. The smallest scientifically decisive action for Figure 3 is a
collision-protected provenance-only regeneration or a new prediction run
from the canonical 176-track checkpoint, recording immutable checkpoint,
code, manifest, FASTA, and container identities before comparing the new
BigWigs/metrics with the preserved artifacts. No existing Figure 3 output
should be overwritten.

## Canonical full-model Figure 2A and 2C regeneration, 2026-07-27

The completed 176-track BF16 fine-tuning run under
`full_176_subset_protocol_bf16_lr1e-4_20260727` is now the canonical full-data
source for Figure 2A and Figure 2C. Its held-out evaluation uses checkpoint
SHA-256
`243084606d092a8b53426bc5a8a9457f85b420392f2f2dc33f7509a3e4468c1a`,
selected at epoch 32 by the lowest finite validation Poisson NLL
(`2.0375354756479678`). The run completed cleanly at epoch 40 with BF16
autocast, no recovered overflows, and a strictly loadable all-finite FP32
checkpoint.

Figure 2A now reads the evaluator's tab-separated per-track table directly.
All 176 finite tracks were retained and the plotted median Pearson correlation
is `0.725`.

Figure 2C no longer uses the old full-model prediction BigWigs or manually
entered correlation labels. The displayed Chr4 interval lies within corrected
held-out test example 5 (zero-based), so a fail-closed extraction script
selects the three named tracks directly from the canonical evaluation NPZ.
It records hashes for the NPZ, corrected `sequences.bed`, target manifest, and
extracted table. Display-region Pearson correlations are calculated from the
plotted 25-bp representations and written to a TSV. The new fine-tuned values
are ATAC `0.7863976722`, CAGE `0.4624606367`, and ChIP `0.6661485554`.
The corresponding recalculated zero-shot values are ATAC `0.1098684462`, CAGE
`0.0682747675`, and ChIP `0.1579791619`.

Canonical regenerated outputs:

- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/full_176_subset_protocol_bf16_lr1e-4_20260727/figure2_canonical_20260727/fig2a`
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/full_176_subset_protocol_bf16_lr1e-4_20260727/figure2_canonical_20260727/fig2c`
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/full_176_subset_protocol_bf16_lr1e-4_20260727/figure2_canonical_20260727/fig2c_extraction_provenance.json`
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/full_176_subset_protocol_bf16_lr1e-4_20260727/figure2_canonical_20260727/fig2c_finetuned_heldout_tracks.tsv`

Commands actually executed:

- `python -m py_compile revalidation/extract_fig2c_heldout_tracks.py`: passed;
- `revalidation/extract_fig2c_heldout_tracks.py` against the canonical
  evaluation NPZ: passed, producing 3 × 896 track-bin rows;
- publication plotting-container Figure 2A command: passed, 176/176 rows;
- publication plotting-container Figure 2C command: passed;
- visual inspection of both PNGs: passed;
- artifact row-count, SHA-256, and provenance inspection: passed;
- `git diff --check`: passed.

No checkpoint, evaluation bundle, prior plot, BigWig, source dataset, or
existing canonical output was overwritten. No training, evaluation, genome-
wide prediction, or cluster job was launched. The smallest next action is to
review manuscript Figure 2A/2C captions against the regenerated values and,
if desired, assemble Figure 2 using the existing completed Figure 2B panel.

## Figure 2B font-path repair and regeneration, 2026-07-26

The publication plotting container initially failed while sourcing
`plots/fig1_theme.R` because that file registered `./arial.ttf` and
`./ArialBold.ttf`. Those paths were interpreted relative to the caller's
working directory, although both font files are stored beside the theme under
`plots/`.

Font registration now resolves both files relative to the sourced
`fig1_theme.R` path. This is a plotting-only path correction and does not
change data selection, statistics, aggregation, or plotted numerical values.
The exact `phytoformer-plots.sif` Figure 2B command then succeeded, retained
all 14 aggregate rows, and produced the PDF, PNG, and plotted TSV under:

`/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_grid_lr1e-4_final_20260724/final_plotting_tables/figure2b`

The only runtime message was a non-failing ggplot2 deprecation warning for
numeric `legend.position`. `git diff --check` passed. No training or
evaluation was launched.

## Corrected subset-grid reevaluation completion, 2026-07-26

Work resumed on branch `publication-audit-hpc` at commit
`631a3f52878c3088de73e990218480cffa2edf3e` after an interrupted
`--force-reevaluate --amp-mode bf16` run. Read-only artifact inspection
established that the interrupted run had successfully regenerated all 21
fine-tuned evaluations (tasks 0--20) before failing at task 21, the
two-track, replicate-1 linear probe.

The failure occurred before the task runner created an evaluation stage.
The forced-reevaluation launcher recovered the accepted linear-probe
provenance value `amp_mode=not_applicable` and incorrectly passed it as
`run_subset_task.sh --amp-mode not_applicable`. That task-runner CLI accepts
only `fp16`, `bf16`, or `off`; it derives `not_applicable` internally for
linear-probe provenance. The exact error was:

```text
Invalid AMP mode: not_applicable; expected fp16, bf16, or off
```

This was runner argument propagation, not checkpoint loading, model
construction, frozen-trunk handling, state-dict keys, activation behavior,
BF16 autocast, output paths, or evaluator overwrite behavior. The smallest
repair converts the provenance-only value back to the launcher's valid
fine-tuning AMP argument at the task-runner boundary for tasks 21--41.
A regression test now makes the harness enforce the real task-runner AMP CLI
and covers a forced linear-probe evaluation plan.

The exact evaluation-only GPU command was then executed successfully:

```bash
singularity exec --nv \
  /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif \
  ./run_subset_grid_lr1e-4_final.sh \
  --force-reevaluate \
  --amp-mode bf16
```

It reported `eligible=42`, `skipped=0`, `failed=0`. The finalizer accepted all
42 cells: 21 fine-tuned and 21 linear-probe. Every cell uses the corrected
46-window held-out test set, a hash-verified accepted checkpoint, finite
outputs, explicit CUDA BF16 autocast with FP32 metric tensors, and exactly one
internal Softplus with no evaluator-side activation. Paired model types use
identical ordered selected targets. All Pearson correlations are finite:
1,524 finite track-level values across the grid and zero undefined values.

Regenerated result/provenance paths:

- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_grid_lr1e-4_final_20260724/final_plotting_tables/completion_manifest.json`
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_grid_lr1e-4_final_20260724/final_plotting_tables/subset_cell_metrics.tsv`
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_grid_lr1e-4_final_20260724/final_plotting_tables/subset_aggregate_metrics.tsv`

Validation actually executed:

- shell syntax checks for the task runner, sequential launcher, and top-level
  runner: passed;
- canonical Enformer Python focused tests for forced reevaluation, evaluator,
  and finalization: 43 passed with three non-failing environment/deprecation
  warnings;
- production task-21 forced-reevaluation plan: passed and resolved the
  accepted checkpoint SHA-256 and evaluation command without mutation;
- production 42-cell evaluation-only GPU run: passed, 42/42 complete;
- finalizer completeness and scientific contracts: passed, 42/42 valid;
- `git diff --check`: passed.

No model was retrained. Existing evaluation stages and plotting outputs were
archived transactionally before regeneration; the earlier valid task-21
bundle remains preserved under its cell's `interrupted_evaluations`
directory. No partial current evaluation output remains. A Figure 2B plotting
attempt was interrupted before producing files; the aggregate input remains
valid and the exact plotting command is recorded in the task handoff.

## Deterministic CuBLAS probe environment, 2026-07-26

The first replacement linear-probe attempt reached its forward pass and
failed because `--deterministic` enabled PyTorch deterministic algorithms
without the CuBLAS workspace configuration required for deterministic CUDA
matrix multiplication. Depending on the caller to export that variable was
not reproducible.

Linear-probe training commands now start with
`env CUBLAS_WORKSPACE_CONFIG=:4096:8` in the Conda runtime. The container path
uses the corresponding `SINGULARITYENV_CUBLAS_WORKSPACE_CONFIG` injection so
the value is present inside the clean environment before Python starts.
Runtime preflight and the stage runtime check assert that the in-process value
is one of PyTorch's supported deterministic values (`:4096:8` or `:16:8`).
The fixed publication value, resolved command, and training provenance all
record `:4096:8`. `--deterministic` remains enabled. Fine-tuning commands and
their non-deterministic behavior are unchanged.

The current task-21 failure directory has no accepted-attempt manifest or
evaluation and remains the sole current probe archive target. The existing
forced-probe preflight/transaction logic will move it to a new unique archive
only after fine-tuned eligibility, data/model, CUDA, and CuBLAS environment
checks pass. Historical archives remain untouched.

Validation actually executed:

- shell syntax checks for all three subset workflow scripts: passed;
- canonical Enformer Python compilation of the trainer, finalizer, and focused
  test module: passed;
- focused publication-readiness tests: 38 passed, with two non-failing
  dependency deprecation warnings;
- `git diff --check`: passed;
- production-root forced-probe plan: passed without filesystem mutation; all
  21 probe-training commands begin with
  `env CUBLAS_WORKSPACE_CONFIG=:4096:8`, retain `--deterministic`, and the
  current failed task-21 directory remains the sole archive target.

No GPU training or evaluation was launched.

## Forced-probe preflight failure and transactional repair, 2026-07-26

A real `--force-rerun-linear-probes` invocation failed before its trainer
command because `revalidation/run_subset_task.sh` executed
`python -c '... assert torch.cuda.is_available() ...'` without an available
CUDA device. The top-level wrapper had already moved the current task-21 cell
and, after the launcher returned nonzero, incorrectly invoked the 42-cell
finalizer. That finalizer used the top-level default FP16 identity against the
existing BF16 fine-tuned cells, classified all 21 as invalid, and printed the
misleading zero-completion report. The JSON was not produced by the CUDA
assertion.

Read-only inspection confirmed that the named archive
`rerun_archive/tair10_targets_1_rep1_linear_probe.20260726T125502Z.4038879`
contains a preserved earlier failed task-21 attempt, including its logs,
failure marker, and provenance. The reported invocation then created a new
task-21 preflight-failure directory containing selected targets, worktree
records, resolved command, dataset validation, an empty/failed CUDA check, and
a failure marker. No trainer stdout/stderr or evaluation stage exists for that
new attempt. It also rewrote `final_plotting_tables/completion_manifest.json`
and `.tsv`; the finalizer's incomplete-grid path removes stale aggregate
tables if present. No model training or evaluation command started.

The forced-probe workflow now resolves and validates every archive target
before mutation, detects the common AMP identity recorded by the fine-tuned
cells, performs a read-only fine-tuned eligibility check, snapshots critical
fine-tuned identity files, and runs data/model/CUDA runtime preflight before
moving any probe cell. Archive moves share one batch identifier and have
rollback protection. A launcher failure returns immediately without running
the finalizer. After successful probe work, the fine-tuned snapshot and
eligibility are rechecked, and finalization uses the recorded fine-tuned AMP
mode rather than the unrelated probe invocation default.

The already preserved archives are never restored, overwritten, or treated as
current acceptance. On the next GPU-capable run, the present failed task-21
cell will be archived under a new batch name; the named historical archive
and the earlier accepted-result archive remain distinct and intact.

Validation actually executed:

- shell syntax checks for the three workflow scripts: passed;
- Python compilation for the finalizer and focused test module: passed;
- focused publication-readiness tests: 36 passed, with two non-failing
  dependency deprecation warnings;
- `git diff --check`: passed;
- production-root
  `./run_subset_grid_lr1e-4_final.sh --force-rerun-linear-probes --plan`:
  passed without filesystem mutation, showing 21 training tasks, 21 future
  evaluation placeholders, and the current failed task-21 cell as the sole
  present archive target.

No GPU training or evaluation was launched during this repair.

## Forced linear-probe rerun identity audit, 2026-07-26

The production-root `--force-rerun-linear-probes --plan` originally showed
existing checkpoint paths and hashes for tasks whose old cells were still
present. Execution would have archived those complete cell directories before
launch, but the mixed plan representation was ambiguous.

Forced-probe plan evaluation now explicitly ignores all existing acceptance
artifacts and consistently prints future placeholders:
`attempts/ACCEPTED_ATTEMPT` and `DRY_RUN_CHECKPOINT_SHA256`. This mode is
valid only for dry-run evaluation and is passed only by the forced-probe plan.
Normal planning and execution retain their existing accepted-checkpoint
resolution.

The execution ordering was reviewed and regression-tested. Each complete old
linear-probe cell—including its `accepted_attempt.tsv`, attempts, checkpoint
hash, and accepted plotting outputs—is moved intact under `rerun_archive/`
before the sequential launcher starts. Probe training runs under `set -e`; a
nonzero training or metadata-validation result terminates before a new
acceptance manifest or evaluation. A zero result is returned only after the
task runner has checked the validation-selection metadata and recomputed and
recorded the new checkpoint SHA-256. The sequential launcher then writes the
new accepted-attempt identity, and evaluation rereads that manifest and
verifies its newly generated hash sidecar. No archived path is available
through this resolution chain.

Linear-probe plan summaries and provenance no longer report the unrelated
fine-tuning `learning_rate=0.0001` or
`gradient_clip_max_norm=0.2`. They instead record probe learning rate
`0.0003`, weight decay `0.0001`, maximum steps `5000`, validation interval
`200`, and probe gradient clipping `1.0`.

Validation actually executed:

- shell syntax checks for all three subset workflow scripts: passed;
- canonical Enformer Python compilation of `finetune/eval_enformer.py`:
  passed;
- focused publication-readiness tests: 34 passed, with two non-failing
  dependency deprecation warnings;
- `git diff --check`: passed;
- real production-root
  `./run_subset_grid_lr1e-4_final.sh --force-rerun-linear-probes --plan`:
  passed without GPU work; all 21 training and 21 evaluation tasks were
  printed, every evaluation used `ACCEPTED_ATTEMPT` and
  `DRY_RUN_CHECKPOINT_SHA256`, and the six currently existing probe cells
  were reported as future archive targets.

No production files were moved or created, and no GPU training or evaluation
was launched.

## Validation-selected linear probes, 2026-07-26

Implementation began on branch `publication-audit-hpc` at commit
`ef42e75cadcfb24439454c76f36b26161a742019`.

Subset linear probes still freeze the Enformer trunk, train only the new head,
use fixed seed 42, retain learning rate `3e-4`, and have a standardized
maximum budget of 5,000 optimizer steps. Training now evaluates the
unaugmented validation split every 200 optimizer steps (and at the final
step), atomically saves the checkpoint with the lowest finite validation
Poisson NLL, and strictly restores that checkpoint before probe completion.
Test data and test metrics are not involved in checkpoint selection. The
single internal `HeadAdapterWrapper` Softplus and the downstream canonical
test evaluator were not changed.

Probe training no longer uses `itertools.cycle`, which could retain every
example from an iterable dataset. Exhaustion creates a fresh iterator.
Training TFRecord/file order uses seed-derived bounded-buffer shuffling, and
the publication command enables deterministic per-example reverse-complement
augmentation for training only. Validation and test iteration remain
unaugmented. Training and validation fail closed on nonfinite numerical
values.

Each selected probe checkpoint has machine-readable metadata containing its
selected optimizer step, validation Poisson NLL, full validation trace, seed,
maximum steps, validation interval, learning rate, weight decay, shuffle
buffer, augmentation setting, checkpoint path and SHA-256, and an explicit
record that test data was not used. The task runner validates these fields and
the checkpoint digest before accepting probe training.

The top-level `--force-rerun-linear-probes` option targets only tasks 21–41.
It archives existing linear-probe cell directories under the production
root's `rerun_archive/` before retraining and reevaluating them. It does not
select, archive, retrain, alter, or reevaluate fine-tuned tasks 0–20. Normal
resume behavior is unchanged without the flag, and plan mode makes no
filesystem changes.

CPU-safe validation actually executed:

- `bash -n revalidation/run_subset_task.sh
  revalidation/run_subsets_no_overlap_sequential.sh
  run_subset_grid_lr1e-4_final.sh`: passed;
- canonical Enformer Python `-m py_compile finetune/eval_enformer.py`: passed;
- canonical Enformer Python `-m pytest -q
  tests/publication_readiness/test_linear_probe_selection.py
  tests/publication_readiness/test_final_subset_grid.py
  tests/publication_readiness/test_manual_subset_workflow.py`: 31 passed,
  with two non-failing dependency deprecation warnings;
- `git diff --check`: passed.

No GPU training, final evaluation, Slurm job, production-output mutation, or
full-grid execution was performed. CPU tests establish control flow and
artifact identity; actual numerical stability and reproducibility on the H200
remain unverified. The smallest next action is user review followed by a
side-effect-free plan:

```bash
./run_subset_grid_lr1e-4_final.sh --force-rerun-linear-probes --plan
```

## BF16 evaluation and forced reevaluation recovery, 2026-07-25

Work resumed after an interrupted Codex session on branch
`publication-audit-hpc` at commit
`8cf4e01d1d01b22d02d05e1a54641085d541a2ab`. The interrupted session had
already partially implemented explicit CUDA BF16 evaluator autocast,
precision provenance, accepted-attempt identity checks, and a
`--force-reevaluate` path. Those changes were retained and repaired rather
than discarded.

Evaluation now uses explicit `torch.bfloat16` CUDA autocast and converts model
predictions to FP32 before validation, Poisson NLL accumulation, NumPy
storage, correlations, and saved outputs. Runtime logging and output
provenance distinguish training AMP mode from the fixed evaluation precision.

Forced reevaluation resolves the accepted seed, attempt, run directory, AMP
provenance, checkpoint, and checkpoint hash from the existing accepted
attempt and training records. It requires a valid accepted terminal state,
finite strict checkpoint evidence for fine-tuned models, a checkpoint hash
matching both the hash sidecar and training provenance, and an explicit
record that test results were not used for selection. It archives existing
evaluation stage/output paths under `interrupted_evaluations`, continues
after individual failures, and never calls training. Plan mode is read-only
and prints eligibility, identity, archive targets, and the exact resolved
evaluation command.

CPU-safe validation actually executed:

- `bash -n revalidation/run_subsets_no_overlap_sequential.sh
  revalidation/run_subset_task.sh run_subset_grid_lr1e-4_final.sh`: passed;
- `python -m py_compile` on the evaluator and two focused test modules:
  passed;
- `python -m pytest -q
  tests/publication_readiness/test_force_reevaluate.py`: 6 passed;
- canonical Enformer Python `-m pytest -q
  tests/publication_readiness/test_publication_evaluator.py`: 14 passed
  with three non-failing environment/deprecation warnings;
- canonical Enformer Python `-m pytest -q
  tests/publication_readiness/test_final_subset_grid.py
  tests/publication_readiness/test_manual_subset_workflow.py`: 24 passed;
- `git diff --check`: passed;
- real production-root `--task 13 --force-reevaluate --plan`: task 13 was
  eligible, seed 42/attempt 1 and checkpoint SHA-256
  `2ed0efc52d4208c9876099f2edf13be9fda55a90cd4df3d73b52125d4464c36c`
  were recovered and verified, and no output was changed.

The default Python lacks NumPy, so the first combined focused pytest command
failed during evaluator-test collection; the evaluator suite was then run
successfully with the canonical Enformer environment. No fine-tuning, GPU
evaluation, Slurm job, checkpoint mutation, or production-output mutation was
performed.

The recovery audit found no active prior evaluator/subset workflow process and
no temporary `.tmp`, `.temp`, `.part`, or `.nfs` files. Two `train.lock`
directories remain inside already archived interrupted-attempt directories;
they were preserved because they are historical archive contents, not active
stage locks. Existing interrupted-attempt/evaluation archives were also
preserved.

Smallest next action requiring the user is review of this implementation,
followed—only if approved—by:

```bash
./revalidation/run_subsets_no_overlap_sequential.sh --task 13 --force-reevaluate
```

## User-selectable fine-tuning AMP workflow, 2026-07-25

The user-run final subset workflow now accepts `--amp-mode fp16|bf16|off`
at the top level and propagates it through the sequential launcher and task
runner to the resolved `finetune_enformer.py` command. FP16 remains the
default. Linear-probe trainer commands are unchanged and record AMP mode as
not applicable when newly generated.

Implementation began on branch `publication-audit-hpc` at commit
`4bd6b2e6749395be60036597db3220e7bf422cbb`.

Fine-tuning AMP mode is now part of artifact identity. It is recorded in
trainer checkpoint metadata and terminal summaries; task provenance and stage
markers; attempt status and accepted-attempt metadata; cell classification;
and final completion manifests. Fine-tuned training and evaluation stages are
skipped only when the recorded mode matches the requested mode. The finalizer
validates every fine-tuned cell against the requested grid mode. Existing
linear-probe completions remain reusable because fine-tuning AMP mode does not
apply to their established protocol.

`--force-rerun` retains its prior behavior: outside plan mode it moves the
selected cell intact under the fixed root's `rerun_archive/` before execution.
Plan mode performs no moves or writes and prints task ID, model type, output
root, effective AMP mode, and fully resolved command.

Validation actually executed:

- `bash -n` on the top-level, sequential, and task runners: passed;
- `python -m py_compile` on the trainer, finalizer, and focused test module:
  passed;
- `python -m pytest -q
  tests/publication_readiness/test_final_subset_grid.py
  tests/publication_readiness/test_manual_subset_workflow.py`: 24 passed;
- real top-level task-3 BF16 and off plans: passed, with each fine-tuning
  command containing the requested `--amp-mode`;
- real task-24 BF16-requested plan: its linear-probe command retained
  `--probe-lr 3e-4`, `--probe-weight-decay 1e-4`, and no `--amp-mode`;
- `git diff --check`: passed.

The first `pytest` executable invocation failed at collection because that
entry point did not put the repository on its import path. A subsequent
`PYTHONPATH=.` invocation used an environment lacking the `pytest` module.
The successful, exact validation command was `python -m pytest` as recorded
above. No training was launched and the production output root was not
modified.

## Task-3 exhausted-seed numerical audit, 2026-07-24

Audit-only inspection of the final fixed-`1e-4` root established that task 3
is `tair10_targets_2_rep1`: four selected targets (two ATAC and two ChIP),
with parent indices `105,70,32,165` and identifiers
`SRR21456840_avg2, SRR26098090_avg3, SRR18908786_avg2,
SRR29564191_avg2`.

All three predeclared attempts first became nonfinite in model outputs while
the input and target tensors, stored model parameters, and Adam state were
finite. Loss and backward were not reached on the failing microbatch:

- seed 42: epoch 4, optimizer step 100, raw batch 88, records 174–175 of
  `train-0.tfr`;
- seed 43: epoch 3, optimizer step 84, raw batch 195, records 132–133 of
  `train-1.tfr`;
- seed 44: epoch 9, optimizer step 251, raw batch 93, records 184–185 of
  `train-0.tfr`.

Each output had exactly 3,584 nonfinite values of 7,168, equivalent to one
example's complete 896-by-4 output, but the diagnostics do not record which
batch slot was affected. The three failing record pairs and raw batch
positions differ. This rules against a single recurrent corrupt record and
supports task-specific FP16 optimization/activation instability more strongly
than a data-specific defect. It does not establish a deterministic
implementation defect.

The three attempts ran inside Slurm job `13541300`. Slurm accounting reports
`MaxRSS=5,386,484 KiB` (reported by `seff` as 5.14 GB) against 300 GB
requested RAM. Each trainer exited intentionally with status 20 after writing
`recovered_from_nonfinite`; the enclosing workflow exited 23 only because all
predeclared retries were rejected. There is no OOM, SIGKILL, or CUDA-OOM
evidence. Peak GPU allocation was not recorded by the trainer, Slurm
accounting, or preserved `nvidia-smi` snapshots, so it cannot be reported
retrospectively.

The diagnostics preserve shard path, shard-local record indices, sequence and
target SHA-256 values, seed, epoch, batch, optimizer-step count, augmentation
configuration, and summaries of the failing tensors. They do not preserve the
exact jitter/RC decisions, RNG state at failure, the augmented tensor, the
affected batch slot, or the immediate pre-failure model and optimizer state;
only an earlier validation-selected model checkpoint is retained. They are
therefore sufficient to locate and verify the raw examples, but not to
bit-for-bit reproduce the offending forward pass.

The smallest publication-defensible next action is one controlled task-3
diagnostic using BF16 (supported by the allocated H200) with the same seed,
data, LR, clipping, warmup, batch, accumulation, and stopping settings,
alongside a successful task-0 or task-1 control. If BF16 removes the failures,
make BF16 a single global fine-tuning protocol and rerun every fine-tuned cell,
including the three already completed final-root cells, for protocol
consistency. Do not add a seed, accept the rejected epoch-8 checkpoint, or
alter LR/clipping/warmup/retry count before that diagnostic. No GPU run or
production change was made in this audit.

Commands actually executed: read-only inspection with `rg`, `find`, `sed`,
`jq`, and `git`; `sacct -j 13541300 ...`; and `seff 13541300`. The attempted
read-only `jobstats 13541300` command was unavailable. Current branch is
`publication-audit-hpc` at `4bd6b2e6749395be60036597db3220e7bf422cbb`;
pre-existing worktree changes (`AGENTS.md`, `run_subset_grid.sb`) were not
modified. The preserved task-3 root is
`/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_grid_lr1e-4_final_20260724/tair10_targets_2_rep1`.

## Approved final subset-grid workflow, 2026-07-24

Task-1 seed-42 fine-tuning at base learning rate `1e-4` completed cleanly
without an unrecoverable nonfinite event. Validation selected epoch 19 at
Poisson NLL `1.466862212056699`; the stored checkpoint is finite and strictly
loadable; normal early stopping occurred at epoch 27. This is the approved
global subset fine-tuning configuration.

The top-level user entry point is:

```bash
./run_subset_grid_lr1e-4_final.sh
```

Its immutable default output root is:

```text
/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_grid_lr1e-4_final_20260724
```

Fine-tuned tasks 0–20 use base LR `1e-4`, global gradient clipping `0.2`,
625-step warmup, batch 2, accumulation 8, 60 maximum epochs, patience 8, and
`min_delta=0.001` only for early stopping. Checkpoint selection remains the
lowest finite validation Poisson NLL. Seeds `42,43,44` remain the ordered
retry protocol for genuine early numerical failures. Linear-probe tasks
21–41 retain their existing seed-42, 5,000-step, LR `3e-4`, weight-decay
`1e-4` protocol.

The final runner is scheduler-independent, runs all 42 tasks sequentially,
trains and evaluates each cell, archives interrupted attempts/evaluations
before clean retries, skips only verified complete stages, preserves rejected
attempts, and produces a root-relative completion manifest. Aggregate plotting
tables are emitted only when all 21 fine-tuned and all 21 linear-probe cells
are complete and valid. No older audit root is read automatically.

Historical root inspection is recorded in
`revalidation/HISTORICAL_SUBSET_ROOTS_20260724.md`. No historical checkpoint,
log, metadata, or evaluation output was deleted: the new root and strict
root-relative finalizer make them non-contaminating. In particular, the
successful `1e-4` task-1 pilot and prior `2e-4` task-0 evidence are preserved
but cannot satisfy final-grid completion.

CPU-safe validation performed:

- shell syntax checks for the top-level, sequential, and task runners;
- Python compilation for the trainer, retry classifier, and finalizer;
- full `--plan` expansion: exactly 42 unique tasks, 21 per model type;
- 63 predeclared fine-tune attempt commands all contained LR `1e-4` and clip
  `0.2`;
- linear-probe commands retained probe LR `3e-4`, weight decay `1e-4`, and
  5,000 steps, without fine-tune LR arguments;
- focused tests covering complete and partial mock roots, strict final-root
  isolation, both model types in aggregation, resume/archive and validated
  skip contracts, retry behavior, checkpoint selection, and accumulation.

No full-grid GPU training was launched.

## Task-1 numerical-instability diagnosis, 2026-07-24

This diagnosis used only training and validation data. No test metric was read,
computed, or used, and no experiment cell beyond task 1 and task 0 as its
control was evaluated.

All three predeclared task-1 attempts (`101,102`) first became nonfinite in
model outputs while inputs, targets, stored model parameters, and Adam state
were finite:

- seed 42: epoch 5, raw batch 211, optimizer step 146, LR `4.672e-5`;
- seed 43: epoch 3, raw batch 88, optimizer step 70, LR `2.24e-5`;
- seed 44: epoch 5, raw batch 211, optimizer step 146, LR `4.672e-5`.

The failing output tensors each contained 1,792 nonfinite values out of 3,584.
The loss and gradients were not reached for those batches. The last ten finite
pre-clipping gradient norms were:

- seed 42: `0.889,0.353,0.324,0.596,1.422,0.748,0.340,0.643,21.979,0.384`;
- seed 43: `5.042,6.465,3.186,4.406,3.769,3.631,4.296,3.382,2.954,3.272`;
- seed 44: `0.323,0.828,0.245,0.403,1.910,1.014,0.788,0.692,19.956,0.929`.

The fixed global norm clip of `0.2` was already active in these attempts and
in the proven trainer. Therefore clipping alone at the proven predeclared
threshold is empirically unstable for task 1.

Across corrected train plus validation records, each track has 465,024 target
values. Population summaries `(mean, variance, maximum, zero fraction)` are:

- task-0 track 105: `(12.043115,135.218939,64,0.00390517)`;
- task-0 track 32: `(0.281955,0.344065,32,0.00185582)`;
- task-1 track 101: `(2.806268,29.389200,64,0.07244572)`;
- task-1 track 102: `(0.500783,0.471718,32,0.00017203)`.

In the short task-1 pilot, track 101 contributed 85.5% of the summed
per-track Poisson NLL over the last microbatch at each of 196 finite optimizer
updates and exceeded track 102 at every update. This is loss-scale dominance,
but task 0 was more imbalanced (track 105 contributed 95.6%) and remained
finite in the matched control, so dominance alone does not explain the
task-specific failure.

Two isolated H200 pilots retained seed 42, FP16, the dynamic scaler, Adam,
Poisson NLL, architecture/activation, batch size 2, accumulation 8, warmup
625, jitter 3, data split, and fixed clip `0.2`. The only optimization change
was base LR `2e-4 -> 1e-4`. Both were capped at 200 optimizer steps:

- task 1 (`101,102`) completed diagnostically at epoch 7/raw batch 160 with
  six finite validation epochs (`2.3296,2.0386,1.7264,1.6926,1.6582,1.6086`);
- task 0 (`105,32`) completed diagnostically at the same boundary with six
  finite validation epochs (`13.4457,11.3924,8.0883,4.3488,3.5013,3.1815`).

Both crossed the task-1 historical failure steps 70 and 146 without an
unrecoverable nonfinite event. Each experienced four ordinary GradScaler
overflow/backoff events and ended at scale 4096; these were handled by the
proven skip-and-backoff path. Task-1 finite output maxima across 196 updates
had median 3.2261, p99 6.6021, and maximum 7.1024; task 0 had median 3.6287,
p99 16.9406, and maximum 17.2656. Task-1 gradient norms before clipping had
median 3.6135, p99 23.8921, maximum 29.0017; task 0 had median 30.4654,
p99 83.3455, maximum 87.4582.

Proposed global stabilization configuration for user review: base learning
rate `1e-4` and global gradient-norm clipping `max_norm=0.2`, identically for
every fine-tuned subset; retain the existing 625-step linear warmup and all
other settings. This is supported only through 200 optimizer steps, not a full
training completion. The full grid was not restarted.

Temporary reproducible pilot paths:

- `/tmp/phytoformer_task1_lr1e4_clip02_seed42_20260724`
- `/tmp/phytoformer_task0_lr1e4_clip02_seed42_20260724`

Production workflow behavior was not switched to the proposed LR pending user
review. The trainer gained explicit, default-preserving
`--learning-rate`/`--gradient-clip-max-norm` controls and diagnostic-only
output/target quantiles plus per-track loss reporting.

Commands actually executed for this diagnosis included read-only artifact and
configuration inspection; a CPU train+validation-only TFRecord target scan;
Python compilation; `pytest -q
tests/publication_readiness/test_training_accumulation.py` (7 passed); the two
200-step GPU commands recorded in the temporary stdout/diagnostic artifacts;
and `git diff --check`. The smallest next action, after user approval, is to
make `1e-4` and `0.2` explicit in the canonical subset runner and run one
normal task-1/task-0 gate before any grid resume.

## Predeclared numerical retry protocol

The sequential epoch-based fine-tuning workflow now predeclares ordered seeds
`42,43,44`, isolates every attempt, and rejects any nonfinite termination
before epoch 10 as `failed_early_nonfinite`. Rejected checkpoints are preserved
but cannot feed evaluation or accepted plotting outputs. A nonfinite event at
epoch 10 or later is `recovered_pass` only with a finite, strictly loadable
validation-selected checkpoint. Normal completion is `clean_pass`. At most
three attempts are made, without test metrics in retry, acceptance, or
checkpoint selection.

The audit identifies force-reruns for task 1 (`tair10_targets_1_rep2`,
termination/checkpoint epochs 5/4), task 3 (`2_rep1`, 7/6), task 4 (`2_rep2`,
3/2), and task 5 (`2_rep3`, 8/7). Task 0 (`1_rep1`, 26/23) remains eligible;
task 2 (`1_rep3`) completed cleanly. The killed task-6 output was moved intact
to `tair10_targets_4_rep1/interrupted_attempt_seed42_legacy_layout`. Nothing
was deleted; no trainer process remained; the only Slurm entry was the current
interactive allocation `13518600`.

Exact resume command:

```bash
./revalidation/run_subsets_no_overlap_sequential.sh \
  --start-task 1 --end-task 20 \
  --output-root /mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/manual_subset_grid_v1
```

Commands executed for this change: shell syntax checks; Python compilation of
the retry auditor; targeted workflow tests (12 passed); the audit command
against the current accepted root; plan-only expansion for seeds 42, 43, and
44; local process inspection; and read-only Slurm queue inspection. GPU
training and evaluation were not run.

Pilot status: **recovered_pass**. The corrected instrumented rerun preserved
and canonically evaluated its validation-selected epoch-23 checkpoint after a
later unrecoverable nonfinite model-output event. The first local rerun remains
correctly classified as `failure`; it has not been relabelled.

The subsequent direct comparison with successful full-width job `13425368`
showed that the first-boundary event was an ordinary AMP overflow at scale
65536 that the proven trainer would have passed to `GradScaler.step` and
`GradScaler.update`. The failed pilot's added diagnostic check instead
terminated before those calls. The audit trainer now preserves the proven
skip-and-backoff control flow while retaining per-parameter and
per-micro-batch diagnostics. This correction has not yet been validated by a
GPU pilot; the later rerun described below supplied that validation.

The corrected local pilot subsequently produced `recovered_pass`: epoch 23
was the run's lowest finite validation Poisson NLL (2.0602524850679482), its
finite strictly loadable checkpoint was preserved after epoch-26 model outputs
became nonfinite, and canonical evaluation completed. Before broader execution,
checkpoint saving was tightened so every fine-tuned cell saves the strictly
lowest finite validation loss observed, while the unchanged
`min_delta=0.001` applies only to early stopping. This avoids fixing any cell
to epoch 23 or omitting a smaller validation improvement below `min_delta`.

## Current pilot: two tracks, replicate 1

- Corrected no-input-overlap dataset:
  `/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap`
- Selected parent target indices: `105,32` (one ATAC and one ChIP track).
- Original run: seed 42, batch size 2, accumulation 8, 60 maximum epochs,
  validation-only early stopping with patience 8 and `min_delta=0.001`.
- Epoch 23 had the lowest logged validation Poisson loss, 2.0603. The
  training command contained only train and validation TFRecord globs and the
  training log contains no test reference. Epochs 24, 25, and 26 had validation
  losses 2.1425, 2.1044, and 2.1016.
- A nonfinite batch was skipped during epoch 26 after 100 successful batches.
  The original log did not identify whether the first nonfinite value was in
  model output or loss and did not retain example or optimizer diagnostics.
- Because this was the first skipped batch and successful-batch counting did
  not advance on a skip, the failed raw batch was batch 101: zero-based records
  200 and 201 of `train-0.tfr`. The independently validated TFRecord/BED order
  maps these to `Chr5:6094848-6209536` and
  `Chr5:24669440-24784128` (zero-based half-open target intervals).
  Their sequence SHA-256 values are
  `eb78cfc38776afaa9247ebbbb928c5ca2b78a0a388ec7c85501149d9f7401cbc`
  and
  `e3762f28d58a7fcf906233fe59de42b862684542d09d1554205e564798d4fc22`;
  target-buffer SHA-256 values are
  `242605ad0bb584de5dd68d7ea547877546dda2d1ee05c217b2e17bd076fc9c34`
  and
  `03c45521a2e7b09600b026bc264ebcbe71115ad37319c9b042d75fc5f828565e`.
  Direct inspection confirms finite selected targets for both records. Thus
  the original evidence rules out stored inputs and targets, but cannot
  distinguish model-output nonfiniteness from loss computation.
- The original run was interrupted later and has exit status 130. It must not
  be treated as a completed pilot.

## Preserved epoch-23 checkpoint

- Preserved path:
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/pilot_epoch23_preserved_20260724/tair10_targets_1_rep1_finetuned_epoch23.pth`
- SHA-256:
  `450ebcff1e64d1e7b4cb598f3df23cc6932098713103196bb844a6ffb3a89ee0`
- Structural inspection: an ordered state dictionary with 572 tensors,
  481,132,362 parameters, a two-output adapter, and no nonfinite floating
  tensors.
- Canonical evaluation Slurm job: `13511679`, completed with exit status 0.
- Strict load: succeeded with zero missing and zero unexpected keys against
  pinned base revision `affe5713ae9017460706a44108289b13c5fee16c`.
- Evaluation inputs: only corrected `test-0.tfr`, 46 examples, 896 bins, two
  selected tracks, reverse-complement test-time averaging, one internal
  Softplus activation.
- Results: mean Pearson 0.6341124624; mean Spearman 0.6943158559; mean full
  Poisson NLL 2.0323755820. ATAC Pearson 0.7685212493; ChIP Pearson
  0.4997036755. No correlation was undefined.
- Evaluation/provenance:
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/pilot_epoch23_preserved_20260724/publication_eval`

These test results were produced only after the epoch-23 checkpoint was fixed
from validation history. They were not used for checkpoint selection.

## Numerical diagnostics and manual rerun

### Failed local pilot, 2026-07-24

The local task-0 pilot under
`/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/pilot_rerun_seed42_20260724`
terminated at epoch 1, raw batch 8, before global optimizer step 1. Inputs,
targets, model outputs, and FP32 Poisson loss were finite. The accumulated
gradient norm was nonfinite after AMP unscaling. The initial GradScaler scale
was 65536. No validation-selected checkpoint existed, recovery verification
therefore failed closed, and the run returned exit 22 with status `failure`.
There is no checkpoint and no evaluation or pilot classification. It must not
be relabelled `recovered_pass`.

Raw batch 8 contained `train-0.tfr` records 14 and 15, mapping in the verified
TFRecord/BED order to zero-based half-open target intervals
`Chr3:5724928-5839616` and `Chr2:4985216-5099904`. Their selected two-track
targets are finite. The existing artifact did not record individual gradient
names and inspected only at the accumulation boundary, so it cannot establish
which of micro-batches 1–8 first introduced overflow.

Code audit of the executed version established:

- every micro-batch used `scaler.scale(loss / 8).backward()`;
- the first eight micro-batches all had size 2, so the accumulated gradient is
  the mean over the effective batch of 16;
- `scaler.unscale_(optimizer)` occurred once at the boundary;
- the reported scalar norm was based on unscaled gradients;
- however, `clip_grad_norm_` both computed and applied clipping before the code
  checked whether that norm was finite;
- no individual gradient or per-micro-batch gradient state was recorded;
- `scaler.step`, `scaler.update`, and `zero_grad` were not reached after the
  detected failure.

The first failure is now attributed to the audit policy intercepting AMP's
normal recovery path. The affected parameters and exact first offending
micro-batch remain unknown until the corrected GPU pilot records the enhanced
diagnostics.

The trainer now supports FP16/BF16/off autocast modes, explicit scaler
parameters, per-micro-batch gradient inspection, controlled TFRecord-file
ordering, and diagnostic truncation by optimizer step. Individual affected
gradients are inspected without mutation and report parameter name, shape,
dtype, NaN/+Inf/-Inf counts, finite maximum absolute value, scaling state, and
first observed accumulation micro-batch. Boundary order is now unscale,
inspect, then either normal clipping/update or the proven overflow path:
`scaler.step` skips Adam, `scaler.update` backs off, gradients are cleared, and
training continues. The full set of micro-batch identities in the accumulation
group is recorded.

An isolated AMP overflow is not a training failure. The fixed audit policy
fails after eight consecutive overflowed boundaries or if the post-backoff
scale reaches 1.0. A finite update resets the consecutive count. Nonfinite
outputs/loss, nonfinite gradients without AMP, inconsistent scaler/gradient
state, and other unrecoverable numerical conditions remain terminal. The
existing `fail` and `recover-last-good` policies apply only after such an
unrecoverable event.

The first manual diagnostic command is:

```bash
./revalidation/run_amp_pilot_diagnostic.sh --variant fp16-current-reproduce
```

Its output directory is:

```text
/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/pilot_amp_diagnostics_20260724/fp16-current-reproduce
```

This short run reproduces the same first eight sequential micro-batches and
does not create or approve a scientific checkpoint. Lower-scale FP16,
short dynamic FP16, FP32, BF16, and reversed-file-order variants are prepared
in `revalidation/run_amp_pilot_diagnostic.sh`.

`finetune/finetune_enformer.py` fails explicitly at the first nonfinite stage
among inputs, targets, model outputs, loss, gradients, or validation analogues.
Its JSONL record includes the TFRecord path and zero-based record index for each
example, sequence and target SHA-256 hashes, tensor summaries, epoch and raw
batch, learning rate, accumulation state, global optimizer step, unscaled
gradient norm, clipping threshold, AMP scaler state, and model/optimizer state
inspection when output or loss first becomes nonfinite.

Explicit policies are available:

- `fail`: no recovery; terminal status is nonzero.
- `recover-last-good`: stop immediately, perform no further optimizer step,
  verify the most recent validation-selected pre-event checkpoint by strict
  load, finite stored tensors, metadata, and SHA-256, then return distinct
  status 20 and mark `recovered_from_nonfinite`.

The publication subset workflow uses `recover-last-good`. Recovery never
creates an ordinary clean completion marker. It may be canonically evaluated,
and is classified `recovered_pass` only after evaluation succeeds. A run with
no nonfinite event is `clean_pass` only after both training and canonical
evaluation succeed.

At the single read-only scheduler inspection on 2026-07-24:

- `13511681_0` was `PENDING (Priority)`;
- `13511683_0` was `PENDING (Dependency)`.

Codex did not cancel, submit, or wait for another job in the manual-workflow
task. If the user elects to cancel both old jobs, the exact command is:

```bash
scancel 13511681 13511683
```

The manual pilot command from the repository root is:

```bash
./revalidation/run_local_two_track_pilot.sh
```

Its stable output root is:

```text
/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/pilot_rerun_seed42_amp_recovery_20260724
```

The runner requires the corrected dataset and pinned base model, checks CUDA
directly, and does not require Slurm variables. Optional Slurm identifiers are
recorded only when already present. It retains separate stdout/stderr, resolved
commands, Git/environment/GPU provenance, input hashes, split validation,
selected metadata, epoch metrics, diagnostics, checkpoint metadata/hash,
canonical evaluator outputs, final status, and machine-readable markers.

The local grid launcher is
`revalidation/run_subsets_no_overlap_sequential.sh`. It supports one task, an
inclusive range, or all tasks 0–41; has plan-only mode; isolates model types and
cells; acquires per-stage locks; verifies completion before skipping; refuses
partial output reuse; requires usable checkpoints; and invokes the canonical
strict evaluator. Full-grid execution remains prohibited until the manual
pilot output has been inspected and approved.

## Commands actually executed

- Before the remaining-grid launch attempt, inspected the trainer and local
  orchestration gates, confirmed 82 planned train/evaluate stages for tasks
  1–41, and ran the targeted CPU-safe suite (34 passed, 3
  dependency/CUDA-disabled warnings). CUDA visibility was checked directly:
  `torch.cuda.is_available()` was false and the device count was zero.
  Therefore no remaining training/evaluation process was launched and no
  partial experiment directory was created. The smallest next action is to run
  the prepared tasks 1–41 command from an interactive GPU allocation.
- For the AMP-control-flow correction: Python and shell syntax checks;
  `/mnt/home/john7932/anaconda3/envs/enformer/bin/python -m pytest -q
  tests/publication_readiness/test_training_accumulation.py
  tests/publication_readiness/test_publication_evaluator.py
  tests/publication_readiness/test_subset_dataset_validation.py
  tests/publication_readiness/test_manual_subset_workflow.py` (33 passed,
  3 dependency/CUDA-disabled warnings);
  task-0 train/evaluate plan mode using an output path containing spaces; and
  `git diff --check`. No GPU training or scheduler command was run.
- Repository/status/path and run-artifact inspection with `rg`, `find`, `sed`,
  `tail`, `git status`, and `git rev-parse`.
- `sha256sum` on the original and preserved checkpoint.
- CPU `torch.load(..., weights_only=True)` structural and finite-value
  inspection of the checkpoint.
- `python3 -m py_compile finetune/finetune_enformer.py
  revalidation/evaluate_publication_checkpoint.py`
- `bash -n revalidation/run_subset_task.sh
  revalidation/slurm/eval_preserved_epoch23_pilot.sb
  revalidation/slurm/train_subsets_no_overlap_array.sb`
- `/mnt/home/john7932/anaconda3/envs/enformer/bin/python -m pytest -q
  tests/publication_readiness/test_training_accumulation.py
  tests/publication_readiness/test_publication_evaluator.py`:
  18 passed, 3 warnings.
- Dry runs of task 0 training and evaluation through
  `revalidation/run_subset_task.sh`.
- Submitted only jobs `13511679`, `13511681_0`, and `13511683_0`.
- Read the current state of the two pre-existing pending jobs once; no job was
  submitted, cancelled, or waited on during the manual-workflow update.
- Ran shell and Python syntax checks for the manual runner, grid launcher,
  pilot wrapper, trainer, probe trainer/evaluator, and canonical evaluator.
- Ran task-0 and full-grid plan modes without GPU execution. The full plan
  resolved exactly 84 stage commands (train plus evaluate for 42 tasks),
  including an output-root path containing spaces.
- Final targeted test command:
  `/mnt/home/john7932/anaconda3/envs/enformer/bin/python -m pytest -q
  tests/publication_readiness/test_training_accumulation.py
  tests/publication_readiness/test_publication_evaluator.py
  tests/publication_readiness/test_subset_dataset_validation.py
  tests/publication_readiness/test_manual_subset_workflow.py`: 28 passed, 3
  dependency/CUDA-disabled warnings.
- Final `bash -n`, `python3 -m py_compile`, task-0 plan, and
  `git diff --check` all completed successfully.
- Repository hygiene inspection found no staged files, no generated file over
  10 MB under `revalidation/` or `tests/publication_readiness/`, and no
  checkpoint, log, dataset, or secret staged. `AGENTS.md` remains a pre-existing
  user modification and is not part of the proposed audit commit.

## Manual-workflow changed files

- `finetune/training_utils.py`: explicit, CPU-testable consecutive-overflow and
  minimum-scale failure state.
- `finetune/finetune_enformer.py`: stage-specific diagnostics, atomic
  validation-selected checkpoints, explicit fail/recover policies, strict and
  finite checkpoint verification, proven GradScaler skip/backoff behavior,
  per-micro-batch overflow attribution, epoch metrics, and terminal JSON
  status.
- `finetune/eval_enformer.py`: pinned base-model support and fail-closed,
  finite, strictly reloaded linear-probe training.
- `revalidation/evaluate_publication_checkpoint.py`: caller-supplied auditable
  checkpoint-selection statement instead of an incorrect hard-coded epoch.
- `revalidation/run_subset_task.sh`: scheduler-independent single-cell
  train/evaluate runner, locks, provenance, hashes, logs, markers, checkpoint
  gates, and canonical evaluation.
- `revalidation/run_subsets_no_overlap_sequential.sh`: one-cell, range, full,
  and plan modes with clean/recovered/failure classification.
- `revalidation/run_local_two_track_pilot.sh`: fixed task-0 manual GPU pilot
  wrapper and stable output handoff.
- `revalidation/MANUAL_GPU_WORKFLOW.md`: user commands, recovery policy,
  outputs, and pilot gate.
- `tests/publication_readiness/test_manual_subset_workflow.py`: static
  publication-workflow contract tests.
- `revalidation/slurm/eval_preserved_epoch23_pilot.sb`: retained provenance for
  the already completed epoch-23 canonical evaluation; it is not used by the
  manual pilot.
- `PUBLICATION_STATUS.md`: publication state, preserved epoch-23 result,
  pending-job state, manual workflow, validation, and next action.
- `revalidation/run_amp_pilot_diagnostic.sh`: GPU-user-run, one-update/short
  numerical matrix with exact reproduction, lower-scale FP16, short dynamic
  FP16, FP32, BF16, and reordered-input variants.

### Validation after failed-pilot investigation

- Inspected the failed pilot diagnostics, separate stdout/stderr, resolved
  command, provenance, training summary, and failure marker read-only.
- Verified raw batch-8 TFRecord identities, BED coordinates, hashes, and finite
  selected-target statistics using CPU-only reads.
- Planned all six AMP diagnostic variants using `--plan`; no GPU execution or
  output directory creation occurred.
- `bash -n` passed for the AMP diagnostic runner and all local publication
  launchers.
- `python3 -m py_compile` passed for the fine-tuner, probe/evaluator, and
  canonical evaluator.
- Targeted CPU-safe tests: 30 passed, 3 dependency/CUDA-disabled warnings.
- A CPU GradScaler construction confirmed the expected scaler state keys for
  scale, growth/backoff factors, growth interval, and growth tracker.
- Final `git diff --check` passed. No file is staged and no generated file over
  10 MB was found under `revalidation/` or `tests/publication_readiness/`.

## Unresolved and next action

In a usable interactive GPU allocation, the user should first run only
`./revalidation/run_amp_pilot_diagnostic.sh --variant
fp16-current-reproduce`, then provide Codex its output directory. Codex must
identify the first affected parameter and micro-batch before selecting the
next numerical-only diagnostic. Do not rerun the full pilot, approve the pilot,
or run any other experiment cell until the numerical failure is understood.
Do not mark the pilot passed solely because epoch 23 or any recovered
checkpoint evaluates well.
# Figure 1 human-Enformer canonical regeneration prepared (2026-08-26)

The canonical Figure 1 / Figure 2C zero-shot regeneration is prepared but has
not yet been executed.  The scientifically fixed evaluation unit is the 46
held-out windows in the post-cleanup
`tair10_targets_no_overlap/tfrecords/test-0.tfr`, not genome-wide bins.  This
gives 41,216 values per track and 5,313 human-head channels x 176 plant targets
= 935,088 Pearson and Spearman pairs.  Direct TFRecord inference also avoids a
window-phase mismatch between the audited examples and genome tiling.

New collision-refusing code:

- `revalidation/regenerate_fig1_human_zero_shot.py` strictly reloads the pinned
  pretrained state dict; checks its expected SHA-256; validates all 46 TFRecord
  sequences byte-for-byte against the hashed TAIR10 FASTA and ordered test BED;
  retains the complete float32 prediction and target tensors; treats constant
  columns as undefined; refuses vector-length mismatch; writes the complete
  Pearson/Spearman table and matrices, per-target best matches, Figure 2C
  best-match track identities and region tables, provenance, and output hashes.
- `revalidation/run_fig1_human_zero_shot.sh` pins the snapshot, dataset, FASTA,
  container, precision, and command and refuses an existing output root.
- `tests/publication_readiness/test_fig1_human_zero_shot.py` independently
  checks the matrix orientation and Pearson/Spearman calculations with SciPy,
  constant handling, length mismatch failure, and Figure 2C region selection.

Pinned human checkpoint:
`/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c/pytorch_model.bin`,
SHA-256 `99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c`.
This is the immutable pretrained human Enformer, not the leakage-cleaned
A. thaliana fine-tuned checkpoint used for Figure 3.

Commands actually run:

- focused: `PYTHONPATH=.:${PYTHONPATH:-} /mnt/home/john7932/anaconda3/envs/enformer/bin/python -m pytest -q tests/publication_readiness/test_fig1_human_zero_shot.py tests/publication_readiness/test_zero_shot_evaluator.py`
  -> `7 passed in 1.38s`;
- complete: `PYTHONPATH=.:${PYTHONPATH:-} /mnt/home/john7932/anaconda3/envs/enformer/bin/python -m pytest -q tests/publication_readiness`
  -> `106 passed, 3 warnings in 30.29s`;
- `nvidia-smi` is unavailable in the agent sandbox (`couldn't communicate with
  the NVIDIA driver`); the regeneration itself requires and verifies an H200;
- container execution is likewise unavailable in the restricted agent sandbox.

Smallest next action: from an H200 allocation, run
`FIG1_REGEN_ROOT=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826 bash revalidation/run_fig1_human_zero_shot.sh`.
That root was confirmed absent immediately before handoff.  Do not use it if it
has since appeared; choose a new collision-protected name.  Canonical numerical
values and historical comparisons remain pending this run.  Historical
`/mnt/gs21/scratch/john7932/enformer/athaliana/zeroshot` and the three legacy
Figure 2C comparators (`ENCFF133IZI`, `ENCFF006FZE`, `ENCFF967TSR`) remain
preserved and noncanonical.

## Figure 1 container runtime compatibility repair (2026-08-26)

The first host launch stopped before creating the collision-protected output
root when the immutable SIF's `tfrecord==1.14.6` imported its generated
`example_pb2.py`. The image contains `protobuf==3.19.6`, which does not
provide `google.protobuf.internal.builder`, so no inference or scientific
output was produced.

The launcher now installs only the universal, hash-pinned
`protobuf==3.20.3` wheel into an external Figure 1 runtime overlay and runs
with `PYTHONNOUSERSITE=1` and that overlay first on `PYTHONPATH`. It verifies
both `protobuf==3.20.3` and the unchanged SIF package `tfrecord==1.14.6`
before requesting a GPU. The scientific runner records both resolved package
versions and the path and SHA-256 of
`revalidation/fig1_runtime_requirements.txt` in `provenance.json`. This
changes no model, checkpoint, input, precision, evaluation, or output schema.

Validation actually run after the repair:

- `bash -n revalidation/run_fig1_human_zero_shot.sh`: passed;
- focused Figure 1 plus canonical zero-shot evaluator CPU-safe tests:
  `9 passed in 2.34s`;
- `python -m py_compile revalidation/regenerate_fig1_human_zero_shot.py`:
  passed;
- final `git diff --check`: passed;
- direct container import without the overlay could not be rerun in the agent
  sandbox because its Singularity installation cannot perform unprivileged
  SIF extraction; host environment validation remains required.

The canonical output root remained absent at inspection. The smallest next
action remains the single documented host launcher command; it performs the
short compatibility preflight before beginning the H200 run and refuses an
existing output root.

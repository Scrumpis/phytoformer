# Phytoformer publication-readiness status

Last updated: 2026-07-27

Branch: `publication-audit-hpc`

Commit at task start: `526b4efc30d4a30346d9a705ee78d3e488bf871f`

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

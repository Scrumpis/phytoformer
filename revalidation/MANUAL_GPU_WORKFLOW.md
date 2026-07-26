# Manual GPU publication revalidation

## Final approved 42-cell subset workflow

The approved final subset entry point is:

```bash
./run_subset_grid_lr1e-4_final.sh
```

It is fixed to:

```text
/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_grid_lr1e-4_final_20260724
```

Tasks 0–20 use base learning rate `1e-4`, gradient clipping `0.2`, 625
optimizer-step warmup, batch size 2, accumulation 8, 60 maximum epochs,
patience 8, and validation-selected lowest finite Poisson NLL checkpoints.
Tasks 21–41 use a frozen Enformer trunk and optimize only the newly
initialized head at learning rate `3e-4` for at most 5,000 optimizer steps.
They validate every 200 steps and retain the checkpoint with the lowest
finite validation Poisson NLL. Probe training uses deterministic bounded
example shuffling and training-only reverse-complement augmentation; neither
validation nor test examples are augmented. Test metrics never select the
probe checkpoint.

The deterministic probe process is launched with
`CUBLAS_WORKSPACE_CONFIG=:4096:8` set by the task runner before Python starts.
The resolved command and probe provenance record this value, and runtime
preflight rejects a deterministic probe if the in-process value is not
`:4096:8` or `:16:8`. Caller shell state is neither required nor trusted.
Fine-tuning commands do not receive this probe-only environment setting.
Fine-tuning defaults to FP16 for backward compatibility. Select BF16 or
full-precision autocast-off execution explicitly with `--amp-mode bf16` or
`--amp-mode off`. The option does not change linear-probe training.

Running the same command resumes. Fully validated stages are skipped; partial
attempts and evaluations are moved under the same cell's
`interrupted_attempts/` or `interrupted_evaluations/` directory before a clean
retry. Rejected numerical attempts remain in their attempt directories.

Useful modes:

```bash
./run_subset_grid_lr1e-4_final.sh --plan
./run_subset_grid_lr1e-4_final.sh --finetuned-only
./run_subset_grid_lr1e-4_final.sh --linear-probes-only
./run_subset_grid_lr1e-4_final.sh --task 7
./run_subset_grid_lr1e-4_final.sh --force-rerun 7
./run_subset_grid_lr1e-4_final.sh --force-rerun 3 --amp-mode bf16
./run_subset_grid_lr1e-4_final.sh --force-rerun 3 --amp-mode bf16 --plan
./run_subset_grid_lr1e-4_final.sh --force-rerun-linear-probes --plan
./run_subset_grid_lr1e-4_final.sh --force-rerun-linear-probes
```

`--force-rerun` archives the selected final-root cell under `rerun_archive/`
before starting it again. It does not delete the prior attempt.
Completion reuse is precision-specific: a fine-tuned cell is skipped only
when its accepted attempt, classification, stage marker, and provenance all
record the requested AMP mode. Older results without that identity field are
not silently reused.

`--force-rerun-linear-probes` archives only the 21 existing linear-probe
cells (tasks 21–41) under the production root's `rerun_archive/`, then
retrains and reevaluates those cells with fixed seed 42. It never selects,
retrains, archives, or reevaluates fine-tuned tasks 0–20. Without this flag,
normal completion-resume behavior is unchanged.

Before moving any probe cell, a real forced rerun performs a read-only
eligibility check of all 21 fine-tuned cells using their recorded AMP mode,
validates the data/model/runtime prerequisites, and confirms CUDA is
available. Archive destinations for all probe cells are resolved before the
first move. Archive moves share one batch identifier and are rolled back if a
move fails. Fine-tuned identity files are hashed before probe work and checked
again afterward. A failed launcher is returned immediately and does not run
the grid finalizer.

Its plan deliberately prints `ACCEPTED_ATTEMPT` and
`DRY_RUN_CHECKPOINT_SHA256` for every future probe evaluation. These are
placeholders, not existing artifact identities. During execution, evaluation
is resolved only after successful training has produced and validated a new
checkpoint and digest and a new `accepted_attempt.tsv` has been written.

After successful runs, completion and plotting outputs are regenerated under:

```text
subset_grid_lr1e-4_final_20260724/final_plotting_tables
```

The full aggregate is written only after all 42 cells pass validation.

This workflow runs directly in the current shell after the user has entered a
GPU allocation. It does not submit, cancel, query, or depend on Slurm jobs.
`SLURM_JOB_ID` and `SLURM_ARRAY_TASK_ID`, when present, are recorded only as
optional provenance.

## Pilot gate

From the repository root:

```bash
./revalidation/run_local_two_track_pilot.sh
```

The fixed audit output root is:

```text
/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/pilot_rerun_seed42_amp_recovery_20260724
```

The pilot is task 0: `tair10_targets_1_rep1`, two selected tracks at parent
indices `105,32`, seed 42, corrected no-input-overlap TFRecords, batch size 2,
eight-batch gradient accumulation, 60 maximum epochs, validation patience 8,
`min_delta=0.001`, 625 optimizer-step warmup, and ±3 bp sequence jitter. The
training-matched adapter has one internal Softplus activation. Evaluation uses
the canonical strict evaluator on the held-out test split with reverse-
complement TTA.

Do not run any other cell until Codex has inspected this directory and the
pilot classification.

## Planning and grid execution

Display the complete resolved 42-cell plan without GPU execution:

```bash
./revalidation/run_subsets_no_overlap_sequential.sh --full --plan
```

Run one selected cell:

```bash
./revalidation/run_subsets_no_overlap_sequential.sh --task 0
```

Run an inclusive cell range:

```bash
./revalidation/run_subsets_no_overlap_sequential.sh --start-task 3 --end-task 8
```

Only after pilot review and approval, run the full grid:

```bash
./revalidation/run_subsets_no_overlap_sequential.sh --full
```

The default full-grid output root is:

```text
/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/manual_subset_grid_v1
```

Each cell/model type has an isolated directory. Each train and evaluation
stage acquires an atomic directory lock. A verified zero-status completion
marker and required checkpoint/evaluation artifacts are necessary for a skip.
A partial directory, stale lock, missing checkpoint, bad checkpoint hash, or
failed evaluation stops the launcher with a nonzero status; it is never treated
as complete or overwritten automatically.

## Nonfinite and AMP-overflow policy

At every FP16 accumulation boundary, the trainer unscales once, inspects
individual gradients, and reads the overflow state recorded by
`GradScaler.unscale_`. An AMP overflow does not immediately terminate the run:
the trainer does not clip or update parameters, calls `scaler.step` so the
Adam update is formally skipped, calls `scaler.update` to reduce the scale,
records the before/after values and every micro-batch identity in the group,
clears gradients, and continues.

The fixed publication policy permits isolated AMP overflows and fails after
eight consecutive overflowed accumulation boundaries or when the post-backoff
scale reaches 1.0. A finite update resets the consecutive-overflow count.
Nonfinite model outputs or losses, nonfinite gradients without AMP, a scaler
state inconsistent with the inspected gradients, or another unrecoverable
condition still terminate immediately. These thresholds affect failure
classification only; AMP mode, initial scale, backoff behavior, optimizer,
loss, clipping, accumulation, and scientific settings remain unchanged.

With `every-microbatch` diagnostics, scaled accumulated gradients are inspected
after each backward without modifying them. The boundary report carries the
first micro-batch and examples at which each affected parameter was observed,
plus all micro-batches and examples in the accumulation group. The boundary
batch is therefore not presented as causal unless it was the first observed
introduction point.

Fine-tuning supports:

- `--nonfinite-policy fail`: unrecoverable nonfinite conditions stop training,
  write failure status, and return 21.
- `--nonfinite-policy recover-last-good`: after an unrecoverable condition,
  perform no Adam update and verify the most recent validation-selected
  checkpoint written before the event. Strict load, all stored floating-point
  tensors, SHA-256, checkpoint epoch, and validation metric are recorded. A
  successful recovery is marked
  `recovered_from_nonfinite` and returns 20.

The publication subset launcher explicitly uses `recover-last-good`. Recovery
does not silently turn a run into a clean completion. Canonical evaluation is
allowed after status 20, and the cell is classified `recovered_pass` only if
that evaluation succeeds. A run without nonfinite values is classified
`clean_pass` only after training and canonical evaluation both succeed.

The sequential fine-tuning launcher predeclares the ordered numerical-retry
seeds `42,43,44`. Each seed starts from the pinned original pretrained model
in its own `attempts/attempt_N_seedS` directory. A nonfinite termination before
epoch 10 is `failed_early_nonfinite`; its checkpoint remains rejected-attempt
evidence and is never evaluated. Accepted evaluation products are written
only under `accepted_plotting_outputs`.

Audit an older output root with:

```bash
/mnt/home/john7932/anaconda3/envs/enformer/bin/python \
  revalidation/numerical_retry_protocol.py audit OUTPUT_ROOT
```

For the interrupted 2026-07-24 grid, tasks 1, 3, 4, and 5 are mandatory
force-reruns. Task 6 was interrupted and preserved without acceptance. Resume
from the first invalid cell with:

```bash
./revalidation/run_subsets_no_overlap_sequential.sh \
  --start-task 1 --end-task 20 \
  --output-root /mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/manual_subset_grid_v1
```

Linear probes fail closed on nonfinite inputs, targets, outputs, loss,
gradients, trained parameters, or validation values. Every 200 optimizer
steps, and at step 5,000, the trainer evaluates the unaugmented validation
split and atomically saves a new best checkpoint when finite validation
Poisson NLL improves. It restores that checkpoint before completion.
`checkpoint_metadata.json` records the selected step and loss, complete
validation trace, seed, maximum steps, validation interval, learning rate,
weight decay, shuffle buffer, augmentation setting, checkpoint path and
SHA-256, and the fact that test data was not used for selection.

Checkpoint choice uses only training/validation information. Test performance
is never used to choose a checkpoint. For the historical failed pilot, epoch
23 remains the valid recovery checkpoint because it was the best
validation-selected checkpoint written before the epoch-26 event.

## Inspectable outputs

Each stage preserves:

- separate `stdout.log` and `stderr.log`;
- `resolved_command.sh` with shell-escaped arguments;
- `provenance.tsv` with branch, commit, dirty state, fixed seed, paths, hashes,
  selected indices, optional Slurm identifiers, times, and exit status;
- `dataset_validation.json`, including split counts and overlap checks;
- `selected_targets.tsv`;
- `environment_packages.txt`, `gpu_runtime_check.txt`, and, when available,
  `nvidia_smi_q.txt`;
- training epoch metrics in stdout;
- `numerical_diagnostics.jsonl`;
- checkpoint, SHA-256, validation-selection metadata, and terminal training
  summary;
- canonical evaluator results and provenance;
- exactly one clean, recovered, or failure stage marker;
- `pilot_or_cell_classification.tsv` after successful evaluation.

Fine-tuning provenance, attempt status, accepted-attempt metadata, stage
markers, cell classification, and the final completion manifest record AMP
mode. Linear probes record `not_applicable` and retain their established
trainer command.

The pilot wrapper prints its exact audit output root before returning. Exit 0
means `clean_pass`; exit 20 means an evaluated `recovered_pass`; any other
nonzero status means failure or incomplete execution.

## First-update AMP diagnostics

The preserved 2026-07-24 local pilot failed before its first optimizer step:
inputs, targets, outputs, and FP32 loss were followed by nonfinite accumulated
gradients at the first boundary. No validation-selected checkpoint existed, so
exit 22 and classification `failure` are correct and must be retained. Its
directory is preserved unchanged; the corrected pilot writes to the separate
`pilot_rerun_seed42_amp_recovery_20260724` output root.

Run the exact enhanced reproduction first:

```bash
./revalidation/run_amp_pilot_diagnostic.sh --variant fp16-current-reproduce
```

It replays the same sequential first eight micro-batches with seed 42 and
initial FP16 scale 65536. It inspects accumulated gradients after every
backward, before unscaling, then again after unscaling and before clipping. For
each affected parameter it records shape, dtype, NaN/+Inf/-Inf counts, finite
maximum absolute value, scaling state, and the first micro-batch at which the
nonfinite value was observed.

Diagnostic outputs are isolated under:

```text
/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/pilot_amp_diagnostics_20260724
```

The following variants change numerical execution only. They retain the
dataset, selected tracks, seed, model, Poisson loss, effective batch size,
learning rate, warmup, clipping threshold, augmentation, and target scaling.

```bash
./revalidation/run_amp_pilot_diagnostic.sh --variant fp16-low-fixed
./revalidation/run_amp_pilot_diagnostic.sh --variant fp16-low-dynamic
./revalidation/run_amp_pilot_diagnostic.sh --variant fp32
./revalidation/run_amp_pilot_diagnostic.sh --variant bf16
./revalidation/run_amp_pilot_diagnostic.sh --variant fp16-current-reordered
```

`fp16-low-fixed` starts at scale 1024 and prevents growth during its one-update
run. `fp16-low-dynamic` starts at 1024 and runs only eight optimizer updates
with the normal growth interval. `fp32` disables autocast and GradScaler.
`bf16` uses BF16 autocast without a scaler; H200 hardware supports BF16, but
this path remains unverified until run. `fp16-current-reordered` retains every
training record but reverses the two TFRecord files, testing whether overflow
depends on the original first eight micro-batches.

Plan any variant without requiring a GPU:

```bash
./revalidation/run_amp_pilot_diagnostic.sh --variant fp16-current-reproduce --plan
```

These short diagnostics produce `diagnostic_complete`, not a training
checkpoint or pilot pass. They do not authorize the remaining grid.

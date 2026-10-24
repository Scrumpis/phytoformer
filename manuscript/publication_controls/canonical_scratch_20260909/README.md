# Canonical A. thaliana scratch control — manual launch package

This package compares the fixed canonical pretrained seed-42 checkpoint with
one seed-42 scratch model selected from two learning rates using validation
alone. It contains no automatic Slurm submission. Implementation/preflight
does not authorize execution of the commands below.

## Behavioral source and intentional differences

The baseline is a byte-identical copy of the preserved canonical trainer and
training_utils from commit `d79f90330b7f2d068ed7c90c2244b85543630f2a`.
Original trainer SHA-256:
`b5e726248b593571cd983ecf11d2c041966a509ae5a4bc515e1c6d8318babfde`.
Original utility SHA-256:
`2d3b628b28c30093feecb0c328536ad490289fbc62ed4341dda661e6f01c24a1`.
The unmodified evaluator is exported from canonical evaluation provenance
commit `14fda5419a33b608ee5b47c35f8cd53e0be32700`.
No current maintained trainer behavior was substituted.

`CANONICAL_TRAINER_DIFF.patch` shows the entire training-code change:

- Explicit local-config random construction with learned-weight/state-load
  guards; same 176-by-3072 Linear/Softplus adapter and architecture.
- Frozen task/manifest/split/source/environment checks, collision refusal,
  and initial-state verification against the passed CPU seed-42 preflight.
- LR parameterization, maximum 150 epochs and numerical/provenance records.
- **Canonical warmup behavior:** 625 attempted optimizer boundaries, including
  GradScaler-suppressed calls. The counter increment and warmup callsites are
  identical to the preserved comparator for both full and final partial groups.
  Successful and suppressed updates are logged independently without gating
  warmup. This supersedes the initially prepared successful-update clock.
- Canonical gradient operations, FP16 forward/FP32 Poisson loss, partial-group
  microbatch averaging, augmentation, plateau settings and checkpoint saving
  for an improvement **strictly greater than 0.001** remain unchanged.
- Severe numerical failure terminates instead of silently continuing: eight
  consecutive suppressed boundaries, scaler at/below 1 on overflow, eight
  consecutive nonfinite training batches, or eight OOM batches. Isolated
  training nonfinite batches/GradScaler skips retain canonical handling.
  Any nonfinite validation batch fails rather than allowing incomplete
  validation to select a checkpoint. No BF16 fallback exists.
- Atomic best-weight writes and an epoch-boundary resume bundle; zero-based
  data position is the start of the next epoch. A generic resume CLI is not
  exposed: restarting an interrupted candidate requires review and a new
  destination. Full optimizer/scheduler/scaler/RNG state is preserved for it.

Initial-state hash includes the full adapter state, keys, dtypes and shapes;
it is not the historical control's differently defined trunk digest.
Fresh constructor zero/one tensors and the intrinsic library gamma table
are allowed; the latter is not mammalian learned state. Learned state-dict
loading and learned checkpoint reads are forbidden during random training.

## Manual commands — prepared, NOT executed

Use the verified native SIF runtime inside a suitable existing GPU allocation. The canonical evaluator requires an **H200**; no allocation
command is submitted or assumed by these launchers. Candidate configurations
are identical except LR and their identifying names. Both are seed 42,
FP16, random initialization, max 150 epochs, batch 2/accumulation 8.

The native SIF has now passed independent construction and CPU/GPU semantic
checks. No host Conda environment is required or bound. See
[standalone SIF verification and direct commands](STANDALONE_SIF.md).
The wrapper below uses `--containall --cleanenv --nv`, explicit input binds,
and native `python`; the runtime gate verifies the SIF SHA-256.

Candidate A (2e-4):

```bash
bash /mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_controls/canonical_scratch_20260909/run_native_sif.sh train --candidate A
```

Candidate B (1e-4):

```bash
bash /mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_controls/canonical_scratch_20260909/run_native_sif.sh train --candidate B
```

Run sequentially on one GPU. Training writes no test predictions and does not
invoke the evaluator. Reading the test TFR's checksum during the data gate is
an identity check, not test inference or test-metric use. Each launcher repeats
all seven TFR/metadata/manifest hashes before any model training.

After BOTH training commands complete successfully:

```bash
bash /mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_controls/canonical_scratch_20260909/run_native_sif.sh select
```

Selection is the **lowest finite validation full Poisson NLL of the saved
canonical-rule best checkpoint**, using unrounded JSON values. A strict exact
tie chooses A (2e-4), fixed in advance. The complete validation history also
retains the absolute observed minimum, but sub-min_delta fluctuations do not
change the canonical checkpoint-save rule. Both candidates must have complete
23-batch validation histories, matching initial-state hashes, correct data
identities, and intact checkpoint hashes. Failed/incomplete candidates cause
selection to stop; they are not silently omitted. A maximum-epoch termination
is preserved as `budget_ceiling_reached=true`, not called convergence.

Selection writes `selection.json` and does not evaluate anything. Inspect this
record, including any budget-ceiling flag, before the separate manual test step:

```bash
bash /mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_controls/canonical_scratch_20260909/run_native_sif.sh evaluate --selection /mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_controls/canonical_scratch_20260909/selection.json
```

This evaluates only the selected scratch checkpoint using the frozen evaluator:
46 windows, BF16 autocast, RC TTA, FP32 arrays, unchanged per-track pooled
Pearson/Spearman and full Poisson NLL. It then writes comparison tables from
the retained arrays. Exact expanded training and evaluation commands are
recorded in `command.txt` / `evaluation_command.txt` at execution.

The preserved evaluator initially constructs a pretrained model, then strictly
replaces its entire state with the selected scratch checkpoint. This matches
the canonical evaluation path and does not introduce learned mammalian state
into the completed strict-loaded model. It is separate from guarded training.

## Output paths

All new outputs remain under the isolated package root:

```text
/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_controls/canonical_scratch_20260909
```

Candidate directories (created only by manual training):

```text
runs/candidate_A_random_seed42_lr2e-04_fp16_epochs150/
runs/candidate_B_random_seed42_lr1e-04_fp16_epochs150/
```

Each contains:

```text
config.json
command.txt
git_commit.txt
git_status.txt
git_worktree.patch
environment.json
source_snapshot/
dataset_verification.json
targets.txt
sequences.bed
initialization_proof.json
training.log
numerical_diagnostics.jsonl
validation_history.json
validation_history.tsv
best_model.pth
last_resume_state.pt
final_status.json
SHA256SUMS
```

`last_resume_state.pt` contains model, Adam, both schedulers, scaler, attempted
boundary global_step, separate successful/suppressed counts, epoch/data position, best score/epoch,
early-stop counter, Python/NumPy/CPU/CUDA RNG state, configuration, diagnostic
state and validation history. It is overwritten atomically only within its
new run directory at completed epoch boundaries. On failure, existing logs,
best weights and the last completed epoch state remain; final status says
failed. If failure precedes epoch 1 completion, no valid resume bundle exists.
The bundle contains Python/NumPy RNG objects and is a trusted local training
artifact, distinct from the tensor-only inference checkpoint.

Post-selection outputs:

```text
selection.json
evaluation_command.txt
evaluation_selected.log
evaluation_selected/predictions_and_targets.npz
evaluation_selected/per_track_metrics.tsv
evaluation_selected/summary.json
evaluation_selected/provenance.json
comparison_selected/paired_176_tracks.tsv
comparison_selected/assay_summary.tsv
comparison_selected/summary.json
comparison_selected/provenance.json
comparison_selected/SHA256SUMS
```

The paired table contains index/identifier/curated description/assay, both
Pearson and Spearman values, fine-tuned-minus-scratch deltas, and both per-track
full Poisson NLL values. Comparison verifies identical target arrays and
identifiers, fixed comparator prediction hash, and agreement of per-track NLL
means with both evaluator summaries. NLL element calculations use FP32 Torch
with FP64 accumulation, matching the evaluator. Positive correlation deltas
favor pretraining; negative NLL deltas favor pretraining.

Overall and ATAC/ChIP/CAGE mean/median/defined-count summaries are retained,
including counts of positive/zero/negative/undefined delta-r. No statistical
test across training seeds is performed. This is one pretrained seed 42 versus
one validation-selected scratch seed 42.

The fixed comparator remains:

```text
/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100/seed42/model.pth
```

SHA-256 `52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`.
Canonical inputs, preserved code and all historical outputs remain read-only.

## Executed non-training validation

`preflight_results/` contains the first successful full-model CPU construction
proof; `preflight_final/` is the implementation repetition, and
`preflight_release/` binds the final source lock including comparator-table
hashes before the warmup revision. `preflight_attempted_boundary/` is the
current source-bound preflight after restoring canonical warmup semantics. These
checks construct three full-size models sequentially in memory, do not call
forward/backward/optimizer steps, and write no model checkpoints. They verify
seed42 equality, seed43 inequality, all 572 canonical keys/shapes, fresh
BatchNorm state, the 176×3072 head, forbidden learned-load attempts, and the
canonical dataset identities/counts.

`tests/test_control.py` additionally exercises selection/ties, min_delta,
partial-group normalization, analytical per-track NLL, delta signs, corrupted
hash refusal, and exact baseline dataset/loss/scheduler AST equality. Tiny CPU
diagnostic fixtures exercise actual GradScaler suppression and an extracted
optimizer-update function (initial LR zero), plus resume serialization; these
do not train Enformer or access plant test data.

Principal commands executed:

```text
CUDA_VISIBLE_DEVICES='' /mnt/home/john7932/anaconda3/envs/enformer/bin/python -m pytest -q publication_controls/canonical_scratch_20260909/tests/test_control.py
/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_controls/canonical_scratch_20260909/preflight.py
/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_controls/canonical_scratch_20260909/preflight.py --output publication_controls/canonical_scratch_20260909/preflight_final
/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_controls/canonical_scratch_20260909/preflight.py --output publication_controls/canonical_scratch_20260909/preflight_release
/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_controls/canonical_scratch_20260909/preflight.py --output publication_controls/canonical_scratch_20260909/preflight_attempted_boundary
```

GPU capacity, FP16 learning dynamics and end-to-end GPU evaluation remain
unexecuted by design. Neither candidate nor selection/evaluation stage has
been executed. Source/config/package hashes are locked and rechecked at launch;
environment changes fail closed rather than silently changing the experiment.

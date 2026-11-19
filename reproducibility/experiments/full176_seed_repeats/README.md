# Matched full176 training-seed repeats

The canonical model is **seed42**, checkpoint SHA-256
`52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`.
The two flanking seeds requested by the user are consequently **41 and43**,
not42 and44. Seed42 is retained without retraining or replacing manuscript files.

## Existing data audit

`EXISTING_RUN_AUDIT_20261022.json` binds the actual historical seed43/44
provenance and launch commands. They used
`tair10_targets_no_overlap`: its BED hash equals the corrected leakage-safe
473/46/46 split. Therefore those particular runs are **not labeled as leaking**.
Their target metadata and TFRecord hashes differ from current canonical data:
mean/scale2/clip32 metadata versus sum/scale1 and softclip256/64/608, and their
optimization was BF16/LR1e-4/max150 instead of FP16/LR2e-4/max100. They cannot
stand in for matched repeats of the current full model. No matching41/43 runs
were established in the inspected canonical/full-model roots; existing data
and old checkpoints are preserved.

## Exact training contract

Fresh initialization from original mammalian Enformer snapshot
`affe5713ae9017460706a44108289b13c5fee16c`, weights SHA
`99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c`.
No initialization from the plant model or from a failed run. All176 canonical
tracks contribute to the loss in their existing order, no subset filtering.
TAIR10 input196608bp, target896×128bp, crop40960bp per side; corrected dataset
`tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap`.

Use the **byte-identical archived trainer** actually used for seed42:
SHA `b5e726248b593571cd983ecf11d2c041966a509ae5a4bc515e1c6d8318babfde`,
helper SHA `2d3b628b28c30093feecb0c328536ad490289fbc62ed4341dda661e6f01c24a1`.
Do not substitute today's trainer, whose checkpoint-save behavior differs.
The exact source is copied read-only into each new output namespace.

Only training seed changes: FP16 autocast/GradScaler, Adam LR2e-4,
β0.9/0.999,eps1e-8; batch2/accum8;625 attempted-boundary warmup;
plateau factor0.5/patience2/minLR1e-6; gradient clip0.2;max100epochs;
patience8,min_delta0.001; RC and sequence jitter±3bp; same model/head and
same data order. CUDA/TF32 kernels are not guaranteed bitwise deterministic.
The archived canonical rule saves only a validation-loss improvement **strictly
greater than0.001**, and resets early stopping on that same improvement.
Selection does not use held-out test data or A.lyrata observations.

### Explicit numerical and provenance limits

The archived trainer skips NaN/Inf training batches; the real seed42 log
contains two such warnings. This behavior is retained for a faithful matched
repeat and its count is reported, not hidden. Standard GradScaler calibration
behavior and its attempted-boundary warmup counter are unchanged. Any skipped
validation batch invalidates the repeat's evaluation; OOM or incomplete base
loading stops the wrapper. Checkpoint tensors must be finite with a176×3072
output layer, followed by strict evaluation loading. Failed attempts remain
visible and are not silently replaced with BF16 runs or another seed.

The old trainer logs epoch losses rounded to4decimals. New metadata explicitly
labels these rounded values and records the **actual saved epoch** from save
messages; it does not infer a new checkpoint by minimizing rounded losses.
Detailed learning curves are saved as TSV. Package/environment versions,
source/data hashes, exact commands, stage timestamps, wall time, failures and
Slurm metadata are retained in each new run. All7 dataset-file hashes and
all565 sequence/target records/FASTA coordinates were validated before submission;
expanded input windows have no cross-split or within-split overlap.

## Execution and outputs

Prepared runs:

```text
runs/seed41_fp16_canonical_v1/
runs/seed43_fp16_canonical_v1/
```

Each requests **one H200,20CPUs,160GB,general-short,1:59:00**. Seed41 follows
the existing H2A.Z GPU sequence; seed43 follows seed41. The site may add long
partitions on submission, so verify actual records and restrict to general-short
after submission. There are no persistent screen/tmux/background shells.
The job runs training and the same strict held-out test evaluator:46 windows,
BF16 evaluation with RC TTA, pooled Pearson/tie-aware Spearman and Poisson NLL.
Training remains FP16; inference precision is recorded separately.
No extra genome-wide176-output A.lyrata inference is launched for these repeats.

`seed_runs.json` records their job IDs and paths. `finalize.sb` is a CPU-only
15min job following both repeats. It records all three seed outcomes, refuses
different test targets/channel order/checkpoint identities, and writes
`seed_metrics.tsv`, `per_track_seed_metrics.tsv`, provenance and a refreshed
runtime inventory/table. If either repeat fails, it writes an explicit partial
status instead of a successful-seed-only stability aggregate. It does not
choose a new canonical model based on test performance.

Reproduction commands (use a fresh directory rather than overwrite):

```bash
PY=/mnt/home/john7932/anaconda3/envs/enformer/bin/python
$PY -m unittest discover -s tests/publication_readiness -p test_full176_seed_repeats.py -v
$PY reproducibility/experiments/full176_seed_repeats/workflow.py prepare --out /fresh/output --seed 41
sbatch reproducibility/experiments/full176_seed_repeats/submit.sb /fresh/output
```

Six focused tests cover verified seed flanks, obsolete-data rejection despite
identical split hashes, all176 outputs, unchanged archived CLI, real saved-epoch
selection, explicit skipped-batch counts and permuted target/metadata refusal.
Only code/config/docs/tests and small audit records belong in Git; runs are ignored.

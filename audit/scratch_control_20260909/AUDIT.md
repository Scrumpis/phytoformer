# A. Historical scratch experiment

Audit date: 2026-09-09. Branch `publication-audit-hpc`, HEAD
`72bbb14680dc55e894288e7f0fbb80a5e5765f98`. The worktree already contained
unrelated modifications, including PUBLICATION_STATUS.md; these were preserved.
No training, inference, checkpoint creation, Slurm submission, or canonical-data
modification was performed. This audit supports the proposed manuscript control:
the effect of mammalian initialization on final plant regulatory prediction.

## Exact path registry

The following absolute roots are used in the tables below. Paths joined to these
roots are literal filesystem locations, not suggestions for future outputs.

| Symbol | Absolute path |
|---|---|
| R | `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer` |
| C | `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_controls_20260727` |
| O | `/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap` |
| N | `/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap` |
| F | `/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100` |
| E | `/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100/test_evaluation_rc_tta.20260828T093011-0400` |
| B | `/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c` |
| P42 | `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/full_176_subset_protocol_bf16_lr1e-4_20260727` |

`artifact_inventory.txt` records expanded absolute paths to retained control,
dataset, and comparator files, including ignored logs, checkpoints and NPZs.
`historical_commands.txt` preserves the exact expanded training commands from
the logs, with commit and timestamp lines. Do not execute that record.

Three completed full-model random controls exist:

| Seed | Exact checkpoint |
|---|---|
| 42 | `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_controls_20260727/runs/random_full_model_all_176_seed42_attempt2/train/random_all_176_seed42.pth` |
| 43 | `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_controls_20260727/runs/random_full_model_all_176_seed43/train/random_all_176_seed43.pth` |
| 44 | `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_controls_20260727/runs/random_full_model_all_176_seed44/train/random_all_176_seed44.pth` |

Each run directory contains `train/stdout_stderr.log`, `train/diagnostics.jsonl`,
`train/checkpoint_metadata.json`, `train/training_summary.json`,
`train/checkpoint.sha256`, `evaluation.log`, and an `evaluation/` directory with
`predictions_and_targets.npz`, `per_track_metrics.tsv`, `summary.json`,
`summary.tsv`, and `provenance.json`.

The recovered manual launch commands, from R, were:

```text
bash publication_controls_20260727/scripts/run_random_all_176_to_early_stop.sh --attempt 2
bash publication_controls_20260727/scripts/run_full176_seed_pair.sh random 43
bash publication_controls_20260727/scripts/run_full176_seed_pair.sh random 44
```

These are historical commands, not candidate rerun instructions. Their shell
launchers use `singularity exec --nv`, the image
`/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif`, and the
explicitly bound host executable
`/mnt/home/john7932/anaconda3/envs/enformer/bin/python`. Thus the SIF alone does
not identify the Python environment. The outer H200 `srun` allocation command
and scratch job IDs were not recovered; do not invent an `sbatch` command.

The training entry point is `C/scripts/run_random_initialization.py`, which
executes `R/finetune/finetune_enformer.py`. Configuration is CLI plus
`B/config.json`, not a separate scratch YAML. Recorded trainer commits are
`526b4efc30d4a30346d9a705ee78d3e488bf871f` for seed 42 and
`14fda5419a33b608ee5b47c35f8cd53e0be32700` for seeds 43/44. A Git diff confirms
no trainer difference between these two commits. Some control launchers were
untracked; a commit alone does not reconstruct the entire launch package.

All three used:

- `O/tfrecords/train-*.tfr`, `O/tfrecords/valid-*.tfr`; input/output width 176,
  no target-index subset; `O/targets.txt` supplies the channel identities.
- Adam, betas (0.9, 0.999), epsilon 1e-8, no weight decay; peak LR 1e-4.
- Microbatch 2, accumulation 8; 237 microbatches and 30 updates per epoch.
  Final partial group is retained. Its five microbatches contain nine examples;
  gradient averaging follows microbatches, not exact example weighting.
- BF16 autocast, FP32 parameters/loss, no GradScaler; norm clipping 0.2.
- 625 optimizer-step linear warmup; then validation-loss ReduceLROnPlateau,
  factor 0.5, patience 2, minimum LR 1e-6. No forced deterministic kernels;
  TF32 allowed; Python/NumPy/Torch seeded 42, 43, 44 respectively.
- Maximum 150 epochs; early-stop patience 8, min_delta 0.001.
  Save lowest finite validation full Poisson NLL; min_delta governs stopping.
- Full trunk training; one Softplus on a Linear(3072,176) adapter; no extra
  evaluator activation. PoissonNLLLoss(log_input=False, full=True, eps=1e-8),
  predictions clamped at 1e-8 for loss.
- Sequential file/record traversal, zero DataLoader workers, random RC with
  probability 0.5 (reverse sequence/complement bases/reverse target bins),
  sequence-only zero-padded integer jitter ±3 bp; no target-channel swap.

## Historical results

The old-data result is real but cannot be compared numerically with the final
canonical-data result to estimate a pretraining effect.

| Arm/seed | Best epoch | Stop epoch | Test mean r | Test median r | Mean rho | Median rho | Full Poisson NLL |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pretrained 42 | 32 | 40 | 0.707347 | 0.724591 | 0.675814 | 0.692327 | 1.986545 |
| Scratch 42 | 63 | 71 | 0.528126 | 0.544771 | 0.609249 | 0.616816 | 2.080815 |
| Pretrained 43 | 33 | 41 | 0.705895 | 0.728232 | 0.689562 | 0.705905 | 1.956331 |
| Scratch 43 | 78 | 86 | 0.524433 | 0.526731 | 0.603773 | 0.613017 | 2.083433 |
| Pretrained 44 | 27 | 35 | 0.663470 | 0.678598 | 0.659885 | 0.676294 | 2.009345 |
| Scratch 44 | 62 | 70 | 0.538314 | 0.542359 | 0.600322 | 0.608345 | 2.093351 |

Tables are `C/tables/full176_pretraining_vs_random_replicates.tsv`,
`full176_pretraining_vs_random_aggregate.tsv`, `full176_assay_group_replicates.tsv`,
and `full176_assay_group_aggregate.tsv`. Pretrained seed 42 is in P42;
seeds 43/44 are `C/runs/pretrained_full_model_all_176_seed43` and `...seed44`.
All six have 176 defined Pearson and Spearman values. The prior three-seed
average median-r advantage, 0.172520, applies only to the old target contract.

Do not confuse these with `C/runs/random_full_model_rep1` (four targets,
60-epoch pilot), `random_full_model_rep1_restart_to_early_stop` (four targets),
or `random_full_model_all_176_seed42` (incomplete first full-width attempt).
The incomplete full-width log ends during epoch 71 at 2,120 successful updates;
no terminal error explains why. Attempt 2 starts again at epoch 1 with the
same initial-state hash and seed, not an optimizer resume, and completes.
`C/README.md`, `STATUS.json`, and `tables/pretraining_vs_random_summary.tsv`
are stale/mixed-scope evidence and must not supply the new paper comparison.

Broader searches covered R, the external `enformer` tree, the separate
`/mnt/gs21/scratch/john7932/phytoformer` checkout, `Athaliana`, and `old_cache`.
Additional `Enformer.from_hparams` hits in
`/mnt/gs21/scratch/john7932/enformer/DL_CRE/arabidopsis_enformer/At_enformer_base/run_enformer_base_v2.py`,
`run_enformer_base_v3.py`, and `run_enformer_base_v4.py` are random-model
human-head prediction prototypes, without the 176-target plant training loop.
They are not these trained controls. A `from scratch` comment in
`finetune_enformer_v23.py` describes restarting training after an LR experiment;
it is not proof of random parameter initialization. Searches cannot prove
absence of experiments in inaccessible/unsearched lab storage.

# B. Old vs canonical data contract

| Component | Historical full-width controls | Frozen canonical |
|---|---|---|
| Species/assembly/chromosomes | A. thaliana, TAIR10, Chr1–Chr5 | Same |
| Dataset root | O | N |
| Dataset ID | No old ID recovered; identify by hashes | dataset_403c3e65774b1253 |
| Tracks/order | 176: ATAC 64, ChIP 109, CAGE 3 | Identical indices, identifiers, source BigWig paths |
| Descriptions | Historical descriptions | All 176 curated descriptions changed |
| Geometry | 196608 input; 40960-bp crop each side; 896×128 targets | Identical |
| Windows | 473 train, 46 valid, 46 test | Byte-identical BED |
| ATAC | sum×1, hard clip 64 | sum×1, soft clip 256 |
| ChIP | mean×2, hard clip 32 | sum×1, soft clip 608 |
| CAGE | sum×1, hard clip 384 | sum×1, soft clip 64 |
| Target storage | float16, gzip TFRecords | Same encoding, different target values |
| Manifest SHA-256 | c7c8e41c54beb6626272133f44244f0bea21aed0ecebbea2985516d638d82543 | 90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d |
| Test TFR SHA-256 | 1a6db237ee589ef6e2e0cd15096de521c728e5027fc0c64b7de81bc23b61be8a | 04f30a43dad957dff541cb68055a4a637db653c5f70bfd9d96e4edf6d8f7bfc0 |

The source-to-target path is averaged per-track BigWigs listed in the manifests
→ Basenji scale/pool/clip → float16 targets → TFRecords indexed by BED order
→ trainer decoder/RC/jitter → Enformer adapter → validation-selected state
→ strict held-out evaluator → NPZ/per-track table → aggregate statistics.
The canonical preprocessing source/configuration and record-validation evidence
are in `R/revalidation/preprocessing_ab_20260828/`, including
`EXECUTION_20260828.md` and `validate_dataset.py`; reader behavior is in
`R/preprocess/scripts/basenji_data_read.py` (locate actual repository reader
with the inventory if the tree is reorganized). ChIP sum×1 is 64× mean×2
before clipping; nonlinear clipping and Poisson weighting make this a material
task change, not a harmless Pearson rescaling.

Canonical exact input files are N plus:

```text
tfrecords/train-0.tfr
tfrecords/train-1.tfr
tfrecords/valid-0.tfr
tfrecords/test-0.tfr
statistics.json
targets.txt
sequences.bed
```

The named manifest is
`/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/revalidation/preprocessing_ab_20260828/targets_sum_scale1_softclip_atac256_cage64_chip608.txt`.
Dataset identity metadata are
`/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/revalidation/subset_finetune_frozen_preprocessing/dataset_manifest.json`.
`targets.txt` itself supplies target names, order, source paths and descriptions.
There are no separate authoritative per-split BEDs: split labels are in column
4 of `sequences.bed`, whose intervals are the central 114688-bp targets.
Expanding each side by 40960 reconstructs the model input intervals.

Recomputed hashes match all seven canonical manifest files.
BED hash is `ddacc644a52006574df2d0182c13079e28d15b76b5721b9b37151c816fd682a0`;
statistics hash is `d56584cf1c28dff4ac283c20a056d86e2c666d40443b6dfcabadf6e5722b09f5`.
An independent all-pairs interval check finds zero full-input overlaps,
including within splits. TFR byte hashes bind prior record-level validation;
this audit did not re-extract source BigWigs or decode every TFR record.
Genome source is
`/mnt/gs21/scratch/john7932/enformer/athaliana/data/GCF_000001735.4_TAIR10.1_genomic_clean.fa`.

# C. Fairness audit

PASS here means equal or supported for the named comparison, not evidence of
global optimality. Historical matched arms were a useful old-data control.

| Major component | Against final canonical comparator | Evidence/action |
|---|---|---|
| Random versus mammalian initialization | PASS | Config-only training construction; see D |
| Architecture/trunk/attention/head | PASS | Same config; all 572 checkpoint keys/shapes agree |
| Output activation and loss | PASS | One Softplus, full Poisson NLL, same clamp |
| 176 identities/order | PASS | All identifiers/index/file fields identical |
| Input/crop/bin geometry | PASS | Same 196608/40960/896/128 contract |
| Train/valid/test regions | PASS | Same BED hash; independently no input overlap |
| Target values/preprocessing | FAIL | All assays change clipping; ChIP also changes pooling/scale |
| Adam/batch/accumulation/clipping | PASS | Adam, 2×8, norm 0.2, same partial-group convention |
| LR/training precision | NEEDS UPDATE | Scratch BF16/1e-4; final comparator FP16/2e-4 |
| Scheduler/augmentation/regularization | PASS | Same warmup/plateau, RC/jitter and model dropout |
| Maximum budget | NEEDS UPDATE | Scratch 150 vs canonical 100; longer scratch budget can be justified |
| Early-stop patience/min_delta | PASS | 8/0.001 |
| Checkpoint-save semantics | NEEDS UPDATE | Canonical historical trainer saves only improvement >0.001; newer trainer saves any strict minimum |
| Held-out evaluation | PASS | Same evaluator family, BF16, FP32 storage, RC averaging, strict load |
| Pearson/low-variance policy | PASS | Pool 46×896 bins per track; exact constants undefined; no low-variance track filtering |
| Seeds | NEEDS UPDATE | Final canonical is seed 42; 43/44 historical arms do not create new canonical pretrained replicates |
| Numerical failures/provenance | NEEDS UPDATE | Canonical skipped two nonfinite batches; old control notes are stale |

Materiality ranking: (1) changed target task invalidates an old-scratch versus
new-comparator pretraining claim; (2) optimization/numerical/save-rule differences
can change quantitative results and must be declared or aligned; (3) stale
scope labels, untracked launchers and missing outer job command affect provenance.
No architecture refactor or new main figure is required.

# D. Random-initialization audit

`C/scripts/run_random_initialization.py` patches the package-level
`enformer_pytorch.from_pretrained` symbol before `runpy.run_path` imports the
trainer. Its replacement verifies the exact local snapshot path, calls
`EnformerConfig.from_pretrained(..., local_files_only=True)`, then `Enformer(config)`.
The method name on **EnformerConfig** loads configuration, not model weights.
Seeds are set in the trainer before this replacement is called. The adapter is
constructed afterward, so its Linear weights are fresh too.

The resulting scratch trunk includes fresh convolutional filters, attention
Q/K/V/relative-key weights and positional biases, pointwise layers, normalization
parameters and BatchNorm buffers. Intrinsic zero/one initialization (including
attention output projections, normalization affine values and running statistics)
is correct fresh-model behavior; not every tensor should be random noise.
Human/mouse output modules are also freshly constructed, retained in state, and
bypassed by `return_only_embeddings=True` in the plant adapter.

The installed implementation inspected is
`/mnt/home/john7932/anaconda3/envs/enformer/lib/python3.10/site-packages/enformer_pytorch/modeling_enformer.py`,
with `config_enformer.py` and `finetune.py` in the same directory.
Config: dim 1536, depth 11, heads 8, key dim 64, seven downsamples,
dropout 0.4, attention dropout 0.05, positional dropout 0.01, target length 896.
The adapter uses final pointwise embeddings of width 3072, not the immediate
transformer output. Full model construction logs 251,221,292 base parameters.

Two subtleties must be preserved:

1. `from_pretrained` sets TensorFlow gamma positional behavior only when its
   argument equals the literal online model ID. Both audited conditions pass
   the absolute snapshot path, so config-default `use_tf_gamma=False` applies
   in both. Do not replace that path with the online identifier without checking
   the resulting attention flags.
2. Importing the library reads its bundled `precomputed/tf_gammas.pt`. This is a
   positional numerical table, not learned mammalian parameters, and that branch
   is inactive here. A test banning every `torch.load` would incorrectly reject
   this intrinsic library import; prohibit learned-checkpoint access instead.

Training logs record distinct initial-state hashes for seeds 42/43/44 and
`mammalian_weights_loaded=false`. Code inspection supports that statement;
it is not a historical OS-level file-access trace. The initial-state digest is
of the entire base state before adapter construction despite its `trunk` label.
There is no scratch training resume/checkpoint-load path in the wrapper.

**Evaluation does initially load mammalian weights.**
`R/revalidation/evaluate_publication_checkpoint.py` constructs the pretrained
adapter and then calls `model.load_state_dict(scratch_state, strict=True)`.
All persisted parameters/buffers are replaced. Retained provenance records
zero missing/unexpected keys; CPU inspection of the actual three scratch states
finds 572 matching keys/shapes, all finite, including the 176×3072 adapter.
There is no evidence of retained learned mammalian state in scratch predictions.
For future scratch evaluation, config-only construction would remove the
unnecessary learned-weight dependency, but requires an explicit, validated
evaluator change; it is not needed to declare historical training truly scratch.

Small proposed trainer change, **not implemented**:

```diff
-from enformer_pytorch import from_pretrained
+from enformer_pytorch import Enformer, from_pretrained
+from enformer_pytorch.config_enformer import EnformerConfig
@@ get_args
+p.add_argument('--initialization', choices=('pretrained', 'random'),
+               default='pretrained')
@@ model construction, after existing RNG seeding
-enformer = from_pretrained(args.base_model)
+if args.initialization == 'random':
+    config_path = Path(args.base_model) / 'config.json'
+    if not config_path.is_file():
+        raise ValueError('Random initialization requires a pinned local config')
+    config = EnformerConfig.from_pretrained(args.base_model,
+                                            local_files_only=True)
+    enformer = Enformer(config)
+else:
+    enformer = from_pretrained(args.base_model)
```

Retain the adapter unchanged. Add resolved config/package source hashes,
initialization arm, initial full-adapter state digest, attention flags and
parameter counts to provenance. The existing wrapper already works, but a
first-class option is easier to test than process-wide monkeypatching.

Before implementation acceptance: a CPU constructor test must reject any call
to a learned-model loader in random mode, work with a config-only directory,
check exact module settings/key shapes against the comparator construction,
check fresh normalization buffers, and verify reproducibility of initial state
for a fixed seed. This audit did not construct a fresh full model or execute
those proposed tests.

# E. Optimization audit

| Scratch seed | Train NLL first → last epoch | Validation first → best → last | Best/total successful updates | Final logged LR |
|---|---|---|---|---|
| 42 | 26.2814 → 1.9799 | 19.8570 → 2.102763 → 2.1062 | 1890 / 2130 | 3.125e-6 |
| 43 | 26.2859 → 1.9943 | 19.9850 → 2.148132 → 2.1538 | 2340 / 2580 | 1e-6 |
| 44 | 26.2953 → 2.0330 | 20.0223 → 2.164972 → 2.1714 | 1860 / 2100 | 1e-6 |

These are observed log/diagnostic values, not estimates from plausible test r.
All completed runs record 237 successful microbatches/epoch, no bad-gradient
or overflow diagnostics, and eight post-best validation epochs without recovery.
Warmup completed around epoch 21; they received many post-warmup updates and
multiple LR reductions. They were not stopped by the 150-epoch ceiling and
were not still improving in validation when terminated. They plateaued under
this recipe; this does not establish a globally optimal scratch solution.

Historical pretrained arms took 1200/1230/1050 updates at termination
(seeds 42/43/44). Scratch received substantially more updates. The isolated
seed-42 first attempt was interrupted; completed attempt 2 fixes its incomplete
endpoint without selecting a different seed.

Canonical pretrained training used 100 maximum epochs and stopped at 74, best
66. Training NLL fell 117.5909→5.9571; validation 107.5405→8.3791 (best), then
8.4530 at termination. Two explicit nonfinite training batches were skipped,
one each in epochs 3 and 4. No validation skip was found. With 236 successful
microbatches in those epochs and 237 otherwise, the code reaches 30 optimizer
boundaries/epoch: 2220 boundaries overall, 1980 through the selected epoch.
**Actual FP16 parameter updates cannot be recovered exactly:** the historical
trainer increments its global step even when GradScaler may suppress a step,
and does not log scaler skip counts. Do not call 2220 verified effective updates.
It also changes LR on those counted boundaries. This is a comparator limitation,
not grounds to overwrite the canonical checkpoint.

Recommended minimal optimization strategy:

1. Start with the canonical 2e-4 Adam recipe, 625-step warmup, 2×8 accumulation,
   norm 0.2, RC/jitter, and validation NLL scheduler/selection. Use seed 42.
2. Permit up to 150 epochs for scratch with the same patience/min_delta;
   disclose that maximum budget differs. If it reaches the ceiling while
   improving, report budget-limited, not converged, and review a continuation
   using validation only. Preserve optimizer/scheduler/scaler/RNG state for it.
3. A second LR, 1e-4, is the only proposed fallback, triggered by a predeclared
   validation/numerical failure criterion. Historical 1e-4 learning gives no
   justification for a broad sweep. Never choose LR, precision or duration
   using new held-out test performance.
4. Prefer FP16 to match the fixed comparator, with explicit successful-update
   and overflow counts. If it is unstable, a documented BF16 scratch condition
   is reasonable, but label the precision difference; a matched BF16 pretrained
   sensitivity run is needed for a strictly initialization-only attribution.
   That would be an additional authorized experiment, not replacement of F.
5. Align checkpoint-save min_delta semantics with F for the primary direct
   comparison, or explicitly disclose the newer strict-minimum rule. Saving
   both choices and validation history is cheap; never select between them by test.

# F. Recommended changes

The smallest safe rerun changes are a new isolated launcher/output directory,
canonical dataset hash gate, pinned trainer/environment, explicit random
constructor, aligned checkpoint-selection behavior, and complete diagnostics.
Do not edit O, N, F, old logs or the historical control launchers in place.

| Component | Must be identical to fine-tuned model? | Recommendation / rationale |
|---|---|---|
| Architecture | Yes | Same implementation, width/depth, attention flags, adapter and dropout |
| 176 targets | Yes | Include all 64 ATAC, 109 ChIP and 3 CAGE |
| Target ordering | Yes | Require index+identifier equality and manifest hash |
| Training windows | Yes | N train shards; preserve traversal and complete coverage |
| Validation windows | Yes | N valid shard; tuning/selection only here |
| Test windows | Yes | N test shard; evaluate after recipe is fixed |
| Preprocessing | Yes | Sum×1; soft 256/64/608, float16 stored targets |
| Loss | Yes | Same full Poisson NLL and rate clamp/reduction |
| Augmentation | Yes | RC 0.5 and ±3-bp sequence jitter; same validation behavior |
| Batch size | Prefer yes | Keep 2, including BatchNorm behavior |
| Gradient accumulation | Prefer yes | Keep 8 and existing final partial-group weighting |
| Optimizer | Prefer yes | Keep Adam, betas/epsilon and zero weight decay |
| Learning rate | May optimize on validation | Start 2e-4; at most a justified 1e-4 comparison |
| Scheduler | Prefer yes | 625-step warmup then plateau factor .5/patience 2/min 1e-6 |
| Max epochs | May differ | Allow scratch 150; disclose compute and ceiling status |
| Early stopping | Prefer yes | Patience 8/min_delta .001; no test-driven extension |
| Seed | Matched primary seed | 42; optional scratch 43/44 assess scratch variability only |
| Checkpoint selection | Yes for primary result | Match validation-NLL save threshold; record full history |
| Training precision | Prefer yes | FP16 primary; BF16 only with declared stability rationale |
| Evaluation precision | Yes | BF16 autocast, FP32 arrays/loss inputs |
| Evaluation script | Yes | Same pinned evaluator, RC TTA, strict state load and metrics |

Smallest meaningful future validation gates: full-key strict checkpoint roundtrip;
config-only random construction that cannot open mammalian weights; hash-bound
176-order/TFR checks; tiny sentinel sequence/target RC and crop checks; final
partial-accumulation and actual scaler-update tests; independent per-track
metric computation including exact-constant and low-variance fixtures. Reuse
existing scientific tests where applicable. Do not add a test that merely
compares a new output to its own unverified reference.

# G. Canonical comparator

The submission manifest is
`/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/revalidation/figure2_publication/CANONICAL_NATURE_PLANTS_FIG2.json`.
It explicitly links dataset_403c3e65774b1253, F/seed42/model.pth and E to the
frozen manuscript Figure 2. This outranks older `final` filenames and the stale
`PUBLICATION_PATHS.local.yaml` checkpoint entry.

- Checkpoint: `F/seed42/model.pth`; verified SHA-256
  `52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`.
- Actual trainer: `F/historical_code/finetune_enformer.py`, SHA-256
  `b5e726248b593571cd983ecf11d2c041966a509ae5a4bc515e1c6d8318babfde`, exported
  from commit `d79f90330b7f2d068ed7c90c2244b85543630f2a`; companion
  `F/historical_code/training_utils.py`. It is not today's maintained trainer.
- Launcher: `R/run_finetune_newpreprocess.sh`;
  config summary: `R/revalidation/full_176_protocol_comparison/canonical_fp16_lr2e-4.json`.
- Run provenance: `F/seed42.provenance.20260828T082502-0400.txt`;
  log: `F/seed42.training.20260828T082502-0400.log`, verified log SHA-256
  `61e72f9fed604224a9f424e8e3cb7871981a778353d6c64a0ee7fa75cba1da0a`.
  Outer allocation ID recorded: 16487749, nfh-005.
- Evaluation launcher: `R/run_evaluate_newpreprocess.sh`; script:
  `R/revalidation/evaluate_publication_checkpoint.py`.
- Predictions: `E/predictions_and_targets.npz`, verified SHA-256
  `780e1fcb721326908a79723fb46a1fcfdc08e87119a13b730f2740f8489bfa50`.
- Metrics: `E/per_track_metrics.tsv`, `E/summary.json`, `E/summary.tsv`;
  exact command, strict-load result, order/data hashes and dtype:
  `E/provenance.json`.
- Final mean/median Pearson **0.7372829225 / 0.7487221062**;
  mean/median Spearman **0.7069162977 / 0.7219973701**;
  full Poisson NLL **8.2835867407**; all 176 correlations defined.
- Evaluation pools 41,216 bins per track, averages forward/RC predictions,
  reverses RC genomic bins back, applies no extra Softplus, uses BF16 autocast
  and stores FP32 predictions/targets. Exact constants produce undefined
  correlations with a reason; there is no small-variance exclusion threshold.
  The evaluator validates finite, nonnegative tensors before its metric helper.

The base model identifier/revision are encoded in B; recorded learned-weight
SHA-256 is `99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c`.
The actual canonical run used the existing conda environment directly, not
the SIF launcher used by old controls. Evaluation provenance records Python
3.10.8, Torch 2.7.0+cu126, NumPy 1.26.4, SciPy 1.15.2. Pin package source files
as well as the environment version string for the rerun.

# H. Proposed outputs to preserve

Use one new immutable run package, plus a comparison package, with:

```text
resolved_config.json
command.txt
git_commit.txt
git_worktree.patch
environment_versions.txt
package_source_sha256.tsv
dataset_manifest.json
targets.txt
sequences.bed
initialization_proof.json
train/stdout_stderr.log
train/validation_history.tsv
train/epoch_training_metrics.tsv
train/update_diagnostics.jsonl
train/best_model.pth
train/best_model_metadata.json
train/last_resume_state.pt
train/termination_summary.json
evaluation/predictions_and_targets.npz
evaluation/per_track_metrics.tsv
evaluation/summary.json
evaluation/provenance.json
comparison/per_track_finetuned_minus_scratch.tsv
comparison/assay_summary.tsv
comparison/aggregate_summary.json
SHA256SUMS
```

Retain all attempted LR/precision runs, failed attempts and stopping reasons.
Resume state must contain model/optimizer/scheduler/scaler/RNG states and data
position, distinct from best inference weights. Include elapsed time, successful
updates, attempted boundaries, overflows, skipped examples and LR at each epoch.

Per-track comparison: canonical index, identifier, curated description, assay,
both Pearson r and Spearman rho, delta r = **fine-tuned minus scratch**, delta
rho, and both per-track full Poisson NLL values where computed. The current
evaluator records aggregate NLL, not per-track NLL: add an audit/comparison
calculation from saved arrays using the same eps/full/log-input convention.
Do not claim a raw molecular-count likelihood for transformed continuous targets.
Report mean/median r, rho and NLL, number positive/zero/negative delta-r tracks,
defined/undefined counts, and separate ATAC/ChIP/CAGE summaries (64/109/3).
Keep tracks paired by identifier rather than row position alone. Three CAGE
tracks warrant descriptive reporting; tracks are not independent training seeds.
One canonical pretrained seed versus several scratch seeds must be labeled as
such. A Results statement and supplementary table suffice; no new main figure.

# I. Final verdict

**READY AFTER MINOR UPDATES.**

The historical full-width scratch initialization was genuinely free of learned
mammalian weights during training, and the completed runs learned and plateaued
under a reasonable recipe. The old result is not the requested final-data
control. Repointing to the verified canonical task is mandatory, and the new
launcher must pin initialization, selection and numerical behavior rather than
silently inherit the historical BF16/1e-4 defaults or today's trainer drift.
The update is small in code/configuration scope; it still requires a complete
new training experiment after review.

Executed validation: `collect_evidence.py` successfully hashed all seven
canonical dataset files and the canonical checkpoint/log; verified historical
completed control checkpoint hashes; checked manifest identity/order and all
full-input interval pairs; parsed log trajectories/update events; independently
recomputed Pearson from retained arrays. Separate CPU-only `torch.load` checks
verified all three scratch state key/shape sets and finiteness against F without
constructing any model. Historical pretrained seed 42 was also independently
hashed and recomputed. No full TFR re-decoding, BigWig extraction, fresh-model
initialization test, GPU inference, optimizer step or test-set model selection
was performed. Historical Spearman/NLL values were read from retained reports,
not independently recomputed in this pass.

Exact principal command executed:

```text
/mnt/home/john7932/anaconda3/envs/enformer/bin/python audit/scratch_control_20260909/collect_evidence.py
```

Other executed read-only command families: `pwd`, `ls`, `rg --files`, `rg -n`,
`cat`, `sed`, `head`, Git status/revision/diff, and inline Python CSV/JSON/log,
hash, centered-dot-product and CPU checkpoint inspections. A few exploratory
reads used stale paths and returned file-not-found; they were corrected before
conclusions. Initial broad filename matching inadvertently matched the common
`/scratch/` parent; subsequent searches stripped that prefix and used content
searches. No external sources or packages were downloaded.

# J. Candidate command

Withheld. Material launch choices still require the user's review: primary
FP16 versus an explicitly qualified BF16 condition, pinned trainer revision
and matching save-rule implementation, and the isolated destination/initializer
entry point after implementation. No historical launcher should be run as-is:
it points to old data and an already populated output path. After approval,
implement the small option and fail-closed launcher, validate initialization
and data/metric contracts, then present the resolved command for launch review.

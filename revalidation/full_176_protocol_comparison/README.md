# Full-176 protocol comparison

This directory keeps the two full-176 protocols distinct. Neither checkpoint
is selected using test-set performance.

## Preserved current canonical checkpoint

`canonical_fp16_lr2e-4.json` identifies the completed soft-clipped,
sum-scale-1 full-176 checkpoint selected at epoch 66. It used historical
trainer commit `d79f9033`, CUDA FP16 autocast, Adam at `2e-4`, batch 2,
accumulation 8, warmup 625, a 100-epoch maximum, and patience 8. The manifest
records the immutable checkpoint, trainer, dataset, and training-log hashes.
Run `verify_canonical_fp16_lr2e-4.sh` to fail closed if any preserved artifact
has moved or changed.

This remains the current canonical model until the protocol comparison is
reviewed. The comparison run must not overwrite or relabel it automatically.

## Matched-subset BF16 full-176 candidate

`run_full176_matched_subset.sh` trains all 176 tracks using the same frozen
TFRecords and scientific optimization protocol as the current subset series:
seed 42, BF16, Adam `1e-4`, batch 2, accumulation 8, warmup 625, clip norm 0.2,
100 maximum epochs, patience 8 with `min_delta=0.001`, reverse complement, and
3-bp jitter. It uses the same verified trainer lineage and nonfinite recovery
policy.

The intentional observability difference is compact diagnostics: gradient
inspection occurs at accumulation boundaries instead of every micro-batch,
and ordinary batch-loss progress is printed every 20 successful batches.
Epoch train/validation summaries and all failure diagnostics are retained.

Preflight without creating output:

```bash
bash revalidation/full_176_protocol_comparison/run_full176_matched_subset.sh --preflight-only
```

Run inside an already allocated GPU/container environment:

```bash
bash revalidation/full_176_protocol_comparison/run_full176_matched_subset.sh --run
```

Evaluate the validation-selected checkpoint with the same held-out evaluator,
BF16 evaluation autocast, batch size 2, and reverse-complement TTA used for the
subsets:

```bash
bash revalidation/full_176_protocol_comparison/evaluate_full176_matched_subset.sh
```

The output defaults to
`/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/full_176_matched_subset_bf16_lr1e-4`
and is collision-protected. `PHYTOFORMER_FULL176_COMPARISON_OUTPUT`,
`PHYTOFORMER_DATA_ROOT`, `PHYTOFORMER_BASE_MODEL`, and `PYTHON_BIN` may override
machine-specific paths.

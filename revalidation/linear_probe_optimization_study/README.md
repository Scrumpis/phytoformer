# Linear-probe optimization study

This is an isolated, validation-only protocol-selection study for
`tair10_targets_8_rep1` on `dataset_403c3e65774b1253`. It does not evaluate or
cache the test split.

The cache captures the float32 tensor entering the canonical
`HeadAdapterWrapper.to_tracks[0]` linear layer. Training examples have both
forward and reverse-complement representations. Each trial reproduces the
canonical epoch-specific bounded shuffle and seed-42 per-example RC draws,
selecting the reversed target-bin order whenever the RC representation is used.
Validation uses only forward representations in deterministic record order.

All trials load the same saved seed-42 `Linear(3072,16)` initialization and use
AdamW, weight decay 1e-4, batch 2, no accumulation, FP32 Poisson NLL, gradient
clip 1.0, no scheduler, 40,000 maximum steps, and validation every 500 steps.
The only trial-specific value is LR: 1e-4, 3e-4, or 1e-3.

The completed study writes full trajectories, validation-selected head states,
a numerical convergence summary, an SVG trace plot, a global-protocol
recommendation (or an explicit insufficient-convergence result), provenance,
and hashes under the dedicated external study root. Existing incomplete or
mismatched caches/trials are rejected rather than overwritten.

Run `run_linear_probe_optimization_study.sh --subset tair10_targets_8_rep1
--seed 42 --preflight-only` for the non-writing preflight. Use `--run-direct`
only inside the pinned GPU Singularity environment.

## Validation-only 80k extension

The completed 40k study remains immutable. `run_extension_80k.sh` hash-checks
that study, reuses its feature cache and initial head read-only, and starts new
3e-4 and 1e-3 trajectories from step zero under `seed42/extension_80k/`.
It never resolves test TFRecords.

Like the immutable 40k wrapper, the extension exports
`CUBLAS_WORKSPACE_CONFIG=:4096:8` before Python starts. This is required by the
process-wide `torch.use_deterministic_algorithms(True)` state used by the
original cache-generation-plus-training process. Read-only memory-mapped cache
slices are copied one minibatch at a time before conversion to Torch tensors;
the values are unchanged and the complete cache is never copied into RAM.

Each extension writes an exact continuation state every 5,000 optimizer steps.
The state includes the current head, AdamW state, optimizer step, Python/NumPy/
Torch/CUDA/RC-generator RNG states, deterministic shuffle epoch and cursor,
EMA and validation history, current best metric, and best-head identity. An
interrupted trial resumes only from its latest hash- and contract-validated
state. The final 80k state is retained so a later isolated 120k continuation
can begin exactly at step 80,000 without restarting.

Before interpreting 40k--80k convergence, the analyzer compares steps 500,
1,000, 5,000, 10,000, 20,000, 30,000, and 40,000 against the original traces
with relative tolerance 1e-7 and absolute tolerance 1e-9. A mismatch fails the
workflow. The unchanged plateau criterion requires both less than 0.1% best
improvement and less than 0.2% range over the final 5,000 steps.

## Exact continuation from 80k to 120k

`run_continuation_120k.sh` continues only the winning 1e-3 trajectory from
the immutable step-80,000 resume state. It verifies the complete 80k output
manifest, cache, source checkpoint, sidecar, optimizer settings, data cursor,
RNG state, and embedded validation history before writing to the separate
`seed42/continuation_120k/` directory.

The continuation preserves the original FP32 AdamW protocol, deterministic
shuffle and RC augmentation, validation interval, and deterministic cuBLAS
configuration. Exact resume states are saved every 5,000 steps from 85k
through 120k. The unchanged plateau rule is applied to the final 5k; failure
recommends another exact resume rather than preparing the final probe grid.
The test split is never resolved, cached, or evaluated.

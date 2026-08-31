# Conda versus Singularity parity test

This audit compares runtime environments without changing the frozen dataset,
subset membership, model implementation, or evaluation method. The fixed data
identity is `dataset_403c3e65774b1253`; the same-checkpoint test uses checkpoint
SHA-256 `fca6ce50b7fbc795360159d8f32f7956b393af7690d06fe1f181c8e4aac6b174`.

The maintained workflow scripts remain ordinary command-line programs. These
parity wrappers are explicitly environment-management helpers. Singularity is
invoked externally with `--nv`; testing on the HPCC H200 showed that the rebuilt
image sees no GPU without `--nv` and sees the H200 with it.

Run stages independently:

```bash
bash revalidation/subset_finetune_frozen_preprocessing/parity_test/run_environment_comparison.sh
bash revalidation/subset_finetune_frozen_preprocessing/parity_test/run_same_checkpoint_evaluation.sh conda
bash revalidation/subset_finetune_frozen_preprocessing/parity_test/run_same_checkpoint_evaluation.sh singularity
bash revalidation/subset_finetune_frozen_preprocessing/parity_test/run_same_checkpoint_comparison.sh
```

Optional full Singularity training and evaluation:

```bash
bash revalidation/subset_finetune_frozen_preprocessing/parity_test/run_optional_singularity_finetune.sh
bash revalidation/subset_finetune_frozen_preprocessing/parity_test/evaluate_optional_singularity_finetune.sh
```

All external outputs default to
`/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/conda_vs_singularity_parity`.
Every scientific output path is fail-closed. Full GPU training is not expected
to be bitwise deterministic across runtime stacks even with seed 42; compare
loss trajectories, validation-selected epoch, checkpoint hash, test metrics,
and predictions without changing selection rules in response to test results.

## Completed same-checkpoint result

The paired H200 evaluation produced exactly identical float32 predictions,
targets, per-track correlations, aggregate correlations, and Poisson NLL. Both
prediction arrays have shape `46 x 896 x 2`; maximum and mean absolute
differences are zero. Conda took 31.926 seconds and Singularity took 31.119
seconds including preflight and startup. This single paired measurement shows
no material Singularity slowdown, but it is not a replicated performance
benchmark and does not establish a small speed advantage for either runtime.

Runtime stacks match on PyTorch 2.7.0, CUDA 12.6, cuDNN 9.5.1, NumPy 1.26.4,
SciPy 1.15.2, pandas 2.2.3, TFRecord 1.14.6, Transformers 4.51.3,
Enformer-PyTorch 0.8.10, and protobuf 4.21.12. Conda uses Python 3.10.8 and
includes TensorFlow 2.11.0; the SIF uses Python 3.10.12 and intentionally has no
TensorFlow. TensorFlow is not used by this trainer/evaluator.

# Fine-tuning

[Project](../README.md) · [Installation](../docs/INSTALLATION.md) · [Manuscript reproduction](../reproducibility/README.md)

Adapt Enformer to an ordered set of plant signal targets using prebuilt TFRecords.
You can start here with your own processed data; [preprocessing](../preprocess/README.md) is optional
when you already have compatible sequences, targets and leakage-safe splits.

Inputs: train/validation TFRecord globs, matching ordered target metadata, sequence/statistics manifests,
a pinned base-model snapshot, and a CUDA-capable model image. Evaluation additionally needs a held-out
test split. Keep each split separated at full input-context width; do not select hyperparameters on test data.

Primary interfaces are `finetune_enformer.py` (training) and `eval_enformer.py` (evaluation).
`training_utils.py` holds shared training contracts; subset study wrappers remain in
`subset_evaluation/` and the manuscript's frozen revalidation packages.

## Run

From repository root, with `MODEL_SIF`, `INPUTS` and a fresh `OUTPUTS` directory set:

```bash
singularity exec --nv --cleanenv \
  --bind "$PWD:/repo:ro,$INPUTS:/inputs:ro,$OUTPUTS:/outputs" --pwd /repo \
  "${MODEL_SIF:?set the identified model SIF}" \
  python finetune/finetune_enformer.py \
  --train_glob '/inputs/tfrecords/train-*.tfr' \
  --valid_glob '/inputs/tfrecords/valid-*.tfr' \
  --num_tracks 176 --base_model /inputs/base_model --save_path /outputs/model.pth
```

Set `--num_tracks` to your ordered target count. This command illustrates the existing interface
and its defaults; it is **not** the frozen paper training protocol. Read `--help` before training and
budget GPU resources explicitly. Nonfinite losses require diagnosis and preserved logs; restarting
until a desired result appears is not an acceptable selection rule.

Outputs include the selected checkpoint and training logs. Preserve the exact command, selected epoch,
seed, precision, base-model revision, target order and image identity alongside them. Checkpoints feed
[zero-shot inference](../zero_shot/README.md). For evaluation inspect `eval_enformer.py --help`;
the paper's strict evaluator is `revalidation/evaluate_publication_checkpoint.py`.

The manuscript uses distinct full-model, scratch, subset fine-tuning and converged probe protocols.
Their optimizer/precision/selection settings are not interchangeable. The recommended plant model is
full176 seed42, validation-selected epoch66/stopped74, SHA-256
`52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`.
See [reproduction](../reproducibility/README.md) and [artifact distribution](../docs/DATA_DISTRIBUTION.md).

[Container status](../docs/CONTAINER_EXECUTION.md): the existing SIF has bounded CLI/CUDA evidence;
release revalidation against the current recipe is outstanding. The historical launcher templates
contain site paths and must be reviewed before use. No scheduler submission is needed to inspect a CLI.

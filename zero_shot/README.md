# Zero-shot prediction and evaluation

[Project](../README.md) · [Installation](../docs/INSTALLATION.md) · [Manuscript reproduction](../reproducibility/README.md)

Predict per-track BigWigs from a genome using a compatible fine-tuned checkpoint or the mammalian
base model. No TFRecord preparation is needed for inference. Compare those predictions with
experimental tracks using `eval_zero_shot.py`.

Required inputs: FASTA, ordered Basenji-style target metadata, compatible checkpoint and pinned
Enformer base snapshot. Select the model image using [installation](../docs/INSTALLATION.md).
For the recorded plant head, the target order must match all176 outputs. A channel index is a model
output identity, not an interchangeable experimental assay label.

## Run

From repository root, with `INPUTS`, `OUTPUTS` and `MODEL_SIF` set:

```bash
singularity exec --nv --cleanenv \
  --bind "$PWD:/repo:ro,$INPUTS:/inputs:ro,$OUTPUTS:/outputs" --pwd /repo \
  "${MODEL_SIF:?set the identified model SIF}" \
  python zero_shot/run_zero_shot.py \
  --targets /inputs/targets.txt --fasta /inputs/reference.fa \
  --checkpoint /inputs/athaliana_176.pth --base-model /inputs/base_model \
  --outdir /outputs/predictions --batch-windows 1
```

Use a fresh output directory. `/inputs/base_model` is the local pinned upstream snapshot, including
its configuration and weights. If using the mammalian model directly, supply `--use-base-enformer`,
`--base-head human` (or mouse), and matching human/mouse target metadata instead of a plant
checkpoint. Inspect `--base-map` before requesting a selected subset of base outputs.

The outputs are per-channel `*.pred.bin128.bw` tracks and run metadata. These feed
[annotation/signal retrieval](../annotation/README.md) or `zero_shot/eval_zero_shot.py --help`.
Evaluation additionally needs observed targets and an explicitly selected evaluation population;
a whole-genome pooled correlation differs from held-out TFRecord evaluation or regional AP.

The terminal-alignment correction and output-safety guards are approved in S commit `e1f0554`.
Terminal-only runs require a distinct new output path; the merger validates the canonical terminal
replacement before publishing outputs. The focused scientific SIF suite passed 41 tests.
The manuscript preserves historical Fig.3a/b predictions and corrected Fig.3c predictions;
current inference must not silently replace the earlier generation.
[Reproduction guide](../reproducibility/README.md) records that distinction and final Fig.3c's
annotation-aware evaluation. Validation-guided channel selection is target-species adaptation of
selection even when weights are zero-shot.

Prior local H200 checks covered CLI startup, a bounded inference/evaluation run and synthetic
BigWig boundary contracts. They do not certify full-genome inference, public image installation,
or the updated Dockerfile. See [container verification boundaries](../docs/CONTAINER_EXECUTION.md).

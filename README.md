# Phytoformer

Phytoformer predicts plant regulatory signals from DNA sequence using representations learned
by Enformer. It provides workflows for adapting a mammalian-pretrained model to plant genomic
assays and evaluating how those predictions transfer across species.

Use Phytoformer to:

- **Predict regulatory signal** along a reference genome, with per-track BigWig outputs.
- **Fine-tune on plant data** using processed TFRecords and ordered assay metadata.
- **Evaluate cross-species transfer**, including zero-shot predictions and annotation-aware comparisons.
- **Reproduce the manuscript** from recorded datasets, model identities, numerical results and figure sources.

## Installation

```bash
git clone https://github.com/Scrumpis/phytoformer.git
cd phytoformer
```

Scientific workflows use stage-specific Singularity/Apptainer or Docker environments. Follow the
[installation guide](docs/INSTALLATION.md) to select the appropriate runtime and configure input
and output paths. Public image and plant model/data download links are still being finalized;
the guide describes the existing environments and current access options.

## Getting started

If you already have a genome and a compatible checkpoint, start with
[prediction](zero_shot/README.md). You do not need to repeat preprocessing.
To inspect prediction options without loading model weights, set `MODEL_SIF` to your model image:

```bash
export MODEL_SIF=/path/to/verified-model.sif
singularity exec --cleanenv --bind "$PWD:/repo:ro" --pwd /repo \
  "$MODEL_SIF" python zero_shot/run_zero_shot.py --help
```

The prediction guide provides the runnable command and explains the required FASTA, checkpoint,
upstream model snapshot and target/channel order. If your data are already TFRecords, go directly
to [fine-tuning](finetune/README.md).

## Workflows and documentation

- [Prediction and zero-shot evaluation](zero_shot/README.md)
- [Fine-tuning and held-out evaluation](finetune/README.md)
- [Preprocessing sequencing data and signal tracks](preprocess/README.md)
- [Annotation-aware evaluation and signal retrieval](annotation/README.md)
- [Model and data access](docs/DATA_DISTRIBUTION.md)
- [Manuscript reproducibility](reproducibility/README.md)

Each stage describes its inputs, commands and outputs. The [repository map](docs/REPOSITORY_MAP.md)
locates maintained software, frozen manuscript packages and historical material. Developer guidance
and test commands are in [CONTRIBUTING.md](CONTRIBUTING.md).

## Manuscript and citation

The [reproduction guide](reproducibility/README.md) connects manuscript analyses to their numerical
records and figure sources. Citation metadata is maintained in [CITATION.cff](CITATION.cff);
the manuscript citation will be added when available. Record the software commit and model/data
version used in your analysis.

## License

Original Phytoformer software is licensed under [Apache-2.0](LICENSE).
See [NOTICE](NOTICE) and [third-party licensing](docs/LICENSING.md) for dependency and asset terms.

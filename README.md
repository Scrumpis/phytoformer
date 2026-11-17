# Phytoformer

Phytoformer predicts plant regulatory signals from DNA sequence using Enformer representations.
Its workflows support adapting a mammalian-pretrained model to plant genomic assays and evaluating
how those predictions transfer across species.

## What you can do

- **Predict genomic signal tracks** from a reference genome and compatible model, with per-track BigWig output.
- **Fine-tune on plant data** using processed TFRecords, ordered assay targets and held-out splits.
- **Evaluate cross-species transfer** against experimental signal and annotation-aware regions.
- **Reproduce manuscript analyses** using recorded model/data identities, numerical results and figure sources.

## Installation

```bash
git clone https://github.com/Scrumpis/phytoformer.git
cd phytoformer
```

Scientific scripts run in the recorded Singularity/Apptainer or Docker environment for their stage.
The [installation guide](docs/INSTALLATION.md) explains runtime selection and input/output mounts.
Public plant model/data downloads and verified versioned images are still being prepared;
[model and data access](docs/DATA_DISTRIBUTION.md) describes the current artifact inventory.

## Quick start

With a genome and compatible checkpoint, start at [prediction](zero_shot/README.md);
preprocessing is not required. To inspect the interface without loading weights or requiring a GPU,
set `MODEL_SIF` to the identified model environment:

```bash
export MODEL_SIF=/path/to/verified-model.sif
singularity exec --cleanenv --bind "$PWD:/repo:ro" --pwd /repo \
  "$MODEL_SIF" python zero_shot/run_zero_shot.py --help
```

This checks CLI startup; it is not an inference demonstration. The prediction guide gives the
command and required FASTA, checkpoint, upstream snapshot and target order. With your own processed
TFRecords, go directly to [fine-tuning](finetune/README.md).

## Workflows

- [Prediction and zero-shot evaluation](zero_shot/README.md)
- [Plant fine-tuning and held-out evaluation](finetune/README.md)
- [Preprocessing accessions and signal tracks](preprocess/README.md)
- [Annotation-aware evaluation and retrieval](annotation/README.md)
- [Plotting](plots/README.md)

Each stage documents inputs, entry points, outputs and prerequisites. You can enter at the stage
your data support instead of following the entire pipeline.

## Manuscript reproducibility

[Start with the reproduction guide](reproducibility/README.md) to locate each main/Extended Data
figure, its scientific authority, source tables, generating code and external inputs. It distinguishes
saved-record verification, figure rendering, evaluation, inference and preprocessing/training.
The guide provides one current builder per figure, retained numerical sources and independent regional
evaluation, with clear boundaries between saved-source rendering and raw-input recomputation.

## Documentation and development

The [repository map](docs/REPOSITORY_MAP.md) separates maintained software, manuscript records and
supporting records. See [contributing](CONTRIBUTING.md) and [testing](docs/TESTING.md) for development,
and [the task guide](docs/AGENT_GUIDE.md) for code ownership, scientific safeguards and repository skills.

## Citation and license

Use [CITATION.cff](CITATION.cff) for current software citation metadata; the manuscript citation will
be added when available. Record the software commit and model/data version used in your analysis.
Original Phytoformer software is [Apache-2.0](LICENSE). [NOTICE](NOTICE) and
[licensing boundaries](docs/LICENSING.md) describe third-party code, model and asset terms.

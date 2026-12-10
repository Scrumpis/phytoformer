# Phytoformer

Phytoformer is an Enformer-based computational framework for plant regulatory genomics. It supports
transfer learning, fine-tuning and evaluation of sequence-based regulatory predictions across plant species.
The neural-network architecture comes from [Enformer](https://doi.org/10.1038/s41592-021-01252-x),
using Phil Wang’s [enformer-pytorch](https://github.com/lucidrains/enformer-pytorch) implementation.
Phytoformer supplies plant data preparation, model adaptation, inference and manuscript evaluation workflows.

The study evaluates mammalian-to-plant transfer, adaptation to 176 *Arabidopsis thaliana* regulatory
tracks, and transfer to *A. lyrata*. The documented workflows and scientific evidence cover these
species and assay settings.

The manuscript was submitted to bioRxiv on 9 December 2026. Source and the model/data deposit are
public; the v0.2.0 software tag and three versioned container images await publication approval.
See the [release checklist](docs/RELEASE_CHECKLIST.md) for verified status. The preprint identifier
will be linked when available.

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
The public v0.2.0 [Arabidopsis model/data record](https://doi.org/10.5281/zenodo.20388787) identifies
`athaliana_176.pth`, the ordered 176-target definitions and processed train/validation/test TFRecords.
See [model/data installation](docs/INSTALLATION.md#arabidopsis-model-and-dataset) for filenames,
checksums and extraction instructions. Download the [checkpoint](https://zenodo.org/api/records/20388787/files/athaliana_176.pth/content)
and [processed dataset](https://zenodo.org/api/records/20388787/files/phytoformer-v0.2.0-athaliana-dataset.tar.gz/content)
from that record.

[Docker images and usage](containers/README.md): `scrumpis/enformer-pytorch:v0.2.0` for prediction/training,
`scrumpis/basenji-preprocess:v0.2.0` for raw-data processing, and optional `scrumpis/geoquery:v0.2.0`
for metadata acquisition. The container guide identifies release validation and platform support.

## Quick start

With a genome and compatible checkpoint, start at [prediction](zero_shot/README.md);
preprocessing is not required. Inspect the versioned model interface without loading weights
or requiring a GPU:

```bash
docker run --rm --network none --entrypoint python -v "$PWD:/repo:ro" -w /repo \
  scrumpis/enformer-pytorch:v0.2.0 -B zero_shot/run_zero_shot.py --help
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
Each figure entry documents its required inputs, demonstrated reproduction and remaining external dependencies.

## Documentation and development

The [repository map](docs/REPOSITORY_MAP.md) separates maintained software, manuscript records and
supporting records. See [contributing](CONTRIBUTING.md) and [testing](docs/TESTING.md) for development,
and [the task guide](docs/AGENT_GUIDE.md) for code ownership, scientific safeguards and repository skills.

## Citation and license

Use [CITATION.cff](CITATION.cff) for software citation metadata and cite the
[checkpoint/dataset DOI](https://doi.org/10.5281/zenodo.20388787) separately. Record the software version
and model/data identities used in your analysis. Publication links are maintained on the live default
branch; adding bioRxiv or journal DOIs does not require a new software release.
Original Phytoformer software is [Apache-2.0](LICENSE). [NOTICE](NOTICE) and
[licensing boundaries](docs/LICENSING.md) describe third-party code, model and asset terms.

<div align="center">

# Phytoformer

**A species-agnostic framework for sequence-based regulatory genomics**

[![CI](https://github.com/Scrumpis/phytoformer/actions/workflows/source-checks.yml/badge.svg?branch=main)](https://github.com/Scrumpis/phytoformer/actions/workflows/source-checks.yml) [![bioRxiv preprint](https://img.shields.io/badge/bioRxiv-preprint-b31b1b.svg)](https://www.biorxiv.org/content/10.64898/2026.12.09.772491v1) [![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-315c88.svg)](LICENSE) [![Releases](https://img.shields.io/badge/Releases-GitHub-526173.svg)](https://github.com/Scrumpis/phytoformer/releases)

[![Software DOI: 10.5281/zenodo.25078369](https://img.shields.io/badge/Software_DOI-10.5281%2Fzenodo.25078369-blue)](https://doi.org/10.5281/zenodo.25078369) [![Model/data DOI: 10.5281/zenodo.20388787](https://img.shields.io/badge/Model%2Fdata_DOI-10.5281%2Fzenodo.20388787-blue)](https://doi.org/10.5281/zenodo.20388787)

**[Quick start](#quick-start)** · **[Installation](docs/INSTALLATION.md)** · **[Workflows](#workflows)** · **[Reproduce the manuscript](reproducibility/README.md)**

</div>

Turn genomic sequences into regulatory signal tracks. Phytoformer connects functional-genomics data
preparation, pretrained model inference, fine-tuning and quantitative evaluation around
[Enformer](https://doi.org/10.1038/s41592-021-01252-x). Start with the inputs you already have:
a compatible checkpoint and reference genome are enough for prediction.

The framework accepts genomes and assay targets from different species. Our study demonstrates
mammalian-to-plant transfer, adaptation to **176 Arabidopsis regulatory tracks**, and application to
*A. lyrata*. These are the experimentally demonstrated applications of the species-agnostic workflow.

![Phytoformer workflow: enter with a genome and checkpoint for prediction, or prepare experimental data and fine-tune before prediction.](docs/assets/workflow.svg)

## Quick start

Run **real pretrained inference on CPU** for one supplied genomic window. This example uses two
human DNase outputs on a plant sequence: no training and no manuscript dataset required.

```bash
git clone https://github.com/Scrumpis/phytoformer.git
cd phytoformer
export DEMO="$PWD/../phytoformer-demo"
export IMAGE='scrumpis/enformer-pytorch@sha256:3a3760c9db97b821bc1c12f19846339df787e6863c7cb8d01a81ff529c56a810'
mkdir -p "$DEMO"
python3 examples/zero_shot/example.py --download-model "$DEMO/model"
docker run --rm --network none --entrypoint python \
  -e OMP_NUM_THREADS=2 -e MKL_NUM_THREADS=2 -e OPENBLAS_NUM_THREADS=2 \
  -v "$PWD:/work:ro" -v "$DEMO:/data" -w /work "$IMAGE" \
  -B zero_shot/run_zero_shot.py --use-base-enformer --base-head human \
  --base-model /data/model --targets examples/zero_shot/targets.tsv \
  --fasta examples/zero_shot/sequence.fa --outdir /data/predictions \
  --device cpu --dtype fp32 --batch-windows 1
```

The result is **two BigWig tracks, each with 896 predictions at 128-bp resolution**, plus
`preds_list.tsv`. The first run downloads about 1 GB of pretrained weights and the runtime image;
several GB of RAM are needed. The [complete example](examples/zero_shot/README.md) includes output
verification, the sequence's genomic coordinates, Apptainer/Singularity commands and an optional GPU route.

## Workflows

| Your starting point | What Phytoformer does | Guide |
|---|---|---|
| Genome + compatible checkpoint | Zero-shot or adapted-model prediction → genomic signal tracks | [Prediction](zero_shot/README.md) |
| Public accessions, reads or experimental tracks | Metadata curation, alignment, coverage processing and model-ready TFRecords | [Data preparation](preprocess/README.md) |
| TFRecords + ordered targets | Fine-tune a pretrained model; select and evaluate on held-out splits | [Fine-tuning](finetune/README.md) |
| Predictions + observations or annotations | Correlation, signal calibration and regulatory-region evaluation | [Evaluation](annotation/README.md) |
| Manuscript inputs and saved results | Regenerate numerical summaries and current main/Extended Data figures | [Reproducibility](reproducibility/README.md) |

## Models and data

The [Arabidopsis model/data deposit](https://doi.org/10.5281/zenodo.20388787) provides:

- [**Full 176-track checkpoint**](https://zenodo.org/api/records/20388787/files/athaliana_176.pth/content):
  `athaliana_176.pth`, for prediction with the Arabidopsis output head.
- [**Processed training dataset**](https://zenodo.org/api/records/20388787/files/phytoformer-v0.2.0-athaliana-dataset.tar.gz/content):
  ordered targets, genomic splits and train/validation/test TFRecords.

[Model/data installation](docs/DATA_DISTRIBUTION.md) gives checksums, extraction instructions and
required companion inputs. The zero-shot example uses the separate public
[EleutherAI Enformer initialization](https://huggingface.co/EleutherAI/enformer-official-rough).

## Containers

Install only the environments your task needs. Images are Linux amd64; Docker and
Apptainer/Singularity use the same registry sources.

| Container | Use it for | Published image |
|---|---|---|
| [enformer-pytorch](https://hub.docker.com/r/scrumpis/enformer-pytorch) | Prediction, fine-tuning, evaluation and Python figures | `scrumpis/enformer-pytorch:v0.2.0` |
| [basenji-preprocess](https://hub.docker.com/r/scrumpis/basenji-preprocess) | Read alignment, signal tracks and TFRecord generation | `scrumpis/basenji-preprocess:v0.2.0` |
| [geoquery](https://hub.docker.com/r/scrumpis/geoquery) | Optional GEO metadata retrieval | `scrumpis/geoquery:v0.2.0` |
| [phytoformer-plots](https://hub.docker.com/r/scrumpis/phytoformer-plots) | R manuscript figures and genomic-track plotting | `scrumpis/phytoformer-plots:v0.2.0` |

[Container guide](containers/README.md): immutable image references, HPC mounts, build recipes,
and the external font requirements for manuscript plotting. Prediction does not require the
preprocessing, metadata or R plotting images.

## Reproduce the manuscript

The [reproduction guide](reproducibility/README.md) identifies the inputs, generating code,
commands and expected results for every main and Extended Data figure. Maintained sources and
canonical outputs live together under `reproducibility/figures/`; model/data identities and independent
numerical validations accompany the scientific protocols.

## Citation and acknowledgments

**Manuscript:** Johnson, N. A., Bernhofer, M., Islamovic, E., VanBuren, R., Conner, J. K., Jiang, N., Murphy, B. P., & Patterson, E. L. (2026). [*Mammalian gene regulatory information transfers to plants through deep learning*](https://www.biorxiv.org/content/10.64898/2026.12.09.772491v1). bioRxiv, version 1 (posted December 10, 2026). [doi:10.64898/2026.12.09.772491](https://doi.org/10.64898/2026.12.09.772491).

**Software DOI:** Johnson, N. A. (2026). *Phytoformer* (v0.2.0) [Computer software]. Zenodo.
[10.5281/zenodo.25078369](https://doi.org/10.5281/zenodo.25078369). Machine-readable citation: [CITATION.cff](CITATION.cff).
The [concept DOI, 10.5281/zenodo.25078368](https://doi.org/10.5281/zenodo.25078368), identifies all
software versions; use the version-specific DOI above to cite v0.2.0.

**Model/data DOI:** cite [10.5281/zenodo.20388787](https://doi.org/10.5281/zenodo.20388787)
when using the deposited checkpoint or processed dataset. This record is distinct from the manuscript
and software archives.

Phytoformer builds on [Enformer](https://doi.org/10.1038/s41592-021-01252-x) by Avsec and colleagues,
Phil Wang's [enformer-pytorch](https://github.com/lucidrains/enformer-pytorch), the
[EleutherAI weight port](https://huggingface.co/EleutherAI/enformer-official-rough), and
[Calico's Basenji](https://github.com/calico/basenji) preprocessing tools.
Original software is [Apache-2.0](LICENSE); component-specific attribution and model/data terms are
in [NOTICE](NOTICE) and [licensing](docs/LICENSING.md).

[Contributing](CONTRIBUTING.md) · [Testing](docs/TESTING.md) · [Repository map](docs/REPOSITORY_MAP.md) · [Agent guide](docs/AGENT_GUIDE.md)

# Phytoformer

Phytoformer adapts mammalian Enformer representations to plant regulatory signal prediction.
Use it to predict genomic signal tracks, fine-tune on processed plant data, and evaluate transfer
across species. Workflows remain organized by stage; enter at the stage your data support.

The initial [distribution scope](docs/PUBLIC_DISTRIBUTION.md) is source and existing reproduction
records. Model/data deposits and built container images are separate distributions.

| Your starting point | Start here |
|---|---|
| Genome and compatible pretrained checkpoint | [Zero-shot prediction and evaluation](zero_shot/README.md) |
| Processed TFRecords and ordered target metadata | [Fine-tuning](finetune/README.md) |
| Sequencing accessions or signal BigWigs | [Preprocessing](preprocess/README.md) |
| Predicted and experimental tracks | [Annotation and signal retrieval](annotation/README.md) |
| Manuscript results or figure source tables | [Manuscript reproduction](reproducibility/README.md) |

[Installation](docs/INSTALLATION.md) explains the supported container route and current limitations.
The validated local runtimes are not yet bound to a verified public image download contract.
No `pip install phytoformer` distribution is claimed. The stage scripts are the supported interfaces;
a scientist with processed data can start directly with prediction or fine-tuning.

The owner confirms that the [data/model Zenodo record](https://doi.org/10.5281/zenodo.20388787)
is currently private and plans to open it with GitHub at preprint submission. Its downloadable inventory
is not yet independently verified. See [artifact identities and distribution plan](docs/DATA_DISTRIBUTION.md).
The recommended plant checkpoint is the validation-selected full176 seed42 model, SHA-256
`52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`.

For CPU-only source checks, with Python 3.11+ and Bash:

```bash
python -B tools/check_release_source.py
python -B tools/verify_release_artifacts.py --validate-manifest
python -B -m unittest discover -s tests/release_checks -v
```

These commands need no weights, GPU, scientific packages, or private dataset. See [testing](docs/TESTING.md)
for the separate scientific/container checks and [contributing](CONTRIBUTING.md) before changing code.

The [scientific manifest](CANONICAL_SCIENTIFIC_MANIFEST.json) is the sole panel authority.
Current Fig. 3 is the November 12 freeze; current ED1/2/3/4/6 are November 14 freezes.
Fig. 3a/b and annotation-aware Fig. 3c retain distinct prediction generations.
[Repository map](docs/REPOSITORY_MAP.md) distinguishes reusable software, manuscript packages,
research, and preserved history. Frozen results are not regenerated in place.

Original software is [Apache-2.0](LICENSE), approved by the owner on November 14, 2026.
[NOTICE](NOTICE) and [licensing boundaries](docs/LICENSING.md) describe third-party code,
fonts, data and model obligations. Citation metadata is in [CITATION.cff](CITATION.cff);
use a verified version DOI when the private record is opened. No public software release tag is asserted.

Release preparation and remaining gates: [report](docs/release_preparation_20261114/PUBLIC_RELEASE_GATE.md).

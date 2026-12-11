# Repository map

| Purpose | Owner / entry point |
|---|---|
| Genome prediction and zero-shot evaluation | [zero_shot](../zero_shot/README.md) |
| Training, fine-tuning and held-out evaluation | [finetune](../finetune/README.md) |
| Metadata, signal and TFRecord construction | [preprocess](../preprocess/README.md) |
| Annotation and retrieval metrics | [annotation](../annotation/README.md) |
| General-purpose plots | [plots](../plots/README.md) |
| Exact current paper identities, builders and scientific inputs | [reproducibility](../reproducibility/README.md), [manifest](../reproducibility/manifest.json) |
| Reviewed supporting numerical records | [reproducibility/results](../reproducibility/results/RECORD_MANIFEST.json) |
| Training/evaluation protocols and scientific controls | [reproducibility/protocols](../reproducibility/protocols/README.md) |
| Additional reproducible experiments | [reproducibility/experiments](../reproducibility/experiments) |
| Published environments and build workflows | [containers](../containers/README.md) |
| Tests and developer rules | [testing](TESTING.md), [AGENTS](../AGENTS.md) |

Canonical figure packages have one owner under `reproducibility/figures/`; `reference/` files are
canonical outputs, not executable intermediates. `data/` holds compact rendering inputs.
Shared calculations are called rather than copied into figure packages.

Original execution paths inside scientific provenance are identifiers, not current entry points.
Use explicit input arguments and checksum inventories. Temporary validation results, debugging,
release preparation and agent records belong outside tracked source; Git preserves development history.

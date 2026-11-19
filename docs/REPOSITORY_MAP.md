# Repository map

| Purpose | Owner / entry point |
|---|---|
| Genome prediction and zero-shot evaluation | [zero_shot](../zero_shot/README.md) |
| Training, fine-tuning and held-out evaluation | [finetune](../finetune/README.md) |
| Metadata, signal and TFRecord construction | [preprocess](../preprocess/README.md) |
| Annotation and retrieval metrics | [annotation](../annotation/README.md) |
| General-purpose plots | [plots](../plots/README.md) |
| Exact current paper identities, builders and scientific inputs | [reproducibility](../reproducibility/README.md), [manifest](../reproducibility/manifest.json) |
| Reviewed supporting numerical records | [reproducibility/records/20261022](../reproducibility/records/20261022/RECORD_MANIFEST.json) |
| Training/evaluation protocols and scientific controls | [reproducibility/protocols](../reproducibility/protocols/README.md) |
| Additional reproducible experiments | [reproducibility/experiments](../reproducibility/experiments) |
| Image build candidates | [containers](../containers/README.md) |
| Tests and developer rules | [testing](TESTING.md), [AGENTS](../AGENTS.md) |

Canonical figure packages have one owner under `reproducibility/figures/`; `reference/` files are
immutable approved outputs, not executable intermediates. `data/` holds compact rendering inputs.
Shared calculations are called rather than copied into figure packages.

Superseded figures, typography audits, migration machinery, failed experiments and development
journals were removed from the current source tree after independent archival verification.
They remain recoverable privately and in earlier Git history; this cleanup does not rewrite history.
No root compatibility aliases are needed. Old `analysis_records/`, `research/experiments/`, `revalidation/`, `manuscript/`, `audit/`, `archive/` and `triage/` paths
are retired. Use the current manifest rather than restoring historical aliases on an HPC checkout.
Original execution-time paths inside frozen source/provenance records are historical identifiers;
current commands resolve external files through explicit arguments and checksum inventories.

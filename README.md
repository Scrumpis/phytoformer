# Phytoformer

Phytoformer adapts mammalian Enformer representations to plant regulatory signal prediction.
This research checkout contains manuscript workflows, reusable software, and preserved experimental history.

Start with [repository map](docs/REPOSITORY_MAP.md), [manuscript reproduction](docs/MANUSCRIPT_REPRODUCTION.md),
and [scientific status](docs/SCIENTIFIC_STATUS.md). Agents should read [AGENTS.md](AGENTS.md)
and [agent guide](docs/AGENT_GUIDE.md).

The [scientific manifest](CANONICAL_SCIENTIFIC_MANIFEST.json) binds approved panel data,
models, checkpoints and artwork. Figures 1 and 2 are frozen; Figure 3 is an **unfrozen v16 candidate**.
Historical manifest statements that the current manuscript is unavailable are superseded by the
[2026-10-23 draft reconciliation](docs/PUBLICATION_READINESS.md).

| Task | Implementation / instructions |
|---|---|
| Prepare signal tracks and leakage-safe TFRecords | [preprocess](preprocess/README.md) |
| Fine-tune plant heads | `finetune/finetune_enformer.py` |
| Strict held-out checkpoint evaluation | `revalidation/evaluate_publication_checkpoint.py` |
| Predict another genome | `zero_shot/run_zero_shot.py` |
| Compare predicted and observed tracks | `zero_shot/eval_zero_shot.py` |
| Reproduce manuscript panels | [reproduction guide](docs/MANUSCRIPT_REPRODUCTION.md) |
| H2A.Z / seed-repeat research | `research/experiments/` and [reviewed results](CURRENT_ANALYSIS_RESULTS.md) |

Use the recorded containers, not a newly resolved environment. Build recipes remain at
`zero_shot/docker/Dockerfile`, `preprocess/docker/basenji-preprocess/Dockerfile`, and `plots/Dockerfile`;
recorded hardware/packages are in `reproducibility/`. These recipes are not substitutes for
historical image hashes. Local HPC paths are in ignored `PUBLICATION_PATHS.local.yaml`.
See the [command ledger](revalidation/PUBLICATION_COMMAND_LEDGER.md) for recorded Singularity usage.
No checkpoint or raw-data download is needed for structural checks:

```bash
python tools/validate_repository_structure.py
python analysis_records/20261022/verify_record.py
# In the existing scientific environment:
python -m pytest -m "not hpc" tests/publication_readiness tests/h2az_only tests/reorganization tests/integration
```

Tests establish bounded contracts, not biological validity. Full reproduction needs the original
references, target tracks, TFRecords, model weights and containers; their availability is recorded in
the reproduction guide. Do not rerun writing workflows into frozen output directories.

Earlier paths are relative compatibility symlinks; physical ownership is described in the map.
No source or scientific artifact was intentionally deleted. See [reorganization report](docs/REORGANIZATION_REPORT.md)
for byte-level accounting and [release blockers](docs/PUBLICATION_READINESS.md).

Post-reorganization review: [final integration audit](docs/FINAL_INTEGRATION_AUDIT.md).
Portable structural checks exclude explicitly inventoried local artifacts; use
`python tools/validate_repository_structure.py --include-local-artifacts` to verify them in this full worktree.

Integration does not confer publication or redistribution approval. Figure3 draft statistics still
require reconciliation; licensing, bundled Arial font rights and external artifact deposition remain
release blockers. A Git archive currently includes those fonts. Do not use a repository archive as a
public release package before resolving the [release limitations](docs/FINAL_INTEGRATION_AUDIT.md).

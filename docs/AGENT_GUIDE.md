# Developer and agent task guide

Read [AGENTS.md](../AGENTS.md) and select a workflow from the [repository map](REPOSITORY_MAP.md).
The same source and review rules apply to human contributors and coding agents. No chronological
publication log or provider-specific installation is required to understand the project.

## Find the implementation

| Task | Maintained entry point / contract |
|---|---|
| Inference and terminal geometry | `zero_shot/run_zero_shot.py`; tests in `tests/publication_readiness/` |
| Training and held-out evaluation | `finetune/finetune_enformer.py`, `eval_enformer.py`, `training_utils.py` |
| Metadata, coverage and TFRecords | `preprocess/scripts/` and its recorded Basenji runtime |
| Signal retrieval and annotation metrics | `annotation/`; manuscript regional AP has its own named audit producer |
| New public plots | `plots/run_public_plot.R`; frozen builders remain in manuscript packages |
| Source layout and historical paths | `tools/validate_repository_structure.py`, `tools/legacy_paths.py` |

For a new model implementation, first identify the stage's input/target/output contracts and add an
explicit adapter beside that stage's maintained code. Keep model-specific context width, crop, bins,
head activation and checkpoint format explicit. Do not change the existing implementation or introduce
a packaging hierarchy merely to anticipate another model. No additional architecture is implemented here.

## Scientific review

Trace a named claim through assembly, coordinates, split population, preprocessing, target order,
model/head/checkpoint, metric and source artwork before changing it. Validate separation at the full
input-context width. Test crop/bin orientation, reverse-complement augmentation/TTA, chromosome
names, constant/nonfinite tracks, strict loading and a single intended activation. Distinguish pooled
correlations, per-track summaries and replicate-level uncertainty. A. lyrata label-guided channel
selection is target-species adaptation of selection even when weights are zero-shot.

[Manuscript reproduction](../reproducibility/README.md) identifies current approvals and old lineages.
Figure3's November12 freeze and the November14 ED freezes supersede older explanatory Markdown;
the scratch-comparison directory historically named ED2 is current ED5. Preserve scientific JSON,
SHA inventories, original/corrected prediction grids and frozen source bytes. When a historical script
needs root paths, use [explicit compatibility](LEGACY_PATHS.md) in a disposable copy, never the original
scientific workspace. Some renderers write beside inputs; output arguments alone do not protect them.

## Execution and tests

Follow [container execution](CONTAINER_EXECUTION.md) and the stage README before importing scientific
code or even requesting a heavyweight CLI's help. Use the provenance-matched SIF on HPC or its verified
OCI counterpart; missing runtimes are a reported boundary, not permission to build an unrelated host
environment. Frozen SIF smoke evidence does not validate newly built release candidates.

For source/path work run the [dataset-free checks](TESTING.md). For a scientific change, audit first
unless implementation is explicitly authorized, state expected behavior independently, add a detecting
test, then run narrow and broader checks in the proper runtime. Report actual results and external
data/GPU/container requirements separately; saved outputs are not independent reproduction evidence.

## Task-specific skills and records

Skills are ordinary repository files; load the appropriate one directly:

- [Usage](../skills/phytoformer-usage/SKILL.md)
- [Development](../skills/phytoformer-development/SKILL.md)
- [Reproduction](../skills/phytoformer-reproduction/SKILL.md)
- [Audit](../skills/phytoformer-audit/SKILL.md)
- [Challenge/negative controls](../skills/phytoformer-challenge/SKILL.md)

File/frontmatter validation does not claim automatic client discovery. No changes to `.agents/`,
`.codex/`, client settings or global packages are needed for manual use.

Document durable interfaces and scientific decisions in their owned guides/approved records. Keep
transient task reports, private paths and credentials in ignored local storage. The complete local
development journal was preserved privately; its previously committed bytes are retained as a
[historical journal](reorganization/historical_root/PUBLICATION_STATUS.md), not an active authority or
mandatory task log. Do not append new tasks to that frozen historical document.

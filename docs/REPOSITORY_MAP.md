# Repository map

## Start with your data

- Genome and compatible model → [prediction](../zero_shot/README.md).
- Processed TFRecords and ordered targets → [fine-tuning](../finetune/README.md).
- Sequencing accessions or signal tracks → [preprocessing](../preprocess/README.md).
- Predicted/observed tracks → [annotation-aware evaluation](../annotation/README.md).
- A manuscript panel or saved result → [reproducibility](../reproducibility/README.md).

The root contains the project homepage, license/citation, contributor/agent guidance and source
configuration. Scientific authority and development history have their own locations below.

## Ownership and authority

| Location | Purpose |
|---|---|
| `preprocess/`, `zero_shot/`, `finetune/`, `annotation/` | Maintained stage interfaces; enter independently |
| `plots/` | Public plotting wrapper and preserved historical plotting components |
| `reproducibility/manifests/` | Single cross-figure authority, hash-bound component contracts and artifact inventories |
| `manuscript/` | Frozen main/Extended Data packages, source tables/code and required parent generations |
| `analysis_records/20261022/` | Reviewed additional-analysis index and 72 portable numerical/provenance records |
| `research/experiments/` | Study implementations and run records; not automatic manuscript approval |
| `revalidation/` | Evaluation/control workflows and investigations of mixed age; follow a named panel's provenance |
| `audit/`, `publication_audit/` | Scientific evidence and validation history; not ordinary user entry points |
| `archive/deprecated/artwork/` | Earlier artwork packages, including dependencies of frozen builders |
| `archive/generated/root/` | Historical execution logs |
| `triage/unknown/` | Unpromoted historical implementations/launchers; not supported defaults |
| `containers/` and stage Dockerfiles | Workflow-to-environment mapping and candidate source recipes |
| `tests/`, `tools/`, `skills/` | Regression tests, maintenance utilities and task guidance |
| `docs/reorganization/historical_root/` | Earlier explanations, audits and previously committed development journal |

[The scientific manifest](../reproducibility/manifests/CANONICAL_SCIENTIFIC_MANIFEST.json) is the
cross-figure authority. The Figure1 and historically named ED2 JSONs are component contracts; the
latter now supplies current ED5. Old Markdown descriptions are retained as dated evidence and do not
override the current November12 Figure3 / November14 Extended Data selections.

## Historical paths

No root aliases or scientific/log records are required in the default checkout. The
[location crosswalk](reorganization/retired_root_aliases.json) maps old names to physical locations
without changing scientific bytes or recorded execution-time paths. It supplements the original
file-level `moves.json`; it is not another scientific manifest.

Maintained source tools resolve locations directly. Frozen source can still expect root filenames:
follow [legacy/HPC migration](LEGACY_PATHS.md) in a separate reproduction copy. Unknown external HPC
callers have not been migrated. Preserve older generations whenever a selected builder depends on them.
The [agent guide](AGENT_GUIDE.md) gives task routing without requiring the historical journal.

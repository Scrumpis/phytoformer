# Repository map

## Start with a workflow

- `zero_shot/`: sequence-based prediction and comparison with observed signal.
- `finetune/`: fitting and evaluation on prepared plant TFRecords.
- `preprocess/`: metadata, coverage, target construction and dataset preparation.
- `annotation/`: annotation-aware evaluation and signal retrieval.
- `reproducibility/`: manuscript navigation, artifact identities and reproduction levels.

The root holds project documentation, configuration and scientific authority/index files.
These authority files remain byte-identical: their historical recorded paths must be interpreted
with the [location crosswalk](reorganization/retired_root_aliases.json), not rewritten as new results.

## Physical locations

| Location | Purpose |
|---|---|
| `manuscript/` | Frozen main/Extended Data figures, exact sources, tables and required parent generations |
| `analysis_records/20261022/` | Portable hash-bound numerical/provenance records |
| `research/experiments/` | Supplementary H2A.Z and seed-repeat code and preserved run records |
| `plots/` | Shared plotting components and the public plotting wrapper |
| `revalidation/` | Evaluation/control workflows and preserved investigations; use the named panel's provenance |
| `audit/`, `publication_audit/` | Scientific evidence and validation records; not default software entry points |
| `archive/deprecated/artwork/` | Historical artwork packages, including dependencies of frozen builders |
| `archive/generated/root/` | Preserved historical execution logs |
| `triage/unknown/` | Unpromoted historical implementations and launchers; not recommended user workflows |
| `containers/` and stage Dockerfiles | Environment mapping and source build recipes |
| `tests/`, `tools/`, `skills/` | Regression tests, repository maintenance and agent guidance |
| `docs/reorganization/historical_root/` | Former root scientific audit documents |

Do not delete earlier figure generations merely because they are superseded: current builders can
depend on their exact tables, geometry or source artwork. The scientific manifest identifies current
panels; the [reproduction guide](../reproducibility/README.md) documents original/corrected lineages.

## Root-alias retirement

The former root had 92 tracked entries, including 47 directory and 4 launcher symbolic links.
Those 51 compatibility links are removed from the default checkout; their targets are retained.
Two audit documents were relocated byte-for-byte; the internal HPC audit prompt is preserved
privately and in unchanged history. The default tree has 38 root entries with no root symlinks.
`PUBLICATION_STATUS.md` remains at the root to preserve the existing local work/logging contract.

Maintained imports/tests use physical paths. Frozen source and registry hashes are unchanged;
older scripts retain their execution-time path spellings. Use [legacy/HPC migration](LEGACY_PATHS.md)
for path resolution or explicit alias restoration in a disposable reproduction copy.
`docs/reorganization/moves.json` remains the original file-level historical record; the new retirement
registry supplements it. It does not replace the scientific authority or hide missing data.

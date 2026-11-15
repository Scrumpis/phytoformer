# Repository map

| Physical location | Purpose |
|---|---|
| `manuscript/extended_data_figures_2_3_4_6_canonical_20261114/` | Frozen current-manuscript ED2/3/4/6 formatting, exact approved exports and source |
| `manuscript/extended_data_figure1_canonical_20261114/` | Frozen author-approved cropped ED1 workflow, reusable vector builder and hashes |
| `manuscript/figure1_canonical_20261004/` | Frozen Figure 1, exact source tables, code and hashes |
| `manuscript/figure2_canonical_20261012/` | Frozen recovered Figure 2 with scratch overlay |
| `manuscript/extended_data_figure2_canonical_20261004/` | Frozen paired scratch/fine-tuning comparison |
| `manuscript/figure3_canonical_20261112/` | Current approved Fig.3: historical a/b and final annotation-aware AP c |
| `manuscript/figure3_candidate_v22/` | Preserved earlier approved enrichment artwork; historical, not current submission |
| `manuscript/figure3_candidate_v17/`–`v21/` | Preserved parent build chain for v22; intermediate presentation revisions, not separate scientific authorities |
| `manuscript/publication_tables_20260910/` | Target and paired-model supplementary tables |
| `manuscript/publication_controls/` | Canonical scratch control evidence |
| `research/experiments/` | H2A.Z and full176 seed-repeat implementations and local run evidence |
| `archive/deprecated/artwork/` | Earlier presentation packages, including predecessors used by builds |
| `archive/generated/root/` | Preserved root execution logs and incidental R plot |
| `triage/unknown/` | Unpromoted dev implementations, launchers, earlier controls/provenance |
| `finetune/`, `zero_shot/`, `preprocess/`, `annotation/` | Reusable training, inference, preprocessing and scoring |
| `plots/` | Shared themes and figure components; frozen packages bind exact versions |
| `revalidation/` | Validation/corrected workflow infrastructure, plus historical investigations |
| `audit/`, `publication_audit/` | Audits and provenance, not automatically current pipeline defaults |
| `analysis_records/20261022/` | Portable, hash-bound reviewed numerical records |
| `tests/` | CPU unit/integration/scientific contract tests |
| `reproducibility/` | Current manuscript navigation, reproduction levels, artifact manifest and historical runtime records |
| `containers/` and component Dockerfiles | Release image map; recipes retained in working build contexts |
| `skills/`, `tools/`, `docs/` | Agent workflows, maintenance checks and documentation |

Root authority/status files stay available to existing tools. Relocated names are compatibility
symlinks, not duplicate implementations. The root therefore retains visible historical aliases;
removing them is deferred until external/HPC callers migrate. `docs/reorganization/moves.json`
is the exhaustive file-level mapping; `move_plan.json` records directory decisions.

The old `manuscript/figure2_canonical_20261004/` package remains generation-time provenance
for component contracts; October 12 is the current artwork. Containers are kept with their existing
build contexts rather than moved into a new build system. There is no new package/API or invented CLI.

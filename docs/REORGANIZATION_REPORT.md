# Repository reorganization report — 23 October 2026

Starting/current branch `publication-audit-hpc`; commit `f678cc4c16814d051f9d3cfc4839ee97f09236c1`.
No staging, commit, branch change, push, merge, external mutation or cluster submission.

## Scope and preservation

Inventoried **4693 files**, including tracked/untracked/ignored content (~24GB worktree excluding Git).
Protected `.git`, `.agents`, `.aws`, `.codex` internals were excluded; no symlink-directory traversal.
`inventory.json` records original path, physical destination, bytes, SHA256, Git tracking status,
classification and evidence. `original_git_status*.txt` and `original_git_identity.json` precede moves.
All six pre-existing modified files remain unchanged by this task; their binary Git diff is preserved
in `preexisting_user_changes.diff`. Untracked and ignored scientific content was retained.

**69 relocations /3074 files** physically moved. Immediately after moves, every moved regular file
matched its original byte size and SHA256. After testing, all moved scientific files still pass byte
checks except seven explicitly recorded path-only source repairs, whose original bytes are preserved.
Thirty-three Python bytecode caches are regenerable and excluded from the post-test hash contract;
the first post-test hash check correctly exposed regenerated cache bytes and failed. No raw data,
checkpoint, source, result table or figure was intentionally deleted. Existing Figure3 validator writes
its validation.json; the retained bytes still satisfy the relocation hash check.

**812 pre-existing source files** were separately rehashed: only the seven documented path repairs
changed. These locate the shared repository/snapshot root for relocated research scripts and active
Figure3 build/validation. No training/scoring/preprocessing algorithm, precision, CLI or schema changed.
`content_changes.json` records before/after hashes and recoverable originals. Root guidance was
consolidated with verbatim originals retained; three component README banners route historical
examples to the current reproduction guide. Documentation originals and edits are recorded separately.

## Classification and actual structure

The manifest was reconciled with current packages, available run configs/logs, current-result registry,
recent Git history and the newly accessible adjacent manuscript PDF. Current figure tables/selected
checkpoint are preserved; filenames or modification dates alone were not used to promote science.
Earlier presentation packages are deprecated **as presentations**, not discarded scientific evidence.
Former dev code and unpromoted launchers/controls are conservatively unknown. Shared software,
container build contexts, tests and mixed-age audit infrastructure remain in place.

Physical ownership is in `docs/REPOSITORY_MAP.md`. All old paths are relative compatibility aliases.
This preserves hash-bound historical/absolute HPC references and prevents duplicate implementations,
but means root aliases remain visible. A fully minimal root and portable execution of every historical
builder are deferred: archived builders should run in an original-layout copy; current entry points
have tested root repairs. Do not mistake compatibility names for canonical status.

Five short repository skills are validated under `skills/`; preferred `.agents/skills/` installation
is blocked by the explicit read-only permission rule. No bypass was attempted. Manual agent loading
is documented. No licensing terms or unsupported CLI operations were invented.

Classification counts (file-level evidence, not automatic executable promotion):

| Classification | Files |
|---|---:|
| current research | 525 |
| deprecated presentation | 1501 |
| generated or local metadata | 99 |
| generated provenance | 15 |
| manuscript candidate | 31 |
| manuscript provenance | 160 |
| manuscript support | 181 |
| mixed-age validation evidence | 1105 |
| retained evidence | 15 |
| reviewed research record | 76 |
| shared infrastructure | 164 |
| unknown | 821 |

## Complete relocation decisions

The table lists every directory/file relocation operation. The exhaustive **3074-file** mapping,
including hashes and rationale, is `docs/reorganization/moves.json`; there are no unrecorded moves.

| Original path | Physical destination | Status |
|---|---|---|
| `.basenji_data.16486735.err` | `archive/generated/root/.basenji_data.16486735.err` | generated provenance |
| `.basenji_data.16486735.out` | `archive/generated/root/.basenji_data.16486735.out` | generated provenance |
| `FIG1_OBSERVED_VS_NULL_STATS_20261001` | `triage/unknown/FIG1_OBSERVED_VS_NULL_STATS_20261001` | unknown |
| `PRE_TOUCH_PROVENANCE_AUDIT_20260928` | `triage/unknown/PRE_TOUCH_PROVENANCE_AUDIT_20260928` | unknown |
| `Rplots.pdf` | `archive/generated/root/Rplots.pdf` | generated provenance |
| `annotation/dev` | `triage/unknown/annotation/dev` | unknown |
| `experiments` | `research/experiments` | current research |
| `finetune/dev` | `triage/unknown/finetune/dev` | unknown |
| `publication_controls` | `manuscript/publication_controls` | manuscript support |
| `publication_controls_20260727` | `triage/unknown/publication_controls_20260727` | unknown |
| `publication_figures_20260910_scratch_comparison` | `archive/deprecated/artwork/publication_figures_20260910_scratch_comparison` | deprecated presentation |
| `publication_figures_20260914_fig1_collaborator_v1` | `archive/deprecated/artwork/publication_figures_20260914_fig1_collaborator_v1` | deprecated presentation |
| `publication_figures_20260923_fig1c_comparison_v1` | `archive/deprecated/artwork/publication_figures_20260923_fig1c_comparison_v1` | deprecated presentation |
| `publication_figures_20260923_fig1c_dots_summary_v1` | `archive/deprecated/artwork/publication_figures_20260923_fig1c_dots_summary_v1` | deprecated presentation |
| `publication_figures_20260923_fig1c_dots_v1` | `archive/deprecated/artwork/publication_figures_20260923_fig1c_dots_v1` | deprecated presentation |
| `publication_figures_20260923_fig1c_fixed_strips_v1` | `archive/deprecated/artwork/publication_figures_20260923_fig1c_fixed_strips_v1` | deprecated presentation |
| `publication_figures_20260923_fig1c_horizontal_v1` | `archive/deprecated/artwork/publication_figures_20260923_fig1c_horizontal_v1` | deprecated presentation |
| `publication_figures_20260923_fig1c_matrix_v1` | `archive/deprecated/artwork/publication_figures_20260923_fig1c_matrix_v1` | deprecated presentation |
| `publication_figures_20260923_fig1c_quantile_dots_v1` | `archive/deprecated/artwork/publication_figures_20260923_fig1c_quantile_dots_v1` | deprecated presentation |
| `publication_figures_20260923_fig1c_stacked_v1` | `archive/deprecated/artwork/publication_figures_20260923_fig1c_stacked_v1` | deprecated presentation |
| `publication_figures_20261001_fig1c_larger_wider_v1` | `archive/deprecated/artwork/publication_figures_20261001_fig1c_larger_wider_v1` | deprecated presentation |
| `publication_figures_20261004_extended_data_fig2_axes_margins_v2` | `archive/deprecated/artwork/publication_figures_20261004_extended_data_fig2_axes_margins_v2` | deprecated presentation |
| `publication_figures_20261004_extended_data_fig2_cage_seq_v3` | `archive/deprecated/artwork/publication_figures_20261004_extended_data_fig2_cage_seq_v3` | deprecated presentation |
| `publication_figures_20261004_extended_data_fig2_polish_v1` | `archive/deprecated/artwork/publication_figures_20261004_extended_data_fig2_polish_v1` | deprecated presentation |
| `publication_figures_20261004_fig1_compact_key_v6` | `archive/deprecated/artwork/publication_figures_20261004_fig1_compact_key_v6` | deprecated presentation |
| `publication_figures_20261004_fig1_key_alignment_v7` | `archive/deprecated/artwork/publication_figures_20261004_fig1_key_alignment_v7` | deprecated presentation |
| `publication_figures_20261004_fig1_key_spacing_v8` | `archive/deprecated/artwork/publication_figures_20261004_fig1_key_spacing_v8` | deprecated presentation |
| `publication_figures_20261004_fig1_legend_key_v3` | `archive/deprecated/artwork/publication_figures_20261004_fig1_legend_key_v3` | deprecated presentation |
| `publication_figures_20261004_fig1_legend_key_v4` | `archive/deprecated/artwork/publication_figures_20261004_fig1_legend_key_v4` | deprecated presentation |
| `publication_figures_20261004_fig1_legends_measured_v5` | `archive/deprecated/artwork/publication_figures_20261004_fig1_legends_measured_v5` | deprecated presentation |
| `publication_figures_20261004_fig1_polish_v2` | `archive/deprecated/artwork/publication_figures_20261004_fig1_polish_v2` | deprecated presentation |
| `publication_figures_20261004_fig1c_best_match_null_v1` | `archive/deprecated/artwork/publication_figures_20261004_fig1c_best_match_null_v1` | deprecated presentation |
| `publication_figures_20261004_fig1c_paired_violins_v1` | `archive/deprecated/artwork/publication_figures_20261004_fig1c_paired_violins_v1` | deprecated presentation |
| `publication_figures_20261004_fig2c_measured_v1` | `archive/deprecated/artwork/publication_figures_20261004_fig2c_measured_v1` | deprecated presentation |
| `publication_figures_20261004_fig3a_metadata_heatmap_v1` | `archive/deprecated/artwork/publication_figures_20261004_fig3a_metadata_heatmap_v1` | deprecated presentation |
| `publication_figures_20261004_fig3a_tissue_heatmap_v2` | `archive/deprecated/artwork/publication_figures_20261004_fig3a_tissue_heatmap_v2` | deprecated presentation |
| `publication_figures_20261005_fig3a_bottom_annotations_heatmap_v9` | `archive/deprecated/artwork/publication_figures_20261005_fig3a_bottom_annotations_heatmap_v9` | deprecated presentation |
| `publication_figures_20261005_fig3a_broad_tissues_heatmap_v8` | `archive/deprecated/artwork/publication_figures_20261005_fig3a_broad_tissues_heatmap_v8` | deprecated presentation |
| `publication_figures_20261005_fig3a_centered_top_legend_v11` | `archive/deprecated/artwork/publication_figures_20261005_fig3a_centered_top_legend_v11` | deprecated presentation |
| `publication_figures_20261005_fig3a_diagonal_heatmap_v5` | `archive/deprecated/artwork/publication_figures_20261005_fig3a_diagonal_heatmap_v5` | deprecated presentation |
| `publication_figures_20261005_fig3a_distinct_tissues_v12` | `archive/deprecated/artwork/publication_figures_20261005_fig3a_distinct_tissues_v12` | deprecated presentation |
| `publication_figures_20261005_fig3a_finishing_v15` | `archive/deprecated/artwork/publication_figures_20261005_fig3a_finishing_v15` | deprecated presentation |
| `publication_figures_20261005_fig3a_pastel_tissues_v13` | `archive/deprecated/artwork/publication_figures_20261005_fig3a_pastel_tissues_v13` | deprecated presentation |
| `publication_figures_20261005_fig3a_puor_heatmap_v3` | `archive/deprecated/artwork/publication_figures_20261005_fig3a_puor_heatmap_v3` | deprecated presentation |
| `publication_figures_20261005_fig3a_right_aligned_labels_v14` | `archive/deprecated/artwork/publication_figures_20261005_fig3a_right_aligned_labels_v14` | deprecated presentation |
| `publication_figures_20261005_fig3a_single_top_legend_v10` | `archive/deprecated/artwork/publication_figures_20261005_fig3a_single_top_legend_v10` | deprecated presentation |
| `publication_figures_20261005_fig3a_specific_tissues_heatmap_v7` | `archive/deprecated/artwork/publication_figures_20261005_fig3a_specific_tissues_heatmap_v7` | deprecated presentation |
| `publication_figures_20261005_fig3a_top_legends_heatmap_v6` | `archive/deprecated/artwork/publication_figures_20261005_fig3a_top_legends_heatmap_v6` | deprecated presentation |
| `publication_figures_20261005_fig3a_transposed_heatmap_v4` | `archive/deprecated/artwork/publication_figures_20261005_fig3a_transposed_heatmap_v4` | deprecated presentation |
| `publication_figures_20261012_fig2_recovered_measured_v1` | `archive/deprecated/artwork/publication_figures_20261012_fig2_recovered_measured_v1` | deprecated presentation |
| `publication_figures_20261012_fig3a_alignment_v16` | `manuscript/figure3_candidate_v16` | manuscript candidate |
| `publication_tables_20260910` | `manuscript/publication_tables_20260910` | manuscript support |
| `run_evaluate_newpreprocess.sh` | `triage/unknown/launchers/run_evaluate_newpreprocess.sh` | unknown |
| `run_finetune_newpreprocess.sh` | `triage/unknown/launchers/run_finetune_newpreprocess.sh` | unknown |
| `run_subset_grid.sb` | `triage/unknown/launchers/run_subset_grid.sb` | unknown |
| `run_subset_grid_lr1e-4_final.sh` | `triage/unknown/launchers/run_subset_grid_lr1e-4_final.sh` | unknown |
| `subset-grid-13541300.err` | `archive/generated/root/subset-grid-13541300.err` | generated provenance |
| `subset-grid-13541300.out` | `archive/generated/root/subset-grid-13541300.out` | generated provenance |
| `subset-grid-13621379.err` | `archive/generated/root/subset-grid-13621379.err` | generated provenance |
| `subset-grid-13621379.out` | `archive/generated/root/subset-grid-13621379.out` | generated provenance |
| `subset-grid-13644551.err` | `archive/generated/root/subset-grid-13644551.err` | generated provenance |
| `subset-grid-13644551.out` | `archive/generated/root/subset-grid-13644551.out` | generated provenance |
| `subset-grid-13650463.err` | `archive/generated/root/subset-grid-13650463.err` | generated provenance |
| `subset-grid-13650463.out` | `archive/generated/root/subset-grid-13650463.out` | generated provenance |
| `subset-grid-13656367.err` | `archive/generated/root/subset-grid-13656367.err` | generated provenance |
| `subset-grid-13656367.out` | `archive/generated/root/subset-grid-13656367.out` | generated provenance |
| `subset-grid-13659740.err` | `archive/generated/root/subset-grid-13659740.err` | generated provenance |
| `subset-grid-13659740.out` | `archive/generated/root/subset-grid-13659740.out` | generated provenance |
| `zero_shot/dev` | `triage/unknown/zero_shot/dev` | unknown |

## Executed validation and limitations

| Executed command | Outcome |
|---|---|
| `python tools/reorganize_repository.py` then immediate SHA256/size comparison |3074 moved files byte-identical before repairs |
| Existing environment `python -m pytest tests/publication_readiness tests/h2az_only -q` |196 passed,10 warnings,59.15s; CUDA unavailable warnings, CPU contracts only |
| Existing environment `python -m pytest tests/reorganization -q` |3 initial path tests passed; final6 include independent context/boundary audit fixtures |
| `python tools/validate_repository_structure.py` | PASS; moved science preserved,7 backed-up path repairs,33 caches excluded |
| `python tools/audit_repository_static.py` | 444 Python files syntax checked,2 historical/optional errors;133 shell scripts parse; no broken aliases |
| `python analysis_records/20261022/verify_record.py` |72 portable records pass; HPC originals not requested by this command |
| Existing environment `python manuscript/figure3_candidate_v16/code/validate.py` | PASS176 tracks/352 cells, typography and lower-artwork preservation |
| Skill creator `quick_validate.py skills/<name>` using existing scientific environment |5 skills pass; first system-Python attempt failed for missing PyYAML |
| Independent Python statistics.median from v16 rows + SHA256 of3 global Figure3 inputs | Matches registry; exposes stale draft medians |
| `git diff --check` | See preserved command log/final status |
| `pdftotext ../phytoformer_manuscript.pdf /tmp/phytoformer_manuscript_audit.txt` | Current PDF read; hash/size recorded, original PDF untouched |

Exact environment command strings and outcomes: `validation_summary.json`; local raw logs are
`docs/reorganization/*.log` (ignored). `static_checks.json`, `source_preservation.json`,
`immediate_move_verification.json` and `figure3_summary_recheck.json` are reviewable numerical evidence.
631 manifest path records existed; availability is not content validation. No weights were loaded for
new inference, no training or Slurm jobs ran, no packages were installed and no full fresh scientific
reproduction was performed.

Duplicate inspection found100 exact source-hash groups. `duplicate_sources.json` preserves them;
version-name candidate groups are in `near_duplicate_candidates.json`. Shared figure snapshots
are intentional provenance; no automatic deduplication was performed. `unused_import_candidates.json`
contains99 heuristic unused bindings, not verified dead-code findings; no imports were removed.
`large_files.json` lists108 files≥10MB,2 tracked frozen source tables. The bounded text secret scan
found no specified token/key signatures; historical Git secrets and public-release licensing remain unsealed.
`.gitignore` now excludes pytest caches, retained root-generated artifacts, migrated research runs and
local command logs. Existing tracked artifacts are not removed from the index by ignore rules. All106 originally untracked
large artifacts are now ignored at their owned paths, including47 exact-path historical tables/archives;
all remain local. `local_artifact_retention.json` identifies the intended separate reproducibility archive
material; the2 tracked frozen Figure1 tables remain tracked.

Additional read-only real-data check: `python tools/check_publication_geometry.py` independently
expands target BED intervals by40960bp per flank. Both current datasets have zero cross-split
input overlaps and ordered unique176/2 target indices. Initial stricter no-left-padding assumption
failed; the final check records negative context starts without claiming padded bytes were verified.
Analytical fixtures detect81920bp hidden context overlap, touching half-open intervals and1bp leakage.
See `real_data_geometry_check.json` and the final6-test relocation suite.

## Scientific findings and remaining work

`docs/PUBLICATION_READINESS.md` ranks numerical/protocol draft discrepancies and target-informed
selection/control limitations separately from structural issues. Current data are not changed to agree
with draft text. The Methods and Figure3 values need human reconciliation, supplementary inclusion
and artwork freeze remain decisions, and independent real-data validation/full raw-read provenance
are not certified. See that document for ordered integration actions. Preferred skill discovery, root-alias
retirement and universal historical-builder portability remain explicit structural limitations.

## Independent post-reorganization review

See [FINAL_INTEGRATION_AUDIT.md](FINAL_INTEGRATION_AUDIT.md). An independent full hash audit
accounted for4693 original paths with no loss/unexplained changes, and Git comparison recovered
exactly6 pre-existing dirty source files. Clone testing exposed the original all-local-artifacts structural
checker defect and13 ignored frozen-checksum metadata files; these are repaired. The two syntax
failures are now fixed by literal-path joining, with originals preserved. Current Figure3 retrieval
claims disagree substantially with the draft's recovered August31 lineage, including84× versus zero
at top0.1%; the final report supersedes the narrower initial numerical assessment.

# Figure 1 / Figure 1c version history before touch — 2026-09-28

## Authority and evidence

Submission-canonical Figure 1 remains `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7`. Its authority is explicitly recorded in PUBLICATION_STATUS.md and audit/FIG1_NULL_OVERLAY_AND_LABEL_REFINEMENT_20260904.md. The latest documented Fig. 1c candidate is `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1`. No later canonicalization or named September 24–28 candidate was found in the inventoried project trees. This does not rule out an external unsaved edit or material outside scope.

The complete locator lists 1,033 Fig1-named files in FIG1_ALL_IDENTIFIED_FILES_20260928.tsv; 24 identified Figure 1 output/workflow roots are detailed in fig1_versions_evidence.json. Per-artifact original times, scripts, source-data paths, docs and content hashes are retained there. This report orders recent versions from explicit parent references, retained audit descriptions, preserved-hash chains and scripts. Dates/times corroborate that sequence; copied source timestamps do not date a candidate.

Fresh read-only verification checked 550 existing Figure 1 checksum records: 548 matched, 0 mismatched, 0 missing; skipped-large checks, if any, are enumerated in fig1_checksum_verification.json. No generator or existing write-producing validator was executed.

## Earlier foundations

- August 26: figure1_human_zero_shot_20260826 is the human-head prediction lineage; launcher_smoke is a smoke-test artifact, not publication authority. figure1_canonical_final_20260826 through _v5 are older outputs, superseded after preprocessing/source updates. Their exact scripts/docs found on disk are recorded below; filenames alone do not establish scientific equivalence.
- September 3 base/v2/v3: source/preprocessing and Nature-format refinements; v3 retained a combined active-associated/H2A.Z category. Existing audits identify it as superseded. The near-zero audit supplied the single deterministic whole-window shuffle.
- September 4 v4: corrected separate H2A.Z grouping and audited total-H3 exclusion. v5/v6 are preserved null-overlay/label intermediates; v7 is the final canonical null-overlay package with 56/11/64/41/3 categories. The existing v7 audit explicitly distinguishes these intermediates.
- Earlier biological/statistical audit previews under audit/fig1c/plots and audit/fig1c_stats/plots are audit alternatives, not canonical Figure 1 releases. The complete locator preserves their original files/times.

## Recent progression (documented order; A/B and fallback are branches)

### 1. publication_figures_20260914_fig1_collaborator_v1

- Path: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1`
- Status: Superseded collaborator candidate.
- Original directory mtime: 2026-09-14T21:40:42.129943000Z; final SVG mtime: 2026-09-14T21:38:55.072892+00:00.
- Change: Offset full violins: null, total observed and category-colored best hits; transcription points. Added overall mean/variance and paired target-block bootstrap summaries.
- Panel script: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/code/fig1c_best_match_categories.R`; assembler and launch script: `code/assemble_fig1_vector.R`, `code/render.sh` beneath this root.
- Final outputs: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/Fig1.svg`, `/Fig1.pdf`, `/Fig1.png`; individual panel output paths are enumerated in fig1_versions_evidence.json.
- Source data: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/source_data/fig1_pairwise_metrics.tsv`, `fig1_shuffled_pairwise_metrics.tsv`, `fig1_best_matches_by_plant_category.tsv`; other source/validation files retained in the evidence JSON.
- Audit/README paths: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/AUDIT.md`
- SVG SHA-256: `1e500f36be927d3d39e784613c6d1debae4bc582921fa004603e7702f5cb52e0`.

### 2. publication_figures_20260923_fig1c_comparison_v1/nested_violins

- Path: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins`
- Status: Experimental parallel A; subsequently abandoned.
- Original directory mtime: 2026-09-23T05:55:02.443187000Z; final SVG mtime: 2026-09-23T05:54:13.087866+00:00.
- Change: Gray left/blue right half-violins plus narrow central best-match violin; transcription points; compact legend.
- Panel script: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/code/fig1c_best_match_categories.R`; assembler and launch script: `code/assemble_fig1_vector.R`, `code/render.sh` beneath this root.
- Final outputs: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/Fig1.svg`, `/Fig1.pdf`, `/Fig1.png`; individual panel output paths are enumerated in fig1_versions_evidence.json.
- Source data: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/source_data/fig1_pairwise_metrics.tsv`, `fig1_shuffled_pairwise_metrics.tsv`, `fig1_best_matches_by_plant_category.tsv`; other source/validation files retained in the evidence JSON.
- Audit/README paths: No root-specific Markdown found; use enclosing comparison README and PUBLICATION_STATUS.
- SVG SHA-256: `c6132954645981ea49787355f6ae2c340e58c997028e1cee5838100a9e54c0d0`.

### 3. publication_figures_20260923_fig1c_comparison_v1/best_match_points

- Path: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points`
- Status: Experimental parallel B; subsequently abandoned.
- Original directory mtime: 2026-09-23T05:55:02.693899000Z; final SVG mtime: 2026-09-23T05:54:21.593252+00:00.
- Change: Same split background plus raw best-match points and gray shuffled-best median reference.
- Panel script: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/code/fig1c_best_match_categories.R`; assembler and launch script: `code/assemble_fig1_vector.R`, `code/render.sh` beneath this root.
- Final outputs: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/Fig1.svg`, `/Fig1.pdf`, `/Fig1.png`; individual panel output paths are enumerated in fig1_versions_evidence.json.
- Source data: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/source_data/fig1_pairwise_metrics.tsv`, `fig1_shuffled_pairwise_metrics.tsv`, `fig1_best_matches_by_plant_category.tsv`; other source/validation files retained in the evidence JSON.
- Audit/README paths: No root-specific Markdown found; use enclosing comparison README and PUBLICATION_STATUS.
- SVG SHA-256: `988f024426f74d843b989a376e0dcfbad20d0c9db44583c193abeffe089f6a8a`.

### 4. publication_figures_20260923_fig1c_horizontal_v1

- Path: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1`
- Status: Superseded candidate.
- Original directory mtime: 2026-09-23T06:19:54.463635000Z; final SVG mtime: 2026-09-23T06:18:45.641429+00:00.
- Change: Five horizontal category rows; overlaid gray/blue density, best-match strip above; original full-figure gtable preserved to avoid resizing a/b/d.
- Panel script: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/code/fig1c_best_match_categories.R`; assembler and launch script: `code/assemble_fig1_vector.R`, `code/render.sh` beneath this root.
- Final outputs: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/Fig1.svg`, `/Fig1.pdf`, `/Fig1.png`; individual panel output paths are enumerated in fig1_versions_evidence.json.
- Source data: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/source_data/fig1_pairwise_metrics.tsv`, `fig1_shuffled_pairwise_metrics.tsv`, `fig1_best_matches_by_plant_category.tsv`; other source/validation files retained in the evidence JSON.
- Audit/README paths: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/README.md`
- SVG SHA-256: `4980a03169a53038645ce9036252ce6bdef91da3fa29c62a8208c34156f42c4a`.

### 5. publication_figures_20260923_fig1c_stacked_v1

- Path: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1`
- Status: Superseded candidate.
- Original directory mtime: 2026-09-23T06:32:18.949401000Z; final SVG mtime: 2026-09-23T06:31:19.088012+00:00.
- Change: Separate top-null/middle-observed density subrows and bottom raw best-match strip; no overlap.
- Panel script: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/code/fig1c_best_match_categories.R`; assembler and launch script: `code/assemble_fig1_vector.R`, `code/render.sh` beneath this root.
- Final outputs: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/Fig1.svg`, `/Fig1.pdf`, `/Fig1.png`; individual panel output paths are enumerated in fig1_versions_evidence.json.
- Source data: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/source_data/fig1_pairwise_metrics.tsv`, `fig1_shuffled_pairwise_metrics.tsv`, `fig1_best_matches_by_plant_category.tsv`; other source/validation files retained in the evidence JSON.
- Audit/README paths: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/AUDIT.md`
- SVG SHA-256: `59b3580cb56a9d633545c23af05bd8c356aca23c50ba9fa6381622fb9031739c`.

### 6. publication_figures_20260923_fig1c_matrix_v1

- Path: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1`
- Status: Superseded candidate.
- Original directory mtime: 2026-09-23T06:44:08.715643000Z; final SVG mtime: 2026-09-23T06:42:30.402465+00:00.
- Change: 5 × 3 small-multiple density matrix with fixed x scales, medians and raw transcription ticks; no legend.
- Panel script: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/code/fig1c_best_match_categories.R`; assembler and launch script: `code/assemble_fig1_vector.R`, `code/render.sh` beneath this root.
- Final outputs: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/Fig1.svg`, `/Fig1.pdf`, `/Fig1.png`; individual panel output paths are enumerated in fig1_versions_evidence.json.
- Source data: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/source_data/fig1_pairwise_metrics.tsv`, `fig1_shuffled_pairwise_metrics.tsv`, `fig1_best_matches_by_plant_category.tsv`; other source/validation files retained in the evidence JSON.
- Audit/README paths: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/AUDIT.md`
- SVG SHA-256: `77c5df105ad518eed2538611d987c8f24d7522b3943b1d93921bc6d9873b69c8`.

### 7. publication_figures_20260923_fig1c_dots_v1

- Path: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1`
- Status: Superseded count-dot candidate.
- Original directory mtime: 2026-09-23T17:31:23.938643000Z; final SVG mtime: 2026-09-23T17:27:51.567557+00:00.
- Change: Common 0.01 bins; pairwise full dot = 20,000 correlations, fractional remainder opacity; best dot = one target; raw transcription values.
- Panel script: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/code/fig1c_best_match_categories.R`; assembler and launch script: `code/assemble_fig1_vector.R`, `code/render.sh` beneath this root.
- Final outputs: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/Fig1.svg`, `/Fig1.pdf`, `/Fig1.png`; individual panel output paths are enumerated in fig1_versions_evidence.json.
- Source data: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/source_data/fig1_pairwise_metrics.tsv`, `fig1_shuffled_pairwise_metrics.tsv`, `fig1_best_matches_by_plant_category.tsv`; other source/validation files retained in the evidence JSON.
- Audit/README paths: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/AUDIT.md`; `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/SUMMARY_STATISTICS.md`
- SVG SHA-256: `11ca15b48b81a0a4c603bc1401e2d4c3fab65b505220d20dfe0e7e41d81de87e`.

### 8. publication_figures_20260923_fig1c_dots_summary_v1

- Path: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1`
- Status: Parallel fallback; subsequently superseded.
- Original directory mtime: 2026-09-23T17:31:24.185914000Z; final SVG mtime: 2026-09-23T17:28:56.360493+00:00.
- Change: Median/IQR/5th–95th fallback after small pairwise samples appeared faint; no smoothing.
- Panel script: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/code/fig1c_best_match_categories.R`; assembler and launch script: `code/assemble_fig1_vector.R`, `code/render.sh` beneath this root.
- Final outputs: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/Fig1.svg`, `/Fig1.pdf`, `/Fig1.png`; individual panel output paths are enumerated in fig1_versions_evidence.json.
- Source data: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/source_data/fig1_pairwise_metrics.tsv`, `fig1_shuffled_pairwise_metrics.tsv`, `fig1_best_matches_by_plant_category.tsv`; other source/validation files retained in the evidence JSON.
- Audit/README paths: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/AUDIT.md`; `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/SUMMARY_STATISTICS.md`
- SVG SHA-256: `57227cce50ff6f35179f54d418de9021cd82e2da330992e51efd4b3d872e69dd`.

### 9. publication_figures_20260923_fig1c_quantile_dots_v1

- Path: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1`
- Status: Superseded by fixed strips.
- Original directory mtime: 2026-09-23T18:53:24.619644000Z; final SVG mtime: 2026-09-23T18:51:22.454309+00:00.
- Change: 100 empirical quantile dots per pairwise layer; 175 raw best matches; different dot sizes; small vertical best-match offsets.
- Panel script: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/code/fig1c_best_match_categories.R`; assembler and launch script: `code/assemble_fig1_vector.R`, `code/render.sh` beneath this root.
- Final outputs: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/Fig1.svg`, `/Fig1.pdf`, `/Fig1.png`; individual panel output paths are enumerated in fig1_versions_evidence.json.
- Source data: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/source_data/fig1_pairwise_metrics.tsv`, `fig1_shuffled_pairwise_metrics.tsv`, `fig1_best_matches_by_plant_category.tsv`; other source/validation files retained in the evidence JSON.
- Audit/README paths: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/AUDIT.md`; `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/SUMMARY_STATISTICS.md`
- SVG SHA-256: `9244ebec93b2afc8fa5781446a59e7d81bec04b3429e0aebb1ffa2d681cc51a1`.

### 10. publication_figures_20260923_fig1c_fixed_strips_v1

- Path: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1`
- Status: Latest documented candidate; not submission-canonicalized.
- Original directory mtime: 2026-09-23T19:14:58.121799000Z; final SVG mtime: 2026-09-23T19:13:55.864621+00:00.
- Change: Same 1,175 x values; all 15 strips fixed y; identical 0.75-mm circles; spacing .14; alpha .35/.45/.90; gray/blue/category colors.
- Panel script: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/code/fig1c_best_match_categories.R`; assembler and launch script: `code/assemble_fig1_vector.R`, `code/render.sh` beneath this root.
- Final outputs: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/Fig1.svg`, `/Fig1.pdf`, `/Fig1.png`; individual panel output paths are enumerated in fig1_versions_evidence.json.
- Source data: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/source_data/fig1_pairwise_metrics.tsv`, `fig1_shuffled_pairwise_metrics.tsv`, `fig1_best_matches_by_plant_category.tsv`; other source/validation files retained in the evidence JSON.
- Audit/README paths: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/AUDIT.md`; `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/SUMMARY_STATISTICS.md`
- SVG SHA-256: `0432edc43d4d3a1b39def62b60aa35bb038cba889ca722a4fc7679094769dbfa`.

## Latest direction: matches and remaining refinements

- Verified directly in the latest plotting script and rendered table: three same-size fixed-y dot strips, top gray shuffled / middle blue all comparisons / bottom category-colored best matches; 0.75 mm circles; alpha 0.35/0.45/0.90; strip spacing 0.14. The gray/blue layers remain 100 empirical quantiles each, not millions of raw dots. Best matches remain the 175 actual values, including three partially overlapping raw transcription dots.
- `n =` labels are inline with each biological category, not beneath them. The guide is the text “Top to bottom: Shuffled / All comparisons / Best matches”; there is no color-key legend. No later documented legend simplification or two-line-label candidate was located.
- Important unresolved alignment detail: direct SVG geometry shows panel-a x-axis endpoints (41.49,161.75)–(261.00,161.75), width 219.51; panel-c endpoints (76.95,421.43)–(269.16,421.43), width 192.21. The original a/b/d geometry is preserved, but c does NOT have the same drawable x-axis width or left margin as a. Equal overall figure cells should not be confused with aligned drawable axes. The requested alignment is an outstanding design preference, not an established completed revision.
- All recent candidate source-data comparisons to canonical v7 and standalone a/b/d SVG comparisons matched. This is a read-only content check, not a new scientific validation run.

## Ordering and provenance limitations

- The nested-violin and best-match-point candidates are parallel alternatives; numerical listing is not a claim that B descends scientifically from A. The summary fallback is similarly a parallel response to the count-dot design.
- The directories say 20260923, and original artwork mtimes corroborate September 23. There is no evidence here to invent additional September 24–28 steps. This audit preserves the user’s September 28 preferred-direction description as a preference, not proof of unlocated outputs.
- Source_data directories and copied statistics retain September 4/14 mtimes in later candidates. The latest source-table mtime must not be used to date the latest visual design.
- Several inherited code snapshots are historical and not active entry points (e.g. older prepare.py/make_dots.py in later dot roots). Active final renderer is the recorded fig1c_best_match_categories.R via render.sh; the fixed-strip candidate overrides only plot y positions and preserves its parent dot table.
- A candidate directory generally retains only its final successful artwork. The audits describe intermediate failed renders and geometry fixes, but overwritten within-directory intermediate attempts cannot be recreated exactly from final mtimes. Existing Rplots.pdf is unassigned unless an explicit generator log can be found.
- Recent candidate directories are predominantly untracked or ignored in Git. The commit alone cannot recover them. This audit preserves scripts/docs and recent artwork under evidence/, plus hashes and original mtimes. Raw source tables remain at recorded paths; this is not a full data backup.

## All discovered Figure 1 workflow/output roots

### `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826`

Directory mtime: 2026-08-26T23:03:24.044806000Z. Files discovered: 0 artwork, 0 scripts, 4 source-data entries, 0 Markdown records.

### `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v2`

Directory mtime: 2026-08-26T23:06:38.654003000Z. Files discovered: 9 artwork, 0 scripts, 4 source-data entries, 0 Markdown records.

Artwork:
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v2/figure1_canonical.pdf` — 2026-08-26T23:06:39.611263+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v2/panels/fig1a_all_pairs.pdf` — 2026-08-26T23:06:35.811173+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v2/panels/fig1a_all_pairs.png` — 2026-08-26T23:06:36.543528+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v2/panels/fig1b_best_matches.pdf` — 2026-08-26T23:06:36.611436+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v2/panels/fig1b_best_matches.png` — 2026-08-26T23:06:36.984633+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v2/panels/fig1c_categories.pdf` — 2026-08-26T23:06:37.131919+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v2/panels/fig1c_categories.png` — 2026-08-26T23:06:37.575241+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v2/panels/fig1d_tracks.pdf` — 2026-08-26T23:06:37.915771+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v2/panels/fig1d_tracks.png` — 2026-08-26T23:06:38.636935+00:00

### `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v3`

Directory mtime: 2026-08-26T23:07:08.579411000Z. Files discovered: 11 artwork, 0 scripts, 4 source-data entries, 0 Markdown records.

Artwork:
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v3/figure1_canonical.pdf` — 2026-08-26T23:07:06.636146+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v3/figure1_canonical.png` — 2026-08-26T23:07:09.004403+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v3/figure1_canonical.svg` — 2026-08-26T23:07:07.577920+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v3/panels/fig1a_all_pairs.pdf` — 2026-08-26T23:07:02.954618+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v3/panels/fig1a_all_pairs.png` — 2026-08-26T23:07:03.662779+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v3/panels/fig1b_best_matches.pdf` — 2026-08-26T23:07:03.730386+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v3/panels/fig1b_best_matches.png` — 2026-08-26T23:07:04.089577+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v3/panels/fig1c_categories.pdf` — 2026-08-26T23:07:04.234486+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v3/panels/fig1c_categories.png` — 2026-08-26T23:07:04.665108+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v3/panels/fig1d_tracks.pdf` — 2026-08-26T23:07:04.977949+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v3/panels/fig1d_tracks.png` — 2026-08-26T23:07:05.704377+00:00

### `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v4`

Directory mtime: 2026-08-26T23:08:36.399961000Z. Files discovered: 11 artwork, 0 scripts, 4 source-data entries, 0 Markdown records.

Artwork:
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v4/figure1_canonical.pdf` — 2026-08-26T23:08:33.166852+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v4/figure1_canonical.png` — 2026-08-26T23:08:35.501510+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v4/figure1_canonical.svg` — 2026-08-26T23:08:34.081467+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v4/panels/fig1a_all_pairs.pdf` — 2026-08-26T23:08:29.341290+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v4/panels/fig1a_all_pairs.png` — 2026-08-26T23:08:30.162780+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v4/panels/fig1b_best_matches.pdf` — 2026-08-26T23:08:30.231320+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v4/panels/fig1b_best_matches.png` — 2026-08-26T23:08:30.599164+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v4/panels/fig1c_categories.pdf` — 2026-08-26T23:08:30.744634+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v4/panels/fig1c_categories.png` — 2026-08-26T23:08:31.185819+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v4/panels/fig1d_tracks.pdf` — 2026-08-26T23:08:31.521231+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v4/panels/fig1d_tracks.png` — 2026-08-26T23:08:32.232087+00:00

### `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v5`

Directory mtime: 2026-08-26T23:09:59.749362000Z. Files discovered: 11 artwork, 0 scripts, 4 source-data entries, 0 Markdown records.

Artwork:
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v5/figure1_canonical.pdf` — 2026-08-26T23:09:56.545892+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v5/figure1_canonical.png` — 2026-08-26T23:09:58.919765+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v5/figure1_canonical.svg` — 2026-08-26T23:09:57.455833+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v5/panels/fig1a_all_pairs.pdf` — 2026-08-26T23:09:52.824625+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v5/panels/fig1a_all_pairs.png` — 2026-08-26T23:09:53.544746+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v5/panels/fig1b_best_matches.pdf` — 2026-08-26T23:09:53.611599+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v5/panels/fig1b_best_matches.png` — 2026-08-26T23:09:53.981143+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v5/panels/fig1c_categories.pdf` — 2026-08-26T23:09:54.129839+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v5/panels/fig1c_categories.png` — 2026-08-26T23:09:54.566884+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v5/panels/fig1d_tracks.pdf` — 2026-08-26T23:09:54.908839+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v5/panels/fig1d_tracks.png` — 2026-08-26T23:09:55.626974+00:00

### `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826`

Directory mtime: 2026-08-26T21:17:56.414375000Z. Files discovered: 6 artwork, 0 scripts, 0 source-data entries, 0 Markdown records.

Artwork:
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826/figure1_panels/fig1a_overall_pairwise_correlation_histogram.pdf` — 2026-08-26T21:17:59.565570+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826/figure1_panels/fig1a_overall_pairwise_correlation_histogram.png` — 2026-08-26T21:18:00.272373+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826/figure1_panels/fig1b_global_biological_category_heatmap.pdf` — 2026-08-26T21:19:23.277416+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826/figure1_panels/fig1b_global_biological_category_heatmap.png` — 2026-08-26T21:19:23.800424+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826/figure1_panels/fig1c_best_match_correlation_histogram.pdf` — 2026-08-26T21:19:58.030864+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826/figure1_panels/fig1c_best_match_correlation_histogram.png` — 2026-08-26T21:19:58.484198+00:00

### `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_launcher_smoke_20260826`

Directory mtime: 2026-08-26T19:54:08.268543000Z. Files discovered: 0 artwork, 0 scripts, 0 source-data entries, 0 Markdown records.

### `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903`

Directory mtime: 2026-09-03T20:22:48.470538000Z. Files discovered: 11 artwork, 0 scripts, 7 source-data entries, 0 Markdown records.

Artwork:
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903/Fig1.pdf` — 2026-09-03T20:22:46.082769+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903/Fig1.png` — 2026-09-03T20:22:47.203517+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903/Fig1.svg` — 2026-09-03T20:22:45.071154+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903/panels/Fig1a.pdf` — 2026-09-03T20:22:42.332210+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903/panels/Fig1a.svg` — 2026-09-03T20:22:41.537317+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903/panels/Fig1b.pdf` — 2026-09-03T20:22:42.608770+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903/panels/Fig1b.svg` — 2026-09-03T20:22:42.553993+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903/panels/Fig1c.pdf` — 2026-09-03T20:22:43.084614+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903/panels/Fig1c.svg` — 2026-09-03T20:22:42.945944+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903/panels/Fig1d.pdf` — 2026-09-03T20:22:43.862219+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903/panels/Fig1d.svg` — 2026-09-03T20:22:43.551957+00:00

### `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v2`

Directory mtime: 2026-09-03T20:26:12.682346000Z. Files discovered: 11 artwork, 0 scripts, 7 source-data entries, 0 Markdown records.

Artwork:
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v2/Fig1.pdf` — 2026-09-03T20:26:10.551591+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v2/Fig1.png` — 2026-09-03T20:26:11.617944+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v2/Fig1.svg` — 2026-09-03T20:26:09.399366+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v2/panels/Fig1a.pdf` — 2026-09-03T20:26:06.848792+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v2/panels/Fig1a.svg` — 2026-09-03T20:26:06.341890+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v2/panels/Fig1b.pdf` — 2026-09-03T20:26:07.095348+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v2/panels/Fig1b.svg` — 2026-09-03T20:26:07.041902+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v2/panels/Fig1c.pdf` — 2026-09-03T20:26:07.508245+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v2/panels/Fig1c.svg` — 2026-09-03T20:26:07.369983+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v2/panels/Fig1d.pdf` — 2026-09-03T20:26:08.242045+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v2/panels/Fig1d.svg` — 2026-09-03T20:26:07.937373+00:00

### `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v3`

Directory mtime: 2026-09-03T23:43:24.755394000Z. Files discovered: 11 artwork, 0 scripts, 7 source-data entries, 0 Markdown records.

Artwork:
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v3/Fig1.pdf` — 2026-09-03T23:43:23.093490+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v3/Fig1.png` — 2026-09-03T23:43:23.988270+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v3/Fig1.svg` — 2026-09-03T23:43:22.458296+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v3/panels/Fig1a.pdf` — 2026-09-03T23:43:20.256141+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v3/panels/Fig1a.svg` — 2026-09-03T23:43:19.809604+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v3/panels/Fig1b.pdf` — 2026-09-03T23:43:20.547393+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v3/panels/Fig1b.svg` — 2026-09-03T23:43:20.460031+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v3/panels/Fig1c.pdf` — 2026-09-03T23:43:21.024006+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v3/panels/Fig1c.svg` — 2026-09-03T23:43:20.887395+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v3/panels/Fig1d.pdf` — 2026-09-03T23:43:21.374532+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v3/panels/Fig1d.svg` — 2026-09-03T23:43:21.259076+00:00

### `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v4`

Directory mtime: 2026-09-04T17:18:15.624076000Z. Files discovered: 11 artwork, 0 scripts, 7 source-data entries, 0 Markdown records.

Artwork:
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v4/Fig1.pdf` — 2026-09-04T17:18:13.884300+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v4/Fig1.png` — 2026-09-04T17:18:14.815022+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v4/Fig1.svg` — 2026-09-04T17:18:13.240621+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v4/panels/Fig1a.pdf` — 2026-09-04T17:18:11.201438+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v4/panels/Fig1a.svg` — 2026-09-04T17:18:10.753095+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v4/panels/Fig1b.pdf` — 2026-09-04T17:18:11.426028+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v4/panels/Fig1b.svg` — 2026-09-04T17:18:11.372099+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v4/panels/Fig1c.pdf` — 2026-09-04T17:18:11.825085+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v4/panels/Fig1c.svg` — 2026-09-04T17:18:11.683254+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v4/panels/Fig1d.pdf` — 2026-09-04T17:18:12.170409+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v4/panels/Fig1d.svg` — 2026-09-04T17:18:12.054533+00:00

### `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v5`

Directory mtime: 2026-09-04T18:16:31.194157000Z. Files discovered: 11 artwork, 0 scripts, 9 source-data entries, 0 Markdown records.

Artwork:
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v5/Fig1.pdf` — 2026-09-04T18:16:27.650729+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v5/Fig1.png` — 2026-09-04T18:16:29.023587+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v5/Fig1.svg` — 2026-09-04T18:16:26.557819+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v5/panels/Fig1a.pdf` — 2026-09-04T18:16:24.047413+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v5/panels/Fig1a.svg` — 2026-09-04T18:16:23.134514+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v5/panels/Fig1b.pdf` — 2026-09-04T18:16:24.337338+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v5/panels/Fig1b.svg` — 2026-09-04T18:16:24.262419+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v5/panels/Fig1c.pdf` — 2026-09-04T18:16:24.726363+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v5/panels/Fig1c.svg` — 2026-09-04T18:16:24.595416+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v5/panels/Fig1d.pdf` — 2026-09-04T18:16:25.194498+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v5/panels/Fig1d.svg` — 2026-09-04T18:16:25.066722+00:00

### `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v6`

Directory mtime: 2026-09-04T18:17:25.452190000Z. Files discovered: 11 artwork, 0 scripts, 9 source-data entries, 0 Markdown records.

Artwork:
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v6/Fig1.pdf` — 2026-09-04T18:17:21.771666+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v6/Fig1.png` — 2026-09-04T18:17:23.128516+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v6/Fig1.svg` — 2026-09-04T18:17:20.669927+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v6/panels/Fig1a.pdf` — 2026-09-04T18:17:18.102211+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v6/panels/Fig1a.svg` — 2026-09-04T18:17:17.319331+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v6/panels/Fig1b.pdf` — 2026-09-04T18:17:18.434267+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v6/panels/Fig1b.svg` — 2026-09-04T18:17:18.360934+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v6/panels/Fig1c.pdf` — 2026-09-04T18:17:18.891360+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v6/panels/Fig1c.svg` — 2026-09-04T18:17:18.762080+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v6/panels/Fig1d.pdf` — 2026-09-04T18:17:19.297403+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v6/panels/Fig1d.svg` — 2026-09-04T18:17:19.170014+00:00

### `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7`

Directory mtime: 2026-09-04T18:20:21.799186000Z. Files discovered: 11 artwork, 0 scripts, 9 source-data entries, 0 Markdown records.

Artwork:
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/Fig1.pdf` — 2026-09-04T18:20:18.148143+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/Fig1.png` — 2026-09-04T18:20:19.452909+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/Fig1.svg` — 2026-09-04T18:20:17.085694+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/panels/Fig1a.pdf` — 2026-09-04T18:20:14.852643+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/panels/Fig1a.svg` — 2026-09-04T18:20:13.950011+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/panels/Fig1b.pdf` — 2026-09-04T18:20:15.120451+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/panels/Fig1b.svg` — 2026-09-04T18:20:15.047626+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/panels/Fig1c.pdf` — 2026-09-04T18:20:15.491288+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/panels/Fig1c.svg` — 2026-09-04T18:20:15.364438+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/panels/Fig1d.pdf` — 2026-09-04T18:20:15.851512+00:00
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/panels/Fig1d.svg` — 2026-09-04T18:20:15.731039+00:00

### `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1`

Directory mtime: 2026-09-14T21:40:42.129943000Z. Files discovered: 11 artwork, 9 scripts, 9 source-data entries, 1 Markdown records.

Artwork:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/Fig1.pdf` — 2026-09-14T21:38:56.226967+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/Fig1.png` — 2026-09-14T21:38:57.459329+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/Fig1.svg` — 2026-09-14T21:38:55.072892+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/panels/Fig1a.pdf` — 2026-09-14T21:38:52.206629+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/panels/Fig1a.svg` — 2026-09-14T21:38:51.345142+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/panels/Fig1b.pdf` — 2026-09-14T21:38:52.645443+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/panels/Fig1b.svg` — 2026-09-14T21:38:52.570161+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/panels/Fig1c.pdf` — 2026-09-14T21:38:53.104999+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/panels/Fig1c.svg` — 2026-09-14T21:38:52.954953+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/panels/Fig1d.pdf` — 2026-09-14T21:38:53.547597+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/panels/Fig1d.svg` — 2026-09-14T21:38:53.420914+00:00

Scripts:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/code/assemble_fig1_vector.R` — 2026-09-14T21:37:34.237729+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/code/fig1_theme.R` — 2026-09-14T21:37:34.235024+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/code/fig1a_overall_distribution_histogram.R` — 2026-09-14T21:37:34.235466+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/code/fig1b_best_match_histogram.R` — 2026-09-14T21:37:34.236016+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/code/fig1c_best_match_categories.R` — 2026-09-14T21:38:28.625390+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/code/fig1d_genomic_tracks.R` — 2026-09-14T21:37:34.237215+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/code/prepare.py` — 2026-09-14T21:37:34.706049+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/code/render.sh` — 2026-09-14T21:38:28.634585+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/code/report.py` — 2026-09-14T21:40:08.653936+00:00

Documentation:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260914_fig1_collaborator_v1/AUDIT.md` — 2026-09-14T21:40:42.015648+00:00

### `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points`

Directory mtime: 2026-09-23T05:55:02.693899000Z. Files discovered: 12 artwork, 9 scripts, 9 source-data entries, 0 Markdown records.

Artwork:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/Fig1.pdf` — 2026-09-23T05:54:22.589244+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/Fig1.png` — 2026-09-23T05:54:23.904608+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/Fig1.svg` — 2026-09-23T05:54:21.593252+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/panels/Fig1a.pdf` — 2026-09-23T05:54:18.989822+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/panels/Fig1a.svg` — 2026-09-23T05:54:18.272209+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/panels/Fig1b.pdf` — 2026-09-23T05:54:19.323319+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/panels/Fig1b.svg` — 2026-09-23T05:54:19.251204+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/panels/Fig1c.pdf` — 2026-09-23T05:54:19.825326+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/panels/Fig1c.png` — 2026-09-23T05:54:20.004093+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/panels/Fig1c.svg` — 2026-09-23T05:54:19.695385+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/panels/Fig1d.pdf` — 2026-09-23T05:54:20.424111+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/panels/Fig1d.svg` — 2026-09-23T05:54:20.299792+00:00

Scripts:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/code/assemble_fig1_vector.R` — 2026-09-23T05:53:43.436540+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/code/fig1_theme.R` — 2026-09-14T21:37:34.235024+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/code/fig1a_overall_distribution_histogram.R` — 2026-09-14T21:37:34.235466+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/code/fig1b_best_match_histogram.R` — 2026-09-14T21:37:34.236016+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/code/fig1c_best_match_categories.R` — 2026-09-23T05:53:43.470566+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/code/fig1d_genomic_tracks.R` — 2026-09-14T21:37:34.237215+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/code/prepare.py` — 2026-09-14T21:37:34.706049+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/code/render.sh` — 2026-09-23T05:53:43.436346+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/best_match_points/code/report.py` — 2026-09-14T21:40:08.653936+00:00

### `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins`

Directory mtime: 2026-09-23T05:55:02.443187000Z. Files discovered: 12 artwork, 9 scripts, 9 source-data entries, 0 Markdown records.

Artwork:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/Fig1.pdf` — 2026-09-23T05:54:14.312931+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/Fig1.png` — 2026-09-23T05:54:15.580516+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/Fig1.svg` — 2026-09-23T05:54:13.087866+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/panels/Fig1a.pdf` — 2026-09-23T05:54:10.316785+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/panels/Fig1a.svg` — 2026-09-23T05:54:09.253967+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/panels/Fig1b.pdf` — 2026-09-23T05:54:10.658543+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/panels/Fig1b.svg` — 2026-09-23T05:54:10.587404+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/panels/Fig1c.pdf` — 2026-09-23T05:54:11.171267+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/panels/Fig1c.png` — 2026-09-23T05:54:11.373643+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/panels/Fig1c.svg` — 2026-09-23T05:54:11.042506+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/panels/Fig1d.pdf` — 2026-09-23T05:54:11.810982+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/panels/Fig1d.svg` — 2026-09-23T05:54:11.696967+00:00

Scripts:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/code/assemble_fig1_vector.R` — 2026-09-23T05:53:43.378057+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/code/fig1_theme.R` — 2026-09-14T21:37:34.235024+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/code/fig1a_overall_distribution_histogram.R` — 2026-09-14T21:37:34.235466+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/code/fig1b_best_match_histogram.R` — 2026-09-14T21:37:34.236016+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/code/fig1c_best_match_categories.R` — 2026-09-23T05:53:43.461210+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/code/fig1d_genomic_tracks.R` — 2026-09-14T21:37:34.237215+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/code/prepare.py` — 2026-09-14T21:37:34.706049+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/code/render.sh` — 2026-09-23T05:53:43.377862+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_comparison_v1/nested_violins/code/report.py` — 2026-09-14T21:40:08.653936+00:00

### `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1`

Directory mtime: 2026-09-23T17:31:24.185914000Z. Files discovered: 12 artwork, 10 scripts, 9 source-data entries, 2 Markdown records.

Artwork:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/Fig1.pdf` — 2026-09-23T17:28:57.421737+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/Fig1.png` — 2026-09-23T17:28:58.728594+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/Fig1.svg` — 2026-09-23T17:28:56.360493+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/panels/Fig1a.pdf` — 2026-09-23T17:28:52.564801+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/panels/Fig1a.svg` — 2026-09-23T17:28:51.650166+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/panels/Fig1b.pdf` — 2026-09-23T17:28:52.991413+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/panels/Fig1b.svg` — 2026-09-23T17:28:52.907228+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/panels/Fig1c.pdf` — 2026-09-23T17:28:53.409838+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/panels/Fig1c.png` — 2026-09-23T17:28:53.691331+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/panels/Fig1c.svg` — 2026-09-23T17:28:53.336679+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/panels/Fig1d.pdf` — 2026-09-23T17:28:54.309103+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/panels/Fig1d.svg` — 2026-09-23T17:28:54.077475+00:00

Scripts:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/code/assemble_fig1_vector.R` — 2026-09-23T06:18:34.044766+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/code/fig1_theme.R` — 2026-09-14T21:37:34.235024+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/code/fig1a_overall_distribution_histogram.R` — 2026-09-14T21:37:34.235466+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/code/fig1b_best_match_histogram.R` — 2026-09-14T21:37:34.236016+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/code/fig1c_best_match_categories.R` — 2026-09-23T17:28:36.471855+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/code/fig1d_genomic_tracks.R` — 2026-09-14T21:37:34.237215+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/code/make_dots.py` — 2026-09-23T17:26:09.746582+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/code/prepare.py` — 2026-09-23T17:25:16.170851+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/code/render.sh` — 2026-09-23T17:28:36.459094+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/validate.py` — 2026-09-23T17:29:38.795516+00:00

Documentation:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/AUDIT.md` — 2026-09-23T17:31:23.436437+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_summary_v1/SUMMARY_STATISTICS.md` — 2026-09-23T17:31:23.435127+00:00

### `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1`

Directory mtime: 2026-09-23T17:31:23.938643000Z. Files discovered: 12 artwork, 10 scripts, 9 source-data entries, 2 Markdown records.

Artwork:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/Fig1.pdf` — 2026-09-23T17:27:52.613420+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/Fig1.png` — 2026-09-23T17:27:53.904538+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/Fig1.svg` — 2026-09-23T17:27:51.567557+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/panels/Fig1a.pdf` — 2026-09-23T17:27:48.451407+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/panels/Fig1a.svg` — 2026-09-23T17:27:47.587533+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/panels/Fig1b.pdf` — 2026-09-23T17:27:48.810210+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/panels/Fig1b.svg` — 2026-09-23T17:27:48.737180+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/panels/Fig1c.pdf` — 2026-09-23T17:27:49.119914+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/panels/Fig1c.png` — 2026-09-23T17:27:49.245376+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/panels/Fig1c.svg` — 2026-09-23T17:27:49.065340+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/panels/Fig1d.pdf` — 2026-09-23T17:27:49.712685+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/panels/Fig1d.svg` — 2026-09-23T17:27:49.595150+00:00

Scripts:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/code/assemble_fig1_vector.R` — 2026-09-23T06:18:34.044766+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/code/fig1_theme.R` — 2026-09-14T21:37:34.235024+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/code/fig1a_overall_distribution_histogram.R` — 2026-09-14T21:37:34.235466+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/code/fig1b_best_match_histogram.R` — 2026-09-14T21:37:34.236016+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/code/fig1c_best_match_categories.R` — 2026-09-23T17:26:52.118426+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/code/fig1d_genomic_tracks.R` — 2026-09-14T21:37:34.237215+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/code/make_dots.py` — 2026-09-23T17:26:09.746582+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/code/prepare.py` — 2026-09-23T17:25:16.170851+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/code/render.sh` — 2026-09-23T17:25:16.156659+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/validate.py` — 2026-09-23T17:29:38.795516+00:00

Documentation:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/AUDIT.md` — 2026-09-23T17:31:23.435641+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_dots_v1/SUMMARY_STATISTICS.md` — 2026-09-23T17:31:23.435127+00:00

### `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1`

Directory mtime: 2026-09-23T19:14:58.121799000Z. Files discovered: 12 artwork, 11 scripts, 9 source-data entries, 2 Markdown records.

Artwork:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/Fig1.pdf` — 2026-09-23T19:13:56.981223+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/Fig1.png` — 2026-09-23T19:13:58.364690+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/Fig1.svg` — 2026-09-23T19:13:55.864621+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/panels/Fig1a.pdf` — 2026-09-23T19:13:52.014270+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/panels/Fig1a.svg` — 2026-09-23T19:13:51.119411+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/panels/Fig1b.pdf` — 2026-09-23T19:13:52.513142+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/panels/Fig1b.svg` — 2026-09-23T19:13:52.440845+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/panels/Fig1c.pdf` — 2026-09-23T19:13:52.985687+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/panels/Fig1c.png` — 2026-09-23T19:13:53.115504+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/panels/Fig1c.svg` — 2026-09-23T19:13:52.922913+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/panels/Fig1d.pdf` — 2026-09-23T19:13:53.740759+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/panels/Fig1d.svg` — 2026-09-23T19:13:53.623186+00:00

Scripts:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/code/assemble_fig1_vector.R` — 2026-09-23T06:18:34.044766+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/code/fig1_theme.R` — 2026-09-14T21:37:34.235024+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/code/fig1a_overall_distribution_histogram.R` — 2026-09-14T21:37:34.235466+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/code/fig1b_best_match_histogram.R` — 2026-09-14T21:37:34.236016+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/code/fig1c_best_match_categories.R` — 2026-09-23T19:13:22.202763+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/code/fig1d_genomic_tracks.R` — 2026-09-14T21:37:34.237215+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/code/make_dots.py` — 2026-09-23T17:26:09.746582+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/code/prepare.py` — 2026-09-23T17:25:16.170851+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/code/prepare_quantiles.py` — 2026-09-23T18:50:54.387174+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/code/render.sh` — 2026-09-23T19:13:22.202327+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/validate.py` — 2026-09-23T19:13:22.203100+00:00

Documentation:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/AUDIT.md` — 2026-09-23T19:14:58.032030+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1/SUMMARY_STATISTICS.md` — 2026-09-23T17:31:23.435127+00:00

### `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1`

Directory mtime: 2026-09-23T06:19:54.463635000Z. Files discovered: 12 artwork, 8 scripts, 9 source-data entries, 1 Markdown records.

Artwork:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/Fig1.pdf` — 2026-09-23T06:18:46.757925+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/Fig1.png` — 2026-09-23T06:18:48.069676+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/Fig1.svg` — 2026-09-23T06:18:45.641429+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/panels/Fig1a.pdf` — 2026-09-23T06:18:42.033745+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/panels/Fig1a.svg` — 2026-09-23T06:18:41.015994+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/panels/Fig1b.pdf` — 2026-09-23T06:18:42.403633+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/panels/Fig1b.svg` — 2026-09-23T06:18:42.325974+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/panels/Fig1c.pdf` — 2026-09-23T06:18:42.946811+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/panels/Fig1c.png` — 2026-09-23T06:18:43.127316+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/panels/Fig1c.svg` — 2026-09-23T06:18:42.788001+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/panels/Fig1d.pdf` — 2026-09-23T06:18:43.565608+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/panels/Fig1d.svg` — 2026-09-23T06:18:43.437087+00:00

Scripts:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/code/assemble_fig1_vector.R` — 2026-09-23T06:18:34.044766+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/code/fig1_theme.R` — 2026-09-14T21:37:34.235024+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/code/fig1a_overall_distribution_histogram.R` — 2026-09-14T21:37:34.235466+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/code/fig1b_best_match_histogram.R` — 2026-09-14T21:37:34.236016+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/code/fig1c_best_match_categories.R` — 2026-09-23T06:14:16.450221+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/code/fig1d_genomic_tracks.R` — 2026-09-14T21:37:34.237215+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/code/render.sh` — 2026-09-23T06:14:15.392356+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/validate.py` — 2026-09-23T06:19:52.509407+00:00

Documentation:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_horizontal_v1/README.md` — 2026-09-23T06:19:54.365636+00:00

### `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1`

Directory mtime: 2026-09-23T06:44:08.715643000Z. Files discovered: 12 artwork, 8 scripts, 9 source-data entries, 1 Markdown records.

Artwork:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/Fig1.pdf` — 2026-09-23T06:42:31.732016+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/Fig1.png` — 2026-09-23T06:42:33.326245+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/Fig1.svg` — 2026-09-23T06:42:30.402465+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/panels/Fig1a.pdf` — 2026-09-23T06:42:26.542645+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/panels/Fig1a.svg` — 2026-09-23T06:42:25.572236+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/panels/Fig1b.pdf` — 2026-09-23T06:42:26.896391+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/panels/Fig1b.svg` — 2026-09-23T06:42:26.826257+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/panels/Fig1c.pdf` — 2026-09-23T06:42:27.609013+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/panels/Fig1c.png` — 2026-09-23T06:42:27.922938+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/panels/Fig1c.svg` — 2026-09-23T06:42:27.356597+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/panels/Fig1d.pdf` — 2026-09-23T06:42:28.369860+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/panels/Fig1d.svg` — 2026-09-23T06:42:28.256757+00:00

Scripts:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/code/assemble_fig1_vector.R` — 2026-09-23T06:18:34.044766+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/code/fig1_theme.R` — 2026-09-14T21:37:34.235024+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/code/fig1a_overall_distribution_histogram.R` — 2026-09-14T21:37:34.235466+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/code/fig1b_best_match_histogram.R` — 2026-09-14T21:37:34.236016+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/code/fig1c_best_match_categories.R` — 2026-09-23T06:41:39.202074+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/code/fig1d_genomic_tracks.R` — 2026-09-14T21:37:34.237215+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/code/render.sh` — 2026-09-23T06:41:39.185890+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/validate.py` — 2026-09-23T06:42:58.190408+00:00

Documentation:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_matrix_v1/AUDIT.md` — 2026-09-23T06:44:08.630725+00:00

### `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1`

Directory mtime: 2026-09-23T18:53:24.619644000Z. Files discovered: 12 artwork, 11 scripts, 9 source-data entries, 2 Markdown records.

Artwork:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/Fig1.pdf` — 2026-09-23T18:51:23.598265+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/Fig1.png` — 2026-09-23T18:51:24.888461+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/Fig1.svg` — 2026-09-23T18:51:22.454309+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/panels/Fig1a.pdf` — 2026-09-23T18:51:18.550480+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/panels/Fig1a.svg` — 2026-09-23T18:51:17.490480+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/panels/Fig1b.pdf` — 2026-09-23T18:51:18.986466+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/panels/Fig1b.svg` — 2026-09-23T18:51:18.914588+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/panels/Fig1c.pdf` — 2026-09-23T18:51:19.391851+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/panels/Fig1c.png` — 2026-09-23T18:51:19.542660+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/panels/Fig1c.svg` — 2026-09-23T18:51:19.329301+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/panels/Fig1d.pdf` — 2026-09-23T18:51:20.186201+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/panels/Fig1d.svg` — 2026-09-23T18:51:19.972076+00:00

Scripts:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/code/assemble_fig1_vector.R` — 2026-09-23T06:18:34.044766+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/code/fig1_theme.R` — 2026-09-14T21:37:34.235024+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/code/fig1a_overall_distribution_histogram.R` — 2026-09-14T21:37:34.235466+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/code/fig1b_best_match_histogram.R` — 2026-09-14T21:37:34.236016+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/code/fig1c_best_match_categories.R` — 2026-09-23T18:50:56.241362+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/code/fig1d_genomic_tracks.R` — 2026-09-14T21:37:34.237215+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/code/make_dots.py` — 2026-09-23T17:26:09.746582+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/code/prepare.py` — 2026-09-23T17:25:16.170851+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/code/prepare_quantiles.py` — 2026-09-23T18:50:54.387174+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/code/render.sh` — 2026-09-23T18:50:54.370144+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/validate.py` — 2026-09-23T18:51:57.167352+00:00

Documentation:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/AUDIT.md` — 2026-09-23T18:53:24.537151+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/SUMMARY_STATISTICS.md` — 2026-09-23T17:31:23.435127+00:00

### `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1`

Directory mtime: 2026-09-23T06:32:18.949401000Z. Files discovered: 12 artwork, 8 scripts, 9 source-data entries, 1 Markdown records.

Artwork:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/Fig1.pdf` — 2026-09-23T06:31:20.232220+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/Fig1.png` — 2026-09-23T06:31:21.599720+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/Fig1.svg` — 2026-09-23T06:31:19.088012+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/panels/Fig1a.pdf` — 2026-09-23T06:31:15.693084+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/panels/Fig1a.svg` — 2026-09-23T06:31:14.788308+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/panels/Fig1b.pdf` — 2026-09-23T06:31:16.041855+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/panels/Fig1b.svg` — 2026-09-23T06:31:15.969699+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/panels/Fig1c.pdf` — 2026-09-23T06:31:16.492585+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/panels/Fig1c.png` — 2026-09-23T06:31:16.663465+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/panels/Fig1c.svg` — 2026-09-23T06:31:16.376115+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/panels/Fig1d.pdf` — 2026-09-23T06:31:17.128626+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/panels/Fig1d.svg` — 2026-09-23T06:31:17.010001+00:00

Scripts:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/code/assemble_fig1_vector.R` — 2026-09-23T06:18:34.044766+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/code/fig1_theme.R` — 2026-09-14T21:37:34.235024+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/code/fig1a_overall_distribution_histogram.R` — 2026-09-14T21:37:34.235466+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/code/fig1b_best_match_histogram.R` — 2026-09-14T21:37:34.236016+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/code/fig1c_best_match_categories.R` — 2026-09-23T06:30:53.300406+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/code/fig1d_genomic_tracks.R` — 2026-09-14T21:37:34.237215+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/code/render.sh` — 2026-09-23T06:30:53.300072+00:00
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/validate.py` — 2026-09-23T06:30:53.300734+00:00

Documentation:
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_stacked_v1/AUDIT.md` — 2026-09-23T06:32:18.869860+00:00


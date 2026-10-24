# Project version snapshot before recursive touch — 2026-09-28

## Scope and capture method

Audit directory: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/PRE_TOUCH_PROVENANCE_AUDIT_20260928`. Metadata scan began 2026-09-28T13:19:29.013955+00:00; metadata pass ended 2026-09-28T13:19:53.040357+00:00; hashing/Git enrichment ended 2026-09-28T13:25:10.360724+00:00. Captured 58,411 non-directory entries and 5,297 directories; 0 scan errors. File inventory includes symlink rows with link targets and does not follow links. It is complete for the included roots, not for every unrelated project under SCRATCH. Root-relative paths are relative to `/mnt/gs21/scratch/john7932`.

Nanosecond epoch mtime plus UTC ISO mtime is authoritative for pre-touch timestamps. atime/ctime, size, inode/device, mode/owner, symlink target and Git classification are also retained. Directory times are in a companion TSV. The scan is sequential, not an atomic filesystem snapshot; a final metadata stability check is supplied separately. No touch, chmod, rename, move, delete, commit or source-output regeneration was performed. No existing status document was updated. Creating this new audit directory necessarily changed its parent directory entry/mtime; that parent’s pre-creation stat is separately saved. Read-only commands may have normal filesystem access-time semantics; no existing timestamp was explicitly set. Content capture used O_NOATIME, with no fallback on permission failure.

| Included root | Files/links/special entries | Regular-file bytes |
|---|---:|---:|
| `/mnt/gs21/scratch/john7932/enformer` | 48,076 | 14,241,342,846,537 |
| `/mnt/gs21/scratch/john7932/phytoformer` | 207 | 2,446,277,755 |
| `/mnt/gs21/scratch/john7932/test_phytoformer` | 3,464 | 37,364,941,326 |
| `/mnt/gs21/scratch/john7932/npz_alyrata_track0` | 449 | 1,581,678,112 |
| `/mnt/gs21/scratch/john7932/npz_alyrata_track1` | 270 | 1,071,700,454 |
| `/mnt/gs21/scratch/john7932/npz_athaliana_zeroshot_alyrata` | 178 | 479,381,787 |
| `/mnt/gs21/scratch/john7932/npz_human_athaliana_zeroshot` | 5,665 | 329,884,642 |
| `/mnt/gs21/scratch/john7932/old_cache` | 82 | 544,493,067 |
| `/mnt/gs21/scratch/john7932/codex_audit_runs` | 1 | 112,611 |
| `/mnt/gs21/scratch/john7932/logs` | 19 | 24,599 |

The exact excluded top-level entries are in scan_metadata.json. They include unrelated species analyses, codex-home/session storage, and generic tmp/runtime directories. Files linked outside scope are not asserted inventoried. This report cannot authorize provenance loss for those excluded trees.

Fresh inventory hashes: 29,330 files, 8,589,528,944 bytes read. Policy: <=16 MiB per file, <=8 GiB total, with Fig1/provenance prioritized; all skipped files still retain path/size/mtime and an explicit reason. Additional targeted Fig1 hashes (up to 128 MiB per file) are in targeted_content_hashes.json. Large model/raw/intermediate files were deliberately not rehashed; prior manifest hashes are retained as historical assertions, not presented as fresh verification.

## Git state

- `/mnt/gs21/scratch/john7932/phytoformer`: branch `main`, HEAD `6091e699a08706e12ee7366ca43dd391f34358f5`; latest commit details: 6091e699a08706e12ee7366ca43dd391f34358f5 / 2026-07-12T20:28:43+02:00 / 2026-07-12T20:28:43+02:00 / Update command to run genomic tracks script with Singularity. Tracked files 115; untracked 2; ignored 0.
- `/mnt/gs21/scratch/john7932/enformer/DL_CRE`: branch `main`, HEAD `3a5fad55ecbf64f46ab550e6c4ee4c8b31133030`; latest commit details: 3a5fad55ecbf64f46ab550e6c4ee4c8b31133030 / 2026-01-22T16:58:43-05:00 / 2026-01-22T16:58:43-05:00 / update align_dedup.sb paths. Tracked files 106; untracked 0; ignored 0.
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer`: branch `publication-audit-hpc`, HEAD `11bb642ebe9b1d897c22149f474cad4e9004e0fc`; latest commit details: 11bb642ebe9b1d897c22149f474cad4e9004e0fc / 2026-09-10T03:16:27-04:00 / 2026-09-10T03:16:27-04:00 / Add canonical manuscript tables with explicit paired-delta summaries. Tracked files 567; untracked 1074; ignored 536.

git_state_pre_touch_20260928.txt contains each raw status, branch, commit and latest date/message. Per-repository TSVs classify tracked/untracked/ignored paths; all-ref history, reflogs, refs, tracked binary diffs and staged diffs are retained separately. GIT_OPTIONAL_LOCKS=0/--no-optional-locks prevented status index refresh. Raw status includes the new audit’s own untracked files because the audit necessarily existed before Git capture; these are audit-created and not prior project changes. The active repo’s seven pre-existing modified tracked paths are recorded verbatim; no commit was made.

## Major output and analysis families

### Figure 1 and Fig. 1c

- Scientific/submission canonical: `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7`.
- Latest documented visual candidate: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_fixed_strips_v1`. It is not a canonical replacement and remains for user review.
- Previous candidate: quantile_dots_v1 (vertical offsets/different sizes), then dots_v1 + summary fallback, matrix_v1, stacked_v1, horizontal_v1, split/nested alternatives, September 14 offset violins. The detailed Fig1c report distinguishes branches and covers all 24 discovered workflow/output roots.
- Scientific source: canonical 5,313 × 176 Pearson matrix and genomic-window null; current panel c uses 175 eligible targets with the explicit total-H3 exclusion. September 14 adds descriptive mean/variance and target-block bootstrap without replacing canonical correlations. September 23 changes presentation only.
- Active canonical production scripts: revalidation/run_fig1_canonical_figure.sh, prepare_fig1_canonical_panels.py, plots/assemble_fig1_vector.R and plots/fig1c_best_match_categories.R. Recent candidates carry local code/ snapshots, separate from these production defaults. Their local render.sh selects the intended version.

### Figure 2

- Latest explicitly documented artwork revision: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260910_scratch_comparison`. FIGURE2_REVISION.json explicitly supersedes the frozen parent’s artwork, with scratch overlay and subsequent label refinements.
- Frozen scientific parent: `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3`, governed by revalidation/figure2_publication/CANONICAL_NATURE_PLANTS_FIG2.json. Retain both identities; the old canonical contract alone does not describe the later scratch-comparison artwork.
- Immediate visual predecessors are previous_panel_b_label/ and previous_histogram_labels/ beneath the September 10 root; older Chr4 v1/v2, shared-locus, best-match, globalplant and failed layout outputs are explicitly historical. DATED_AND_VERSIONED_DIRECTORIES_20260928.tsv records all discovered names/times.
- Sources: dataset_403c3e65774b1253; canonical 176-track checkpoint SHA 52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4; canonical RC-TTA evaluation; converged probe/subset source tables. Scratch checkpoint SHA 5f2ec399a90b52acd8eb5d1e1f7145728a19cbe1d02111d306f20514d3a7ac5e is recorded by the September 10 revision. These large checkpoints were not rehashed for this audit.
- Scripts: plots/assemble_fig2_vector.R; plots/extended_data_scratch_comparison.R; revalidation/figure2_scratch_comparison/{prepare.py,render.sh,validate.py}; canonical wrapper revalidation/figure2_publication/run_figure2.sh. Revision JSON, audits, source tables and SHA manifests provide strong lineage.

### Figure 3

- Latest documented final checkpoint/figure pipeline: `/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2`, with artwork under figure/. PUBLICATION_STATUS.md’s final-checkpoint section and revalidation/run_fig3_final_canonical_checkpoint.sh establish authority.
- Immediately preceding unsuffixed final-checkpoint root is a failed preflight, not interchangeable with _v2. Older figure3_publication_context_dependent_20260904 and the 20260831 sum/scale1/softclip192 variants are preserved scientific/presentation predecessors. Numerous pre_* geometry packages are historical, not current.
- Sources: final canonical A. thaliana checkpoint 52a66b1b…eecb4, canonical regenerated A. lyrata targets, 176 prediction tracks, validation-window channel selection followed by held-out retrieval. Existing reports document species-specific ChIP soft clipping 192 and validation/test separation. The current audit records provenance, not a fresh scientific recomputation.
- Scripts and records: revalidation/run_fig3_final_canonical_checkpoint.sh, revalidation/figure3_target_preprocessing/, final root provenance/logs/figure, PUBLICATION_TFR_CROSS_FIGURE_AUDIT.md. Figures/metrics under legacy intermediate roots should not be selected by mtime.

### Training, preprocessing, source data and revalidation

- `/mnt/gs21/scratch/john7932/enformer/athaliana/` and `/alyrata/` contain original/processed genomes, targets, predictions, checkpoints and successive revalidation runs; `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/revalidation/` contains workflow code/contracts and local audit artifacts.
- Current publication A. thaliana preprocessing is tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap, not every older generic path in PUBLICATION_PATHS.local.yaml. That file still contains historical defaults; explicit dataset manifests/canonical contracts and later status records are stronger evidence.
- Minimal-track/probe lineage: subset_finetune_frozen_preprocessing/, subset_frozen_preprocessing/figure2b_converged_probes_20260830, linear_probe_converged_final/. Scratch lineage: publication_controls/canonical_scratch_20260909 and audit/scratch_control_20260909; large publication_controls_20260727 artifacts are historical. Do not equate similar script names with canonical authority.
- Older SCRATCH /phytoformer checkout is main at July 12; the active /test_phytoformer/phytoformer checkout is publication-audit-hpc at September 10 with subsequent uncommitted work. enformer/DL_CRE is a separate preprocessing repository, also captured.

### Manuscript and text outputs

- Located manuscript named by the project registry: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer_paper_NP.pdf`. Its metadata/hash is in the manuscript inventory; no editable-source authority is inferred from the PDF.
- Current generated tables: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_tables_20260910`, with PROVENANCE.md, source_files.json, release validation, exact table generators and paired-delta clarification. The status file documents in-place editorial table clarifications; Git and saved provenance are stronger than mtime for their intended sequence.
- Fig1c manuscript amendments: audit/fig1c_stats/MANUSCRIPT_FIG1C_AMENDMENTS.md; figure roots retain results/statistics summaries. MANUSCRIPT_AND_TEXT_OUTPUTS_20260928.tsv lists every discovered manuscript/text/table candidate matched by the stated naming/extension search. This is a locator, not a claim every file was part of the submitted manuscript.

## Saved evidence and chronology reconstruction

- all_files_pre_touch_20260928.tsv is the complete scoped file inventory; directories_pre_touch_20260928.tsv preserves directory dates; snapshot.sqlite supports queries.
- FIG1C_VERSION_HISTORY_PRE_TOUCH_20260928.md, FIG1C_IDENTIFIED_ITERATIONS_20260928.tsv and fig1_versions_evidence.json record versions, scripts, sources, final artwork, original times and ambiguities. Recent SVG/PDF/PNG plus selected Markdown/code/contracts are copied under evidence/ using absolute-path hierarchy.
- EXISTING_AUDITS_AND_LOGS_INDEX_20260928.md and .tsv locate all selected existing provenance records. DATED_AND_VERSIONED_DIRECTORIES_20260928.tsv preserves dated/archived/failed directory names. Git history/reflog and diffs preserve the distinction between committed history and working-tree state.
- Evidence priority: explicit canonical/revision contracts and parent-hash relationships > Git history/internal run timestamps > audited dated directories > file mtime. None of these establishes an unrecorded user approval.

## Final read-only stability check

The inventories contain **58,411 files and 5,297 directories**, with no metadata
scan errors. Final file sizes, mtimes and ctimes all match the initial metadata
pass; a second traversal found no added/missing paths outside this audit. All
three Git statuses are unchanged after excluding audit-created files. Both TSVs
passed exact counts, unique-path and original-mtime checks against the metadata DB.

The strict raw `final_validation.json` is REVIEW because two tool-associated
directories, `.codex` and `.agents` under the active repository, changed directory
mtime/ctime during execution. Their sizes and recorded contents did not change;
no audit command explicitly wrote or set times there. The exact cause is not
established by this audit. Both original and observed later timestamps are retained.
`final_assessment.json` classifies this as PASS_WITH_DISCLOSED_METADATA_CHANGES:
no existing project file content/mtime/ctime change, with those directory exceptions.

Ordinary read-only traversal/Git inspection advanced access times for 5,729 entries;
`atime_observations.json` retains both old/new atimes. Hashing/evidence capture used
O_NOATIME, but enumeration/Git have normal access-time semantics. No timestamps
were explicitly set or restored. Creating this audit directory necessarily changed
its parent; parent_directory_before_creation.json preserves the earlier parent stat.

An initial archive was sealed before the strict directory-change review was resolved.
It is retained as an intermediate, not the final delivery. Use the archive whose
name ends `_FINAL.tar.gz`, with FINAL_SHA256SUMS, FINAL_ARCHIVE_SHA256.txt and
FINAL_PACKAGE_VALIDATION.json. The final package includes this clarification.

## Provenance assessment before recursive touch

**For the inventoried Phytoformer/Enformer trees, the main version chronology is sufficiently documented to survive loss of meaningful mtimes once this audit package is verified and retained.** It is not a backup of raw data/models and does not certify purge-policy behavior. Copy the sealed audit package to non-SCRATCH storage before relying on it; under the requested write restriction no off-SCRATCH copy has been made.

**Strongest provenance:** canonical Figure 1 v7 sources and null audit; the recent Fig1c local code/output/hash chains; Figure 2 frozen contract plus explicit September 10 artwork revision; final Figure 3 checkpoint/prediction/selection logs; canonical dataset manifests and manuscript table provenance. Fresh checks validate current Fig1 output/source identity without rerunning analyses.

**Remaining ambiguity:** exact intermediate failed/in-place render attempts; untracked artwork outside Git; copied source mtimes; generic historical paths in PUBLICATION_PATHS.local.yaml; latest-vs-canonical selection; external manuscript/editor changes not saved here. Large files have metadata and prior manifest lineage but may lack fresh hashes. Excluded SCRATCH trees are outside this safety conclusion.

**Fig1c:** yes, its recovered progression is documented well enough to reconstruct the saved design sequence. Fixed_strips_v1 is the latest documented candidate, while September 4 v7 remains canonical. The user’s remembered further axis-width/legend/two-line-n refinements are not established by a later artifact. Latest c/a drawable widths demonstrably differ. This uncertainty is now explicitly preserved rather than guessed away.

**Additional pre-touch notes:** this audit itself supplies the needed non-invasive note for the latest Fig1c status and unfulfilled alignment preference. Preserve the fixed-strips root, canonical v7 root, September 10 Figure 2 revision marker, final Figure 3 _v2 lineage and the modified/untracked working tree. If a newer preferred Fig1c or editable manuscript lives outside scope, inventory it before touching that location. Do not relabel any candidate as canonical merely because its mtime is newest.

**Recommendation:** proceed from a provenance standpoint for the captured roots only after checking final_assessment.json, final_validation.json and FINAL_SHA256SUMS and retaining the audit outside the purge-prone area. No existing file was touched or modified by this audit; the requested recursive touch remains entirely the user’s action.

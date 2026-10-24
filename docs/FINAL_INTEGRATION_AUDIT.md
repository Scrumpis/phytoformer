# Final integration audit

> The October 24 final pass in section 10 supersedes integration status below. Sections 1–9 preserve
> the independent October 23 audit. Repository integration, manuscript readiness and public release
> are separate gates. Figure3 deterministic artwork is **not** a passed manuscript-statistics check.

## 1. Verdict

**Conditionally ready for human integration review; not certified for public release or manuscript submission.**
**Submission blocker:** the draft carries the older August31 Figure3 numerical fingerprint. Current
held-out active top0.1% enrichment is0×, not84×; the strongest-at-most-stringent interpretation must change.

The independent review found no lost inventoried files, repaired two unambiguous historical literal-path
syntax errors, and fixed fresh-clone validation/ignore-policy defects. It also established a substantive
manuscript/approved-lineage mismatch beyond the first report's median checks. No scientific result,
checkpoint, raw data, manuscript PDF, branch or Git index was changed.

Branch/commit remain `publication-audit-hpc` / `f678cc4c16814d051f9d3cfc4839ee97f09236c1`.
All20 panel script/assembler records match the current source hashes, including the
preserved pre-existing edits. Do not roll them back merely to make Git status clean.
All proposed files remain unstaged; a clone of the existing HEAD alone would omit the cleanup.
Review and integration must include destinations, aliases, docs, tools, skills, tests and manifests together.

## 2. Preservation and Git contents

The independently recomputed full-worktree SHA256 pass covers all **4693 unique original paths** and
all **3074 relocated files**. At audit start:4621 byte-identical;7 documented root-path repairs with
verified originals;7 documentation/config changes with original backups;58 regenerated cache files.
No missing paths, unexplained changes, blank classifications, moves absent from inventory or wrong
old-path aliases were found.821 files retain explicit unknown status; unknown is an accountable category,
not a claim that their scientific role is resolved. Protected provider/Git internals were documented exclusions.

Git blob comparison covers894 baseline tracked files: exactly the6 original dirty user files differ from
HEAD. Thus the initial preservation claim is supported independently of the original checker.
Evidence: `integration_audit/preservation.json`, `git_history_comparison.json` and starting Git status.
The two subsequent syntax repairs and test/checker changes are separately backed up/hash-chained in
`integration_audit/changes.json`; the first audit records were not rewritten to conceal them.

**Demonstrated clone bug repaired:** the old structural checker demanded ignored logs, caches and
model artifacts. A proposed-commit snapshot reproduced the failure. Default validation now hashes
2083 distributed relocated files and explicitly excludes958 retained local artifacts plus33 caches;
`--include-local-artifacts` separately hashes3041 scientific/source/log files, excluding only33 caches.
The test proves missing/corrupt required source still fails and full-local mode rejects absent artifacts.
Every move is covered by `artifact_policy.json`; exclusions preserve original paths, sizes and hashes.

**Frozen seals versus ignores:**13 tiny `.uuid` files were required by unchanged Figure2/Extended Data2
SHA256SUMS but excluded by blanket ignore rules. Exact exceptions now include those files. No frozen
code/seal was edited. This exposes a flaw in the first report's assumption that ignored metadata was irrelevant.

`tools/prepare_integration_snapshot.py` materializes current tracked files plus nonignored new files,
removes tracked-child traversal through directory aliases from the *proposal*, and preserves symlinks
without modifying Git. Snapshots are under `/tmp/phytoformer-integration-*`; original files are untouched.
The verified source snapshot is about303MB, with no dangling aliases; it contains canonical code/config/docs,
all five skills and tests. Data/weights/SIFs remain declared external dependencies, not hidden source omissions.
No tracked file is currently ignored. Historical figures remain duplication (~100 exact source groups);
reduction is optional and no provenance was removed. Two tracked Arial font binaries require redistribution
rights review. Large data/model artifacts remain local/ignored; the2 tracked frozen Figure1 tables remain.

## 3. Canonical workflow status and coverage

| Layer | Actual validation | Limit |
|---|---|---|
| Existing worktree tests |202 passed,10 warnings | Includes one existing external historical BigWig test |
| Proposed-source snapshot suite |206 passed,10 warnings | Same shared scientific environment; external paths were still accessible |
| Source-only subset | `-m "not hpc"` excludes the newly marked external-data test | 205 passed,1 deselected,8 warnings in48.58s; existing external data test excluded |
| Structural preservation |2083 portable and3041 full-local files hash-checked | Does not prove scientific validity |
| Python/shell/R syntax | Two literal path breaks repaired;133 shell scripts initially parse;12 current figure R files parse | Parseability is not execution |
| Imports/CLIs |8 safe shared modules import;8 entrypoints emit --help successfully | Trainer is a CLI with top-level initialization, not a generally import-safe library |
| Figure1 frozen package | Whole package/artwork hashes,935088 observed/shuffled pairs and exact maxima verified | No new human-head inference/null generation |
| Figure2 and Extended Data2 | Unchanged frozen seals, mandatory scratch/fine-tuning series,176 paired rows verified | Full re-render not executed |
| Figure3 artwork |176 tracks/352 cells, parent/lower-artwork preservation; separate source-build smoke yields byte-identical SVG/PNG and passes validator | Artwork unfrozen; inherited absolute HPC provenance used; PDF bytes differ |
| Current Figure3 science |33 input identities,352 cell identities,24 enrichment count formulas;7 local correlations independently re-extracted and8 used BigWigs rehashed;24 saved BED intersections checked | No new inference or independent global-bin extraction |
| Portable research records |72 files pass in proposed snapshot | External original runs are not bundled |

R-based Figure1/2 re-rendering is blocked by environment evidence: hostR4.3.2 lacks ggplot2/patchwork/readr/dplyr/rtracklayer;
the existing plotting SIF cannot start (FUSE unavailable, extraction fallback fails without setuid support).
No permission bypass/install was attempted. Isolated `pip check` still reports TensorBoard/protobuf conflict
and conda-verify platform support; the unisolated invocation additionally exposed inherited HPC Python-path
contamination. Neither environment was modified. Passing CPU tests does not certify full runtime parity. Metadata inspection also found that pytest7.4.0
was supplied by the inherited HPC Python path and is absent with PYTHONPATH cleared. Added
`reproducibility/requirements-audit.txt` for the actually used pytest/PyYAML test tools; no installation
was performed. A clean isolated environment build remains unverified. Both inherited and isolated
package inventories are recorded, rather than describing this as a hermetic clone test.

A snapshot in `/tmp` is not a network-isolated machine: the existing historical Figure3 local-correlation
test read external data even from that snapshot. It is now marked `hpc`, registered in pytest.ini, and
explicitly excluded by source-only commands. Current Figure3 signal rechecks are reported separately.
Use `python -m pytest -m "not hpc" tests/publication_readiness tests/h2az_only tests/reorganization tests/integration`.

Figure1 frozen `code/render.sh` writes in place and must not be used as a safe regeneration entrypoint.
The reproduction guide now routes explicit source-table assemblers to new outdirs. Figure2 requires
`--scratch-paired`; the August-only wrapper is not a replacement for approved scratch-overlay artwork.
Historical builders with old root assumptions are preserved, not certified universally portable.

## 4. Figure3 and Methods discrepancies

The current manuscript PDF SHA256 remains
`2a47ebafe4e133c7949ef43804a2f4e670aacdb43dfab11632e3dfbdbbdc745d`.
It was read by pdftotext; local full extraction is ignored to avoid publishing an unfinished draft incidentally.
All rows below are **proposed corrections for review**. The manuscript and scientific results are unchanged.

Independent historical recomputation reproduces the draft's August31 fingerprint: maxima0.571851/0.432322,
21 outputs above0.5, assay medians0.537/0.460/0.352/0.519/0.345/0.285/0.134, and whole-genome84.085×
at0.1%. Current science is September4v2: final checkpoint and validation-selected channels tested on95 windows.
The two retrieval populations are1,546,064 historical genome-wide bins versus85,120 current held-out bins.
They cannot be treated as a numerical-only typography update. The first audit also misdescribed0.572 as
a same-mark median: the draft actually calls the best output a “median,” whereas the recovered number is a maximum.

| Manuscript statement | Actual source evidence | Verified? | Cause | Proposed correction | Scientific consequence |
|---|---|---|---|---|---|
| L220: best output reached median r=0.572 /0.432 | Current global pairwise matrix maxima0.629785/0.466426; historical August31 maxima0.571851/0.432322 | Verified | August31 numerical fingerprint plus maximum/median wording error | Report maximum across176 outputs0.630/0.466; if medians are intended, define assay populations separately | Quantitative correction; stronger maxima; does not establish a different biological mechanism |
| L242–244: H3K27ac→H3K4me3 median 0.537 | 352-row current matrix; exact artwork-ID/cell agreement; median=0.612487299197 | Verified | Exact historical August31 rounding fingerprint | Replace with 0.612 for current lineage | Changes quantitative assay comparison; broad active-mark transfer remains descriptive |
| L242–244: H3K9ac→H3K4me3 median 0.460 | 352-row current matrix; exact artwork-ID/cell agreement; median=0.489455748410 | Verified | Exact historical August31 rounding fingerprint | Replace with 0.489 for current lineage | Changes quantitative assay comparison; broad active-mark transfer remains descriptive |
| L242–244: H3K36me3→H3K4me3 median 0.352 | 352-row current matrix; exact artwork-ID/cell agreement; median=0.413549590116 | Verified | Exact historical August31 rounding fingerprint | Replace with 0.414 for current lineage | Changes quantitative assay comparison; broad active-mark transfer remains descriptive |
| L242–244: H3K4me3→H3K4me3 median 0.519 | 352-row current matrix; exact artwork-ID/cell agreement; median=0.538719686435 | Verified | Exact historical August31 rounding fingerprint | Replace with 0.539 for current lineage | Changes quantitative assay comparison; broad active-mark transfer remains descriptive |
| L244:21/176 outputs exceed0.5 | Current matrix23/176; historical matrix21/176 | Verified | August31 numerical fingerprint | 23/176 | Numerical correction |
| L246/250: H3K27me3→H3K27me3 median0.345 | Current matrix/artwork median0.395967478740 | Verified | Exact historical August31 rounding fingerprint | 0.396 | Quantitative correction; H2A.Z association remains positive, not causal |
| L246/250: H2AZ→H3K4me3 median0.285 | Current matrix/artwork median0.281220719844 | Verified | Exact historical August31 rounding fingerprint | 0.281 | Quantitative correction; H2A.Z association remains positive, not causal |
| L246/250: H2AZ→H3K27me3 median0.134 | Current matrix/artwork median0.245503001617 | Verified | Exact historical August31 rounding fingerprint | 0.246 | Quantitative correction; H2A.Z association remains positive, not causal |
| L253–255: active local r0.70–0.82; repressive0.81; H2A.Z0.41/0.60 | Current seven local correlations independently re-extracted from exact-coordinate BigWigs on25bp display bins; active0.750739–0.877881; repressive0.777115; H2A.Z0.380491/0.637553 | Verified | Older browser-source lineage | Active0.75–0.88; repressive0.78; H2A.Z0.38/0.64; disclose25bp display aggregation and illustrative selection | Changes local labels; does not establish representative performance |
| L260–263: H3K4me3 top0.1% enrichment84× | Current95-window test table; K*N/(n_true*n_pred)=0.000000000000; saved BED intersections independently checked | Verified | Historical whole-genome84× fingerprint; checkpoint/channel/population differ from current held-out test design | Report 0.000× at top0.1%; preserve count-based denominator/ties | The84× at0.1% claim and strongest-at-most-stringent active-peak explanation are unsupported by current lineage; revise interpretation |
| L260–263: H3K4me3 top0.5% enrichment30× | Current95-window test table; K*N/(n_true*n_pred)=6.097555599639; saved BED intersections independently checked | Verified | Historical whole-genome84× fingerprint; checkpoint/channel/population differ from current held-out test design | Report 6.098× at top0.5%; preserve count-based denominator/ties | The84× at0.1% claim and strongest-at-most-stringent active-peak explanation are unsupported by current lineage; revise interpretation |
| L260–263: H3K4me3 top1% enrichment22.4× | Current95-window test table; K*N/(n_true*n_pred)=12.868467636420; saved BED intersections independently checked | Verified | Historical whole-genome84× fingerprint; checkpoint/channel/population differ from current held-out test design | Report 12.868× at top1%; preserve count-based denominator/ties | The84× at0.1% claim and strongest-at-most-stringent active-peak explanation are unsupported by current lineage; revise interpretation |
| L260–263: H3K4me3 top2% enrichment16.3× | Current95-window test table; K*N/(n_true*n_pred)=13.463564711818; saved BED intersections independently checked | Verified | Historical whole-genome84× fingerprint; checkpoint/channel/population differ from current held-out test design | Report 13.464× at top2%; preserve count-based denominator/ties | The84× at0.1% claim and strongest-at-most-stringent active-peak explanation are unsupported by current lineage; revise interpretation |
| L260–263: H3K27me3 top0.5% enrichment8.2× | Current95-window test table; K*N/(n_true*n_pred)=6.970193252538; saved BED intersections independently checked | Verified | Historical whole-genome84× fingerprint; checkpoint/channel/population differ from current held-out test design | Report 6.970× at top0.5%; preserve count-based denominator/ties | The84× at0.1% claim and strongest-at-most-stringent active-peak explanation are unsupported by current lineage; revise interpretation |
| L260–263: H3K27me3 top1% enrichment11.8× | Current95-window test table; K*N/(n_true*n_pred)=13.359537067365; saved BED intersections independently checked | Verified | Historical whole-genome84× fingerprint; checkpoint/channel/population differ from current held-out test design | Report 13.360× at top1%; preserve count-based denominator/ties | The84× at0.1% claim and strongest-at-most-stringent active-peak explanation are unsupported by current lineage; revise interpretation |
| L263: H3K27me3 peaks at1% | Current full12-threshold grid must be described from current counts;1%=13.359537× | Verified numeric point; peak location checked in supplied JSON | Historical curve interpretation | Review current full curve; do not reuse old maximum/biological architecture explanation | Mechanistic attribution remains untested |
| L363–364/410:196608-bp signal windows,80/10/10 splits | Current BEDs/statistics: input196608; target114688=896×128,crop40960/flank;473/46/46,761/92/95; zero full-context cross-split overlaps previously checked | Verified geometry/counts from manifests/BED; serialized padding/homology not certified | Conflating input with target and nominal pre-filter split ratios | Specify input/target widths, resulting counts, full-context filtering and retained split-priority procedure | Reproducibility and evaluation population; no new leakage detected |
| L389–406: technical replicates averaged; singleton experiments excluded | Targets/group identifiers document averaged contributors; technical versus biological independence is not established for every group | Unverified as universal statement | Overgeneralizing curated grouping | Use replicate-group averaging; state supported replicate type per source; audit singleton exclusions from original grouping logs | Affects unit of replication and uncertainty interpretation |
| L399: fastp1.0.1 | Repository build recipe FROM staphb/fastp:0.24.1; executed raw-read binary not revalidated | Conflict in documentation/build recipe; actual version unverified | Unsealed raw-read software version | Recover original processing logs/image digest before specifying binary version | Provenance, potentially preprocessing reproducibility |
| L400:TAIR10 accessionGCF_020379485.1 | Local reference identity uses filenameGCF_000001735.4_TAIR10.1_genomic_clean.fa; no assembly-equivalence claim inferred from names | Verified filename discrepancy; accession equivalence unresolved | Reference identifier transcription or different raw source | Reconcile accession/assembly using original FASTA headers/source archive and digest | Potential coordinate-reference interpretation; no assembly swap performed |
| L427: ambiguous bases excluded | Executed trainer one-hot encodes5 codes then slices4 channels, leaving code4 all-zero; not evidence ambiguous windows/bases removed | Verified code | Loose wording | Ambiguous base code represented as all-zero four-channel vector; distinguish window filtering | Sequence semantics; no computational correction |
| L429–430:5131 human outputs; genome-wide correlation | Frozen Figure1 has5313×176=935088 pairs from46 held-out windows; frozen maxima independently verified | Verified | Typo and evaluation-scope generalization | 5313 human outputs; pooled bins from46 held-out windows | Changes evaluation scope and generalization wording |
| L436:120000-step warmup | Hash-checked canonical protocol specifies625 optimizer updates; launch wrapper at recorded Git commit passes625; executed historical trainer default5000 would require override | Verified recorded protocol/wrapper; exact original full argv not independently recovered here | Conflating probe optimization budget with full-model warmup | 625 accumulation-adjusted optimizer updates for full176 protocol; document probe schedules separately | Training reproducibility; avoid overstating runtime-level evidence |
| L437:maximum60epochs | Executed provenance max_epochs100; log reaches74; selected66; trainer/log hashes reverified | Verified | Historical trainer default versus actual override | Maximum100; validation-selected66, stopped74 | Checkpoint/training identity |
| L432–440:Adam2e-4,batch2×8,clip0.2,RC,jitter±3 | Recorded config and executed trainer support these; log confirms shape2×196608×4 and2×896×176 plus effective batch16 | Supported; not re-trained | No discrepancy in listed values | Retain; distinguish final FP16 model from BF16 subset protocol | Protocol clarity |
| L446–449: nested subset prefixes across sizes | Frozen subset_tracks.tsv independently checked:18/18 adjacent-size comparisons nested across3 replicates | Verified; no discrepancy | N/A | Retain nesting statement; clarify dependence across subset sizes | Do not treat sizes as independent selections |
| L465/468:identical hyperparameters/optimization;LR=X | Frozen subset workflowBF16/Adam1e-4 versus full176FP16/Adam2e-4; converged cached-head probes have separate optimization schedules | Verified distinct recorded workflows | Methods placeholders and conflating full/head-only protocols | Fill separate protocols, checkpoints, budgets and selection rules from panel2b records | Comparative interpretation and reproducibility |
| L458–479:same evaluation procedure across experiments | Figure1 held-out46-window pairwise; Figure2 RC-TTA TFRecord evaluation; Figure3a global BigWig;3b25bp display bins;3c95 test windows after92-window validation channel selection | Verified code/table design | Overgeneralized shared pipeline description | Describe each population, aggregation, activation and RC/TTA setting separately | Evaluation semantics and target-label use |
| L474–485:no further training; best matching outputs | Weights unchanged but same-mark channels42/81 selected using A.lyrata validation labels; target-derived softclip192 used | Verified selector/provenance; model inference not rerun | Omitted distinction between weight transfer and output selection | Zero-shot weights with validation-guided same-mark channel selection; held-out retrieval only | Weakens any label-free selection claim; held-out test design remains |
| L487:Tidyverseversion4.3.3 | 4.3.3 is plotting image R tag; hostR4.3.2; exact executed package versions not newly inspected because container cannot start | Partly verified; package/version statement unsupported | R/image version confused with tidyverse package version | Report actual R and package lock versions from publication runtime | Provenance |
| L503–504:all data/checkpoints on Zenodo | No remote deposit audit performed; current model is trained on A.thaliana and applied to A.lyrata, not an A.lyrata-trained model | Unverified deposition completeness; lineage wording misleading | Availability section not reconciled | Inventory deposited artifacts/digests and distinguish target-species predictions from trained checkpoints | Public reproducibility and model identity |

Evidence is programmatic in `figure3_recomputed.json`, `historical_figure3_fingerprint.json`,
`current_signal_validation.json`, `training_evidence.json` and `subset_nesting.json`.
`tools/audit_figure3_sources.py` recomputes current table statistics without calling the old collector.
The final plant checkpoint was also rehashed read-only and matches
`52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`
(`checkpoint_identity.json`); no model weights were loaded.

Current local correlations use2001 display bins (25bp, inclusive50,001bp window), not2001 independent128bp bins.

**Scientific recommendation:** retain the final Figure2-consistent checkpoint lineage; do not revert to the
older model/population to restore84×. Reconcile manuscript text/curves before freezing Figure3. The
broad active/repressive associations remain supported descriptively, but extreme active enrichment at0.1%
and its strongest-at-highest-stringency explanation do not. No causal chromatin mechanism follows from
these correlations. Keep supplementary H2A.Z/donor/seed/runtime analyses as explicitly bounded descriptive
support pending inclusion review; missing matched controls prevent a pretraining-benefit claim specific to
H2A.Z-only adaptation. This is a recommendation, not a forced inclusion or artwork-freeze decision.

## 5. Agent integration

All five skills have valid frontmatter, real references and tested relevant commands. One challenge-test
reference was made explicit. Root AGENTS.md lists all five exact files for manual loading.
`.agents/` has mode0555 and is expressly read-only in the session policy; user-scoped locations are outside
writable roots. No chmod, installation overwrite or protected-path write was attempted.
[Official skill documentation](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)
describes repository/user discovery and symlink support. Those capabilities do not confer write permission.
Automatic discovery is **not verified**; manual skill use is supported and sufficient for current review.

## 6. Blockers by gate

| Gate | Required action |
|---|---|
| Before integration into main | Review the6 original dirty scientific/plot/test changes separately from structural/syntax fixes; include physical destinations and relative aliases together; inspect proposed-content manifest and final clone results; preserve local-artifact exclusions/backup records |
| Before public GitHub release | Owner-approved LICENSE/CITATION; audit third-party/vendored code notices and Arial font redistribution; review recorded user/HPC paths; publish external artifact locations/hashes with a verified access/deposition inventory; review historical Git credentials beyond the bounded content scan |
| Before manuscript submission | Reconcile all Figure3 values/populations and interpretation; finish Methods with exact model/head/checkpoint/geometry/schedules/preprocessing; decide supplement numbering/inclusion and Figure3 freeze; verify raw-read software/reference provenance and final data deposit contents |
| Optional improvements | Retire compatibility aliases after external callers migrate; reduce historical duplicates via a versioned archive; make legacy builders generally portable; turn CLI-only trainer into an import-safe library only as a separately scoped change |

The bounded proposed-content signature scan found no private-key/AWS/GitHub-token signatures;
this does not clear Git history or establish an exhaustive credential audit.

No repository LICENSE was found. MIT/BSD-3-Clause/Apache-2.0 are possible owner-review candidates,
not assigned permissions or a recommendation that any is legally available. Installed dependency metadata
and container recipes are evidence of package identity, not evidence of redistribution rights. In particular,
tracked Arial fonts need explicit review independently of any license chosen for original Phytoformer code.

## 7. Precise remaining actions

1. Review the proposed Git content paths, five recorded post-audit source/test changes and six pre-existing
   user changes. Integrate files/aliases atomically through the chosen Git process; no index/commit action was taken here.
2. Apply/review manuscript corrections from the discrepancy table using the verified final lineage. Resolve
   target-informed selection language, top0.1% interpretation and supplementary/artwork decisions before submission.
3. On a runtime able to execute the exact plotting image, render source tables into new directories and compare
   outputs without overwriting frozen packages. Resolve runtime dependency conflicts in an isolated environment.
4. Before release, resolve license/font/third-party rights, citation metadata, public artifact packaging/access and
   historical credential/path review. Preferred automatic skill discovery can be installed by an authorized maintainer;
   manual paths already work.

No Slurm/GPU work, branch creation/switch, staging, commit, push, merge, history rewrite or file deletion occurred.

## 8. Final verification record

`integration_audit/verified_clone_results.json` records exact commands/cwd/exit status for all7 final
checks: source-only suite **205 PASS/1 deselected**, portable structure, Figure1 freeze, Figure2 freeze,
Extended Data2 freeze, Figure3 artwork and72 portable records all PASS. The unchanged canonical
package seals pass in the proposed snapshot after the13 ignore exceptions. Full-local mode separately
passes3041 moved files. All20 panel script/assembler hashes match. Figure3 generation-time code seals are addressed below. All377 proposed Python sources outside
explicit original-backup namespaces parse, as do133 shell scripts;12 figure R sources parse.

The current active retrieval curve peaks at **2% (13.463565×)**, not0.1%; the current repressive peak
remains at1% with **13.359537×**. These are saved held-out peak-set statistics, not functional validation.

The first attempt to run frozen checks concurrently with snapshot copying encountered incomplete files;
it was not treated as a scientific failure. All final checks above ran sequentially after snapshot creation.
The genuine ignored-UUID failure was reproduced and fixed independently. Failed/development logs are
preserved locally. No package installation or permission workaround was used.

## 9. Additional Figure3 source-render smoke

Executed the actual current `code/build.py` in a new temporary package copy beneath a proposed-source
snapshot, never in the original package. The enformer interpreter first failed because
`ctypes.util.find_library("cairo")` resolved to a directory. Re-running a separate new copy with existing
system Python3.11 resolved native libraries correctly; no code/environment/library installation was needed.
Build and validator both exit0. `rows.tsv`, both SVGs and both PNGs are **byte-identical** to retained
canonical candidates. Both PDF files were exported but are not byte-identical; byte differences are not
assumed to be harmless metadata. Text extraction comparison is recorded separately. The validator confirms
typography and exact lower-composite preservation.

This is a successful source-table development smoke, distinct from a full publication-runtime reproduction.
The builder checks inherited **absolute historical provenance paths** on this HPC filesystem. That external
dependency remains explicit; an offline clone cannot render until those records are restored or an audited
path-resolution layer is provided. R-based Figure1/2 re-rendering remains unexecuted for the stated runtime
limitations. Details: `integration_audit/figure3_render_smoke.json`; copied outputs remain under
`/tmp/phytoformer-integration-initial/manuscript/figure3_build_smoke_system`.

### Generation-time versus relocated Figure3 code hashes

The unfrozen Figure3 package's original SHA256SUMS has **two expected code mismatches**: build.py
and validate.py retain generation-time hashes, while the working files have the first reorganization's
repository-root repairs. Both exact original versions are preserved and rehashed; both working hashes
match `content_changes.json`. This is not an unexplained scientific change and the old generation seal
was not rewritten. Verify the original seal against preserved code plus the working relocation overlay;
do not claim the raw Figure3 SHA256SUMS alone passes against patched code. The3 frozen package
seals do pass unchanged. Details: `figure3_generation_seal_exceptions.json`.

Final preservation can be rerun independently with:

```bash
python tools/audit_file_preservation.py --output /tmp/phytoformer_new_preservation_report.json
```

Use a new output filename. It checks all4693 original paths and hash-backed repair chains, and fails
on missing/unexplained changes. Initial and final independent results are preserved separately.

Final original-inventory pass: **4618 identical,10 documented repairs with preserved originals,7 backed-up documentation/config changes,58 regenerated caches; zero missing/unexplained files**.

## 10. Conservative final pass — 24 October 2026

### Scope, checklist and Git review

The starting checkout was `publication-audit-hpc` at `f678cc4`; existing `main` at `b415e11` was its
ancestor, 29 commits behind. The authorized integration fast-forwarded the existing `main` to that
history and switched to it without changing worktree bytes. No new branch, reset, stash, history
rewrite, remote mutation, push, job submission, dependency installation or raw-data download occurred.

| Issue | Severity / disposition |
|---|---|
| Preservation, relocations and portable source package | Integration gate: rechecked; all original files accounted for |
| Two historical syntax defects, portable checker, 13 UUID exceptions | Integration gate: previous repairs reviewed and retained; frozen seals pass |
| Static scanner treats preserved broken-source backups as active source | Technical repair: exclude backup namespaces, support new report directory, fail on real parse errors; regression test passes |
| Six pre-existing dirty code/test files | Individually reviewed against saved diff and canonical source hashes; unchanged bytes retained |
| Figure1/2 source rendering | Now executed successfully; mixed-runtime smoke, not replacement-artwork approval |
| Figure3 deterministic rendering | Rows/SVG/PNG identical with configured fonts; does not resolve scientific text |
| Figure3 numerical lineage mismatch | Submission blocker: precisely established; proposed correction table below; manuscript unchanged |
| Missing 0.2/4/8/16/32% Figure3c curve samples | Separate ongoing work: no added/interpolated thresholds or plotting edits in this pass |
| Five agent skills | Manual use and copy installation validated; protected `.agents/` untouched, actual client discovery unverified |
| Font/code licensing, artifact deposits, supplementary inclusion | Human release/submission decisions; explicit limitations below |

The six pre-existing edits are `annotation/regulatory_retrieval_metrics.py`,
`plots/assemble_fig2_vector.R`, `plots/fig3c_threshold_recovery.R`,
`revalidation/figure3_target_preprocessing/audit_corrected_figure3.py`,
`revalidation/run_retrieval_threshold_grid.py`, and
`tests/publication_readiness/test_fig3_regeneration_contract.py`. They add the already-executed held-out
BED route, deterministic same-mark selection tests, test-region summary recognition, and the approved
Figure2 scratch overlay. These are existing implementation/provenance repairs, not newly chosen science.
The companion existing selector and final-checkpoint wrapper are required to reproduce that recorded
workflow. Their canonical hash matches and CPU contracts support integration. Known cache-identity and
mixed-directory matching risks remain documented; do not reuse caches across different inputs/regions.
The proposed content preserves unknown/deprecated material with its classification, not as newly approved science.

No newer edits to those six files were found relative to the pre-reorganization inventory. All 24 current
retrieval summaries retain their manifest hashes. The complete current grid is
0.1, 0.25, 0.5, 1, 2, 2.5, 5, 7.5, 10, 15, 20, 30%; the displayed ticks include additional positions.
Future threshold work must be reconciled by its own provenance before promotion. This pass does not
assume that an axis tick requires an existing measured data point, or invent such points.

Original scientific files, frozen checksums and canonical manifest identities were preserved. Historical
source backups deliberately retain their original syntax/whitespace. Raw datasets, model weights,
local path configuration, execution transcripts and full unpublished manuscript extraction are excluded
from the integration proposal. Existing hash-bound provenance may retain original HPC paths; those are
evidence, not portable runtime configuration. Public path/history review is still required.

### Rendering and validation limits

The three frozen validators pass unchanged. Figure1's source-table render reproduces all text labels,
canvas dimensions, `best_match_summary.tsv` and `plotted_best_match_values.tsv`. Figure2 reproduces
`histogram_bins.tsv`, the six local correlation annotations and canvas dimensions. Both PNGs were
visually inspected: expected panels, series and labels are present. Figure2 retains two historical
`Observed` labels in the builder while frozen artwork says `Measured`; its explicit text-only artwork
promotion is not silently incorporated into frozen code. Other SVG byte differences remain; no new
render was promoted and no claim of pixel equivalence is made for Figures1/2.

The existing SIF still fails to execute because FUSE is unavailable and its fallback requires setuid.
Successful renders used existing host R4.3.2, the existing user library, and libraries extracted from the
same local SIF into `/tmp`. No package was installed. This is a development rendering check, not proof
of original runtime equivalence. Initial attempts exposed missing ggplot2/codetools and incompatible
systemfonts ordering; using the existing user library before the extracted libraries resolved them.

Figure1's frozen assembler also writes diagnostics beside its inputs. The first outdir-only attempt
created an additional `density_qc.tsv` there; all pre-existing package bytes still matched the starting
snapshot. That workflow-created diagnostic was retained in `/tmp`, and rendering was repeated in a
full package copy. The reproduction guide now requires copying inputs and code together.

Figure3 was rebuilt in a separate package copy. With `FONTCONFIG_FILE` pointing to the repository
font configuration, both SVGs, both PNGs and rows are byte-identical; the scientific-interpreter
validator passes 176 tracks/352 cells and lower-artwork preservation. An initial unconfigured render
used different fonts, and system-Python validation failed for missing Pillow; neither attempt is hidden
or accepted as validation. PDFs differ in bytes and are not certified interchangeable.

Exact commands/outcomes are recorded in `integration_audit/final_validation.json`; raw logs and
temporary render/library copies are retained under `/tmp/phytoformer-final-20261024/`.
The source-only suite excludes the explicitly marked historical HPC BigWig test. This pass separately
re-extracts the seven **current** Figure3 local correlations and verifies current saved BED intersections.
No new inference, training, genome-wide reranking, raw-read reconstruction or GPU validation was run.

### Figure3 cause and scientific authority

The inspected draft is `../phytoformer_manuscript.pdf`, SHA256
`2a47ebafe4e133c7949ef43804a2f4e670aacdb43dfab11632e3dfbdbbdc745d`, re-extracted read-only.
It is distinct from the older `phytoformer_paper_NP.pdf` called obsolete in the October5 audit.
No editable manuscript source was found, and no manuscript content was modified.

The 84-fold claim is exactly recovered as **84.0852533691704** from the August31
`figure3_canonical_targets_20260831/retrieval/H3K4me3_genome_top0.1_retrieval.summary.tsv`:
N=1,546,064, observed peaks=1,547, predicted peaks=1,557, intersection=131. The formula is
`intersection * N / (observed_peaks * predicted_peaks)`. Current September4v2 held-out data instead have
N=85,120, observed peaks=86, predicted peaks=87, intersection=0, hence exactly zero enrichment.

| Provenance dimension | August31 draft lineage | September4v2 current lineage |
|---|---|---|
| Model | July27 run, checkpoint `243084606d092a8b53426bc5a8a9457f85b420392f2f2dc33f7509a3e4468c1a` | Final Figure2 model `52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4` |
| Arabidopsis training targets | ChIP mean/scale2/hardclip32; earlier ATAC/CAGE hard clips | Sum/scale1, softclips ATAC256/CAGE64/ChIP608 |
| Retrieval channels, active/repressive | 164/33 inherited from earlier median-representative channel choice | 42/81 maximizing same-mark Pearson on 92 A.lyrata validation windows |
| Retrieval population | 1,546,064 genome-wide bins | 95 held-out test windows × 896 = 85,120 bins |
| A.lyrata observed representation | Same canonical sum1/softclip192/extreme-clipped observed BigWigs | Same observed BigWig paths; current hashes recorded |
| Bin/threshold semantics | 128bp; average-rank scaling, quantile cutoff, `>=` includes ties | Same semantics; BED-local bin origins, test-specific quantiles/background |
| Enrichment denominator | Actual peak counts, not nominal q²N | Same count formula; zero intersection remains zero under either denominator |

Thus the discrepancy is a documented model, output-selection and evaluation-population change, not
a formatting error or division-by-zero bug. Changes are confounded: existing records do not identify
how much of the difference is caused by each factor. A matched counterfactual would be a separate
analysis, not a reason to choose whichever lineage gives the larger enrichment.

The current `CANONICAL_SCIENTIFIC_MANIFEST.json` explicitly records user acceptance of recommendation B
and September4v2 authority for **all three panels**. The October5 authority ambiguity was subsequently
resolved in that manifest; it is not an open choice to restore the older 84× panel. The still-open work
is manuscript interpretation, target-informed-selection disclosure, completion/review of the separate
threshold effort, and artwork freeze. The model weights are zero-shot; selection uses A.lyrata labels.

`python tools/audit_figure3_sources.py --output NEW.json` rechecked 33 named inputs, 352 artwork cells
and 24 current count formulas. `python tools/audit_figure3_lineages.py --output NEW.json` independently
checks 48 old/current count formulas, 24 held-out BED intersections, all 24 actual SVG curve points,
and seven local BigWig correlations. SVG coordinate agreement is within 0.005pt rounding.
Evidence: `integration_audit/figure3_lineage_comparison.json`. These checks find no count/plot mismatch;
they do not independently prove original genome-wide inference or all missing-data treatment.

### Licensing and release package limits

Precisely identified font assets are `plots/arial.ttf` (Arial3.00, SHA256 `413c78f91bd39e134f3c0bb204b1d5a90f29df9efddc8fd26950a178058d5d74`)
and `plots/ArialBold.ttf` (Arial5.01.2x, SHA256 `d72db21f9242aedd6b917d8549ad5921766b24d5f8d0becfda2ff4c620b3c2e0`).
Their embedded notices identify Monotype; the regular font restricts copying/distribution absent additional
rights, and the bold font describes product-license and embedding conditions. OS/2 embedding bits
(0 and 8) do not establish a general font redistribution license. No purchase/source license was recovered.
Both files are already tracked, so a Git clone/archive includes them. Existing PDF artwork embeds fonts;
embedding rights require separate review from distributing standalone font software. The
[Microsoft font FAQ](https://learn.microsoft.com/en-us/typography/fonts/font-faq) distinguishes these rights
and limits its guidance to Windows-supplied fonts; it does not establish this repository's entitlement.

No owner-approved repository license or citation grant is present. `preprocess/scripts/basenji_data_read.py`
contains an Apache2.0 notice/link; the corresponding upstream license/notice inventory still needs release
review. Container/package identities do not license their redistribution. Retained historical figure
packages, manuscript extracts, external scientific data, weights and images are not automatically covered
by a future source-code license. Full unpublished manuscript extraction and transient status/exit logs
are now explicitly ignored; original files remain local. No assets were deleted, relicensed or substituted.

**Release decision required:** establish font and third-party rights; choose an original-code license;
approve a public artifact/deposition inventory and citation metadata. A future font alternative would
need separate layout validation because frozen artwork requires Arial. No public release bundle or push
was produced. The source integration snapshot is an internal review package, not a redistribution grant.

### Manuscript and supplementary review

The draft's Figure3 maxima/medians, all reported retrieval thresholds and local labels are compared below.
Methods issues remain at draft lines363–364/410 (input/target widths and resulting split counts),389–406
(replicate type and singleton exclusions),399 (fastp identity),400 (reference accession),427 (ambiguous-base
encoding),429–430 (5313 outputs and 46 test windows),436–437 (warmup625/max100, selected66/stopped74).
See section4 for verified evidence and proposed wording constraints. No new claim or parameter was
silently substituted. Scientific code changes predate relocation and match the recorded execution lineage.

The draft uses `Supplementary Table 1` at line82 but `Supplementary Data Table 1/2` at393/396;
available target tables are under `manuscript/publication_tables_20260910/`. It cites S1–S3 at133 and
Extended Data1 at77/151/359. A finalized supplement package tying these names to approved artifact IDs
is not established. This is an editorial inclusion/numbering decision, not a safe automatic renumbering.
Broken documentation about safe Figure1 regeneration was corrected; scientific prose was left intact.

### Figure3 claim-to-source comparison

For panel a, “Figure value” is the statistic recomputed from the heatmap's identified cells, not a
printed median annotation. For panel b it is the displayed local label (two decimals); analysis uses
2001 display bins of 25bp. For panel c it is the actual plotted curve verified against count-derived data.
`A` = the manifest's 3a matrix plus candidate `rows.tsv`; `B` = its `Fig3b_window_correlations.tsv` and
named BigWigs; `C` = its 3c test summaries and saved BED sets. `H` values are the corresponding
August31 historical rows, resolved in the comparison JSON; they are never substituted for current data.

| Claim | Manuscript value | Figure value | Current analysis value | Source | Status |
|---|---|---|---|---|---|
| 3a best H3K4me3 output (maximum) | 0.572, called median | 0.629785 | 0.629785 | A; H=0.571851 | Draft correction prepared; not applied |
| 3a best H3K27me3 output (maximum) | 0.432, called median | 0.466426 | 0.466426 | A; H=0.432322 | Draft correction prepared; not applied |
| 3a H3K27ac → H3K4me3 median | .537 | 0.612487 | 0.612487 | A; H=0.537317 | Draft correction prepared; not applied |
| 3a H3K9ac → H3K4me3 median | .460 | 0.489456 | 0.489456 | A; H=0.459789 | Draft correction prepared; not applied |
| 3a H3K36me3 → H3K4me3 median | .352 | 0.413550 | 0.413550 | A; H=0.351810 | Draft correction prepared; not applied |
| 3a H3K4me3 → H3K4me3 median | .519 | 0.538720 | 0.538720 | A; H=0.518590 | Draft correction prepared; not applied |
| 3a H3K27me3 → H3K27me3 median | .345 | 0.395967 | 0.395967 | A; H=0.345009 | Draft correction prepared; not applied |
| 3a H2AZ → H3K4me3 median | .285 | 0.281221 | 0.281221 | A; H=0.285235 | Draft correction prepared; not applied |
| 3a H2AZ → H3K27me3 median | .134 | 0.245503 | 0.245503 | A; H=0.133946 | Draft correction prepared; not applied |
| 3a outputs with active r > 0.5 | 21/176 | 23/176 | 23/176 | A; H=21/176 | Draft correction prepared; not applied |
| 3b active local correlations | 0.70–0.82 | 0.75–0.88 | 0.750739–0.877881 | B | Draft correction prepared; not applied |
| 3b repressive local correlation | 0.81 | 0.78 | 0.777115 | B | Draft correction prepared; not applied |
| 3b H2A.Z → active local correlation | 0.41 | 0.38 | 0.380491 | B | Draft correction prepared; not applied |
| 3b H2A.Z → repressive local correlation | 0.60 | 0.64 | 0.637553 | B | Draft correction prepared; not applied |
| 3c H3K27me3 top 0.1% enrichment | No enrichment | 0.000000× | 0.000000× | C; H=0.000000× | Agrees at zero |
| 3c H3K27me3 top 0.25% enrichment | — | 0.000000× | 0.000000× | C; H=0.717977× | Curve validated; no draft number |
| 3c H3K27me3 top 0.5% enrichment | 8.2 | 6.970193× | 6.970193× | C; H=8.225827× | Different lineage; correction prepared |
| 3c H3K27me3 top 1% enrichment | 11.8 | 13.359537× | 13.359537× | C; H=11.803892× | Different lineage; correction prepared |
| 3c H3K27me3 top 2% enrichment | — | 10.904722× | 10.904722× | C; H=10.056180× | Curve validated; no draft number |
| 3c H3K27me3 top 2.5% enrichment | — | 9.719101× | 9.719101× | C; H=9.104059× | Curve validated; no draft number |
| 3c H3K27me3 top 5% enrichment | — | 6.416589× | 6.416589× | C; H=6.134432× | Curve validated; no draft number |
| 3c H3K27me3 top 7.5% enrichment | — | 4.919275× | 4.919275× | C; H=4.670435× | Curve validated; no draft number |
| 3c H3K27me3 top 10% enrichment | — | 4.136880× | 4.136880× | C; H=3.843349× | Curve validated; no draft number |
| 3c H3K27me3 top 15% enrichment | — | 3.100787× | 3.100787× | C; H=2.841420× | Curve validated; no draft number |
| 3c H3K27me3 top 20% enrichment | — | 2.538570× | 2.538570× | C; H=2.263722× | Curve validated; no draft number |
| 3c H3K27me3 top 30% enrichment | — | 1.987270× | 1.987270× | C; H=1.646199× | Curve validated; no draft number |
| 3c H3K4me3 top 0.1% enrichment | 84 | 0.000000× | 0.000000× | C; H=84.085253× | Different lineage; correction prepared |
| 3c H3K4me3 top 0.25% enrichment | — | 5.550339× | 5.550339× | C; H=42.517724× | Curve validated; no draft number |
| 3c H3K4me3 top 0.5% enrichment | 30.0 | 6.097556× | 6.097556× | C; H=29.996112× | Different lineage; correction prepared |
| 3c H3K4me3 top 1% enrichment | 22.4 | 12.868468× | 12.868468× | C; H=22.412613× | Different lineage; correction prepared |
| 3c H3K4me3 top 2% enrichment | 16.3 | 13.463565× | 13.463565× | C; H=16.294413× | Different lineage; correction prepared |
| 3c H3K4me3 top 2.5% enrichment | — | 12.662942× | 12.662942× | C; H=14.412528× | Curve validated; no draft number |
| 3c H3K4me3 top 5% enrichment | — | 9.258480× | 9.258480× | C; H=9.814852× | Curve validated; no draft number |
| 3c H3K4me3 top 7.5% enrichment | — | 7.310015× | 7.310015× | C; H=7.305207× | Curve validated; no draft number |
| 3c H3K4me3 top 10% enrichment | — | 5.799531× | 5.799531× | C; H=5.490818× | Curve validated; no draft number |
| 3c H3K4me3 top 15% enrichment | — | 3.737192× | 3.737192× | C; H=3.078746× | Curve validated; no draft number |
| 3c H3K4me3 top 20% enrichment | — | 2.615705× | 2.615705× | C; H=1.845238× | Curve validated; no draft number |
| 3c H3K4me3 top 30% enrichment | — | 1.658793× | 1.658793× | C; H=1.295489× | Curve validated; no draft number |
| 3c active maximum on saved grid | Strongest at 0.1% | 2% | 13.463565× at 2% | C | Interpretation needs revision |
| 3c repressive maximum on saved grid | 11.8× at 1% | 13.359537× at 1% | 13.359537× at 1% | C | Peak position agrees; magnitude differs |

### Final integration validation gate

The staged-source suite passed **206 tests, 1 HPC test deselected** (10 warnings). The corrected static
scan passed **378 distributed Python files, 133 shell files**, and 29 current/frozen R sources parsed.
All eight documented safe CLI `--help` checks passed from staged sources. The three frozen packages,
72 portable records, 13 UUID inclusions, portable/full-local preservation and 18 maintained local links
passed. All five skill files copy and validate. Source dependencies still come from the existing shared
runtime; this is not a clean environment build or full raw-data reproduction.

Complete staged review maps retained files to inventory hashes/repair chains, with new integration
code/docs/tests reviewed separately. There are no new large datasets or runtime binaries. The 282 PDFs,
172 PNGs and two already-tracked fonts are preserved inventoried artifacts, not new generated results.
Whole-diff whitespace checking reports 290 paths of unchanged historical content/backups/saved diffs;
newly edited integration files pass. Frozen/archived evidence was not reformatted to suppress those reports.
The remaining scientific/release decisions above do not prevent committing validated infrastructure.

### Committed outcome and actual clone

**Repository integration complete on `main`**, committed as
`7f97ed597e823856354d42ce9ea857b7f5a60826` (`Finalize Phytoformer repository integration and validation`).
An actual fresh local clone of that commit passes **206 source tests** (one HPC test deselected), then
**one separately executed historical HPC-data test**. All seven clone checks pass: structure, three frozen
packages, Figure3 artwork, portable records, and syntax. Five skill directories copy/validate from the
clone; all 13 UUID files also match the Git source archive. Both original worktree and clone were clean.
The subsequent verification-record commit changes only this audit, status and validation JSON.
No push or public release was performed.

Ready for continued manuscript preparation; **not manuscript-submission ready and not public-release
ready**. Highest remaining blockers are (1) Figure3/Methods interpretation and text reconciliation,
(2) separate threshold completion and Figure3/supplement approval, (3) code/font/third-party rights and
public artifact deposition. Actual skill discovery and exact-container re-rendering remain runtime limits.

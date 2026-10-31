> Current integration: see the appended **2026-10-24 conservative final integration** entry.
> Historical entries below retain their original branch/commit and validation scope.

## Independent integration audit and safe repairs — 2026-10-23 UTC

- Branch/commit unchanged: publication-audit-hpc / f678cc4c16814d051f9d3cfc4839ee97f09236c1.
  No Git index/branch/commit/push/merge changes, Slurm/GPU submissions, environment installs or deletions.
- Independent full SHA256 pass: all4693 unique inventoried files and3074 moves accounted. At start4621
  identical,7 recorded source root repairs,7 backed-up doc/config changes,58 regenerated caches; no
  missing/unexplained files or blank classifications.894 original tracked blobs compared to HEAD; exactly
  the6 pre-existing dirty user files differ.821 files remain explicitly unknown, not silently deprecated.
- Reproduced fresh proposed-source failure in old structural checker. Default now verifies2083 distributed
  moved files; optional --include-local-artifacts verifies3041 retained files, excluding33 bytecode caches.
  Missing/corrupt source and missing-local-artifact negative tests pass. Exact13 frozen UUID metadata
  exceptions fix unchanged Figure2/Extended Data2 seals in proposed clones. No frozen science edited.
- Fixed2 noncanonical Python syntax errors by joining line-broken literal HPC paths; no legacy training
  executed. Original bytes and all5 post-audit source/test/checker edits are hash-backed in
  docs/integration_audit/changes.json. Documentation corrections are appended there separately.
- Actually ran202 existing worktree tests;206 snapshot tests passed with10 warnings. One historical
  BigWig-dependent test was then marked hpc so source-only verification can exclude external artifacts.
 8 CLI --help operations and8 safe module imports passed; all5 skills validated;12 figure R scripts parse.
  Full plotting not run: missing host R packages and existing SIF blocked byFUSE/setuid runtime. No bypass.
  Isolated pip check reports TensorBoard/protobuf and conda-verify issues; no shared dependency changes.
- Current Figure3 audit rehashed33 source-table identities, matched352 artwork cells and24 enrichment
  formulas. Independently extracted7 local correlations, rehashed8 used BigWigs, checked24 saved peak-set
  intersections. All20 canonical script hashes and final plant checkpoint SHA256 match registry. Executed
  trainer/provenance/log identities also rehashed.18/18 subset nesting comparisons pass.
- Draft fingerprint independently reproduced from older August31 matrix/retrieval:84× at active top0.1%,
 21 outputs>0.5 and all quoted old medians/maxima. Current held-out top0.1% has0 overlap for both marks;
 23 active outputs exceed0.5. This materially weakens the most-stringent active-retrieval interpretation;
  broad descriptive transfer associations remain. No manuscript numbers/results/checkpoints changed.
- Final report/proposed discrepancy table: docs/FINAL_INTEGRATION_AUDIT.md and
  docs/integration_audit/discrepancies.json. Source-only snapshot/frozen results are recorded in
  verified_clone_results.json (205 PASS/1 hpc deselected; all7 final checks PASS); source snapshots preserved under /tmp/phytoformer-integration-*.
- Skills manually usable via five explicit AGENTS paths. .agents mode0555 and explicit read-only rule
  preclude installation; no authorized user-level discovery location writable. Automatic discovery not claimed.
- Additional runtime finding: isolated environment lacks pytest; executed tests used inherited HPC pytest7.4.0.
  Added reproducibility/requirements-audit.txt with actual pytest/PyYAML versions; no installation, and no
  clean environment certification.
- Additional actual Figure3 rendering smoke: separate temporary copy, existing system Python3.11/native
  Cairo/librsvg build+validator PASS. Rows/SVG/PNG byte-identical; PDFs exported but byte-different.
  Scientific Python Cairo lookup first failed; inherited absolute historical provenance still required.
  No original artwork overwritten; R Figure1/2 re-render remains blocked.
- Figure3 unfrozen generation seal has2 expected code mismatches for first-task root repairs; exact
  original code and working overlay hashes are verified in figure3_generation_seal_exceptions.json.
  The3 frozen package seals pass unchanged; no claim that raw Figure3 generation code seal passes.
- Final independent preservation pass after repairs:4618 identical +10 documented repairs with exact
  originals +7 backed-up doc/config changes +58 regenerated caches =4693; no missing/unexplained files.
  Final proposed sources:377 Python/133 shell parse;18 maintained Markdown links checked before final
  report additions; all generated audit evidence is in docs/integration_audit.
- Smallest next action: review final content/source differences and integration gates, then integrate the
  destination/alias/docs/skills/tests/manifests atomically through the chosen Git process. Before submission,
  reconcile draft/Methods and decide Figure3/supplements. Before public release, resolve license/font
  redistribution, public artifact availability and historical credential/path review. Full plotting needs the
  actual runtime; any new expensive model/control work remains separately authorized.

## Repository reorganization and publication reconciliation — 2026-10-23 UTC

- Branch/commit: `publication-audit-hpc` / `f678cc4c16814d051f9d3cfc4839ee97f09236c1`; unchanged.
  No staging, commit, branch switch, push, merge, package installation, external mutation or job submission.
- Inventoried4693 tracked/untracked/ignored files with sizes/classifications/SHA256 and captured original
  Git state before69 physical relocations (3074 files). All moved bytes matched immediately. Seven source
  root-discovery repairs have before/after hashes and recoverable originals;812 pre-existing sources were
  rehashed, with no other source changes. All six original dirty source/test edits preserved, with diff saved.
- Actual ownership: manuscript packages/support, research/experiments, archive/deprecated/artwork,
  archive/generated/root, triage/unknown. Relative compatibility aliases retain historical absolute HPC paths.
  Root alias retirement and historical-builder portability remain limitations, not a claim of a perfectly minimal root.
- Added README, concise AGENTS, seven requested docs, machine-readable inventory/mapping, progress log,
  static/structural/scientific checks and five skill-creator-validated skills under skills/. Preferred .agents/skills
  blocked by explicitly read-only session permissions; no bypass. Original guidance retained in docs/reorganization.
- Actually executed existing scientific environment pytest:196 passed/10 warnings/59.15s across
  tests/publication_readiness and tests/h2az_only. New tests/reorganization suite:6 passed. Python static
  scan retains2 pre-existing syntax errors in unknown/optional scripts; all133 shell scripts parse. Portable
  record checker passed72 files; active Figure3 validator passed176 tracks/352 cells/preserved lower artwork.
  Skill validator first failed under system Python (no yaml); all5 passed under existing enformer environment.
- Read ../phytoformer_manuscript.pdf via pdftotext; identity recorded. Earlier unavailable-draft registry
  statements are superseded. Current draft Figure3 medians and Methods warmup/epoch/output-count/
  evaluation-scope descriptions disagree with current source records. Independently aggregated176 unique
  artwork rows and rehashed3 original Figure3 global tables: current medians agree with registry, not draft.
  No scientific outputs or approved selections were changed to match text.
- `python tools/check_publication_geometry.py`: TAIR10473/46/46 and A.lyrata761/92/95 target BEDs have
  zero cross-split full-input-context overlaps; ordered unique channel counts176/2. Negative padded-context
  starts recorded; serialized padding, homology leakage and fresh inference remain unvalidated.
- Preservation/commands/results: docs/reorganization/{inventory,moves,content_changes,validation_summary,
  source_preservation,static_checks,dependency_availability,real_data_geometry_check,figure3_summary_recheck}.json;
  raw local command logs remain ignored alongside them.631 explicit manifest path records existed;
  presence does not certify content. Original checkpoints/data/results remain at relocated paths or external originals.
- Smallest next action: human review docs/REORGANIZATION_REPORT.md and docs/PUBLICATION_READINESS.md,
  reconcile draft values/protocol, decide supplementary inclusion/Figure3 freeze, resolve licensing and authorized
  skill discovery, then review integration. Any fresh GPU/Slurm reproduction/control study needs separate authorization.

## Current analysis registry and requested Git snapshot — 2026-10-23 UTC

- User explicitly requested canonical access, a Git commit and a push command. Starting branch/commit `publication-audit-hpc`/`38a8d56bafe2d44caa7dac1dceecf0bda8d2114b`; current checkout has unrelated dirty work, preserved. Commit remains on this existing branch; no branch switch, merge or push.
- Added sole current additional-results entry point `CURRENT_ANALYSIS_RESULTS.{md,json}`, linked from `CANONICAL_SCIENTIFIC_MANIFEST.json`. Only the new additional-analysis pointer changes the existing manuscript authority; approved panel/checkpoint/figure records are unchanged. Labels distinguish current reviewed supplementary candidates from manuscript-approved main results, old preprocessing, failed attempts, superseded reports/artwork and deferred controls/designs.
- Added `analysis_records/20261022/`: **72 small reviewed tables/provenance files** copied byte-for-byte from current outputs, source paths/SHA256 bound by RECORD_MANIFEST.json, plus build/verification utilities. This commits numerical evidence for all4 analyses without checkpoints, raw genomic data, predictions, logs or large arrays. Original run artifacts remain intact on HPC; this is not an off-cluster backup of them. Main paper seed42 median0.748722 versus mean0.737283 explicitly recorded to prevent statistic confusion.
- Commit scope: today's H2A.Z/full176/fig1-donor/runtime code, configurations, tests, reports, current registry and portable result record. Unrelated Figure2/Figure3/retrieval work, legacy controls and historical publication-artwork folders excluded. Runtime historical result folders now ignored in that namespace; all preserved locally. Existing ignored model/data/run directories remain excluded.
- Actually reran focused unit suites: H2A.Z19 PASS, full1766 PASS, donor7 PASS (**32 total**). `verify_record.py --check-originals` PASS all72 portable records and HPC originals. Canonical JSON change is a6-line pointer addition; existing scientific values preserved. Staged-file checks and final commit identity are reported to the user; push is left to the user. Smallest next action: push the current branch with `git push origin HEAD`; manuscript selection and optional control questions remain explicit in the registry.

## Submitted H2A.Z and full176 workflows completed and reviewed — 2026-10-23 UTC

- Same branch/commit `publication-audit-hpc`/`38a8d56bafe2d44caa7dac1dceecf0bda8d2114b`; no commit/push, original-output changes or new jobs. Completion report: `experiments/h2az_only/COMPLETION_REVIEW_20261023.md`.
- Actually ran `squeue -u john7932` (empty), `sacct -j 19650537,19650750,19650751,19650829,19654342,19654351,19654648 --format=JobID,JobName%28,State,Elapsed,ExitCode,MaxRSS --parsable2`: all7 recent jobs COMPLETED/exit0. H2A.Z GPU wall30:26/22:45/29:41; full176 GPU33:32/27:35; CPU finalizers00:34/00:24. Earlier failed FP16 attempt remains preserved, not reclassified successful.
- Inspected executions, training summaries, aggregate metrics/enrichment, provenance/matching definitions, 5/20% sensitivity values and runtime rows. Independently recomputed all27 hashes from both aggregate `summary.json` source maps: PASS; both status complete. Full176 aggregator reports identical observed target arrays and track order. Aggregate H2A.Z PNG visually inspected. No new inference/testing claim beyond these actual read-only completion checks.
- H2A.Z dataset-replicates1/2/3: held-out TAIR10 r0.779/0.532/0.827; A.lyrata H3K4me3 cross-feature r0.155/0.247/0.364, H3K27me3 r0.140/0.218/0.322 (76958 shared valid bins). Promoter-distance+GC-matched high-H2A.Z enrichment for H3K4me3-only1.69/2.05/2.30× and H3K27me3-only3.19/2.85/3.16×; all primary block-bootstrap lower95% bounds above1. Shared support98.3%/95.5%; 5/20% definitions retain direction but have no uncertainty intervals. Both-mark category is not consistently enriched. Supports HypothesisA association with each only-mark context; not direct two-mark prediction, HypothesisB discrimination, direct A.lyrata H2A.Z accuracy (observed assay absent), or pretraining benefit (controls absent).
- Full176 seed41/42/43 mean held-out per-track Pearson0.73236/0.73728/0.69003; new seeds selected40/30, stopped48/38; no validation/OOM skips, training skips0/1 versus canonical2. Seed43 weaker, retained; canonical42 model/figures unchanged and no test-based selection. Source paths: `experiments/full176_seed_repeats/runs/seed41_42_43_summary_v1/`.
- H2A.Z fine-tuning23.83/15.96/23.00min; canonical genome-wide one-output A.lyrata prediction1.7565/1.7743/1.7572min onH200, separate from evaluation/analysis. Full176 training41/43=32.90/26.92min (canonical42=51.27). Latest complete runtime CSV/TSV and SVG/PDF table under full176 aggregate `runtime_inventory/` and `runtime_table_artwork/`. Older subset timing lower-bound/protocol caveats retained; no timing inference for the5313-output human head.
- Completed H2A.Z supplementary figure: `experiments/h2az_only/runs/three_single_track_summary_v1/Supplement_H2AZ_three_single_track.{svg,pdf,png}` plus cross-species/enrichment/held-out CSV/TSV. Individual runs preserve TSS/descriptive spatial plots, categories, learning curves, checkpoints and provenance. Smallest next scientific action: inspect matched scratch/frozen-trunk control design before attributing transfer benefit to pretraining; these controls and deferred3×3 design are not run. All submitted workflows have finished; scientific control questions remain explicit.

## Fig1 donor-class structure supplement completed — 2026-10-22

- Branch `publication-audit-hpc`, commit `38a8d56bafe2d44caa7dac1dceecf0bda8d2114b`; unrelated dirty work preserved. No source-data/manuscript/main-Fig1 changes, training, inference, cluster submission, environment modification, deletion, commit or push.
- New namespace `revalidation/fig1_donor_structure_20261022/`: analysis/robustness/plot/report/validation/sealing code,7 focused CPU tests, README/COMMANDS, exact46-window inventory, source snapshots and91-file hash manifest. Final report **REPORT_final_v2.md**, primary tables **results_v2/**, influence/fine-mark/window sensitivity **robustness_v1/**, explicit observed/shuffled winner crosstabs **additional_tables/**, final vector Arial SVG/PDF plus PNG **figures_v4/**. Prior failed/partial attempts preserved and documented.
- Audited canonical metadata, frozen matrices, saved predictions/current targets, pooled46×896-bin Pearson, deterministic seed20260903 whole-target-window derangement, and historical category permutation. Original inference-directory matrix used older preprocessing (median0.020846 vs frozen0.024855; max cell difference0.323098); guard rejected it. Used exact v7/frozen observed matrix and matching retained null;48 independently recalculated SciPy observed/null pairs agree within5e-13. All935088 indexed cells and176 winner identities checked; current target archive/metadata/source hashes verified.
- Reproduced observed all-pair median0.0248546373, best median0.1961549043, shuffled max median0.0530645705; category medians and exact H1 permutation4/100000 exceedances, plus-one P4.9999500005e-5;71/176 technology mismatches,30/175 equivalent-class winners. Human ontology retains exact targets/biosamples; separates45 H2AFZ from16 H3F3A and unresolved175 ChIPs; coarse protein/functional annotation limits explicit.
- Completed raw/null/paired-delta176×12 donor-class analysis;1000 paired without-replacement candidate draws atK1/10/16/45/64, explicit sparse-class exclusions, primaryK16 all12 classes. Same candidates in observed/null, shared across plant targets; percentiles mean **candidate-set sensitivity**, not genomic CI/P. Top1/5/10/50, exact-mark variation, removal of top5 influential outputs, and fixed-pair leave-one-whole-window-out sensitivity preserved. One genomic null only: no new empirical P/FDR or formal enrichment/depletion claim.
- Main descriptive findings: both donor and recipient dimensions vary; no clean equivalent-class correspondence. K16 paired delta mean across recipient-median draws: human H2A.Z→plant H3K27me3 **0.106**, human repressive→plant H3K27me3 **0.078**; human accessibility→plant H2A.Z **0.136** vs same H2A.Z **0.115**. Contrasts often have overlapping candidate ranges; no superiority significance claimed. Only39 human outputs win; top5 account119/176 (67.6%). Removing top5 retains H2A.Z→H3K27me3 r0.141/delta0.108 and active→accessibility r0.155/delta0.124. H2A.Z→H3K27me3 is positive in median89.1% of finite windows; accessibility→H2A.Z97.8%; omission sensitivity documented, not independent validation. Same-class winners17.14% observed vs32% one-shuffle; K16 mean11.50% observed vs15.20% shuffled, descriptive only.
- Actually ran existing-environment `python -m unittest discover -s revalidation/fig1_donor_structure_20261022 -p 'test_*.py' -v`: **7 PASS**; analysis.py/robustness.py/figures.py/report.py/validate.py/seal.py executed successfully with fresh destinations and preserved logs. Final `validate.py` **PASS**:2112 target×donor values,72 aggregates,1000×176×12 balanced arrays,15 source hashes,3 vector figures/no SVG raster objects. `pdffonts` all3 final PDFs: embedded subset ArialMT; PNG visual checks passed. Initial vector validator caught imshow/colorbar rasterization; v4 uses vector quadrilaterals/colorbars, no data changes. Frozen `python -B manuscript/figure1_canonical_20261004/verify_freeze.py` **PASS** (hashes/maxima/176 assay records); `git diff --check` **PASS**. COMMANDS.md records exact commands and failures; PACKAGE_MANIFEST.json binds final outputs/code snapshots.
- Scientific interpretation and exact proposed Results/Discussion replacements are in final report, **not applied to manuscript**. Defensible claim: heterogeneous sequence-associated transfer, often cross-class; donor-count effects alone do not explain all descriptive differences. Formal donor specificity/class enrichment, regulatory-state identity and conserved mechanisms are unestablished. Smallest next action: manuscript review of report/three supplement figures; replicated spatial genomic nulls are optional future work from saved arrays, not launched. No user input or HPC dependency blocks completed descriptive deliverables.

## Queue clarification — 2026-10-22

- Inspected actual user queue with `squeue`: no redundant long GPU jobs remain. Jobs19650829 and19654648 were CPU-only15min H2A.Z/full176 report finalizers listed in both general-long and general-short by the site plugin. Partition-only updates were rejected by Slurm; explicitly supplying the time limit succeeded: `scontrol update JobId=19650829 Partition=general-short TimeLimit=00:15:00` and the same for19654648. Subsequent `squeue` verified all five remaining jobs restricted to general-short. Preserved required reporting work; no jobs cancelled and no scientific outputs changed. Branch/commit remain as recorded below.

## Matched full176 seed repeats queued — 2026-10-22

- Branch `publication-audit-hpc`, commit `38a8d56bafe2d44caa7dac1dceecf0bda8d2114b`; unrelated dirty work preserved. No commit, push, branch switch or manuscript-output replacement.
- Verified canonical full176 seed is **42**, so the requested flanking repeats are **41 and 43**. Older `publication_controls_20260727` seeds43/44 share the leakage-safe split but use obsolete mean/scale2/clip32 targets and BF16/LR1e-4/150-epoch settings; they are not matched repeats. Evidence: `experiments/full176_seed_repeats/EXISTING_RUN_AUDIT_20261022.json`.
- Implemented `experiments/full176_seed_repeats/{workflow.py,submit.sb,summarize.py,finalize.sb,seed_runs.json,README.md}` and focused tests. Prepared immutable per-run code/input manifests for exact archived canonical trainer/helper, original mammalian initialization, 176 outputs, FP16/LR2e-4/100 epochs, canonical augmentation/optimizer/early stopping. Preserved historical significant-improvement checkpoint rule rather than substituting today's trainer. Canonical log contains two skipped nonfinite training batches; repeats retain and report this behavior, reject validation skips or OOM for evaluation. All seven dataset hashes checked; all565 records verified against FASTA coordinates, with zero within/between-split input overlaps.
- Actually submitted **19654342** (seed41, afterany19650751) and **19654351** (seed43, afterany19654342). `scontrol update` followed by individual `scontrol show job` verified both **PENDING Dependency**, `general-short`, **1 H200**, **01:59:00**, 20 CPUs/160GB. Sequential dependency preserves H2A.Z priority and avoids simultaneous GPU consumption. CPU finalizer **19654648**, afterany19654351, requests15min and writes `experiments/full176_seed_repeats/runs/seed41_42_43_summary_v1/` including all outcomes, aligned held-out seed comparison and runtime CSV/TSV/PDF/SVG. No additional full176 A.lyrata inference launched.
- Executed `/mnt/home/john7932/anaconda3/envs/enformer/bin/python -m unittest discover -s tests/publication_readiness -p test_full176_seed_repeats.py -v`: **6 PASS** (verified seed flanks, obsolete-target rejection, actual saved checkpoint selection, skip accounting, original176-head command, permuted labels/observations rejection). `bash -n experiments/full176_seed_repeats/submit.sb experiments/full176_seed_repeats/finalize.sb` and `git diff --check` passed. One combined `scontrol show job` command was rejected by CLI syntax; individual queries succeeded.
- Extended runtime collector for these repeats; actually ran `build_table.py --out revalidation/runtime_supplement_20261022/results_full176_seed_design_v1`: **60 records**, including pending/failed attempts. Full176 summary still contains only completed canonical seed42; new runs do not enter completed timing aggregates prematurely. Two completed H2A.Z one-track runs have logged training durations15.96/23.83min; these timings alone establish no biological result.
- **Pending:** GPU execution, checkpoint/finite-state checks, strict46-window held-out RC-TTA evaluation, aggregate seed metrics and automatic runtime refresh. Existing canonical checkpoint/figures remain unchanged. Smallest next action: inspect jobs19654342/19654351 and CPU19654648 outcomes when dependencies finish; no new approval needed.

## Three single-track H2A.Z replicates; short jobs and runtime supplement — 2026-10-22

- Latest user instruction supersedes the briefly discussed3×3 design: **three separate one-track H2A.Z adaptations**, not three outputs per model. Disjoint source139/SRR11680167_avg2,38/SRR31537811_avg2,99/SRR22306265_avg2; all six underlying SRRs distinct and curated memberships verified. Assays fixed from WT/standard-condition metadata, not full-model A.lyrata scores. Same seed42 and canonical windows/protocol; these are dataset replicates, not independent random-seed repeats. Three-tracks×three-runs is logged as **DEFERRED, NOT LAUNCHED** in `experiments/h2az_only/REPLICATE_DESIGN.md`.
- Branch remains `publication-audit-hpc`, commit `38a8d56bafe2d44caa7dac1dceecf0bda8d2114b`; unrelated dirty work and existing scientific outputs preserved. No commit/push/branch change.
- Corrected actual H200 requests to **general-short,1H200,1:59:00** and updated future wrapper. Initial corrected-FP16 job19647300 actually ran11:03 and **FAILED** on epoch15 nonfinite forward outputs; logged inputs/targets/parameters/optimizer state finite. Failure/checkpoint/logs preserved, no held-out/A.lyrata evaluation from it. Precision-only BF16 restart from the **original mammalian weights**; no checkpoint resume or test/transfer tuning. LR2e-4, seed42, augmentation, budget and stopping unchanged. BF16 is already supported by canonical subset workflows.
- Submitted active GPU jobs **19650537** (`runs/primary_seed42_bf16_v3`), **19650750** (`runs/singletrack_rep2_idx38_bf16_v1`,afterany19650537), **19650751** (`runs/singletrack_rep3_idx99_bf16_v1`,afterany19650750). Actual scheduler records verified1:59:00/general-short; latest check shows **19650537 RUNNING on neh-000**, others pending Dependency. Site submission plugin can add long partitions despite script directives; actual jobs were explicitly restricted afterward. No concurrent GPU consumption requested for these runs. Captured verification in `experiments/h2az_only/runs/replicate_submission_record_20261022.json`: all three one-output target columns, same BF16 configuration/original mammalian initialization, disjoint six SRRs, executable snapshot hashes and actual scheduler constraints PASS.
- Added numerical/source overrides to `prepare.py`; each one-output command slices only its own source index and verifies original input/checkpoint hashes plus all565 record/FASTA coordinates. Replicate design/job mapping in `replicate_runs.json`. Added `summarize_replicates.py` and CPU-only15min `finalize_replicates.sb`; job **19650829**,afterany19650751, will write `experiments/h2az_only/runs/three_single_track_summary_v1/`. It records every outcome, refuses mismatched evaluation bins/categories or shared SRRs, produces pooled-source CSV/TSV plus three-panel SVG/PDF only if all three source workflows complete, and refreshes runtime tables/artwork. It does not pool bins across models as independent replicates or drop a failed dataset.
- Runtime supplement implemented in `revalidation/runtime_supplement_20261022/`. `results_v2/` preserves53 identified run records, per-run CSV/TSV, compact summary CSV/TSV and source hashes. `results_v3_three_single_track_design/` refreshes the inventory for the active three-run design and preserved FP16 failure. Initial eight fine-tuning rows cover2/4/8/16/32/64/128/full176 tracks; H200 medians32.11/42.06/48.97/54.48/83.06/42.88/48.61/51.27min. Each uses473train/46valid windows. Subset durations are explicit first-UTC-diagnostic→completion **lower bounds**, excluding startup; full176 is measured launcher start/end. Precision/LR/diagnostic/stopping differences prohibit a controlled scaling claim. All attempts remain visible; cached-probe final-invocation times exclude prior resumed work/cache costs and are not end-to-end adaptation times.
- Created and visually inspected `revalidation/runtime_supplement_20261022/table_artwork_v1/Supplementary_runtime_table.{svg,pdf,png}` with manuscript Arial, source/provenance. Older reference zero-shot durations are **not logged**; no mtime/README estimate substituted. New workflow records separate GNU-time training/evaluation/inference durations. CPU-only10min refresh jobs19650392(afterfailedFP16) and19650590(afterBF16rep1) preserve unique inventories; final job19650829 refreshes after all three.
- Actually executed `MPLCONFIGDIR=/tmp/h2az_test_mpl XDG_CACHE_HOME=/tmp/h2az_test_cache /mnt/home/john7932/anaconda3/envs/enformer/bin/python -m unittest discover -s tests/h2az_only -v`: **19 tests PASS**, including three-source disjointness, precision-only argument change, synthetic three-run table→SVG/PDF, mismatched-bin refusal and failed-replicate visibility. Earlier19-count result is from real commands, no real scientific figure claimed from synthetic fixtures. All job wrappers passed `bash -n`; `git diff --check` passed. Runtime extraction initially detected a quarantined duplicate run ID and was corrected to require the accepted destination/checkpoint identity; earlier outputs preserved.
- **Pending:** completion of running/queued BF16 adaptations, strict held-out evaluations, zero-shot outputs, chromatin-context estimates, real aggregate supplement and final scientific interpretation. No positive H2A.Z biological result, pretraining attribution or context-discrimination claim. No observed A.lyrata H2A.Z/mappability inputs added. Phase2 controls and the deferred3×3 alternative not launched. Smallest next action: let the submitted short-job sequence and CPU finalizer run, inspect all three outcomes and matching/sensitivity evidence, then determine further controls; no user approval/input required for this active sequence.

## H2A.Z-only supplementary experiment implemented and submitted — 2026-10-22

- Starting/current branch `publication-audit-hpc`, commit `38a8d56bafe2d44caa7dac1dceecf0bda8d2114b`. User requested the permanent main branch, but existing checkout has substantial unrelated dirty work; no branch switch, commit or push performed. Existing manuscript outputs and production code preserved.
- Added only `experiments/h2az_only/` (config, preparation, orchestrator, analysis, vector/QC plotting, Slurm wrapper, documentation/ignore rules) and `tests/h2az_only/`. Details: `experiments/h2az_only/IMPLEMENTATION_REPORT.md`; full fixed protocol: `experiments/h2az_only/README.md`.
- Primary supervision fixed from biological metadata: source139 `SRR11680167_avg2`, Col-0 14d seedlings22°C, curated replicate runs SRR11680167/SRR11680168. Canonical loader slices to one channel before augmentation/loss. Mammalian initialization snapshot `affe5713ae9017460706a44108289b13c5fee16c`, SHA99b09d…; new3072→1 Softplus head; no plant checkpoint initialization. Canonical FP16/Adam2e-4/batch2/accum8/warmup625/max100/patience8/seed42 retained. Validation-only H2A.Z Poisson selection; original full176 is only a multi-assay reference.
- Actual validation: `MPLCONFIGDIR=/tmp/h2az_test_mpl XDG_CACHE_HOME=/tmp/h2az_test_cache /mnt/home/john7932/anaconda3/envs/enformer/bin/python -m unittest discover -s tests/h2az_only -v` PASS12 tests, including actual canonical dataset slicing/loss exclusion with deliberate no-slice mutation, analytic tied Spearman, promoter-only confound removal, GFF +/- coordinates, incomplete coverage and temporary synthetic BigWig→SVG/PDF integration. New modules passed `python -m py_compile`, scheduler `bash -n`, and `git diff --check`.
- Executed preparation for smokev1/v2 and primaryv1/v2: all565 canonical records read (473/46/46), target dtype/geometry verified, all565 sequences matched directly to TAIR10 FASTA/BED, all expanded input overlap counts zero, original/reference checkpoints and canonical metadata/observations/full H2A.Z prediction hashes verified. All95 A. lyrata test windows are896 bins long. No data downloads or shared-environment changes.
- GPU smokev2 actually ran on allocated idle H200:8 accumulation boundaries,4 FP16 calibration skips and4 actual positive-LR optimizer updates; controller27.32s. Preserved `experiments/h2az_only/runs/smoke_seed42_v2/{run_manifest.json,execution.json,training.log,numerical_diagnostics.jsonl,training_summary.json}`. Smokev1's single boundary only calibrated the scaler; it is retained and not counted as an update validation. Neither smoke is a scientific checkpoint/result.
- **Current primary Slurm job19647300 submitted**, latest verified **PENDING (Priority)** in general-long;1H200,20CPUs,160GB,72h maximum. Runs training→strict held-out TAIR10 evaluation→canonical A. lyrata inference→fixed cross-feature/category/promoter-GC/spatial-block analysis→vector supplement automatically after allocation. Root: `experiments/h2az_only/runs/primary_seed42_v2/`; scheduler logs `experiments/h2az_only/scheduler-19647300.{out,err}` appear when started. `execution.json` appears on worker start. Source/config/font snapshots and input hashes already preserved.
- Initial job19647043 was canceled while pending and primaryv1 preserved, after discovering test scaffolds9/13/14 lack gene annotations. Corrected v2 retains their signals in correlations/category prevalence but marks their promoter backgrounds unsupported, reporting matching coverage. No valid data silently discarded for missing annotations. Exact submission/accounting record: `experiments/h2az_only/runs/submission_record.json`.
- Primary definitions fixed before transfer results: upper10% observed128bp signal, tied cutoffs included/zero excluded;5%/20% sensitivities, four exclusive categories, same valid-bin mask, chromosome/TSS-distance and additional GC matching,200 chromosome-stratified approximately1-Mb block bootstraps. No called-peak/state/discrimination claim. Same-channel full-model H2A.Z reference; illustrative Fig3b locus scaffold_4:21900000–21950000. Observed A. lyrata H2A.Z and mappability are absent from canonical inputs; direct H2A.Z accuracy/pretraining benefit/context discrimination remain unestablished.
- **Pending:** primary training metrics/selected checkpoint, transfer numbers, real SVG/PDF and scientific conclusion. No real supplementary result/figure claimed. Phase2 scratch/frozen controls not launched pending promising primary results/resources; Phase3 still requires approval. Smallest next action: monitor job19647300 and its execution/log files, inspect completed estimates/shared support/sensitivities, then decide on Phase2. Scheduler allocation is the immediate dependency; no additional user input is required for primary execution.

## Figure3a requested alignment v16 — 2026-10-12

- Branch publication-audit-hpc, commit a69088b7f81d1bbd3f5e78b30092ac2d95b20f46. Created new-only `publication_figures_20261012_fig3a_alignment_v16/`; v15 and frozen Figure2 preserved. Title x15.97pt matches3b Active; matrix right504.26pt matches3c axes. Row labels/matrix shifted right; tile widths2.386875pt; associated label and legend centers adjusted. Vertical geometry/typography unchanged.
- Existing code/build.py with repository fontconfig and librsvg/Cairo rendered saved352correlations; enformer Python code/validate.py PASS: all176tracks, cell colors/order, row bytes and text preserved; exact lower b/c SVG and PNG pixels unchanged. FullPNG visually reviewed; git diff --check and manifest verification PASS. No inference/statistical recomputation, jobs, installs, commit/push or scientific lineage changes.
- Central manifest/active candidate references now v16, explicitly UNFROZEN. Saved code diff, input/provenance hashes, SVG/PDF/450dpiPNG, independent alignment checks and SHA256SUMS. Smallest next action: user review v16; further edits/freeze only as directed. No HPC action required.

## Approved Figure 2 freeze; Figure 3 heatmap working candidate — 2026-10-12

- Branch `publication-audit-hpc`, commit `a69088b7f81d1bbd3f5e78b30092ac2d95b20f46`; user explicitly approved recovered Figure2 and requested freeze. Canonical manuscript package now `manuscript/figure2_canonical_20261012/`; SVG/PDF/PNG and panel files copied exactly from approved recovery without rendering. Both176-track distributions, final refined style and Measured label retained. All historical packages preserved, no commit/push requested or performed.
- Central manifest and Figure2 component JSON/Markdown now point to the October12 package, exact scratch-overlay assembler, SVG edit/export scripts, paired176 table/bin counts, scratch model and statistics. Freeze record, SHA256SUMS and verify_freeze.py guard approved hashes plus expected panels/series/medians. README/readable authority/QC point to current package; October4 package remains recoverable historical artwork.
- User requested heatmap for3a and explicitly withheld Figure3 freeze. Latest v15 `publication_figures_20261005_fig3a_finishing_v15/` is active manuscript candidate (standalone heatmap and full composite); its existing hashes verified and bound in manifest. All176outputs/352correlations including H3n1; prior validator PASS preserved. September4v2 scientific model/data/statistics remain canonical. Sealed violin artwork retained as historical presentation/scientific reference. No Figure3 edits, regeneration, inference or new analysis.
- Executed `python3 -B audit/figure2_recovery_20261012/freeze_approved.py` (PASS); `python3 -B manuscript/figure2_canonical_20261012/verify_freeze.py` (PASS); `python3 -B audit/manuscript_freeze_20261012/verify_manifest.py` (PASS,437small hashes/all sizes); approved-source equality checks and `git diff --check` (PASS). Exact freeze approval and historical authority snapshots in new package.
- Smallest next action: user-directed Figure3 heatmap edits/review, then explicit artwork-freeze approval. Current editable manuscript remains separate submission dependency. Figure2 artwork final; no HPC/user action needed for its scientific result. No cleanup, jobs, package installs or shared environment changes.

## Figure 2 regression recovery — 2026-10-12

- Branch `publication-audit-hpc`, commit `a69088b7f81d1bbd3f5e78b30092ac2d95b20f46`; existing dirty changes preserved. No commit/push/jobs/cleanup.
- Recovered finalized scratch-overlay composite in `publication_figures_20260910_scratch_comparison/`, including final histogram and panel-b title refinements. October4 `update_labels.py` selected August31 v3 artwork, not this revision; commit `566d6eb` froze the wrong-parent output. Direct bytes prove the October edit only changed its chosen parent's text; loss is source-selection/artwork regression, not a changed analysis or missing input. The earlier final audit correctly hashed the recorded October package but failed to reconcile the newer saved scratch revision; artwork-final recommendation superseded.
- Proposed recovery `publication_figures_20261012_fig2_recovered_measured_v1/`: full and standalone c SVG/PDF/450-dpi PNG plus a/b SVG, small source tables, exact assembler snapshot, hashes and validations. Complete source SVG identical to finalized scratch revision except two Observed→Measured nodes. Original/current outputs untouched. Four original input TSVs byte-identical; all176 track identities and metric pairs verified, both independently reconstructed histograms sum176. Correct final epoch66 full model and validated scratch seed42 control preserved; same46 test windows/896bins/176tracks. Panel b title regression also restored; other b non-text elements identical; c SVG identical to current approved Measured panel.
- Successful commands: `python3 -B audit/figure2_recovery_20261012/recover.py`; `env -u LD_LIBRARY_PATH /usr/bin/python3 -B publication_figures_20261012_fig2_recovered_measured_v1/export_formats.py`; `check_artwork.py` label-only/expected-series check (PASS); unchanged Figure1/3 reference comparisons; `python3 -B audit/manuscript_freeze_20261012/verify_manifest.py`; `pdffonts`, `pdfimages -list`, `git diff --check`. Regression gate demonstrably rejects October4 missing-scratch SVG and synthetic stroke change. Default renderer probes failed (missing gi/Cairo library-path conflict), documented existing system renderer with child-process cleared library path passed. No installs/environment edits.
- Rendered old SVG in `/tmp/phytoformer_fig2_recovery_reference_20261012` using identical renderer; Pillow/NumPy comparison (existing enformer environment) PASS: pixel differences confined to Measured label, full bbox[134,2224,167,2413], c bbox[0,1142,24,1331]. Exported PNG inspected; embedded Arial/vector PDF confirmed. Source SVG hash14565e97915943b38ee1b66f08b8cba21685d894edb689d0a80c2b46400786d8. Original R previews may rasterize italics/dashes differently; same-renderer preservation is exact outside approved label.
- Durable audit `audit/figure2_recovery_20261012/REPORT.md`, explicit diffs, lightweight FIGURE_QC.json/.md and strict read-only complete-SVG checker. Central manifest adds explicit Figure2 artwork-freeze hold, retains current paths/hashes, records candidate as proposed only. User approval required before promotion of visually/scientifically different frozen artwork.
- Smallest next action: user visually approve recovery, then promote existing candidate and update sole canonical hashes/expected scratch requirement together. No scientific reanalysis/HPC action needed. Current editable manuscript remains a separate submission dependency. Figures1/3/supplementary artwork unchanged; scientific analyses remain final, Figure2 artwork freeze pending.

## Final scientific reconciliation and canonical lineage — 2026-10-12

- Branch `publication-audit-hpc`; starting/current commit `a69088b7f81d1bbd3f5e78b30092ac2d95b20f46`. Pre-existing dirty files and all scientific outputs preserved. No commit/push requested or performed.
- User accepted recommendation B from `audit/figure3_canonical_choice_20261005/REPORT.md`: September 4 v2 is canonical for **all Figure 3 panels and associated statistics**, based on model identity, final preprocessing, Figure 2 consistency and selection/evaluation separation. August 31 downstream outputs are historical; its corrected target dataset remains canonical. Existing sealed violin artwork retained; October 5 heatmap v15 remains an unpromoted presentation candidate.
- Created sole cross-figure authority `CANONICAL_SCIENTIFIC_MANIFEST.json` and readable `.md`, covering all ten main panels, exact scripts/results/figures/hashes, split/configuration/model evidence, 42 Figure 2b run identities, limitations and superseded Figure 3 sources. Component contracts now delegate to it and name Nature Genetics. No duplicate datasets/checkpoints or regenerated scientific results.
- Figure 3c: all 95 original/frozen test windows, 85,120 bins, 10,895,360 nonredundant evaluated bp, ten scaffolds; no scaffold 4 test window. All full-context within/cross-split overlap counts independently zero. Validation-only selection reproduces channels 42/81 from 92 valid windows (27/41 same-mark candidates). All 24 formula summaries and exact saved BED intersections verified. Metric is cumulative top-q predicted/observed bin-overlap enrichment over analytical random-set expectation, not called-peak recovery. At 1%: H3K4me3 12.868468× (110 overlaps; precision0.128806/recall0.129108), H3K27me3 13.359537× (115;0.133721/0.134977). Both have zero overlap at0.1%; monotonic higher-confidence recovery is unsupported. Retain panel with precise proof-of-concept wording; no new experiment needed.
- Final Figure 2/3 checkpoint rehashed: `52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`, epoch66 selected/74 stopped, actual FP16/Adam2e-4/625warmup/max100 protocol. Found epoch44 stopping in two distinct subset runs (selected36,32/128outputs); exact historical manuscript attribution unresolved, not a blocker for the identified final model. Original frozen Figure2 plotting script located/hash verified despite current optional-overlay edits.
- Checked frozen Figure1/Figure2/ExtendedData2/Figure3 package hashes; directly reproduced Figure1d/Figure2c local correlations and all seven Figure3b local r values from exact BigWigs; checked Figure2b 14 mean/SE aggregates and 42 run/subset records; rehashed probe heads; verified supplementary metadata, CSV equality and paired differences. H2A.Z global/category/local scopes reconciled; Figure3a violin excludes TotalH3n1 (175 displayed of176 computed per target). Supplementary generation-time Figure2 contract bytes found unchanged in previous_canonical_manifest.json.
- Successful commands: `/mnt/home/john7932/anaconda3/envs/enformer/bin/python -B audit/manuscript_freeze_20261012/collect.py`; same Python `-B manuscript/figure1_canonical_20261004/verify_freeze.py`; `python3 -B manuscript/extended_data_figure2_canonical_20261004/code/verify_freeze.py`; `python3 -B audit/manuscript_freeze_20261012/verify_manifest.py`; `git diff --check`. Collector PASS,400 bound artifact hashes; manifest verifier PASS,392 small hashes/all sizes. Audit-code schema assumptions were corrected before final successful run; no production defect inferred from them. No inference/model execution, GPU, Slurm, installs or new statistical tests.
- Preserved paths: Figure1/2/ExtendedData2 October4 frozen packages; Figure3 `/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2`; audit diagnostics/report/proposed exact text/diffs under `audit/manuscript_freeze_20261012/`. Local obsolete checkpoint/prediction/result/manuscript aliases corrected; historical wrappers explicitly classified in README; local-path file remains machine-specific and ignored.
- **Remaining submission dependency:** current editable manuscript and current supplementary text/package not located after searches across repository/adjacent project roots; obsolete NP PDF is explicitly not authoritative. Precise proposed Results/Methods/legend corrections are ready in `MANUSCRIPT_CORRECTIONS.md`; no manuscript or figure file was edited. Cannot certify current writing or a complete manuscript freeze without that source.
- Freeze recommendation: existing analyses can be scientifically final with the documented restrained claims. Smallest next action: locate current editable draft/supplementary writing, apply only needed prepared corrections and seal source/submission exports. No HPC job required. Optional broader retrieval, additional nulls/homology work and unresolved historical epoch44 attribution are not new-experiment submission blockers.

## Canonical manuscript Extended Data Fig. 2 freeze — 2026-10-04

- User-approved final v3 (CAGE-seq legend) frozen in `manuscript/extended_data_figure2_canonical_20261004/`; SVG/PDF/450-dpi PNG exact copies. Authority: `CANONICAL_MANUSCRIPT_EXTENDED_DATA_FIG2.json` and `.md`. Prior candidates and main figures preserved.
- Branch `publication-audit-hpc`, starting commit `566d6ebc66719c41ec49f9e180c9209a77d3af8b`. Source data/statistics unchanged; all 176 improve, displayed mean Δr 0.115. Freeze includes complete plotted table, provenance, environment record, code, historical references and SHA256SUMS.
- Executed package hash checks, `python3 manuscript/extended_data_figure2_canonical_20261004/code/verify_freeze.py`, and staged whitespace checks excluding byte-preserved CRLF TSVs/R session record: PASS. Final requested CAGE→CAGE-seq legend edit and its text width were the only additional SVG changes; exports regenerated using existing librsvg/Cairo. No inference or scientific changes during freeze. Current package edit/export code uses archived v1 artwork and local font configuration. Executed v3 code/render.sh, legend reversibility validation and visual PNG review: PASS.
- User authorized canonical freeze and commit; no push requested. Commit records this entry; unrelated working-tree changes excluded. No unresolved issue or HPC action. Smallest next action: use frozen exports for manuscript.

## Extended Data Fig. 2 panel-b axes and outer margins — 2026-10-04

- Branch `publication-audit-hpc`, commit `566d6ebc66719c41ec49f9e180c9209a77d3af8b`.
- New exports in `publication_figures_20261004_extended_data_fig2_axes_margins_v2/`: zero reference line removed, panel b x-axis restored, left/right canvas trimmed to 4.403-mm margins (average of unchanged top/bottom). No scaling; all other SVG content and all data/statistics unchanged. v1 preserved.
- Executed package code/render.sh (revise_svg.py plus existing system librsvg/Cairo export), pdffonts, pdfimages, Cairo raster-margin assertions and git diff --check: PASS. Final PNG visually reviewed. A default-Python Pillow measurement failed due to absent Pillow; Cairo measurement passed. Final formats vector SVG/PDF and 450-dpi PNG (2930 × 1470); canvas 468.82 × 235.28 pt.
- validation.json proves exact parent recovery after reversing authorized edits; margin_validation.json records measured 78/86/78/70 pixel margins; source/provenance copies and SHA256SUMS retained. No unresolved issue or HPC action. Smallest next action: user review/use revised exports. No commit or push.

## Extended Data Fig. 2 requested publication polish — 2026-10-04

- Branch `publication-audit-hpc`, commit `566d6ebc66719c41ec49f9e180c9209a77d3af8b`.
- Revised only Extended Data Fig. 2 in `publication_figures_20261004_extended_data_fig2_polish_v1/`: teal ATAC squares, purple ChIP circles, golden-brown CAGE triangles, matching legend and requested possessive axis titles without colons. All other SVG elements byte-identical; input table/statistics unchanged; 176/176 and mean Δr 0.115 preserved.
- Executed existing-SIF render.sh (sandbox extraction failed; approved retry passed), preserve_geometry.py (PASS), system-Python export_formats.py (PASS), pdffonts/pdfimages and git diff --check (PASS); final PNG visually reviewed. Formats SVG/PDF/450-dpi PNG; original 183 × 83 mm geometry retained via original-SVG coordinate preservation. Code, source copies, parent provenance, validation and hashes in output package.
- Prior exports and main figures preserved. No unresolved issue, HPC job, commit or push. Smallest next action: use/review the revised exports.

## Canonical manuscript Figure 2 freeze — 2026-10-04

- User-approved Measured-label Fig2 frozen at `manuscript/figure2_canonical_20261004/`: full SVG/PDF/PNG and standalone c exact copies of the approved candidate. Existing Figure 2 canonical JSON/Markdown authority updated; prior external package preserved.
- Verified: only Observed→Measured in c y-label changes original SVG; all source tables and numerical results byte-identical. Full package SHA256SUMS retained; embedded Arial PDF/450-dpi PNG export records included. No figure regeneration or scientific changes during freeze.
- Branch publication-audit-hpc; starting commit 5e52bb6. Freeze preparation assertions passed for candidate equality, prior canonical SVG hash, exact text-only replacement and source identity. Commit authorized; no push requested. Unrelated work remains unstaged. Next: use frozen exports for manuscript.

## Canonical manuscript Figure 1 freeze — 2026-10-04

- User-approved canonical artwork: `manuscript/figure1_canonical_20261004/`, exact SVG/PDF/PNG copies of `publication_figures_20261004_fig1_key_spacing_v8/`. Authority: `CANONICAL_MANUSCRIPT_FIG1.md` and `.json`; earlier artwork preserved.
- Frozen `FIG1C_MANUSCRIPT_CLAIMS_AUDIT.md`: category-label P reproduced as 4.999950000499995e-5 (4/100000 exceedances plus-one); assay technology differs for 71/176 targets. Broad-class counts among 175: 30 same, 143 known different, 2 unresolved. Definitions and limitations retained; no scientific values changed.
- Full plotting TSV inputs, code (including historical layout reference), per-target identity audit, supporting evidence and SHA256SUMS included. Canonical figure c uses observed and max-selected shuffled best matches; all-pair mean/variance conclusions apply to a.
- Branch `publication-audit-hpc`, starting commit `11bb642ebe9b1d897c22149f474cad4e9004e0fc`. Executed Enformer Python `verify_freeze.py`: PASS for artifact/package hashes, complete observed/shuffled maxima and audited identity counts. Original read-only audit reproduced category permutation in memory; freeze introduced no recomputation of correlations or artwork.
- Commit authorized by user; no push performed. Unrelated working-tree edits and previous candidates remain outside this freeze commit. Smallest next action: user push and use frozen artwork/audit for manuscript; no HPC job required.

## Figure 1c fixed-y strip refinement, 2026-09-23

- Branch publication-audit-hpc, commit 11bb642ebe9b1d897c22149f474cad4e9004e0fc.
- New publication_figures_20260923_fig1c_fixed_strips_v1/ contains full/standalone
  SVG/PDF/PNG and audit. Only plotting logic changed: all 15 strips now have one
  fixed y, 0.14 strip spacing, common 0.75-mm circles, gray/blue/best opacity
  0.35/0.45/0.90. No jitter; transcription's raw dots naturally partially overlap.
- Parent quantile/raw dot table, sources, categories and statistics byte-identical.
  validate.py passed fixed-y/order/count/size checks, independent quantile and
  summary checks, hashes, a/b/d SVG equality and unchanged pixels outside c.
  Existing-SIF render passed after approved sandbox-extraction retry. Embedded
  Arial/vector PDF checks, standalone visual review and whitespace checks passed.
- No canonical/prior overwrite or other panel change. Next action: user review.

## Figure 1c compact quantile-dot candidate, 2026-09-23

- Branch publication-audit-hpc, commit 11bb642ebe9b1d897c22149f474cad4e9004e0fc.
- Created publication_figures_20260923_fig1c_quantile_dots_v1/ with full/standalone
  SVG/PDF/PNG, exact source/statistic copies, plotted-dot table, audit and hashes.
- Each category has tightly grouped Shuffled / All comparisons / Best matches
  strips: 100 equally weighted empirical quantiles per pairwise strip at
  0.5th–99.5th percentiles; every best match remains a raw dot. Transcription has
  three explicit raw salmon dots. Small vertical visibility offsets only; no
  smoothing, stacking, x jitter or summary glyphs. Strip spacing reduced .31→.17.
- prepare_quantiles.py reproduced all 15 descriptive summaries; render.sh passed
  in existing SIF after approved sandbox-extraction retry; validate.py passed
  independent sorted-array quantile checks, 175 exact raw values, categories,
  common built x limits, all 1,175 dots, source/statistic/prior-candidate hashes.
  a/b/d SVGs byte-identical; full-figure pixels outside c unchanged. PDF Arial/
  vector checks and visual panel review passed. No fallback for this request.
- No canonical overwrite, scientific change, other-panel edit or HPC job.
  Next action: user visual review of quantile-dot candidate.

## Figure 1c dot candidate and authorized summary fallback, 2026-09-23

- Branch publication-audit-hpc, commit 11bb642ebe9b1d897c22149f474cad4e9004e0fc.
- Created publication_figures_20260923_fig1c_dots_v1/ and
  publication_figures_20260923_fig1c_dots_summary_v1/ (full/standalone SVG/PDF/PNG).
- Primary: common 0.01 bins; circles only; full pairwise dot = 20,000 correlations,
  fractional remainder encoded by opacity; best-match dot = one target. Three
  transcription best matches retain raw x values. All 549 dots conserve bin mass.
  Different dot units explicitly documented in audit/caption; small pairwise
  samples are visually faint. No KDE/smoothing or statistical/data modifications.
- Visual limitation triggered authorized fallback: median circles, IQR segments,
  5th–95th whiskers on the identical grouped/shared axis. This is clearer for small
  samples; quantile whiskers are descriptive, not confidence intervals.
- Added 15 n/mean/median/SD/IQR/Q05/Q95 summaries, plus Q25/Q75; independently
  verified from canonical arrays. Population SD ddof=0. Existing stats unchanged.
- Ran prepare.py, make_dots.py, both existing-SIF render.sh scripts and validate.py
  for both candidates; PDF and visual checks passed. Sandbox extraction retries
  approved. Initial bin-center clipping fixed using unchanged expanded axis limits.
  Final source/prior-output hashes, a/b/d SVGs and pixels outside c unchanged.
- Audit, full precision TSVs, count/dot tables and hashes retained. No canonical
  overwrite, HPC job or other figure change. Next: review candidates/dot encoding.

## Figure 1c 5 × 3 matrix candidate, 2026-09-23

- Branch publication-audit-hpc, commit 11bb642ebe9b1d897c22149f474cad4e9004e0fc.
- Created publication_figures_20260923_fig1c_matrix_v1/ with full/standalone
  SVG/PDF/PNG, source/statistic copies, code, audit, hashes and validation.
- Five category rows × Shuffled / All comparisons / Best matches columns;
  one normalized density per cell with median markers. Transcription best matches
  use three exact-value ticks, no KDE. No legend, gridlines, overlays or footer.
- All 15 cells use identical built x limits [-0.31132372061993535,
  0.4464371406719249], preserving the preceding range/expansion. Original
  typography/colors/dimensions and a/b/d device geometry retained.
- render.sh passed in existing SIF after sandbox extraction failure/approved retry.
  validate.py passed all input/prior-candidate hashes, source/statistic copies,
  categories/counts/medians, common scales, 14 normalized KDEs and n=3 exception.
  a/b/d SVGs byte-identical; full-figure pixel changes confined to c. PDF Arial/
  vector checks and visual standalone PNG review passed.
- No canonical or reviewed-candidate overwrite, scientific recomputation, other
  panel changes or HPC job. Next action: user visual review of matrix candidate.

## Figure 1c stacked three-subrow candidate, 2026-09-23

- Branch publication-audit-hpc, commit 11bb642ebe9b1d897c22149f474cad4e9004e0fc.
- New publication_figures_20260923_fig1c_stacked_v1/ contains full Figure 1 and
  standalone c SVG/PDF/PNG, exact source/statistic copies, code, hashes and audit.
- Each of five ordered category blocks has top gray Shuffled density, middle
  blue All comparisons density, bottom colored Best matches points and black
  median tick. Equal density height, separate bands, larger intercategory gaps,
  original shared Pearson-r limits, fonts/colors/dimensions; no best-match KDE.
- Existing SIF render.sh passed after approved retry of sandbox extraction failure.
  validate.py passed input/prior-candidate hashes, unchanged statistics, 175 best
  points/medians, counts, equal heights, disjoint subrows/order and common scale.
  a/b/d SVGs byte-identical; full-figure pixel changes confined to c. Embedded
  Arial/vector PDF checks and visual standalone panel inspection passed.
- No canonical or prior candidate overwrite, scientific recomputation, other
  panel changes or HPC job. Smallest next action: user visual review.

## Figure 1c horizontal-row candidate, 2026-09-23

- Branch publication-audit-hpc, commit 11bb642ebe9b1d897c22149f474cad4e9004e0fc.
- Created publication_figures_20260923_fig1c_horizontal_v1/ with full and standalone
  c SVG/PDF/PNG, code, copied sources/statistics, README, hashes and validation.
  Previous split/nested designs abandoned as options but preserved on disk.
- Five horizontal category rows: equal-peak gray/blue pairwise densities, colored
  best-match point strips and short black median ticks; shared Pearson-r x-axis,
  required legend, no best-match KDE or shuffled-best marker, no grids/prose.
- Rendered in existing SIF after approved sandbox retry. Fixed assembler alignment
  by replacing only c's drawing in the original device-specific gtable. Final
  render passed without warnings; source/statistic hashes and a/b/d SVGs unchanged.
  Full-figure pixel differences confined to c; medians, points, counts, density
  heights and Pearson range validated by validate.py. PDF font/vector checks and
  visual full-figure inspection passed. Intermediate layout failures documented.
- No scientific recomputation, canonical overwrite, or other figure changes.
  Next action: user review; no HPC or unresolved scientific action required.

## Figure 1c two-design comparison, 2026-09-23

- Branch publication-audit-hpc, commit 11bb642ebe9b1d897c22149f474cad4e9004e0fc.
- Created publication_figures_20260923_fig1c_comparison_v1/ with nested_violins
  and best_match_points candidates (full figure and standalone c SVG/PDF/PNG).
  compare.html provides side-by-side panels; README.md includes caption wording.
- Split pairwise half-violins restore one center/category. A overlays narrow
  best-match violins; B overlays best-match points and shuffled-best median ticks.
  Required legend wording, category colors/order, no footer/gridlines, original
  dimensions and y limits preserved. Transcription best matches remain points.
- Both render.sh commands succeeded in the existing SIF after approved retries
  for sandbox extraction failure. validate.py passed exact source/statistics and
  a/b/d SVG preservation, old/canonical hash checks, medians and y-range checks,
  PDF font/vector inspection. Both panel PNGs visually inspected successfully.
- No scientific recomputation, other-panel redesign, canonical overwrite, jobs,
  or unresolved numerical issues. Next action: user chooses preferred design.

## Figure 1 collaborator distribution candidate, 2026-09-14

- Branch `publication-audit-hpc`, base commit `11bb642ebe9b1d897c22149f474cad4e9004e0fc`.
- Created `publication_figures_20260914_fig1_collaborator_v1/`: full SVG/PDF/PNG,
  isolated pipeline snapshot, byte-identical canonical v7 source copies, full-precision
  overall/category tables, target-level shuffled-max QC, 10,000 bootstrap draws,
  input hashes, validation.json and AUDIT.md. Canonical files remain unchanged.
- Verified complete unique 176 × 5,313 matrices, exact TSV/binary and best-hit
  equality, canonical category counts 56/11/64/41/3 and explicit total-H3 exclusion.
  Panel a/b/d SVGs are byte-identical to v7. No established numerical discrepancy.
- Panel c adds offset gray null / blue total / category-colored best-hit densities;
  equal maximum widths, median bars, common Pearson scale, no grids. Existing
  transcription best-hit points retained. No fourth distribution plotted.
- Mean difference 0.028730342517585 (paired target-block 95% CI
  0.02355838133580545–0.033860833470708895); population variance ratio
  15.571128709674873 (13.626519264651916–17.80570833627527).
  Seed 20260914; 10,000 draws, all 176 tracks, complete paired human-output blocks.
  Intervals are conditional on the single canonical shuffle, not study-level CIs.
- Executed existing Enformer Python on code/prepare.py and code/report.py;
  bash code/render.sh in the existing plotting SIF; pdfinfo/pdffonts/pdfimages;
  visual PNG inspection. All final checks passed. Initial sandbox container
  extraction failed; approved retry succeeded. Report sidecar enumeration was
  corrected and validation rerun successfully. No models, jobs, or other figures.
- Smallest next action: collaborator visual review of candidate; no canonical
  promotion or further HPC action performed or required.

# Phytoformer publication-readiness status

## Figure 2b label refinement, 2026-09-10

- Branch publication-audit-hpc, base commit 11bb642. Changed panel-b y-axis
  to Median Pearson's r (mean ± SE), retaining italic r. Rendered using
  assemble_fig2_vector.R in plotting SIF; validate.py PASS. Source metrics
  and panel c unchanged. Updated code snapshots, audit and checksums in
  publication_figures_20260910_scratch_comparison/; previous artwork preserved
  in previous_panel_b_label/. Next action: user visual review.

## Figure 2 label refinement, 2026-09-10

- Branch publication-audit-hpc, base commit 11bb642. Aligned median labels
  and used Pearson's r (italic r) for the comparison histogram x-axis.
- Ran assemble_fig2_vector.R in the plotting SIF and validate.py: PASS.
  Exact SVG y-coordinate equality and possessive title/italic r checks pass.
- Outputs remain publication_figures_20260910_scratch_comparison/; prior
  artwork preserved in previous_histogram_labels/. Refreshed provenance and
  checksums. No numerical or Extended Data changes. Next: user visual review.

## Figure 2 scratch overlay and paired Extended Data, 2026-09-10

- Branch `publication-audit-hpc`, base commit `11bb642`. Updated only the
  optional panel-a overlay path in plots/assemble_fig2_vector.R; added
  plots/extended_data_scratch_comparison.R and revalidation/figure2_scratch_comparison/.
- Output: publication_figures_20260910_scratch_comparison/ (SVG/PDF/PNG for
  both figures, exact source copies, statistics, code snapshots, AUDIT.md,
  input_hashes.json, validation.json, FIGURE2_REVISION.json and SHA256SUMS).
  The frozen August parent and its contract remain intact; the new revision
  records the requested Figure 2 artwork update without changing model results.
- Executed prepare.py, render.sh in the existing plotting SIF, and validate.py.
  PASS: 176 matched tracks, canonical fine-tuning mean/median .7372829224914312 /
  .748722106218338, scratch .6225478738885034 / .6453152596950531; all 176 improve,
  mean delta .11473504860292781. Shared histogram edges and independently counted
  bins pass. Panels b/c SVGs and local-correlation table remain byte-identical.
  All 19 recorded source hashes unchanged. Embedded Arial, vector panels and
  visual PNG review pass. No training, inference, jobs, or source-result edits.
- Axis exception: left limit extended to .25 to include scratch minimum .276;
  original bin lattice retained/extended. Full details and commands in AUDIT.md.
- Next action: visual manuscript review of the new versioned artwork. No HPC
  computation or unresolved scientific discrepancy remains.

## Extended Data paired-delta labels clarified, 2026-09-10

- Branch `publication-audit-hpc`, commit
  `72bbb14680dc55e894288e7f0fbb80a5e5765f98`. Updated only manuscript-facing
  Extended_Data_Table_scratch_vs_pretraining TSV/CSV/MD/HTML and supporting
  generation/provenance/validation documentation/checksums.
- Replaced the ambiguous adjacent Paired difference column with separate
  condition-summary rows, mean/median per-track delta rows, and explicitly
  labelled differences between condition medians. Now 33 rows; original
  condition and paired-delta values preserved exactly. Pearson median
  subtraction is 0.10340684652328491 versus median per-track delta
  0.08832001686096191; corresponding Spearman/NLL distinctions are explicit.
- Added clarify_extended_data.py and validate_extended_data.py; updated the
  full generator for future reproduction without executing it. Focused
  validator first failed on the old layout and passed after clarification.
  Executed clarification script, focused validator and validate_release.py.
  All checks PASS, including independently recomputed statistics, disjoint
  condition/comparison cells, TSV/CSV equality and MD/HTML labels/values.
- All nine protected supplementary-table files and all 52 canonical source
  files remain byte-identical. No training, inference, canonical artifact,
  other table or manuscript text was modified. Evidence remains under
  publication_tables_20260910/: clarification_baseline.json, validation.json,
  release_validation.json, PROVENANCE.md and refreshed SHA256SUMS.
- Next action: user review of the clarified Extended Data layout; no scientific
  blocker or new HPC action required.

## Canonical manuscript tables generated, 2026-09-10

- Branch `publication-audit-hpc`, commit
  `72bbb14680dc55e894288e7f0fbb80a5e5765f98`. Created isolated
  `publication_tables_20260910/` with descriptively named, unnumbered tables.
  No manuscript text, canonical figure/data/model/evaluation output changed;
  no retraining, inference or Candidate A test evaluation was performed.
- Recovered completed scratch candidate B, seed42, random initialization,
  LR1e-4, best epoch72, stopping epoch80. Validation-only selection and initial
  learned-weight-free proof verified. Rehashed scratch checkpoint
  `5f2ec399a90b52acd8eb5d1e1f7145728a19cbe1d02111d306f20514d3a7ac5e`
  and canonical pretrained checkpoint `52a66b1b...eecb4`, both evaluation
  archives, canonical At manifest and dataset files.
- Extended_Data_Table_scratch_vs_pretraining.tsv: 15 descriptive summary rows;
  random/pretrained mean Pearson 0.6225478738885034 / 0.7372829224914312;
  mean paired difference 0.11473504860292781; median paired difference
  0.08832001686096191; Pearson better/equal/worse 176/0/0. Paired median delta
  is explicitly distinguished from difference of condition medians. NLL uses
  existing per-track comparison values, preserving full precision and its
  documented sub-1e-6 reduction-order difference from evaluator scalar NLL.
- Supplementary_Table_At176_scratch_vs_pretrained.tsv: 176 ordered paired rows;
  all Pearson/Spearman/NLL values finite, deltas exactly recomputed, all Pearson
  differences positive. Supplementary_Table_At_targets_176.tsv: 176 canonical
  tracks (ATAC64/ChIP109/CAGE3), exact target metadata and sum/scale1/softclip
  256/608/64. Identifier uniqueness and source metadata one-to-one joins pass.
- Supplementary_Table_Alyrata_targets.tsv: exactly two observed ChIP tracks,
  SRR1162931_avg2/H3K27me3 then SRR1162929_avg2/H3K4me3. Traced final Figure 3
  `figure3_final_canonical_ath_checkpoint_20260904_v2` to validated canonical
  sum/scale1/clip192 targets and exact-extremeclip observed manifest. Its
  observed_reader_sum_stat=mean refers only to reading pretransformed bins.
  Both selector choices independently reproduced from validation metrics;
  four current provenance/metric files match the sealed final inventory.
- TSVs have identical-value CSV companions for journal-compatible supplementary
  upload, Markdown previews with captions/definitions, and an editable/printable
  HTML compact summary. Names deliberately have no manuscript ordinal numbers.
  Nature Plants and Nature Genetics official formatting guidance was checked;
  final numbering/document placement remains a later editorial assembly step.
- Executed `python3 publication_tables_20260910/generate_tables.py`: PASS,
  1667 checks and 50 source files. Executed `python3
  publication_tables_20260910/validate_release.py`: PASS; unchanged sources,
  selector reproduction, output round-trip/order/uniqueness/deltas. Final
  source inventory includes two additional validation inputs (52 total).
- Provenance/checksums: PROVENANCE.md, source_files.json, validation.json,
  release_validation.json, SHA256SUMS, plus both reproducible Python scripts.
  Canonical descriptions are retained verbatim; absent structured tissue,
  strand and full replicate-accession lists were not guessed. No unresolved
  scientific source ambiguity. TABLES READY FOR MANUSCRIPT. Next action is
  user review and eventual assignment of submission order/citations.

## Standalone native SIF scratch control verified, 2026-09-09

- Branch `publication-audit-hpc`, commit
  `72bbb14680dc55e894288e7f0fbb80a5e5765f98`. Supersedes the prior host-only
  launch recommendation. The user explicitly required native container Python,
  with no host Conda binding/invocation. All new runtime checks complied.
- Existing SIF `/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif`,
  SHA-256 `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`,
  passed native equivalence. No rebuild, replacement, registry pull/push,
  Candidate A/B launch, SLURM job or held-out evaluation was performed.
- Native Python is 3.10.12 versus canonical 3.10.8; core numerical/model/TFR
  versions and every originally locked Enformer/Adam/scheduler/GradScaler
  source byte match. Three full native CPU constructions reproduce prior host
  state hashes exactly (42,42,43), with 572 keys and the correct 176-track head.
- Modified isolated control.py to use sys.executable and installed package
  resources; retained learned-weight guards. Converted source-lock package
  paths to location-independent entries with unchanged expected hashes.
  Added a strict evidence-bound native-SIF environment profile (exact image,
  Python, package/CUDA versions and proof hashes). launch.py records native
  launcher command and actual image SHA. Numerical trainer, diagnostics,
  configs, evaluator, baseline, canonical data/checkpoints remain unchanged.
- Added standalone_equivalence.py, tests/test_standalone_runtime.py,
  run_native_sif.sh, STANDALONE_SIF.md; updated README and supersession note
  in EXECUTION_ENVIRONMENT.md. Full commands and environment differences are
  in STANDALONE_SIF.md; old locks/evidence preserved under standalone_sif_evidence.
- Executed native SIF construction/semantic phases. CPU full/partial groups
  match canonical across 627 attempted boundaries with four injected skips.
  GPU H200 synthetic FP16 tests match for six attempted boundaries, five
  successful updates and one injected overflow per implementation. Tiny
  checkpoint round-trip and BF16 linear/FP32 stored-rate checks pass. Initial
  GPU assertion incorrectly expected Softplus output to remain BF16; fixed
  test expectation only, with no production numerical change.
- Final --containall --cleanenv native runtime confirmed host Conda absent.
  Six stdlib runtime tests PASS, including real canonical train/valid TFR
  decoding/RC/jitter parity and negative environment gates. Unmodified CPU
  preflight.py --output preflight_native_sif_release PASS for architecture,
  guards, fresh BN, hashes, counts and stage isolation. Its source-lock digest
  matches current source_lock.json. Final verify_sources/verify_environment
  and launch.py --help passed. Existing pytest suite was not run natively:
  pytest is absent, and no packages were installed to obtain it.
- Evidence under publication_controls/canonical_scratch_20260909/:
  standalone_sif_evidence/{construction,semantics,package_comparison,final_runtime_gate}.json,
  runtime_tests_final.log, release_preflight.log, and preflight_native_sif_release/.
  Container commands used native python and only explicit repo, data, cache,
  and image binds; final wrapper preserves allocated CUDA_VISIBLE_DEVICES.
- SIF labels identify docker://scrumpis/enformer-pytorch:0.2. Registry digest
  not recovered; mutable tag is not an immutable publication pin. Maintained
  Dockerfile differs from this older image (e.g. pytest addition). Approval
  applies to the verified SIF bytes, not an untested future Docker rebuild.
- STANDALONE SIF READY TO LAUNCH. Next action is user manual A/B execution
  using the standalone commands in a suitable GPU allocation. Full 150-epoch
  numerical trajectory was not tested or claimed deterministic. No candidate
  outputs, selection or held-out evaluation directories exist.

## Current frozen Figure 2 provenance re-audit, 2026-09-09

- Branch `publication-audit-hpc`, commit
  `72bbb14680dc55e894288e7f0fbb80a5e5765f98`. User requested an urgent
  read-only audit of the current Chr4-restored v3 figure; no figure, source
  data, model, prediction, production code or canonical contract was changed.
- Current root remains
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3`.
  Frozen verifier passed all 11 artifacts, generation-code and audit hashes.
  Panel-a TSV is byte-identical to the canonical evaluator TSV: all 176
  ordered Pearson values identical, zero differing tracks, maximum delta 0.
  Mean 0.7372829224914312, median 0.748722106218338; median=0.749 is correct.
  Independent SciPy Pearson calculations from retained FP32 arrays also match
  all 176 entries exactly. Little-endian float64 vector SHA-256:
  `5e0c34e3403029bbcdbd935754ca44a27b81ca9c5bc800a9b255bf274f764896`.
- Independently verified every panel-c source score against source arrays,
  decoded canonical TFRecord record 5, proved target equality and historical
  zero-shot encoded-sequence equality, and reproduced all six displayed r
  values. Rehashed canonical data, checkpoint, prediction archive and human
  zero-shot tensor. Panel-b 42 cell metrics, selected target ordering and
  preprocessing, and 14 mean/SE aggregates passed; probe test-target cache
  equals canonical full-model targets. Train/valid feature-cache provenance
  is hash-linked to canonical data. Fine-tuned subset checkpoint binaries
  were not all rehashed; recorded evaluator identities were checked.
- 0.731261134147644 is the 16-track fine-tuned mean of three subset medians;
  it rounds to 0.7313 and is distinct from the full-176 mean 0.7372829225.
  Panel c intentionally uses preserved illustrative human channels, not
  current rank-1 channels. Panel b uses three subset draws, all seed42,
  balanced ATAC/ChIP only; it is not three independent training seeds.
- Commands executed: `python3 revalidation/figure2_publication/verify_canonical_nature_plants_fig2.py`;
  `/mnt/home/john7932/anaconda3/envs/enformer/bin/python audit/figure2_current_20260909/check_values.py`;
  same Python on `audit/figure2_current_20260909/check_provenance.py`; read-only
  rg searches and cache/SVG checks. All substantive checks PASS. No model
  inference, training, figure generation or SLURM submission occurred.
- New evidence and exact paths: `audit/figure2_current_20260909/AUDIT.md`,
  `panel_a_176_row_comparison.tsv`, `panel_b_42_cell_trace.tsv`,
  `panel_c_recomputed.tsv`, hashes, historical summaries and numeric-search
  inventories. Verdict: FIGURE 2 FULLY CANONICAL against frozen contract.
  No correction required; next action is manuscript wording review to keep
  mean/median, subset-draw SE and illustrative zero-shot channels distinct.

## Canonical scratch execution environment verified, 2026-09-09

- Branch `publication-audit-hpc`, commit
  `72bbb14680dc55e894288e7f0fbb80a5e5765f98`. Recovered canonical training
  and evaluation wrappers activate host `Conda/3` / `enformer`; evaluation
  provenance explicitly records the absolute Conda Python. No canonical SIF
  launch command was recovered. Scratch `launch.py` never enters a container.
- Current image `/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif`
  SHA-256 `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`
  was built August 28 at 13:45 EDT, after canonical training/evaluation.
  Its native Python 3.10.12 differs from canonical 3.10.8.
- Executed image `sha256sum`, `singularity inspect`, native clean-container
  version/import probes and CPU preflight. Native preflight failed closed on
  the pinned Python version, before model construction. Full CPU preflight
  inside the SIF with canonical Conda bound read-only PASSED: random-load
  guards, seeds, all 572 keys/shapes and canonical data contracts. No forward,
  optimizer step, checkpoint, GPU job or held-out evaluation occurred.
- Evidence: `publication_controls/canonical_scratch_20260909/EXECUTION_ENVIRONMENT.md`
  contains the exact successful container command and provenance paths;
  `preflight_sif_bound_canonical_conda/results.json` in that package preserves
  the new PASS evidence. Clean-container pytest was unavailable (no pytest);
  earlier host tests used module-provided pytest. No packages were installed.
  Clean host Conda `verify_sources()` and core imports passed using
  `env -u PYTHONPATH -u PYTHONHOME` with the pinned Python executable.
- README manual commands now clean inherited Python paths and retain canonical
  host Conda. No trainer, source lock, image or canonical artifact changed.
  READY TO LAUNCH on the documented host environment; native SIF is not a
  drop-in match. GPU execution remains untested in this pass. Smallest next
  action is user manual Candidate A/B execution in a suitable GPU allocation.

## Canonical attempted-boundary warmup restored, 2026-09-09

- At the user's final pre-launch instruction, restored the isolated scratch
  trainer's exact preserved warmup callsites: increment global_step after each
  attempted full or partial optimizer boundary, including GradScaler-suppressed
  updates; advance LambdaLR through boundary 625. This supersedes the earlier
  successful-update clock documented below. Plateau gating uses the same
  canonical attempted counter. No other optimizer, scheduler, accumulation,
  checkpoint-save or early-stopping behavior was changed in this revision.
- Separate attempted/successful/suppressed, overflow and nonfinite diagnostics
  remain active. Resume global_step now preserves the attempted counter;
  successful updates remain a separate diagnostic field. Both candidate
  configs, README, source hashes and the canonical trainer diff were updated.
- Branch `publication-audit-hpc`, commit
  `72bbb14680dc55e894288e7f0fbb80a5e5765f98`. Canonical data, checkpoint,
  preserved code and historical outputs remain unchanged.
- New regression tests first failed for the intended old warmup mismatch.
  After the fix, the CPU suite passed 14 tests. Full and partial accumulation
  fixtures compare extracted scratch and preserved canonical code over 627
  attempted boundaries, injecting four GradScaler suppressions including near
  boundary 625. LR trajectories, model tensors, Adam moments and scaler state
  match exactly; counters independently report 627 attempted, 623 successful,
  four suppressed. Two expected scheduler warnings arise from deliberately
  suppressing the first optimizer call while preserving canonical warmup.
- Executed:
  `CUDA_VISIBLE_DEVICES='' /mnt/home/john7932/anaconda3/envs/enformer/bin/python
  -m pytest -q publication_controls/canonical_scratch_20260909/tests/test_control.py`;
  and the same environment's Python on
  `publication_controls/canonical_scratch_20260909/preflight.py --output
  publication_controls/canonical_scratch_20260909/preflight_attempted_boundary`.
  CPU full-size construction, learned-load guards, same-seed hash equality,
  changed-seed inequality, all 572 keys/shapes and canonical data checks passed.
  New evidence preserves prior preflight directories. Source-lock and whitespace
  checks passed; run, selection and test-evaluation output directories remain
  absent. No Enformer training, forward pass, GPU job or test evaluation ran.
- READY TO LAUNCH. Manual Candidate A/B commands in the package README are
  unchanged. Next action remains user execution in a suitable GPU allocation;
  no outstanding implementation blocker or new permission request.

## Canonical scratch-control implementation and CPU preflight, 2026-09-09

- Implemented the user-approved isolated package at
  `publication_controls/canonical_scratch_20260909/` on branch
  `publication-audit-hpc`, HEAD `72bbb14680dc55e894288e7f0fbb80a5e5765f98`.
  Preserved pre-existing worktree changes, canonical experiments/TFRs,
  historical scratch outputs and preserved historical code.
- Copied the exact comparator trainer/utilities from `d79f9033...`, with a
  reviewable `CANONICAL_TRAINER_DIFF.patch`; copied the canonical evaluator
  from evaluation commit `14fda541...`. Added guarded config-only random
  initialization, frozen data/source/environment checks, seed42 FP16 LR
  candidates A=2e-4 and B=1e-4 (150 maximum epochs), observational diagnostics,
  complete epoch-boundary resume state, validation-only selection and separate
  selected-checkpoint evaluation/comparison. Canonical min_delta saving remains.
- Explicit requested behavior correction: warmup advances on successful
  optimizer calls, whereas the preserved comparator counted attempted
  boundaries. Severe repeated FP16 failures stop without BF16 fallback;
  incomplete/nonfinite validation cannot select a checkpoint.
- CPU preflight constructed full-size models only in memory: both seed42
  states hashed to `f748f69972ecbf61bad92324847d74c5f18908a1bff36b34253a8e4ffb182d83`;
  seed43 differed. All 572 keys/shapes matched the canonical checkpoint,
  176-by-3072 adapter and fresh BatchNorm buffers passed, and learned-model
  loader/state-dict/file-access guards rejected all deliberate attempts.
  All seven canonical dataset hashes, manifest, 473/46/46 counts and zero
  input overlaps passed. Initial and subsequent source-bound results are
  preserved under the package's `preflight_results/`, `preflight_final/`,
  and final `preflight_release/` evidence directories.
- Executed the Enformer environment's Python on `preflight.py` and repeated
  it after final source changes with new output directories. Ran
  `CUDA_VISIBLE_DEVICES='' /mnt/home/john7932/anaconda3/envs/enformer/bin/python
  -m pytest -q publication_controls/canonical_scratch_20260909/tests/test_control.py`:
  13 passed. Tests cover selection/ties, partial groups, baseline AST parity,
  analytical NLL, corrupted data refusal, actual CPU GradScaler suppression,
  successful-update warmup, and tiny-fixture resume serialization. Earlier
  collection intentionally failed before the helper existed; an intermediate
  11-test run reported an NVML warning, removed by explicitly disabling CUDA
  for the final CPU tests. No Enformer forward/backward or training occurred.
- Exact manual A/B, selection and evaluation commands and output locations
  are in the package README. Runs, selection and evaluation output directories
  remain absent. GPU memory/FP16 dynamics and GPU evaluation remain unexecuted;
  no Slurm/GPU allocation was requested. Next action: user manually runs A and
  B in an H200 allocation, selects by saved-checkpoint validation NLL only
  (exact tie A), then separately evaluates the selected model. No test-based LR
  selection or across-seed statistical test is introduced.

## Scratch versus canonical full-176 audit completed, 2026-09-09

- Audited on branch `publication-audit-hpc`, commit
  `72bbb14680dc55e894288e7f0fbb80a5e5765f98`; preserved the pre-existing dirty
  worktree. Report and new audit-only evidence are in
  `audit/scratch_control_20260909/AUDIT.md`, with expanded artifact inventory,
  original resolved commands, hashes, trajectories, metric checks and checkpoint
  structure checks in that directory.
- Recovered three completed genuine random-initialization full-176 controls
  (seeds 42/43/44), plus the interrupted first seed-42 attempt and distinct
  four-track pilots. Completed scratch runs early-stopped at 71/86/70 epochs,
  with 2130/2580/2100 successful optimizer updates. Their old-data metrics must
  not be contrasted directly with the final canonical-data checkpoint.
- Verified all seven files in frozen `dataset_403c3e65774b1253` by SHA-256;
  independently checked 473/46/46 windows and zero expanded input overlaps;
  verified unchanged 176 identifiers/order/source paths. Old targets differ
  materially: hard clipping for all assays, and ChIP mean-times-two rather than
  canonical sum-times-one with soft clipping.
- Verified canonical checkpoint `52a66b1b...`, its log and prediction archive,
  all six old full-width control checkpoint hashes, and independent Pearson
  recomputation from all seven retained prediction archives (maximum discrepancy
  below 2.4e-7). CPU-loaded scratch states all have the same 572 keys/shapes as
  canonical, 176-by-3072 adapter weights, and finite state tensors.
- Confirmed final comparator is FP16/Adam-2e-4, maximum 100 epochs, best 66,
  stop 74, BF16 held-out evaluation. Its historical log contains two skipped
  nonfinite training batches. Approximately 2220 optimizer boundaries are
  reconstructable; actual successful GradScaler parameter updates are not.
  The old scratch recipe was BF16/Adam-1e-4 with maximum 150 epochs. A clean
  first-class random-initialization option and numerical/selection protocol
  alignment are proposed, not implemented.
- Commands actually run: existing Enformer-environment Python on
  `audit/scratch_control_20260909/collect_evidence.py` (all assertions passed);
  inline CPU-only checkpoint key/shape/finiteness inspection and independent
  historical pretrained seed-42 hash/Pearson check (passed); explicit
  `sha256sum` of the named target manifest and pinned trainer (matched);
  Git status/revision/diff, filesystem/content searches, source/log reads,
  and audit whitespace checks. No training, fresh model construction, inference,
  cluster job, package installation, canonical-file edit or historical-output
  overwrite occurred. Spearman/NLL were read from reports, not recomputed.
- Verdict: READY AFTER MINOR UPDATES, meaning a small implementation/configuration
  update followed by a full new experiment, not readiness to execute an existing
  launcher. Smallest next action: user review of the report and precision/save-rule
  recommendation, then implement and validate a new isolated launcher. Training
  and any GPU validation remain explicitly unlaunched and require authorization.

Last updated: 2026-09-04

## Canonical publication checkpoint prepared, 2026-09-04

- On branch `publication-audit-hpc`, prepared a scoped canonical repository
  checkpoint from parent commit `00ea925273ae1e73b6330e69519c705425fc5248`.
  The checkpoint contains the audited Figure 1 production workflow, the
  Figure 3 H2A.Z terminology correction and validation contract, and the
  associated cross-figure, Figure 1a, Figure 1c, and transferability audit
  code/reports/tables.
- Submission-canonical outputs remain external and immutable: Figure 1 is
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7`;
  Figure 2 is
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3`;
  and Figure 3 is
  `/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_publication_context_dependent_20260904`.
- Validation executed immediately before the checkpoint: `pytest` over the
  focused Figure 1 and Figure 3 publication modules (18 passed), `py_compile`
  over all changed/audit Python entry points, `bash -n` over the Figure 1
  launcher, and `git diff --check` over the production-code changes (all
  passed). A whole staged-tree whitespace check additionally reports expected
  trailing delimiters for missing terminal fields in generated TSV records and
  Markdown hard-break spaces; these are data/report formatting, not source-code
  whitespace defects. An initial pytest command
  named a nonexistent `test_figure3_publication.py` and therefore collected no
  tests; it was corrected to the two actual Figure 3 modules before validation.
- Deliberately excluded from the checkpoint: approximately 8.2 GB of
  historical `publication_controls_20260727` run outputs, archived/intermediate
  figure directories, generated audit previews, Python caches, `.uuid` files,
  and ignored large numerical artifacts. Their authoritative hashes and HPC
  paths remain recorded in the committed provenance reports.
- Unresolved manuscript action is unchanged: the only located manuscript is a
  non-editable PDF. Apply `audit/fig1c_stats/MANUSCRIPT_FIG1C_AMENDMENTS.md`
  after the editable source is supplied. No additional model run, data
  regeneration, or figure regeneration is required for this checkpoint.

## Figure 1 observed-versus-shuffled refinement completed, 2026-09-04

- Produced the final immutable Figure 1 package at
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7`.
  Panel a now overlays the audited 935,088-value whole-window shuffled null
  behind observed blue using identical histogram breaks and raw counts, with
  one compact borderless legend. Panel b overlays the 176 max-selected null
  values, using the identical maximum-over-5,313 procedure, and labels its
  gray median line at `0.053`.
- Panel c retains the audited category partition and correlations but uses the
  requested horizontal two-line display labels: Active histone (56), H2A.Z
  (11), Accessibility (64), Repressive histone (41), and Transcription (3).
  The lone total-H3 target remains asserted and excluded; transcription points
  and median remain visible without a KDE violin. Panel d inputs, ordering,
  coordinates, and local correlations are byte-identical to v4.
- The observed all-pairs median is `0.0248546373`; shuffled all-pairs median
  `-0.0000416162`; observed best-match median `0.1961549043`; and identically
  max-selected shuffled median `0.0530645705`. The canonical validator passed
  these values and the 56/11/64/41/3 plus excluded-one count contract.
- Full source paths, hashes, plotted values, code paths, and output validation
  are recorded in `audit/FIG1_NULL_OVERLAY_AND_LABEL_REFINEMENT_20260904.md`.
  PDF inspection confirms 518 x 447 pt (~183 x 158 mm), embedded Arial/Arial
  Bold, and zero raster images. Visual inspection confirmed horizontal labels
  and the final compact legend are legible.
- Commands actually executed: focused Figure 1 tests (13 passed); three
  immutable generation/validation passes (v5 and v6 preserved as intermediates,
  v7 final); direct SHA-256/source-identity checks; `pdfinfo`, `pdffonts`,
  `pdfimages`; visual PNG inspection; and `git diff --check` (passed). No data
  regeneration, model inference, GPU, network, or cluster job was used.

## Figure 1c transferability statistics and corrected production figures completed, 2026-09-04

- On branch `publication-audit-hpc` at commit
  `00ea925273ae1e73b6330e69519c705425fc5248`, completed the target-level
  transferability analysis in `audit/fig1c_stats/`. The authoritative table
  contains 175 eligible targets and joins observed maxima, identically
  max-selected whole-window shuffled-null values, and independently pooled
  fine-tuned correlations over the same 46 x 896 = 41,216 bins.
- All identity assertions passed. The fine-tuned archive SHA-256 is
  `780e1fcb721326908a79723fb46a1fcfdc08e87119a13b730f2740f8489bfa50`,
  its canonical target manifest is `90b6a1ed...`, and its selected checkpoint
  is `52a66b1b...`. Recomputed fine-tuned correlations agree with the retained
  evaluator table within `2.31e-7`.
- Recipient medians differ globally (100,000-label permutation P `5.0e-5`).
  After Holm correction, active-associated marks exceed accessibility by
  median r `0.0545` (95% target-bootstrap CI `0.0328–0.0812`, adjusted P
  `1.0e-4`) and H3K27me3 by `0.0627` (`0.0234–0.0949`, adjusted P `1.0e-4`).
  No other pairwise median contrast passes correction; transcription n=3 is
  descriptive only.
- Above-max-null transfer is supported for active-associated marks, H2A.Z,
  accessibility, and H3K27me3 (Holm sign-test P from `1.84e-13` to
  `9.77e-4`). All three CAGE targets exceed their null values, but n=3 gives
  adjusted exact P `0.125`. The available null is one deterministic
  whole-window permutation, not a formal multi-permutation null ensemble.
- Zero-shot performance correlates with plant fine-tuned predictability
  (Pearson r `0.580`; Spearman rho `0.536`). Recipient category adds no
  explanatory power after Fisher-z adjustment for fine-tuned predictability
  and shuffled maximum (partial F(4,168) `0.728`; Freedman–Lane permutation P
  `0.563`; 100,000 permutations). The manuscript must therefore use Case B:
  raw transferability varies, but much of the hierarchy reflects intrinsic
  target predictability; disproportionate active-associated transfer is not
  supported after adjustment.
- Generated corrected immutable Figure 1 at
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v4`.
  Panel c now shows 56 active-associated marks, 11 H2A.Z, 64 accessibility,
  41 H3K27me3, and three transcription points without a KDE. The lone total-H3
  target is explicitly asserted and excluded. The canonical validator passed;
  the pairwise matrix/table and every panel-d source artifact are byte-identical
  to v3, so panels a, b, and d are scientifically unchanged.
- Generated terminology-corrected immutable Figure 3 at
  `/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_publication_context_dependent_20260904`.
  `Dual-role` is now `Context-dependent`; the full validator and layout-only
  audit pass, and all 11 scientific/provenance artifacts are byte-identical to
  the previous canonical Figure 3.
- The only located manuscript artifact is the non-editable
  `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer_paper_NP.pdf`; it was
  not overwritten. Exact conservative caption, Results, Discussion, Methods,
  and Figure 3 terminology replacements are preserved in
  `audit/fig1c_stats/MANUSCRIPT_FIG1C_AMENDMENTS.md`. Applying them requires
  the editable manuscript source.
- Commands actually executed include the statistical script with 50,000
  bootstrap draws and 100,000 permutations; immutable Figure 1 and Figure 3
  workflows; both canonical validators; Figure 3 layout-only identity audit;
  visual inspection of Figure 1; `pdfinfo`; `py_compile`; three focused test
  modules (18 passed); and `git diff --check` (passed). Two intermediate
  statistical-script runs failed before final outputs because the first was
  computationally inefficient and the second exposed a pandas index error;
  both defects were corrected and the complete deterministic script reran
  successfully. One unprivileged Figure 3 layout-audit attempt failed only
  because its output directory was read-only, then passed with approved write
  access.
- Remaining action: supply the editable manuscript source and apply the exact
  amendments. A defensible study-cluster bootstrap also remains unavailable
  because local metadata do not map SRR runs reliably to study accessions.

## Figure 1c biological-category and best-match audit completed, 2026-09-04

- On branch `publication-audit-hpc` at commit
  `00ea925273ae1e73b6330e69519c705425fc5248`, completed a read-only-first
  audit of the immutable current Figure 1 v3 source artifacts. No production
  figure, source table, target archive, or plotting script was changed by the
  audit. The report and machine-readable outputs are in `audit/fig1c/`.
- Fail-closed assertions verified the complete 5,313 x 176 Cartesian product
  (935,088 unique finite correlations), exact matrix/TSV ordering, and one
  unique independently reproduced argmax winner per plant target. The
  production panel groups by plant recipient, not human donor; each point is
  the maximum human-channel Pearson correlation for one plant target over
  46 x 896 = 41,216 held-out bins.
- Confirmed that the plotted n=175 results from filtering exactly one generic
  total-H3 target (`SRR9119433_avg2`, index 27). Current n=67 `Active histone`
  combines 56 active-associated PTM tracks with 11 H2A.Z tracks. The audit
  therefore recommends a required category-only correction: separate H2A.Z
  as a context-dependent histone variant and disclose exclusion of the lone
  total-H3 track. The correlations themselves require no recomputation.
- The donor/recipient audit does not support a general “like transfers to
  like” interpretation. Plant ATAC is most often won by human active-associated
  histone PTMs; active plant marks split between active PTMs and chromatin
  regulators; H3K27me3 is frequently won by human H2AFZ; H2A.Z is
  heterogeneous; and all three plant CAGE targets are won by RNF2 rather than
  human CAGE. Full availability-normalized and top-k tables are preserved.
- Applied the same maximum-over-5,313 operation to the independently generated
  whole-window permutation null. Observed/null median maxima are 0.1962/0.0531,
  and observed exceeds paired null for 93.2% of targets. This is a diagnostic
  single-permutation null, not a formal multi-permutation test.
- Commands actually executed: `/mnt/home/john7932/anaconda3/envs/enformer/bin/python
  audit/fig1c/run_audit.py`; independent pandas summaries; direct matrix tie
  check; `python -m py_compile audit/fig1c/run_audit.py`; and `git diff
  --check -- audit/fig1c PUBLICATION_STATUS.md`. All audit assertions and
  validation passed. System `python3` was attempted first and failed before
  data access because NumPy is unavailable; the existing Enformer environment
  succeeded. No GPU, model inference, container, network, or HPC job was used.
- Unresolved presentation actions require user approval: update Figure 1c's
  category parser/labels, omit KDE for CAGE n=3 while retaining points, add an
  explicit total-H3 exclusion note, and optionally change Figure 3's
  `Dual-role` browser bracket to `Context-dependent`. The smallest next action
  is review of `audit/fig1c/AUDIT_FIG1C.md` and its audit-only candidate plots.

## Figure 1 canonical-data and Nature Plants formatting refinement completed, 2026-09-03

- On branch `publication-audit-hpc` at commit
  `00ea925273ae1e73b6330e69519c705425fc5248`, regenerated Figure 1 from
  submission-canonical dataset `dataset_403c3e65774b1253`: sum statistic,
  scale 1, and procedural soft clips ATAC 256, CAGE 64, and ChIP 608. The
  authoritative dataset manifest is
  `revalidation/subset_finetune_frozen_preprocessing/dataset_manifest.json`;
  canonical `targets.txt` SHA-256 is
  `90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d`.
- Reused the hash-bound human-head zero-shot prediction tensor because Figure
  2's data contract proves byte-identical test sequences, but replaced the old
  target tensor and recomputed the complete 5,313 x 176 Pearson matrix. Panel-a
  median changed from 0.0208457511 to 0.0248546373 and panel-b median changed
  from 0.1790948884 to 0.1961549043. Panel-c membership is now 64
  Accessibility, 67 Active histone, 41 Repressive histone, 3 Transcription,
  and 1 Other ChIP.
- Panel d now contains three independently paired, exact 25-kb held-out
  examples selected by a recorded programmatic scan. Window correlations are
  0.8400915508, 0.4986631896, and 0.0292026141. The scan requires finite,
  variable signals and maximum single-bin variance leverage below 0.20; the
  selected values are 0.0520, 0.0223, and 0.0222. The top ten candidates per
  regime are preserved in `source_data/fig1d_ranked_candidates.tsv`.
- Adopted the shared Figure 2/3 Arial theme, 5--7-pt hierarchy, shared strokes,
  lowercase unpunctuated panel keys, italic lowercase Pearson *r*, continuous
  vector track polygons, and midpoint/range browser coordinates. Final output
  is 183 x 158 mm. SVG/PDF contain no raster images; PDF embeds Arial and Arial
  Bold, and panel keys remain editable vector text.
- Final package:
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v2`.
  Commands actually executed include the canonical wrapper; the independent
  Figure 1 validator (PASS); `pdfinfo`, `pdffonts`, and `pdfimages`; and
  `/mnt/home/john7932/anaconda3/envs/enformer/bin/python -m pytest -q
  tests/publication_readiness/test_fig1_human_zero_shot.py
  tests/publication_readiness/test_zero_shot_evaluator.py` (16 passed).
  `git diff --check` passed. No GPU inference or cluster job was required.
- Remaining presentation note: Figure 1 is 183 mm wide like Figure 2, whereas
  finalized Figure 3 is 180 mm wide; this preserves the shared manuscript
  theme while following the repository's current Nature double-column width
  constant. The smallest next action is manuscript placement review of the
  regenerated PNG.

## Canonical-paper repository handoff validated, 2026-09-02

- Prepared the submission-canonical Figure 2 and Figure 3 code, contracts,
  result summaries, provenance records, validators, focused tests, and current
  Figure 3 SVG/PDF/PNG for version-control handoff on branch
  `publication-audit-hpc`, starting from commit
  `a314a046237d4cf322d58ae98cc9b628ef39fd89`.
- Deliberately excluded superseded Figure 2/3 candidates, intermediate audit
  graphics, caches/logs, and unrelated publication-control artifacts from the
  commit. Canonical Figure 2 remains hash-bound to its external frozen source
  package; canonical Figure 3 is included directly with its complete
  `SHA256SUMS` and validation/provenance records.
- Commands executed before commit: `python3
  revalidation/figure2_publication/verify_canonical_nature_plants_fig2.py`
  (PASS, 11 canonical artifacts); `python3
  revalidation/figure3_publication/validate_figure3.py --root
  revalidation/figure3_publication/canonical_figure3_sum1_softclip192_20260831`
  (PASS); and `/mnt/home/john7932/anaconda3/envs/enformer/bin/python -m pytest
  -q tests/publication_readiness` (166 passed, 10 environment/deprecation
  warnings). Staged-code whitespace validation passed except for intentional
  trailing empty TSV fields in the generated full-176 summary schema.
- No unresolved scientific-validation issue remains for this handoff. The
  smallest next action is to record the resulting commit identifier and push
  the branch to `origin/publication-audit-hpc`.

## Figure 3 lower annotations and expanded panel c completed, 2026-09-02

- On branch `publication-audit-hpc` at commit
  `a314a046237d4cf322d58ae98cc9b628ef39fd89`, completed a geometry-only
  refinement. The preceding canonical output is preserved at
  `revalidation/figure3_publication/canonical_figure3_sum1_softclip192_20260831.pre_expanded_panel_c_20260902/`.
- All panel-b correlation annotations moved uniformly from y `1.30 * ymax` to
  `1.20 * ymax`. Their text, values, pairing, x alignment, and 5-pt typography
  are unchanged.
- The lower-row panel-b fraction remains `0.690`; the gutter decreased from
  `0.015` to `0.008`, and panel c expanded leftward from `0.295` to `0.302` of
  the usable width. Thus panel c increased from 53.10 to 54.36 mm, its left
  allocation edge and `c` key moved left by 1.26 mm, its right edge remained
  fixed, and the gutter decreased from 2.70 to 1.44 mm. All of panel c scales
  together; no internal plot values or aspect relationships changed.
- Executed the canonical workflow with
  `PHYTOFORMER_FIG3_OUTPUT_ROOT=/tmp/fig3_expand_c_v3`, visually inspected the
  450-dpi PNG, and ran the full Figure 3 validator, layout-only scientific
  identity audit, two focused test modules, checksum verification, and
  `git diff --check`. All 11 scientific/provenance artifacts are byte-
  identical, five tests passed, all checksums passed, and SVG/PDF contain zero
  raster images. Final output remains 180 x 166 mm with editable Arial text.
- No data, correlations, track geometry, scales, colours, labels, or panel-a
  content changed. No unresolved issue or HPC action remains.

## Figure 3 horizontal panel-a labels completed, 2026-09-02

- On branch `publication-audit-hpc` at commit
  `a314a046237d4cf322d58ae98cc9b628ef39fd89`, changed only panel-a's assay
  label geometry: angle `45` to `0`, horizontal justification `1` to `0.5`,
  and top text margin `0` to `4 pt`. Font, wording, line breaks, ordering, and
  5-pt size are unchanged. The preceding canonical output is preserved at
  `revalidation/figure3_publication/canonical_figure3_sum1_softclip192_20260831.pre_horizontal_violin_labels_20260902/`.
- Visual QC at 450 dpi confirms all nine centered horizontal labels remain
  distinct. Direct SVG measurement places the lower matching-box bottom at
  y 121.29 and the H3K27me3 text anchor at y 127.15, providing clear visible
  separation rather than the prior box/label contact.
- Executed the canonical workflow with
  `PHYTOFORMER_FIG3_OUTPUT_ROOT=/tmp/fig3_horizontal_labels_v2`, then ran the
  complete Figure 3 validator, layout-only scientific checksum comparison,
  both focused test modules, and `sha256sum -c SHA256SUMS`. All 11 scientific
  and provenance artifacts are byte-identical, five tests passed, all output
  checksums passed, and SVG/PDF contain zero raster images.
- No data, values, correlations, violin geometry, box geometry, scales,
  colours, or other panels changed. No unresolved issue or HPC action remains.

## Figure 3 final microalignment completed, 2026-09-02

- On branch `publication-audit-hpc` at commit
  `a314a046237d4cf322d58ae98cc9b628ef39fd89`, completed the requested
  layout-only microadjustment. The preceding canonical output is preserved at
  `revalidation/figure3_publication/canonical_figure3_sum1_softclip192_20260831.pre_final_microadjust_20260902/`.
- In panel c, the Top-X% label x position changed from `-0.213` to `-0.240`
  and each dashed guide's left endpoint changed proportionately from `0.020`
  to `-0.007`. This translates both left by 2.88 SVG units, preserves their
  label-to-guide gap, and leaves the guide/plot right edge fixed at 506.25 SVG
  units. The validator now checks the visible-left-edge alignment against the
  rotated Fold-enrichment title (canonical anchor offset -2.62 SVG units).
- Panel a's per-plot margin changed from `0,2,0,1 pt` to `-1,2,0,1 pt`
  (top/right/bottom/left). This extends the violin bodies and centered boxes
  slightly upward while retaining the bottom anchor. Direct SVG comparison
  confirms the `a` key is unchanged at y 8.45 and every assay-label coordinate,
  including H3K27me3 at x/y 323.09/111.35, is unchanged. The lower matching
  box begins 0.51 SVG units higher, increasing its clearance from that label.
- Executed the canonical figure command with
  `PHYTOFORMER_FIG3_OUTPUT_ROOT=/tmp/fig3_microadjust_v3`, visually inspected
  the 450-dpi PNG, and ran `validate_figure3.py`, `validate_layout_only.py`,
  both focused Figure 3 publication-readiness test modules, checksum
  verification, and `git diff --check`. All passed; all 11 scientific and
  provenance artifacts are byte-identical, five tests passed, SVG/PDF contain
  zero raster images, and the final canvas remains 180 x 166 mm. The rendered
  top and bottom artwork margins are both exactly 20 px (1.129 mm).
- No data, scientific values, correlations, track geometry, scales, colours,
  labels, or panel dimensions changed. No unresolved issue or HPC action
  remains for this refinement.

## Figure 3 continuous-track and annotation polish completed, 2026-09-02

- On branch `publication-audit-hpc` at commit
  `a314a046237d4cf322d58ae98cc9b628ef39fd89`, completed a presentation-only
  refinement of canonical Figure 3. The preceding canonical output is
  preserved at
  `revalidation/figure3_publication/canonical_figure3_sum1_softclip192_20260831.pre_continuous_tracks_20260902/`.
- Panel b now renders each genomic signal row as one stepwise, no-stroke vector
  polygon instead of 2,001 adjacent `geom_rect()` elements. Every original
  25-bp display bin and its exact constant height is retained; there is no
  interpolation or smoothing. The output validator now fails if any track-
  coloured rectangle remains or if the expected continuous polygons are
  missing, preventing recurrence of SVG anti-aliasing seams.
- The H2A.Z annotation is generated procedurally in the existing comparison
  order as `Active r = 0.41 / Repressive r = 0.60`, with both `r` glyphs
  lowercase and italic. The values remain the unchanged window-specific
  correlations over the same 2,001 visible bins.
- Matching-assay box padding in panel a changed symmetrically from 6% to 3% of
  the focal violin range above and below. Horizontal placement is unchanged;
  the smaller centered boxes clear the H3K27me3 label while still enclosing
  each corresponding violin.
- Executed the canonical figure command with
  `PHYTOFORMER_FIG3_OUTPUT_ROOT=/tmp/fig3_continuous_tracks_v3`, then ran
  `validate_figure3.py`, `validate_layout_only.py`, the two focused Figure 3
  publication-readiness test modules, and `sha256sum -c SHA256SUMS`.
  Validation passed: all 11 scientific/provenance artifacts are byte-identical,
  five tests passed, all checksums passed, and SVG/PDF raster-image counts are
  zero. Visual QC of the 450-dpi PNG confirmed continuous fills, legible H2A.Z
  labels, and box/label clearance.
- No data, values, correlations, bins, genomic coordinates, scales, track
  selection/order, colours, or biological assignments changed. No unresolved
  issue or HPC action remains for this refinement.

## Figure 3 violin-spacing refinement completed, 2026-09-02

- On branch `publication-audit-hpc` at commit
  `a314a046237d4cf322d58ae98cc9b628ef39fd89`, completed the requested
  geometry-only refinement of canonical Figure 3. The preceding canonical
  directory is preserved at
  `revalidation/figure3_publication/canonical_figure3_sum1_softclip192_20260831.pre_violin_spacing_refinement_20260902/`.
- Removed the obsolete 1-mm assembly spacer above panel a and retained the
  explicit panel-key placement at normalized y `1.145`. The rendered `a` key
  moved from y 24.94 to 8.45 SVG units. The final PNG artwork margins are
  19 px top and 20 px bottom (1.07 and 1.13 mm), so the vertical outer
  whitespace is balanced without changing the 180 x 166 mm canvas.
- Changed the internal violin spacer weight from `0.07` to `0.105`. Direct SVG
  measurement gives a 4.63-unit gap versus 2.32 units in the preceding
  canonical output (twofold within SVG coordinate rounding). Both violin
  allocations increased by exactly 10.88 SVG units: 35.64 to 46.52 for the
  upper plot and 61.62 to 72.50 for the lower plot including its x labels.
- Changed panel-a's right plot margin from 5 pt effective spacing to 2 pt and
  its explicit right margin to 2 pt. Its rendered plot right edge is now
  506.25 SVG units, matching panel c. The Pearson title normalized x is
  `0.775`, placing it 0.07 SVG units from the panel-b category-label column.
- Matching-assay boxes are now derived from each focal violin's actual
  `ggplot_build()` geometry. Each box uses the same 6% vertical padding above
  and below the violin range, while retaining symmetric horizontal bounds of
  focal x +/- 0.48. This replaces asymmetric whole-panel-range padding and
  guarantees top-bottom as well as left-right centering.
- Commands actually executed:
  `PHYTOFORMER_FIG3_OUTPUT_ROOT=/tmp/fig3_violin_gap_v6 bash revalidation/figure3_target_preprocessing/run_corrected_figure3.sh figure`;
  `python3 revalidation/figure3_publication/validate_layout_only.py --before <preceding-canonical> --after /tmp/fig3_violin_gap_v6`;
  `/mnt/home/john7932/anaconda3/envs/enformer/bin/python -m pytest -q tests/publication_readiness/test_fig3_regeneration_contract.py tests/publication_readiness/test_fig3_local_window_correlations.py`;
  and `sha256sum -c SHA256SUMS` in the promoted canonical directory.
- Validation passed: the canonical SVG/PDF/PNG and all audit artifacts passed
  `validate_figure3.py`; the layout-only audit confirms all 11 scientific and
  provenance artifacts are byte-identical; five focused tests passed; every
  checksum passes. The SVG and PDF contain zero raster image objects, embed
  editable Arial/Arial Bold text, and retain the 5--7 pt type range. Visual QC
  of the 450-dpi PNG confirmed unclipped violins and clean, symmetric boxes.
- No scientific values, inputs, correlations, track geometry, enrichment
  values, thresholds, colors, scales, or category assignments changed. No
  unresolved issue or HPC action remains for this refinement. The smallest
  next action is manuscript placement review of the regenerated canonical PNG.

## Figure 3 coordinated alignment refinement completed, 2026-09-02

- On branch `publication-audit-hpc` at commit
  `a314a046237d4cf322d58ae98cc9b628ef39fd89`, completed a layout-only
  refinement of canonical Figure 3. The displayed locus, track geometry,
  2,001 bins, correlations, y scales, enrichment values, thresholds, colors,
  and assay/category assignments are unchanged. All 11 scientific/result/
  provenance files are byte-identical to the preceding canonical directory.
- Panel-c alignment was made explicit in SVG coordinates. The Top-percent
  labels use normalized x `-0.213`; the Fold-enrichment title uses x `0.76`.
  Their rendered x coordinates differ by only 0.26 SVG units. The c-key to
  shared-text-column offset is 15.44 units versus 15.05 for the b-key to the
  Active/Dual-role/Repressive column (difference 0.39). The schematic's final
  right spacer was removed, making its outer right edge exactly 506.25 units,
  identical to the line-plot block. A 5-pt grey `Random` annotation is now
  generated above each of the two random-expectation lines.
- Panel-a's Pearson title normalized x changed from `0.85` to `0.27`, placing
  its rendered x coordinate 0.03 SVG units from the panel-b category-label
  column. The violin-row spacer changed only from `0.04` to `0.07`. Matching
  boxes retain their horizontal geometry and now use vertical padding factors
  2.75 below and 3.25 above. Direct SVG polygon/rectangle measurement confirms
  positive top/bottom clearances of 0.13/5.08 units for the upper violin and
  1.50/0.46 for the lower violin. The panel-a zero line changed from ggplot
  linewidth 0.45 to 0.35 and now renders at the same 0.75-pt SVG width as the
  panel axes.
- The assembled outer plot margin changed from `4,2,0,3 pt` to
  `10,2,-6,3 pt` (top/right/bottom/left), preserving its total vertical margin
  while translating the complete composition downward approximately 2.12 mm.
  The unchanged 180 x 166-mm canvas now has a 1.129-mm bottom artwork margin,
  between the established 0.452-mm left and 1.976-mm right bounds. The panel-b
  and panel-c x-title baselines remain aligned within 0.05 SVG units.
- The negative blank-margin allocation causes three shallow, empty patchwork
  clip rectangles to be emitted below the viewBox; the validator verifies that
  every plot-bearing clip rectangle and all visible artwork remain within the
  canvas. SVG/PDF contain zero raster images and retain editable embedded Arial.
- Canonical outputs remain under
  `revalidation/figure3_publication/canonical_figure3_sum1_softclip192_20260831/`;
  the preceding version is preserved at sibling
  `.pre_alignment_refinement_20260902`. Validation actually run: multiple full
  renders and original-resolution PNG inspection, programmatic SVG text/edge/
  baseline/stroke/box audits, scientific SHA-256 equality, complete checksum
  verification, `pdfimages`, `pdffonts`, syntax/diff checks, and focused tests
  (`5 passed`). Status: passed and canonical; no scientific value changed.

## Figure 3 final margin, panel-c, and stroke refinement completed, 2026-09-02

- On branch `publication-audit-hpc` at commit
  `a314a046237d4cf322d58ae98cc9b628ef39fd89`, completed a formatting-only
  refinement of canonical Figure 3. The displayed locus, 2,001 bins, track
  identities/order/content/scales, local correlations, panel-a observations,
  panel-c enrichment values, thresholds, and colors are unchanged. A SHA-256
  comparison reports all 11 scientific/result/provenance artifacts byte-identical
  to the immediately preceding canonical directory.
- Final export dimensions are 180 x 166 mm, satisfying the task-specific
  conservative limits of width <=180 mm and height <=170 mm. Panel-a's original
  41.25-mm content height and the 123.75-mm lower-row height were retained; a
  dedicated 1-mm top safety band prevents the upper violin contours from
  touching or crossing the canvas. Original-resolution PNG inspection confirms
  that all violins are complete. ImageMagick artwork bounds give left/right/top/
  bottom outer whitespace of 0.452/1.976/3.217/3.217 mm; top and bottom are
  exactly balanced in the raster audit. The intentionally offset panel keys
  determine the smaller measured left bound.
- Lower-row allocation is b = 124.20 mm, gutter = 2.70 mm, and c = 53.10 mm.
  Panel c is 7.5% wider than the preceding 49.41-mm allocation, retains exact
  right-edge alignment with panel a, and the reduced gutter remains explicit.
  The schematic Top-percent labels were moved left into a deliberate annotation
  column aligned visually with the Fold-enrichment title region. The H2A.Z group
  label is now `Dual-role`; bracket geometry and biology are otherwise unchanged.
- Audited all non-white, nonzero visible SVG strokes. Final distinct widths are
  0.26, 0.38, 0.43, 0.64, 0.75, and 0.96 pt. Panel-a zero lines and fattened
  median crossbars, plus panel-c threshold dashes and enrichment curves, were
  reduced only where the prior SVG exceeded 1 pt. The validator now fails on
  any visible stroke outside 0.25--1 pt. SVG typography is 5--7 pt; lowercase
  bold panel keys are 7 pt, and Arial/Arial Bold remains editable and embedded.
- Canonical outputs remain under
  `revalidation/figure3_publication/canonical_figure3_sum1_softclip192_20260831/`.
  The immediately preceding version is preserved at the sibling
  `.pre_margin_stroke_refinement_20260902` directory.
- Validation actually run: three complete candidate renders; original-resolution
  PNG inspection; SVG dimension, text, clipping, margin, font, and stroke audit;
  `pdfimages` and `pdffonts`; scientific-artifact equality audit; complete
  checksum verification; R/Python syntax and `git diff --check`; and focused
  project-environment tests (`5 passed`). SVG and PDF contain zero raster images,
  all 48 clip paths remain inside the canvas, and no text was outlined.
- Status: passed and canonical. No scientific value changed.

## Figure 3 targeted lower-row geometry refinement completed, 2026-09-02

- On branch `publication-audit-hpc` at commit
  `a314a046237d4cf322d58ae98cc9b628ef39fd89`, refined only the existing
  Figure 3 composition. The displayed interval, 2,001 display bins, track
  data/order/scales, local-window correlations, colors, biological groups,
  panel-a values, and panel-c enrichment values are unchanged.
- Corrected a patchwork operator-precedence error that had prevented the
  intended lower-row width allocation from controlling the assembled pair.
  The lower row now explicitly allocates 71% to b, a 2% (3.66-mm) gutter, and
  27% to c. Allocation bounds are a `(0, 0, 183, 41.25 mm)`, b
  `(0, 41.25, 129.93, 123.75 mm)`, and c
  `(133.59, 41.25, 49.41, 123.75 mm)`. Thus c retains its 49.41-mm allocated
  width and ends exactly at the 183-mm right edge of a; b:c width ratio is
  2.6296 and b/c retain equal 123.75-mm heights.
- Tightened panel b's track-side left margin from 38 to 34 pt while moving its
  track-name labels subtly farther left relative to the signals (normalized
  offset 0.060 to 0.065). Brackets remain left-anchored. Active,
  Context-dependent, and Repressive labels now use the canonical 6-pt
  axis-title size, as does the scaffold coordinate title.
- Aligned the scaffold and `Signal threshold (%)` title baselines to 0.05 SVG
  user units (455.30 versus 455.35) and disabled clipping only for the scaffold
  label plot after visual QC caught clipping in an intermediate render. The
  final PNG was inspected at original resolution and contains no clipped text.
  Panel c's three schematic dashed lines now begin farther left, closer to
  their unchanged labels; their values, styles, colors, and y positions remain
  unchanged.
- Canonical output remains
  `revalidation/figure3_publication/canonical_figure3_sum1_softclip192_20260831/`.
  The immediately preceding render is preserved at the sibling
  `.pre_targeted_geometry_20260902` directory. The layout-only SHA-256 audit
  reports all 11 scientific/result/provenance artifacts byte-identical.
- Validation actually run: three candidate renders and original-resolution
  PNG inspection; R/Python syntax and `git diff --check`; canonical SVG/PDF/PNG
  validator; complete checksum verification; and focused tests in the project
  environment (`5 passed`). The first default-Python pytest attempt did not
  collect because that interpreter lacks NumPy/Pandas; no test failure was
  observed. Final SVG and PDF contain zero raster images, retain editable
  embedded ArialMT/Arial-BoldMT text, all 41 SVG clip paths are within the
  canvas, and all eight tracks report identical x geometry.
- The production canvas remains the actual established project standard,
  183 x 165 mm (3242 x 2923 px at 450 dpi), within the 170-mm height limit.
  It is not mathematically square (aspect 1.1091); no square canonical standard
  exists in the inspected Figure 2/3 production code, and changing to 183 mm
  square would violate the Nature height limit.
- Status: passed and canonical. No scientific value changed.

## Figure 3 compact layout and panel-b grouping completed, 2026-09-02

- Refined the existing canonical Figure 3 without changing data, target or
  prediction identity, track selection, displayed locus, local correlations,
  panel-a distributions, or panel-c retrieval values. Work remains on branch
  `publication-audit-hpc` at commit
  `a314a046237d4cf322d58ae98cc9b628ef39fd89` in the preserved dirty
  publication worktree.
- The actual project production standard was retained: 183 mm double-column
  width and height <=170 mm. Final dimensions remain 183 x 165 mm. This is not
  mathematically square (aspect 1.1091); a 183-mm square would exceed the
  170-mm Nature height limit, while a smaller square would violate the exact
  project double-column width. The prompt's claimed pre-existing square
  standard was therefore not present in the canonical Figure 2/3 code.
- Panel allocation changed from a/lower-row `38/62%` to `25/75%`. Allocation
  bounds are: a `(x=0, y=0, w=183, h=41.25 mm)`, b
  `(x=0, y=41.25, w=133.59, h=123.75 mm)`, and c
  `(x=133.59, y=41.25, w=49.41, h=123.75 mm)`. Panels b and c have exactly
  equal allocated heights; b:c width ratio is 2.7037 (73:27).
- Panel a retains full width, both violin rows, ordering, values, points,
  medians, zero lines, and highlight boxes. Its inter-row spacer changed from
  0.06 to 0.04 relative units and outer internal margins from 2 to 1 pt.
- Every panel-b track row weight increased from 1.24 to 1.55, ordinary vertical
  track margins decreased from 4 to 1 pt, group spacers from 0.22 to 0.12, and
  the coordinate-row weight from 0.55 to 0.40. The inherited 72-pt left margin
  was reduced to 38 pt and the right margin to 2 pt, allowing aligned signal
  plots to extend substantially farther horizontally.
- Added thin bracket markers and vertically centered 5-pt Arial labels for
  Active (H3K36me3, H3K9ac, H3K27ac, H3K4me3, observed H3K4me3),
  Context-dependent (H2A.Z), and Repressive (H3K27me3, observed H3K27me3).
  The bracket column uses 6.5% of panel b and does not collide with track names.
- Canonical output remains
  `revalidation/figure3_publication/canonical_figure3_sum1_softclip192_20260831/`.
  The preceding layout is preserved at the sibling
  `.pre_layout_refinement_20260902` directory. Added machine-readable panel
  allocation, track-geometry, and layout-only scientific audit artifacts.
- Validation actually run: two visual iteration renders plus final render;
  original-resolution PNG inspection; SVG/PDF/PNG validator; SVG viewBox and
  all 41 clip-rectangle bounds; `pdfimages`, `pdffonts`, and text audits;
  scientific-artifact SHA-256 equality across 11 files; full checksum
  verification; R/Python/shell syntax checks; focused pytest; and
  `git diff --check`. Final output uses 5--8 pt Arial, has zero SVG/PDF raster
  images, embedded editable ArialMT/Arial-BoldMT, lowercase bold a/b/c, and all
  eight panel-b tracks share scaffold_4:21900000--21950000 and 2,001 display
  bins. No visible clipping was found.
- Status: passed and canonical. The final layout makes panel b the dominant
  detailed result, panel a a compact full-width summary, and panel c a clearly
  secondary equal-height companion.

## Figure 3b annotations changed to displayed-window Pearson correlations, 2026-08-31

- On branch `publication-audit-hpc` at commit
  `a314a046237d4cf322d58ae98cc9b628ef39fd89`, changed only the procedural
  source of panel-b correlation annotations. The browser interval remains the
  inclusive `scaffold_4:21900000-21950000` window labeled Scaffold 4:21.90–
  21.95 Mb. Panel a and panel c code/data were not changed.
- `plots/fig3b_genomic_tracks.R` now constructs the same 2,001 visible 25-bp
  display bins for prediction and observed tracks, checks identical bin
  geometry, masks paired nonfinite values, and computes one Pearson correlation
  over all valid bins before graphical y clipping. Genome-wide metrics are read
  only for the audit table and no longer supply rendered labels. Both H2A.Z
  pairings and their order are preserved.
- Previous genome-wide -> local-window values are: H3K36me3 `0.428893 ->
  0.696553`; H3K9ac `0.538413 -> 0.756913`; H3K27ac `0.543367 -> 0.800783`;
  H3K4me3 `0.571851 -> 0.818502`; H2A.Z-to-H3K4me3 `0.318093 -> 0.406039`;
  H2A.Z-to-H3K27me3 `0.241779 -> 0.597856`; H3K27me3 `0.397029 -> 0.812265`.
  Each comparison has exactly 2,001 valid bins. The rendered labels retain two
  decimals and lowercase italic r.
- The canonical output path remains
  `revalidation/figure3_publication/canonical_figure3_sum1_softclip192_20260831/`;
  the preceding whole-genome-annotation version is preserved at the sibling
  `.pre_local_window_r` path. A new procedural audit table,
  `Fig3b_window_correlations.tsv`, is included in the canonical checksum set.
- Validation actually run: complete collision-safe SVG/PDF/PNG regeneration;
  artwork validator; checksum verification; PDF text inspection; visual QC;
  independent pyBigWig recomputation of all seven local correlations; focused
  pytest (`5 passed`, plus the earlier evaluator suite `8 passed`); R/shell/
  Python syntax checks; and `git diff --check`. Pixel comparison against the
  preserved prior figure found zero changed pixels in panel a and zero in panel
  c; all 3,556 changed pixels were confined to panel-b annotation text.
- Final artwork remains 183 x 165 mm and 3242 x 2923 pixels at 450 dpi. SVG and
  PDF contain zero raster images and retain editable embedded Arial text, bold
  lowercase panel keys, Observed terminology, and eight italic r glyphs.
- Status: passed and canonical. Conceptual interpretation is now panel a =
  overall performance distributions; panel b = agreement within the displayed
  locus; panel c = unchanged retrieval analysis.

## Figure 3 A. lyrata targets corrected to canonical sum/scale-1 procedure, 2026-08-31

- Work completed on branch `publication-audit-hpc`, commit
  `a314a046237d4cf322d58ae98cc9b628ef39fd89`, preserving the pre-existing
  dirty publication worktree. The new collision-protected preprocessing root is
  `/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_target_preprocessing_20260831`.
- The exact A. thaliana canonical procedure was reused: leakage-safe input
  windows; training-split-only log1p Q3 + 3 IQR per-track candidates; assay
  median; round-half-up to a positive multiple of 32; 128-bp float32 sum after
  Basenji's float16 base-value read; scale 1; and soft clipping. A. lyrata
  candidates were `312.67705572743` (H3K27me3) and `81.35966853960616`
  (H3K4me3), assay median `197.01836213351808`, yielding soft-clip `192`.
  Basenji's additional default 0.9999999 post-transform quantile cap was also
  preserved; effective serialized ceilings are 202.75 and 209.375.
- Final geometry is 761 train, 92 validation, and 95 test windows after removal
  of 57 train and 2 validation cross-split conflicts. All within/cross-split
  overlap counts are zero. `TARGET_VALIDATION.json` passed: both derived
  observed BigWigs equal all canonical HDF5 coverage targets at float16
  precision, and all 948 TFRecord targets equal their HDF5 sources.
- Prediction BigWigs and checkpoint were not regenerated. All 176 prediction
  hashes still verify against the 20260826 canonical prediction manifest.
  Corrected evaluation used the current coordinate-aware evaluator, no BED,
  14 scaffolds, 197,897,279 bp, and 1,546,078 per-scaffold anchored 128-bp
  bins; prediction and observed vectors both have exactly 1,546,078 entries.
- Corrected best correlations are H3K4me3 `0.5718508048` (index 48,
  SRR27927418_avg2) and H3K27me3 `0.4323219426` (index 149,
  SRR8955909_avg2). Their mean/median is `0.5020863737`, versus `0.4999857076`
  immediately previously. Displayed panel-b deltas are all small positive:
  H3K36me3 `+0.0015004`, H3K9ac `+0.0023878`, H3K27ac `+0.0024242`,
  H3K4me3 `+0.0024404`, H2A.Z-to-H3K4me3 `+0.0013261`,
  H2A.Z-to-H3K27me3 `+0.0011442`, and H3K27me3 `+0.0023349`.
- Complete numerical audits are under
  `/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_canonical_targets_20260831/numerical_audit_final`.
  They include all 352 pair deltas, previous/new Figure 3a group summaries,
  all 24 Figure 3c values and deltas, displayed Figure 3b values, and overall
  summaries. Figure 3c is essentially unchanged because its rank transform is
  invariant to the monotonic target transformation; maximum absolute fold-
  enrichment delta is 0.007813.
- New canonical artwork is
  `revalidation/figure3_publication/canonical_figure3_sum1_softclip192_20260831/`.
  It passed the complete artwork validator at 183 x 165 mm and 3242 x 2923 px
  (450 dpi): vector-only SVG/PDF, editable embedded Arial/Arial Bold text,
  lowercase bold a/b/c, eight italic lowercase correlation-r glyphs, Observed
  terminology, and no raster image objects. Visual QC confirmed the unchanged
  locus `scaffold_4:21900000-21950000`, unchanged predictions, corrected more-
  dynamic observed tracks, preserved panel arrangement/colors, and no clipping.
- Commands actually run: collision-safe Basenji initial/restart preprocessing,
  leakage filtering, procedural threshold derivation, exact observed-BigWig
  construction, target/TFRecord validation, the complete corrected evaluator,
  both 12-threshold retrieval grids, numerical audit, vector assembly, SVG/PDF/
  PNG audit, hash checks, Python compilation, shell syntax, `git diff --check`,
  and visual comparison with the immediately previous Figure 3.
- Reproduction entry point for downstream evaluation through artwork is
  `bash revalidation/figure3_target_preprocessing/run_corrected_figure3.sh all`
  with a fresh `FIG3_RESULT_ROOT` and `PHYTOFORMER_FIG3_OUTPUT_ROOT`. It fails
  on existing evaluation/retrieval/figure outputs rather than reusing caches.
- Validation status: passed. This sum/scale-1/procedurally clipped Figure 3 now
  replaces `canonical_figure3_20260831` as canonical. The earlier scaffold 1--8
  sensitivity result remains noncanonical and must be recomputed from these new
  targets before it is quoted with the corrected target definition.

## Figure 3 scaffold 1--8 sensitivity analysis completed, 2026-08-31

- Added the read-only cached-vector sensitivity tool
  `revalidation/figure3_publication/analyze_scaffold_subset.py`. It reuses the
  exact provenance-bound 128-bp vectors from the canonical corrected evaluator
  and changes only the complete scaffolds concatenated before Pearson
  correlation. No prediction, observed BigWig, binning, aggregation, ranking
  rule, or production figure was changed.
- Scaffolds 1--8 comprise 194,182,311 bp and 1,517,052 exact per-scaffold bins,
  or 98.1226% of the 1,546,078-bin all-scaffold evaluation. Restricting the new
  predictions to these scaffolds raises the best H3K27me3 target correlation
  from `0.430561` to `0.433009` and the best H3K4me3 target correlation from
  `0.569410` to `0.594762`; mean best-target Pearson rises from `0.499986` to
  `0.513886`. The H3K4me3 rank-1 identity changes narrowly from index 48
  (`0.593971` restricted) to index 42 (`0.594762` restricted); H3K27me3 remains
  index 149.
- New-prediction Figure 3b selected-track changes (all scaffolds to 1--8) are:
  H3K36me3 `0.427392 -> 0.435215`, H3K9ac `0.536025 -> 0.562346`, H3K27ac
  `0.540942 -> 0.573046`, H3K4me3 `0.569410 -> 0.593971`, H2A.Z against
  H3K4me3 `0.316767 -> 0.328557`, H2A.Z against H3K27me3 `0.240635 ->
  0.253441`, and H3K27me3 `0.394694 -> 0.418413`. Matched-mark violin medians
  rise from `0.516501 -> 0.524947` for H3K4me3 and `0.342798 -> 0.370184` for
  H3K27me3.
- The effect is not uniformly beneficial over all 352 pairs: restricted-minus-
  full median is `+0.003153`, mean `-0.007405`, range `-0.126308` to `+0.041798`,
  and 213 pairs change by more than 0.01 in absolute value. Therefore the
  selected biologically matched tracks improve, but scaffold exclusion cannot
  be described as a general correlation improvement.
- Commands actually run: the cached-vector sensitivity script for scaffolds
  1--8, independent pandas summaries against both canonical and reconciled
  historical-prediction grids, Python compilation, and `git diff --check`.
  The initial direct evaluator attempt was interrupted by the preceding srun
  timeout and produced no retained result; the completed cached-vector method
  is mathematically identical to subsetting the canonical exact-bin vectors.
- Unresolved: scaffold numbering alone does not establish assembly quality.
  A publication decision to exclude scaffolds 9--15 should be supported by an
  assembly/annotation, N-content, mappability, and observed-signal QC contract,
  not selected correlation improvement. The canonical Figure 3 remains the
  all-scaffold version pending that independent decision.

## Submission-canonical Nature Plants Figure 3 completed, 2026-08-31

- Publication assembly was completed on branch `publication-audit-hpc`, commit
  `a314a046237d4cf322d58ae98cc9b628ef39fd89`, preserving the existing dirty
  publication worktree. The exact scientific source is the isolated canonical
  TFR-derived A. lyrata regeneration at
  `/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_canonical_20260826`:
  its complete 352-row `evaluation/pairwise_metrics.csv`, two per-target
  `rankings.tsv` files, 176 canonical prediction BigWigs, and 24 retrieval
  summaries. The recorded checkpoint SHA-256 is
  `243084606d092a8b53426bc5a8a9457f85b420392f2f2dc33f7509a3e4468c1a`.
- Added the reproducible publication workflow under
  `revalidation/figure3_publication/`. One collision-protected command,
  `bash revalidation/figure3_publication/run_figure3.sh`, binds the canonical
  artifacts to the preserved Figure 3 panel logic, generates `Fig3.svg`,
  `Fig3.pdf`, and `Fig3.png`, validates them, records source identity and the
  historical comparison, and writes a complete checksum manifest.
- Canonical artwork is
  `revalidation/figure3_publication/canonical_figure3_20260831/`, at exactly
  183 x 165 mm. The PNG is 3242 x 2923 pixels at 450 dpi. Panel a was reduced
  to 38% of assembled height, its internal violin-row gap was halved, excess
  top/inter-panel space was removed, and panels b/c retained 62% of height.
- Figure 2's shared `plots/fig1_theme.R` now governs all Figure 3 final
  typography/export: 5-pt axis/annotation text, 6-pt axis titles, 8-pt bold
  lowercase Arial panel keys, shared tag offsets, svglite SVG, Cairo PDF, and
  450-dpi PNG. All Pearson notation uses lowercase italic *r*, and the two
  ground-truth labels now read `Observed`.
- Scientific encodings, selected Figure 3b tracks, panel-a groups/minimum-n
  rule, retrieval thresholds, and canonical colors were preserved. Figure 3b
  correlation labels are now programmatically drawn from the canonical metric
  grid: H3K36me3/H3K9ac/H3K27ac/H3K4me3/H2A.Z/H3K27me3 display rounded values
  0.43/0.54/0.54/0.57, 0.32 and 0.24, and 0.39. These replace stale historical
  literals solely because the canonical TFR-derived result changed. Panel a
  and c likewise use the new canonical rankings and retrieval series; no
  scientific calculation or selection rule was changed during plotting.
- Validation actually run: R parse checks, shell syntax, Python compilation,
  complete canonical generation, automated SVG dimension/viewBox/text/font/
  terminology/key/style audit, `pdfimages -list`, `pdffonts`, `pdftotext`, PNG
  geometry/DPI inspection, SHA-256 verification, `git diff --check`, and visual
  inspection against the previous Figure 3 arrangement and frozen Figure 2
  style. Results: SVG/PDF contain zero raster images; SVG has editable Arial
  text and eight explicitly italic correlation-*r* glyphs; PDF embeds
  TrueType ArialMT and Arial-BoldMT with no Type 3 fonts; keys are unique bold
  lowercase a/b/c; no uppercase Pearson R or visible True remains.
- Unresolved scientific interpretation is unchanged from the canonical
  regeneration audit: panel-a Wilcoxon tests do not account for related-track
  dependence and must not be described as independent biological replication.
  No new training, inference, retrieval calculation, threshold selection,
  track selection, or HPC job was performed for publication assembly.
- Smallest next action: use the canonical `Fig3.svg`/`Fig3.pdf` masters and
  reconcile the manuscript/caption with the canonical regenerated values.

## Figure 2c corrected to assay-global best-transfer plant targets, 2026-08-31

- Preserved the complete preceding rank-1-channel Figure 2 plus its plotting
  scripts, theme, contracts, and canonical ranking inputs at
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831.pre_globalplant_selection`.
  Its SVG/PDF hashes remain `acf768fb...f08c9` and `d8163d24...df25d`;
  both the original figure manifest and added `PIPELINE_SHA256SUMS` verify.
- Applied the intended selection rule to the provenance-complete 176-row
  current-target best-match table: within ATAC (`n=64`), CAGE (`n=3`), and
  ChIP (`n=109`), select the plant target having the largest rank-1 human-head
  Pearson over all 46 x 896 = 41,216 held-out bins. The frozen selections are
  ATAC 126/SRR13866939_avg3 -> human 1606/ENCFF786NJZ (`R=0.3955988606`),
  CAGE 141/SRR10881986_avg3 -> human 3987/ENCFF394UYP (`R=0.1058455734`),
  and ChIP 2/SRR31357470_avg2 -> human 792/ENCFF146IXR
  (`R=0.4119934652`). The builder independently recomputed each complete
  5,313-channel ranking and reproduced the source table to absolute `1e-12`.
- The existing held-out record-5 locus was retained without window search.
  Across its 119 bins, selected observed ATAC/CAGE/ChIP have SD
  `16.7801/3.6251/17.4389`, maxima `91.25/27.640625/86.8125`, and
  `119/41/116` nonzero bins, so none is flat or uninterpretable.
- The complete Figure 2c table is now generated directly from the canonical
  human prediction tensor and the canonical full-evaluation prediction/target
  archive. For every assay, assertions bind the same selected plant index to
  both fine-tuned and observed rows and its rank-1 human index to zero-shot;
  all three traces have identical coordinates. Local zero-shot/fine-tuned R
  values are ATAC `0.5203929683/0.7596746673`, CAGE
  `0.1739980394/0.7830239836`, and ChIP `0.0992144118/0.8312159637`.
- New fail-closed source contract and frozen top-five audit are under
  `revalidation/figure2_publication/canonical_fig2c_globalplant_20260831/`.
  New canonical candidate figure is
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_globalplant_final`;
  SVG/PDF SHA-256 values are `3111d979...4e015` and
  `af2539f1...8d9c`.
- Validation actually run: source/checkpoint/dataset/prediction hashes;
  independent assay-global plant and human-channel ranking; all top-five
  rows; exact plant/human tensor-order and coordinate pairing; 119-bin locus
  signal diagnostics; byte-identical panel-a/panel-b source tables and SVGs;
  strict complete-SVG diff limiting changes to panel-c signal polygons and
  their derived R text; full PDF/SVG vector/font/layout/provenance validation;
  output and backup checksum manifests; shell/Python syntax; visual inspection;
  and `git diff --check`. No training, inference, locus search, manuscript, or
  other figure was changed.
- Smallest next action: use the global-plant-selection SVG/PDF and describe the
  examples as assay-wise strongest whole-test best-matched zero-shot plant
  targets, not as locally selected examples.

## Figure 2c corrected to whole-test rank-1 zero-shot matches, 2026-08-31

- Before modification, preserved the complete checksum-verified final Figure 2
  at
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831.pre_bestmatch_fig2c`.
  Old SVG/PDF SHA-256 values are respectively `acbd108f...b5001` and
  `cc561cc5...2dacf`; the backup remains immutable and its full checksum
  manifest passes.
- Kept plant tracks 21/SRR12362023_avg4 (ATAC), 142/SRR10881981_avg3
  (CAGE), and 2/SRR31357470_avg2 (ChIP), held-out test record 5, all
  coordinates, 119 displayed bins, observed arrays, fine-tuned arrays, and the
  complete final layout unchanged. Replaced only the three human-head channels:
  917/ENCFF133IZI (rank 2) to 4431/ENCFF662IZN (rank 1),
  1076/ENCFF006FZE (rank 650) to 3987/ENCFF394UYP (rank 1), and
  829/ENCFF967TSR (rank 1572) to 792/ENCFF146IXR (rank 1).
- The builder independently recomputes all 5,313 human-channel Pearson values
  over 46 x 896 = 41,216 canonical test bins for each displayed plant target
  and fails unless the supplied current-target audit table reproduces the
  stable rank-1 argmax to `1e-12`. Selection never uses the displayed window.
  The new whole-test rank-1 correlations are ATAC `0.1993255937`, CAGE
  `0.1023498562`, and ChIP `0.4119934652`.
- New local zero-shot correlations over the unchanged 119 bins are ATAC
  `0.1712197418`, CAGE `0.1389189578`, and ChIP `0.0992144118`; unchanged
  fine-tuned values are `0.9603113684`, `0.7392911715`, and `0.8312159637`.
- New fail-closed source contract is under
  `revalidation/figure2_publication/canonical_fig2c_bestmatch_20260831/`.
  New final artifacts are under
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_bestmatch_final`;
  SVG/PDF SHA-256 values are `acf768fb...f08c9` and `d8163d24...df25d`.
- Validation actually run: canonical dataset/checkpoint/prediction hashes;
  independent rank recomputation; Python and shell syntax; full source,
  provenance, PDF/SVG font/vector/geometry validator; complete output and
  backup checksum manifests; exact equality of all 357 observed and all 357
  fine-tuned source rows; byte equality of all panel-a/panel-b source tables
  and individual SVG panels; exact equality of all observed/fine-tuned SVG
  polygons; strict full-SVG comparison proving differences are limited to the
  three blue zero-shot polygons and their three derived R strings; visual
  inspection; and `git diff --check`. No inference or training ran.
- Smallest next action: visually compare the preserved and best-match SVGs;
  use the best-match artifact for the caption statement that Figure 2c shows
  whole-test rank-1 mammalian matches.

## Figure 2 Results-number forensic audit completed, 2026-08-31

- Audited branch `publication-audit-hpc`, commit
  `a314a046237d4cf322d58ae98cc9b628ef39fd89`, preserving the existing dirty
  publication worktree. No model inference, training, preprocessing, prediction
  tensor, checkpoint, evaluation artifact, or figure was changed.
- Added the fail-closed analysis-only extractor
  `revalidation/figure2_publication/audit_results_numbers.py` and its 16-file
  machine-readable output under
  `revalidation/figure2_publication/results_numbers_audit_20260831/`. It verifies
  the canonical dataset/test-shard/target/checkpoint/human-prediction hashes and
  records sample SD, SE, quantiles, per-replicate subset values, saturation
  diagnostics, local versus whole-test Figure 2c values, and source paths.
- The canonical full model has per-track held-out Pearson mean `0.7372829225`,
  median `0.7487221062`, sample SD `0.0764990119`, range
  `0.4224798977--0.8695999980`, and IQR `0.6935968399--0.7909085453`
  (`n=176`; each track is correlated over 46 x 896 concatenated test bins).
  Assay mean/median values are ATAC `0.7062542788/0.7255598903` (`n=64`),
  CAGE `0.6023858587/0.5994970202` (`n=3`), and ChIP
  `0.7592143389/0.7668955326` (`n=109`).
- The provenance-complete 5,313-channel human prediction tensor was reused
  without inference and correlated against the current canonical target tensor
  (not the obsolete earlier-threshold sensitivity artifact). Best-matched
  zero-shot Pearson mean/median is `0.1892714757/0.1961549043`. Fine-tuned minus
  zero-shot is `0.5525672019` as a difference of global medians, versus
  `0.5480114468` mean and `0.5405751719` median paired per-track improvement;
  all 176 paired tracks improve.
- Figure 2b remains the mean of three independently sampled subset-run median
  test Pearsons plus/minus SE. Fine-tuned means for 2/4/8/16/32/64/128 total
  tracks are `0.669086/0.725756/0.729036/0.731261/0.697971/0.691994/0.697281`;
  converged-probe means are
  `0.443046/0.519991/0.533877/0.519088/0.511026/0.504951/0.509090`.
  Fine-tuning exceeds the matched probe in all 21 replicate comparisons.
- Current-target Figure 2c local correlations over the 119 displayed bins are
  zero-shot to fine-tuned: ATAC `0.0776703437 -> 0.9603113684`, CAGE
  `0.1089352762 -> 0.7392911715`, and ChIP
  `0.1952960348 -> 0.8312159637`. These are explicitly kept separate from
  whole-test per-track correlations.
- Validation actually run: Python compilation; canonical hash and geometry
  checks; complete CPU-side 5,313 x 176 Pearson recomputation against current
  targets; 42-cell/14-aggregate subset checks; exact Figure 2c coordinate/bin
  checks; independent output row-count, positivity, and SHA verification; and
  `git diff --check`. The manuscript PDF's Table 2 and Table 3 values were
  inspected and are superseded by these outputs.
- Smallest next action: reconcile the manuscript Results and Tables 2--3 with
  the audit tables; do not use the legacy zero-shot BigWigs or confuse the
  local Figure 2c correlations with whole-test metrics.

## Figure 2c data-provenance audit and correction completed, 2026-08-31

- Canonical dataset is `dataset_403c3e65774b1253` at
  `/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap`.
  Its manifest hashes the sole test shard as `04f30a...bfc0` and records
  sum/scale=1, ATAC/CAGE/ChIP soft clips 256/64/608, and 473/46/46 splits.
- Panel c is held-out `test-0.tfr` zero-based record 5: target interval
  `Chr4:14,210,432-14,325,120`, 196,608-bp model input
  `Chr4:14,169,472-14,366,080`, displayed interval
  `Chr4:14,310,000-14,325,000`, and `sequences.bed` source line 525. The
  encoded sequence SHA-256 is `b68ce8...bc7e`; the displayed interval is fully
  contained within the 896-bin target interval.
- Direct decoding proved that canonical TFRecord record 5 targets equal the
  stored publication evaluation targets exactly (`array_equal`, maximum
  absolute difference 0). Every displayed Observed value and every displayed
  Fine-tuned value/coordinate also equals the corresponding canonical record-5
  evaluation tensor exactly for ATAC 21/SRR12362023_avg4, CAGE
  142/SRR10881981_avg3, and ChIP 2/SRR31357470_avg2.
- The legacy Zero-shot BigWigs lacked a run/checkpoint/input manifest and did
  not equal the provenance-complete canonical human-head prediction tensor for
  the same channels (ATAC 917/ENCFF133IZI, CAGE 1076/ENCFF006FZE, ChIP
  829/ENCFF967TSR). They were replaced. The canonical tensor used base model
  revision `affe5713...`, weights SHA `99b09d...39c`, human head, BF16
  autocast. Although that completed tensor referenced the older TFRecord file,
  all 46 old/new encoded sequences—and record 5 specifically—are byte-exact;
  only target bytes differ. Thus reuse is exact for sequence-only inference.
- Zero-shot displayed Pearson R changed ATAC `0.127924 -> 0.077670`, CAGE
  `0.098075 -> 0.108935`, and ChIP `0.178227 -> 0.195296`. Fine-tuned R stayed
  `0.960311/0.739291/0.831216`. SVG comparison confirms only the three blue
  signal polygons and their three derived R strings changed; all Fine-tuned
  and Observed polygons and every annotation position/layout attribute stayed
  exact.
- Added fail-closed provenance generation in
  `revalidation/figure2_publication/build_fig2c_canonical_data.py`, canonical
  data/contract artifacts under `canonical_fig2c_20260831/`, preparation-time
  contract checks, and final-artwork provenance checks. The contract records
  canonical roots/hashes, shard/record, coordinates, sequence/target hashes,
  selected tracks, model revision/hash, fine-tuned evaluation, and array
  hashes.
- The pre-audit figure is preserved at
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831.pre_fig2c_provenance_audit`.
  Corrected canonical output remains
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_final`.
  Full preparation, vector generation, artwork/provenance validation, visual
  inspection, source comparisons, and SHA-256 verification passed. No model
  training or new inference was run.

## Figure 2 final label-offset adjustment completed, 2026-08-31

- Shifted only the three visible panel-c row labels from SVG x=20.29 to
  x=26.50 using their single shared `vjust`; all three retained their exact y
  coordinates, orientation, typography, and mutual alignment.
- Direct SVG comparison against the preceding artifact confirms the only
  artwork differences are those three x-coordinate transforms. Regeneration,
  visual inspection, the full Figure 2 validator, `git diff --check`, and all
  output SHA-256 checks passed. Dimensions remain 183 x 149.233 mm and no
  raster images are present.

## Figure 2 final row-label spacing adjustment completed, 2026-08-31

- Shifted the three visible panel-c row labels together by 2.04 SVG pt to the
  right (shared x=20.29; previously 18.25) by changing only their shared
  `vjust` in `plots/assemble_fig2_vector.R`. Their y coordinates, orientation,
  7-pt Arial typography, and equal 73.88-pt row gaps are unchanged.
- A direct SVG diff against the immediately preceding artifact contains only
  the three requested text-transform x-coordinate changes. Panel keys remain
  fixed (`a` and `c` x=10.31), panel-a `Tracks` remains x=18.25, and all track
  polygons, headings, R annotations, axes, dimensions, and scientific inputs
  are unchanged.
- Regenerated and visually inspected `Fig2.svg`, `Fig2.pdf`, and the preview at
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_final`.
  The full artwork validator and SHA-256 verification pass: 183 x 149.233 mm,
  embedded Arial, editable text, zero raster images, and nine unchanged
  continuous stepwise signal polygons.
- Smallest next action: use these final SVG/PDF artifacts.

## Figure 2 final three-correction pass completed, 2026-08-31

- Branch `publication-audit-hpc`, commit
  `668dd8ab58a08bdd6418ef7dc752f435510c3e73` plus the preserved working-tree
  publication changes. No training, prediction, or evaluation inference ran.
- Regenerated the final Figure 2 at 183 x 149.233 mm. Panel key `a` remains at
  SVG x=10.31 and `c` is now exactly aligned at x=10.31 using the shared
  `nature_panel_tag_theme()` placement convention in `plots/fig1_theme.R`.
- Increased both panel-c row-center gaps equally from 67.89 to 73.88 SVG pt.
  The three visible row labels remain centered on their respective facets and
  now all share SVG x=18.25, exactly matching panel-a `Tracks`.
- Replaced adjacent signal-bin rectangles with one no-stroke, stepwise polygon
  for each assay/trace (nine polygons total). The polygon repeats every bin's
  left/right boundary and height, so the piecewise-constant signal values and
  resolution are unchanged while SVG anti-aliasing seams are eliminated.
- Canonical output:
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_final`.
  Validation passed for dimensions, embedded Arial/Arial Bold, editable text,
  zero raster images, lowercase bold upright 8-pt keys, <=7-pt ordinary text,
  exact key/label alignment, equal enlarged gaps, nine continuous signal
  polygons, dataset ID `dataset_403c3e65774b1253`, and all SHA-256 hashes.
- Commands actually run: full `run_figure2.sh --run-direct` generation;
  `validate_figure2.py`; bytewise `cmp` of all four source tables against the
  preceding canonical figure; `bash -n`; Python compilation; R parse checks;
  `git diff --check`; checksum verification; and visual inspection of the
  generated preview. The four plotted source tables were byte-identical.
- Smallest next action: use `Fig2.svg` as the editable manuscript artifact and
  `Fig2.pdf` as its submission/inspection companion.

## Figure 2 targeted final polish completed, 2026-08-31

- Regenerated Figure 2 without changing any scientific input, plotted value,
  colour, histogram binning, subset statistic, error bar, locus, track scale,
  panel arrangement, or 183 x 145 mm design. SHA-256 comparison against the
  2026-08-30 canonical figure confirms the four source tables and displayed
  correlation table are byte-identical.
- Panel b now reads `Number of tracks`. Its in-panel key is explicitly drawn
  at fixed data coordinates so the Linear-probe entry remains effectively
  fixed (`SVG y=134.63` before, `134.83` after; a 0.20-pixel rendering
  difference), while Fine-tuned moved downward (`117.35` to `124.59`). The
  entry separation decreased from 17.28 to 10.24 SVG pixels, with line/point
  keys aligned to black labels.
- Panel c has no conventional y-axis title and no vertical y-axis/baseline
  lines. `Zero-shot`, `Fine-tuned`, and `Observed` moved from the right to the
  left, remain centered on their rows, and use the same bottom-to-top
  `rotate(-90)` reading orientation as the removed y title. Horizontal genomic
  coordinate baselines/ticks remain. Every Pearson annotation retained its
  value, x position, and 5-pt typography and received the same modest downward
  inset (`vjust 1.2` to `1.8`).
- Shared main-figure panel-key placement is now defined in
  `plots/fig1_theme.R` by `PANEL_TAG_X=-0.015`, `PANEL_TAG_Y=1`,
  `PANEL_TAG_HJUST=0`, and `PANEL_TAG_VJUST=1`, applied through
  `nature_panel_tag_theme()`. This moves keys slightly farther left of content
  and establishes one reusable Figures 1--3 convention.
- Artifact validation confirms keys are exactly lowercase `a/b/c`, embedded
  Arial, bold, upright, and 8 pt. The largest non-key text is 7 pt; axis titles
  remain 6 pt and ticks, legend entries, median, and R annotations remain 5
  pt. SVG/PDF remain fully vector with no embedded images; PDF uses embedded
  TrueType Arial/Arial Bold and contains no Type 3 fonts.
- Final output is
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831`.
  `Fig2.svg`, `Fig2.pdf`, individual vector panels, preview, source/provenance
  tables, artwork-validation JSON, and `SHA256SUMS` all pass. The 2026-08-30
  version remains preserved.
- Validation actually run: source-table/correlation SHA comparison; full
  PDF/SVG dimension/font/text/vector validator; visual inspection at original
  preview resolution; Figure 2c output validation; focused subset/probe tests
  (`19 passed`, seven expected CPU-only NVML warnings); shell/Python syntax;
  `git diff --check`; and complete final-output SHA verification. No training,
  prediction, or evaluation inference was launched.
- Smallest next action: use the 2026-08-31 SVG/PDF for manuscript review.

## Publication-ready vector Figure 2 regenerated, 2026-08-30

- Branch `publication-audit-hpc`, commit
  `668dd8ab58a08bdd6418ef7dc752f435510c3e73` plus the preserved working-tree
  publication changes documented here. No model training or prediction
  inference was run.
- Established `revalidation/FIGURE_PRODUCTION_STANDARD.md` and made the
  historically named `plots/fig1_theme.R` the shared Nature Portfolio standard
  for main Figures 1--3: Arial; editable text; 5 pt ticks/legends/annotations,
  6 pt axis titles, 7 pt largest ordinary labels, 8 pt bold upright lowercase
  panel tags; 89/183 mm widths; 170 mm maximum height; intentional 0.25--1 pt
  strokes; RGB; axes/ticks; no grids; and SVG/PDF vector export. `showtext` was
  removed from the authoritative path because it outlines glyphs.
- Figure 2 is assembled from plot objects by
  `plots/assemble_fig2_vector.R`; the old `plots/assemble_fig2.R` remains an
  explicitly non-authoritative raster compatibility assembler. The one-command
  fail-closed workflow is
  `revalidation/figure2_publication/run_figure2.sh`.
- Panel a uses the preserved canonical FP16/Adam-2e-4 full-176 checkpoint
  (`52a66b...`), selected at epoch 66 by validation Poisson NLL, on dataset
  `dataset_403c3e65774b1253`. All 176 tracks and 46 held-out windows are
  represented; median Pearson R is `0.748722106` and mean is `0.737282922`.
  The lower-performing BF16/subset-protocol full-176 sanity control remains
  noncanonical and is not spliced into any panel.
- Panel b uses the 21 frozen-preprocessing subset fine-tunes and 21 converged
  frozen-trunk linear probes. Each point is the mean of three replicate-level
  median test Pearson correlations with SE. Converged-probe means for
  2/4/8/16/32/64/128 tracks are `0.443046`, `0.519991`, `0.533877`, `0.519088`,
  `0.511026`, `0.504951`, and `0.509090`; matched fine-tuned means are
  `0.669086`, `0.725756`, `0.729036`, `0.731261`, `0.697971`, `0.691994`, and
  `0.697281`. The linear-probe contract records a frozen Enformer trunk and
  only a trained linear/Softplus head.
- Panel c retains the established zero-shot/fine-tuned/observed comparison for
  ATAC, CAGE, and ChIP at held-out Chr4:14.310--14.325 Mb. Correlations are
  calculated directly from the same displayed 128-bp-bin dataframe:
  zero-shot `0.127924/0.098075/0.178227` and fine-tuned
  `0.960311/0.739291/0.831216` for ATAC/CAGE/ChIP, respectively. The current
  transformed targets, current full-model predictions, and original zero-shot
  BigWigs are all hash-recorded.
- Canonical outputs are preserved at
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260830`.
  `Fig2.svg` is the preferred editable artifact; `Fig2.pdf`, vector panel
  SVG/PDF files, a preview PNG, source tables, a three-panel provenance table,
  source manifest, artwork-validation JSON, and `SHA256SUMS` accompany it.
- Final dimensions are 183.000 x 145.001 mm in SVG. Cairo 1.16 represents the
  PDF MediaBox at integer points, giving 182.739 x 144.992 mm (the nearest
  lower integer-point width and within 0.3 mm of 183 mm). PDF fonts are
  embedded/subset TrueType `ArialMT` and `Arial-BoldMT`; there are no Type 3
  fonts. `pdftotext` recovered panel tags, axes, ticks, legends, and
  annotations. `pdfimages -list` found zero images. SVG contains 49 editable
  text elements, Arial family declarations, vector geometry, and zero image
  elements. PDF uses DeviceRGB.
- Validation actually run: full source-contract validation (176 tracks, 42
  subset cells, 1,071 panel-c rows); exact dataset/checkpoint/input hashes;
  Figure 2c canonical-output validator (`PASS`); focused converged-probe and
  subset-finalizer tests (`19 passed`, seven expected CPU-only NVML warnings);
  shell/Python syntax; `git diff --check`; PDF/SVG structure/font/text/image/
  dimension validation; complete output SHA-256 verification; and two visual
  inspections of the final-size preview. No unresolved scientific or artwork
  blocker remains for Figure 2.
- Three collision-protected diagnostic attempts were preserved rather than
  deleted: a source-only `svglite` library-order failure, a rendered draft
  rejected because the validator initially ignored Cairo MediaBox rounding,
  and a validated draft rejected on visual review for omitting the established
  zero-shot panel-c row. None is canonical.
- Smallest next action: manuscript review of `Fig2.svg`/`Fig2.pdf`; apply the
  now-centralized theme to Figures 1 and 3 when those figures are finalized.

## Figure 2B regenerated with converged linear probes, 2026-08-30

- Branch `publication-audit-hpc`, commit
  `668dd8ab7b1c9754f835c4580d3414c011b96c6c` (working tree also contains
  preserved publication-readiness work described below).
- Regenerated Figure 2B from the unchanged, previously matched fine-tuned
  subset results and all 21 completed converged linear probes. The new probe
  means of replicate-level median test Pearson R (plus/minus SE) are: 2 tracks
  0.443046 (0.038395), 4 tracks 0.519991 (0.011496), 8 tracks 0.533877
  (0.018216), 16 tracks 0.519088 (0.005259), 32 tracks 0.511026 (0.003077),
  64 tracks 0.504951 (0.002084), and 128 tracks 0.509090 (0.000077).
- The finalizer strictly verified the prior matched-figure checksum manifest,
  all training completion/protocol/best-head/trajectory records, all evaluation
  completion hashes, 46 held-out windows, RC-TTA, BF16 evaluation autocast,
  FP32 metrics, accession ordering, and the independently reconstructed root
  aggregate. The per-track TSV serialization check uses an explicit absolute
  tolerance of `5e-8` because those files round float32 values to eight decimal
  places; the unrounded evaluation-summary value remains the aggregate input.
- Publication-safe outputs, including cell-level and aggregate source tables,
  a completion manifest, PNG/PDF/plotting TSV, and a passing `SHA256SUMS`, are
  preserved at
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_frozen_preprocessing/figure2b_converged_probes_20260830`.
  The archived 5k-probe figure and all model/evaluation outputs were read-only.
- Validation actually run: converged-grid `--preflight-only` in the pinned
  Enformer Singularity image (all 21 runs COMPLETE); finalizer integration
  validation (`PASS`, 42 cells and 14 aggregates); plotting in the pinned
  plots Singularity image (14/14 aggregate rows retained); artifact SHA-256
  verification; Python compilation; `git diff --check`; and visual inspection
  of the rendered PNG. No training or evaluation inference was launched.
- Scientific interpretation: adequately optimized frozen mammalian features
  provide a stronger baseline than the archived 5k probes, but full
  fine-tuning remains higher at every evaluated track count.
- Smallest next action: use the new PNG/PDF for manuscript review; no further
  computation is required for this Figure 2B update.

## Converged linear-probe grid interruption recovery repaired, 2026-08-30

- The workflow maps `tair10_targets_2_rep3` to
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/linear_probe_converged_final/runs/tair10_targets_2_rep3/seed42`.
  The attempted manual removal omitted both `runs/` and `seed42/`, so it did
  not touch the state subsequently loaded by `train_one`.
- Read-only inspection found legacy resume checkpoints every 5k through 60k,
  no sidecars, completion manifest, trajectory, temporary file, or duplicate
  run. The 60k checkpoint was written at 12:26:58 and records best validation
  NLL 9.3842457724 at step 59k with best-head SHA `d73b5e...`; the external
  `best_head.pt` was rewritten 27.36 seconds later at 12:27:25 with SHA
  `b027f0...` and validation NLL 9.3749528381. This is consistent with an
  improvement near 62.5k followed by termination before the 65k periodic
  resume. The old assertion incorrectly treated this ordinary write window as
  corruption.
- The current partial attempt is safely resumable from step 55k. The scanner
  rejects 60k because its earlier best-head content is unavailable, then finds
  the 55k checkpoint where `best_step == checkpoint step`; its current head is
  therefore exactly its recorded validation-best head. Deterministic replay
  from 55k preserves model selection and reproduces later improvements. The
  uncommitted newer external best is preserved before replay by the run action.
- New resume schema 2 is self-contained: current head, AdamW state, Python/
  NumPy/Torch CPU/CUDA and RC-generator RNG states, epoch/cursor, EMA,
  trajectory, best NLL/step, and the complete best-head state. Checkpoint and
  hash sidecar are fsynced and atomically replaced; an incomplete checkpoint or
  sidecar is ignored in favor of the preceding committed state. `best_head.pt`,
  trajectory, completion manifests, quarantine records, and root recovery
  contract also use fsynced atomic replacement.
- Startup now classifies each run as COMPLETE, RESUMABLE, UNSAFE, or ABSENT.
  Strictly complete runs are hash/trajectory/validation-selection verified and
  never modified. Safe partials resume automatically. Unsafe partials are
  atomically moved under `failed_attempts/<subset>/`, with a reason manifest,
  and restarted from the canonical seed-42 initialization. Shared-cache and
  evaluation partials have analogous verify/quarantine/restart handling; a
  completed final aggregate is verified and never overwritten.
- Final preflight classified the shared cache and the five completed runs as
  COMPLETE, `tair10_targets_2_rep3` as RESUMABLE at 55k, and the remaining 15
  runs as ABSENT. Recorded completion-manifest and best-head hashes for the
  five completed runs were rechecked against their pre-repair values and are
  unchanged. Archived 5k probes and the optimization study were read-only.
- Validation actually run: shell syntax, Python compilation, `git diff
  --check`, frozen scientific-protocol/dataset/cache verification, strict
  current-output preflight in the pinned Singularity image, a read-only current
  best-head validation NLL calculation, and focused recovery/study tests
  (`29 passed in 4.24s`; seven expected NVML warnings in CPU-only tests). Tests
  cover completed skip, valid resume, both best-head kill windows, partial temp
  writes, corrupt checkpoint/sidecar, embedded-best recovery, invalid
  completion, atomic quarantine, identical restart initialization, legacy
  fallback, and bit-equivalent deterministic stop/resume. No grid training or
  held-out evaluation was launched by Codex.
- Smallest next action: rerun the unchanged canonical `--run-direct` command.
  It will skip the five completed runs, preserve the uncommitted `2_rep3` best,
  replay `2_rep3` from 55k, and continue automatically. A hard kill loses at
  most the work since the previous 5k committed resume checkpoint.

## Linear-probe practical saturation decision and final grid prepared, 2026-08-30

- Validation-only milestone inference used the exact saved 1e-3 heads at 40k,
  60k, 80k, 90k, 100k, 110k, and 120k and the immutable cached validation
  features/targets. It matched the original CUDA/TF32 head-validation path and
  never resolved or opened test data. Median validation Pearson was 0.506196,
  0.515249, 0.520416, 0.521969, 0.522266, 0.523764, and 0.524640,
  respectively, while validation NLL continued from 14.214977 to 13.677717.
- The conservative formal NLL plateau criterion remains failed: final-5k best
  improvement and range were both 0.2356%, above the respective `<0.1%` and
  `<0.2%` limits. Practical Pearson saturation is supported separately: the
  median-Pearson gain was 0.001497 from 100k to 110k, 0.000876 from 110k to
  120k, and 0.002374 across the entire final 20k. Thus the trajectory was not
  formally NLL-converged but was practically saturated for the plotted
  correlation baseline.
- The validation-only, hash-manifested analysis is preserved at
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/linear_probe_optimization_study/tair10_targets_8_rep1/seed42/validation_pearson_saturation_120k`.
  Two empty failed analysis directories were preserved under
  `failed_validation_analysis_attempts/`: the first exposed a global-versus-
  batchwise NLL reduction mismatch, and the second established that CPU head
  inference did not reproduce the study's CUDA/TF32 validation NLL. Neither
  wrote a metric table or changed a checkpoint/cache.
- The global protocol is now frozen by validation evidence at LR 1e-3, maximum
  120,000 steps, validation every 500, minimum finite validation-NLL checkpoint,
  FP32 AdamW, weight decay 1e-4, batch 2, clip 1.0, no scheduler, and the same
  deterministic shuffle/RC protocol. No 160k extension is scientifically
  justified for this baseline at present.
- Added `revalidation/linear_probe_converged_final/`, an isolated, restartable
  21-run workflow covering seven total-track counts x three replicates. It
  reuses and hash-verifies the immutable 10.4-GB train/validation sequence-
  feature cache, extracts full-width targets once, and caches held-out forward/
  RC representations once only after protocol freeze. All heads train before
  one held-out RC-TTA/BF16 evaluation pass; old 5k outputs are never modified.
  The intended output root
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/linear_probe_converged_final`
  remains absent after preflight.
- Validation actually run: completed 40k/80k/120k SHA manifests; exact
  milestone checkpoint hashes; CUDA validation inference and batchwise NLL
  reproduction; validation metric output SHA manifest; shell/Python syntax;
  `git diff --check`; focused study/continuation/final-grid tests (`16 passed
  in 4.01s`); and final pinned-Singularity preflight with all 21 subset
  identities and complete source-cache hashes. No final-grid training or test
  evaluation was launched by Codex.
- Expected sequential compute is approximately 13--15 GPU-hours plus a small
  one-time test-feature-cache cost, based on 2,247.7 seconds for the observed
  representative 120k trajectory. Independent heads can be distributed across
  separate GPUs after shared-cache completion, but this is optional; the
  provided reproducible launcher is sequential and restartable.

## Winning linear-probe exact 80k -> 120k continuation prepared, 2026-08-30

- Branch/HEAD: `publication-audit-hpc` at
  `668dd8ab58a08bdd6418ef7dc752f435510c3e73`. Added a validation-only
  continuation for the winning LR `1e-3` trajectory; it begins at optimizer
  step 80,000 and stops at 120,000 with validation every 500 and exact resume
  checkpoints every 5,000 steps. The 3e-4 trajectory is not loaded or run.
- The immutable source is
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/linear_probe_optimization_study/tair10_targets_8_rep1/seed42/extension_80k/trials/lr_1em03/resume_step_080000.pt`,
  SHA-256 `ef34ee2412b093c75685059fcbc2d42384bc586b19ef55f11ed086e45c9a5f06`.
  Strict preflight verifies the complete 80k `OUTPUT_SHA256SUMS`, source
  contract/completion/sidecar/trajectory/best head, all six cache files, and
  checkpoint contents before training. The saved state is step 80,000, epoch
  337, cursor 262; the exact next minibatch is cache rows `[427,392]` with RC
  mask `[false,true]`.
- The continuation restores the linear head, AdamW state, optimizer step,
  deterministic shuffle epoch/cursor, Python/NumPy/Torch CPU and CUDA RNGs,
  independent RC-generator RNG, training-loss EMA, best validation state, and
  complete validation trajectory. It preserves FP32, LR 1e-3, weight decay
  1e-4, batch 2, clip 1.0, no scheduler, deterministic RC with target-bin
  reversal, unaugmented validation, and `CUBLAS_WORKSPACE_CONFIG=:4096:8`.
- Output is collision-protected and isolated at
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/linear_probe_optimization_study/tair10_targets_8_rep1/seed42/continuation_120k`.
  Preflight confirmed it remains absent. Original 40k and 80k outputs were
  read-only and their SHA manifest passed; no scientific output was changed.
- The analyzer retains the predeclared final-5k plateau criterion: both best
  improvement `<0.1%` and validation range `<0.2%`. If it fails, it recommends
  exact resume to 160k and does not set up the final grid. Test TFRecords and
  test evaluation are structurally excluded.
- Commands actually run: shell syntax and Python compilation; `git diff
  --check`; static test-path exclusion; complete 80k SHA-manifest verification;
  strict Singularity preflight against the real checkpoint/cache; and focused
  continuation plus 80k-extension tests (`8 passed in 8.67s`). The preflight
  command created no output, and no GPU training was launched by Codex.
- Smallest next action requiring the user/GPU: run the documented single
  Singularity command for `run_continuation_120k.sh --run-direct`. Expected
  incremental training time is about 12--15 minutes on the same GPU, based on
  the completed 80k trajectory's 1,461-second wall time.

## Linear-probe 80k extension cuBLAS repair, 2026-08-30

- The first user-launched extension attempt failed before optimizer step 1 at
  `loss.backward()`: deterministic algorithms were enabled, but the extension
  wrapper had not set the cuBLAS workspace environment required before CUDA
  initialization. This was a wrapper omission, not a target/cache/model
  numerical failure.
- Provenance establishes that the immutable 40k protocol did use deterministic
  cuBLAS: its wrapper explicitly exports `CUBLAS_WORKSPACE_CONFIG=:4096:8`
  before Python, while `study.py` calls
  `torch.use_deterministic_algorithms(True)` during cache generation. Cache
  generation and all trials ran in the same Python process, so that process-wide
  deterministic setting remained active for the original 40k trajectories.
  The extension's explicit deterministic call therefore matches rather than
  strengthens the original behavior.
- Repaired `run_extension_80k.sh` to export the same
  `CUBLAS_WORKSPACE_CONFIG=:4096:8` and `PYTHONHASHSEED=42` before either Python
  process. The copy-paste command also supplies the cuBLAS value through
  Singularity `env`, and the Python preflight fails unless the exact value is
  already present. The extension contract now records both deterministic
  algorithms and the cuBLAS value.
- Read-only memmap slices were never mutated and did not cause the crash. To
  remove PyTorch's undefined-behavior warning, every cache-to-Torch conversion
  now copies only the current minibatch using `np.array(..., copy=True)`.
  Direct validation confirmed identical values and writable output without
  copying the complete cache.
- The failed output contained only an extension contract, provenance, and the
  initialization-equivalent `lr_3em04/best_head.pt`; no backward pass,
  optimizer step, trajectory, resume state, trial manifest, or completion
  record existed. It was preserved intact—not deleted—at
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/linear_probe_optimization_study/tair10_targets_8_rep1/seed42/failed_extension_attempts/extension_80k_20260830_cublas_before_step1`.
  The clean `extension_80k` destination is absent after repaired preflight.
- The strict 40k reproduction tolerance remains `rtol=1e-7`, `atol=1e-9`.
  Original determinism provenance supports retaining it; it was not loosened
  in response to the failure.
- Validation actually run: shell syntax, Python compilation, static test-path
  exclusion, `git diff --check`, complete original `OUTPUT_SHA256SUMS`
  verification, repaired wrapper preflight with strict cache/trial hashes, and
  confirmation that preflight created no output. In the pinned Singularity
  image on the H200, a deterministic CUDA GEMM backward pass succeeded with
  `:4096:8`; minibatch-copy/no-warning validation passed; and the synthetic
  uninterrupted-versus-resumed training remained bit-exact. No 80k training
  trajectory was launched by Codex.

## Linear-probe 80k convergence extension prepared, 2026-08-30

- Added a new validation-only extension workflow under
  `revalidation/linear_probe_optimization_study/` without changing the
  completed 40k implementation or any external study artifact. The extension
  is restricted to `tair10_targets_8_rep1`, seed 42, and LRs `3e-4` and
  `1e-3`; both restart from the original initialization and run to 80,000
  optimizer steps with validation every 500. All other scientific settings
  remain identical to the 40k study, and test TFRecords are structurally
  excluded.
- The extension output is isolated at
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/linear_probe_optimization_study/tair10_targets_8_rep1/seed42/extension_80k`.
  Preflight verified this path remains absent. The original study code,
  wrapper, cache manifest, all six cache files, common initialization, and both
  relevant 40k trials are hash-pinned and read-only inputs.
- Exact resume checkpoints are written every 5,000 steps and at step 80,000.
  They contain current head and AdamW states; optimizer step; deterministic
  shuffle epoch/cursor; Python, NumPy, Torch CPU/CUDA, and separate RC-generator
  RNG states; EMA/loss/gradient diagnostics; complete validation history;
  elapsed time; best validation value/step/head hash; and the extension-contract
  hash. Partial trials resume only from the latest valid checkpoint and fail
  closed on mismatched state.
- Interpretation is gated on reproduction of the original 3e-4 and 1e-3
  trajectories at steps 500, 1,000, 5,000, 10,000, 20,000, 30,000, and 40,000
  using fixed `rtol=1e-7`, `atol=1e-9`. Any mismatch produces a failed
  reproduction report and suppresses protocol selection. The unchanged plateau
  rule is final-5k best improvement `<0.1%` and final-5k range `<0.2%`.
- Validation actually run: shell syntax, Python compilation, static test-path
  exclusion, `git diff --check`, strict cache/original-output preflight, and
  the exact wrapper preflight inside the pinned Singularity image. A miniature
  uninterrupted-versus-stop/resume AdamW/RNG test produced bit-exact final
  parameters, and a synthetic analyzer test passed reproduction gating,
  convergence-table generation, and recommendation logic. The container lacks
  pytest, so the focused pytest invocation could not run; the two relevant
  tests were executed directly instead. No GPU experiment was launched and no
  external output was created.
- Smallest next action requiring the user/GPU: run the documented single
  Singularity command for `run_extension_80k.sh --run-direct`. It re-verifies
  the immutable ~10.4-GB cache, trains both trajectories, checks 40k
  reproduction, and emits the 80k convergence report without test evaluation.

## Linear-probe optimization study completion audit, 2026-08-30

- Read-only audit of the completed study under
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/linear_probe_optimization_study/tair10_targets_8_rep1/seed42`
  verified all entries in `OUTPUT_SHA256SUMS`, including the approximately
  10.4-GB forward/RC train feature cache, validation cache, common initial
  head, all three trajectories, validation-selected heads, manifests, summary,
  and plot. Dataset, base-model, subset-manifest, shape, and accession/assay
  identities match the frozen study contract (`dataset_403c3e65774b1253`, 8
  ATAC + 8 ChIP). All three trials used initialization SHA-256
  `89819f4fd75441b5bcd9ef6ff2390c60d5a776ab406aebe2b27310cbb185c219`,
  completed 40,000 steps, contain finite recorded losses, and declare no test
  use. Static tracing confirms that only train and validation TFRecords are
  resolved by the study.
- The initial validation NLL was `101.7536292169` for every LR. At 5,000 ->
  40,000 steps, validation NLL changed from `18.6810481617` ->
  `15.8213929905` for `1e-4`, `17.0518177570` -> `14.9887677323` for
  `3e-4`, and `15.7526115933` -> `14.2149769240` for `1e-3`. Thus improvement
  beyond 5,000 was respectively 15.31%, 12.10%, and 9.76%, confirming that the
  old 5,000-step budget was insufficient on the new targets.
- No LR converged by the predeclared criterion. Every best checkpoint occurred
  at the 40,000-step boundary; final-5,000-step improvements were 0.815%,
  0.613%, and 0.519% for `1e-4`, `3e-4`, and `1e-3`, respectively. The final
  ten validation intervals were nearly monotone (zero, one, and one upward
  fluctuation, respectively), so this is continuing improvement rather than
  instability or divergence. The generated recommendation correctly records
  `insufficient_evidence_of_convergence` and no selected protocol.
- Because a comfortably converged maximum step count has not been established,
  no global protocol was frozen and no 21-probe final workflow or external
  final-output root was created. The smallest next diagnostic is not an
  extreme subset: extend the same representative study for `3e-4` and `1e-3`
  from the identical initialization to a longer predeclared ceiling, retaining
  validation-only selection. `1e-4` is already dominated throughout the
  observed trajectory. Only after the extended traces plateau should the
  shared train/validation/test feature-cache final workflow be prepared.
- Commands actually run: full `sha256sum -c OUTPUT_SHA256SUMS`; Python parsing
  of trajectory/contract/cache/trial JSON and TSV; static test-path search;
  shell syntax and Python compilation; filesystem timestamp inspection; and
  `git diff --check`. A host-environment focused pytest/preflight attempt could
  not collect because that Python lacks NumPy and PyTorch. A CPU checkpoint
  tensor scan through Singularity was also unavailable on this non-Singularity
  execution host because its unprivileged SIF extraction requires a setuid or
  FUSE installation. These environment failures did not alter artifacts; the
  checkpoint files nevertheless passed both per-trial and top-level SHA-256
  contracts.

## Linear-probe optimization study prepared, 2026-08-29

- Work prepared on branch `publication-audit-hpc` at commit
  `668dd8ab58a08bdd6418ef7dc752f435510c3e73`. No feature extraction, probe
  optimization, test evaluation, or scientific output generation was launched.
- Added an isolated, collision-protected study for the fixed representative
  subset `tair10_targets_8_rep1` (16 total tracks: 8 ATAC and 8 ChIP), seed 42,
  and frozen dataset `dataset_403c3e65774b1253`. Its only permitted external
  output root is `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/linear_probe_optimization_study`;
  that root was confirmed absent after preflight.
- The GPU cache captures the exact float32 tensor entering the canonical
  `HeadAdapterWrapper.to_tracks[0]` layer via a forward pre-hook. It caches train
  forward and RC representations and validation forward representations, never
  resolves or opens test TFRecords, preserves target order, and verifies all
  completed cache files by SHA-256 before reuse.
- One seed-42 canonical linear-head initialization is saved and loaded strictly
  by all three trials. Each uses AdamW, weight decay 1e-4, batch 2, no
  accumulation, FP32 full Poisson NLL, clip norm 1.0, no scheduler, deterministic
  buffer-128 shuffle, canonical per-example seeded RC selection, 40,000 maximum
  steps, and validation every 500 steps. Only LR varies: 1e-4, 3e-4, or 1e-3.
- The analyzer reports validation NLL at the requested milestones, improvements,
  plateau/instability classifications, a numerical table, SVG trace, and one
  global recommendation while preferring historical LR 3e-4 when it is within
  1% of the best stable plateaued LR. If no trial plateaus, it explicitly reports
  insufficient evidence rather than recommending a protocol.
- Validation actually run: shell syntax; Python compilation; direct wrapper
  preflight against dataset/checkpoint/subset identities (`STATUS: PASS`);
  focused study and canonical selection tests (`10 passed, 2 warnings`); final
  focused tests including synthetic convergence analysis (`5 passed`); and
  `git diff --check`. The preflight created no external study output.
- Smallest next action: run the single documented direct Singularity command in
  the study handoff. It creates/verifies the feature cache, runs all three LR
  trajectories, and generates the convergence summary without test evaluation.

## Matched fine-tune and linear-probe Figure 2B completed, 2026-08-30

- Validated the complete 42-cell frozen-preprocessing matrix: seven total
  track counts, three fixed target-subset replicates, and both fine-tuned and
  linear-probe models. All cells use the same soft-clipped/sum-x1 parent
  TFRecords, selected-track manifests, and corrected 46-window test split.
- Each of the 21 probes has a finite validation-selected checkpoint from the
  declared 5,000-step maximum, LR 3e-4, weight decay 1e-4, validation interval
  200, shuffle buffer 128, RC training augmentation, and seed 42 protocol.
  Test metrics were not used for checkpoint selection. All 21 evaluations
  passed strict loading, selected-target identity, single-Softplus activation,
  BF16 evaluation/FP32 metric, RC-TTA, and complete finite Pearson contracts.
- Extended the frozen-subset finalizer to validate both model types and fail
  unless each size/model group contains exactly replicates 1, 2, and 3. The
  plotted statistic remains the mean of replicate-level median Pearson R +/-
  subset-level SE; tracks and bins are not treated as independent replicates.
- Regenerated Figure 2B with the pinned plotting container. Fine-tuned means
  for 2/4/8/16/32/64/128 tracks are 0.66909, 0.72576, 0.72904, 0.73126,
  0.69797, 0.69199, and 0.69728. Matched linear-probe means are 0.32914,
  0.35623, 0.37432, 0.36579, 0.35310, 0.33898, and 0.33404.
- Preserved the 42-cell completion manifest, cell and aggregate tables, plotted
  TSV, PDF, PNG, and checksums under
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_frozen_preprocessing/figure2b_matched_20260830/`.
  Visual inspection of the PNG passed.
- Commands actually run: Python compilation; focused finalizer/grid/workflow
  tests (`28 passed`); checksum-heavy 42-cell aggregation
  (`all_tasks_complete: true`, 14 aggregate rows); pinned plotting-container
  execution (14 rows retained); artifact hashing; visual inspection; and
  `git diff --check`. No training, evaluation, or cluster work was launched.

## Frozen-preprocessing Figure 2B regenerated, 2026-08-29

- Validated exactly 21 completed BF16 fine-tuned subset cells: seven total
  track counts (2, 4, 8, 16, 32, 64, and 128) with fixed replicates 1--3.
  Every accepted evaluation used the frozen soft-clipped/sum-x1 dataset, the
  corrected 46-window test set, strict checkpoint loading, BF16 evaluation
  autocast with FP32 metrics, RC-TTA, exactly one internal Softplus, all
  expected finite Pearson tracks, and no undefined Pearson tracks.
- The preserved failed `tair10_targets_1_rep1/evaluation` was excluded and its
  single successful repaired `evaluation_pathfix` was selected explicitly.
  Every other cell had exactly one successful `evaluation` provenance. No
  incomplete or duplicate successful cell was silently aggregated.
- Added `revalidation/finalize_frozen_subset_finetunes.py`, which validates
  checkpoint, run configuration, selected-track, evaluation, activation, and
  precision identities before producing the approved Figure 2B statistic:
  mean of the three replicate-level median Pearson values +/- subset-level SE.
- Regenerated the fine-tuned-only Figure 2B panel with the pinned
  `phytoformer-plots.sif`. The seven plotted means for 2/4/8/16/32/64/128
  tracks are 0.66909, 0.72576, 0.72904, 0.73126, 0.69797, 0.69199, and
  0.69728. This panel deliberately does not mix in the older linear-probe
  series, which was not rerun on this frozen preprocessing workflow.
- Preserved PDF, PNG, plotted TSV, cell table, aggregate table, 21-cell
  completion manifest, and `SHA256SUMS` under
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_frozen_preprocessing/figure2b_20260829/`.
  Visual inspection of the PNG passed.
- Added a fail-closed full-176 evaluation wrapper matching the subset held-out
  method (46 examples, batch 2, RC-TTA, BF16 evaluation autocast, FP32 metrics)
  for use after the previously prepared BF16/Adam-1e-4 full-176 training run.
- Commands actually run: Python compilation; shell parsing; focused finalizer,
  launcher, and accumulation tests (`24 passed`, followed by `13 passed`);
  21-checkpoint/evaluation aggregation (`all_tasks_complete: true`); pinned
  plotting-container execution (7 rows retained); artifact hashes; visual PNG
  inspection; and `git diff --check`. No training, evaluation, or cluster job
  was launched in this task.

### Matched linear-probe follow-up prepared

- Confirmed that the older Figure 2B linear probes must not be mixed into the
  new panel: they optimized targets from the earlier preprocessing, whereas
  the new fine-tuned cells use soft-clipped, sum-scale-1 targets.
- Added a collision-protected matched probe worker using the frozen dataset and
  recovered subset identities. It retains the established scientific method:
  frozen Enformer trunk, deterministic seed 42, 5,000-step maximum, validation
  selection every 200 steps, AdamW at 3e-4 with weight decay 1e-4, shuffle
  buffer 128, training RC augmentation, and no test-based selection. Each
  selected checkpoint is evaluated on the corrected 46-window test split with
  batch 2, RC-TTA, BF16 evaluation autocast, and FP32 metrics.
- Added a direct resumable Singularity loop. It verifies and skips cells with a
  successful 46-example linear-probe evaluation; any incomplete cell directory
  is moved to a timestamped `interrupted_attempts` archive before that cell is
  restarted. Completed cells are never overwritten.
- A direct H200 run was started at user direction without `sbatch` or `srun`.
  Runtime was healthy, but the observed rate implied roughly 4.5 hours for all
  21 cells, exceeding the remaining two-hour allocation. The run was stopped
  during the first cell after validation step 800. Its partial directory is
  preserved and will be archived automatically by the resumable loop.
- Validation actually run: existing probe-selection tests plus new workflow
  tests (`8 passed`), direct worker preflight for the two-track replicate-1
  cell (`STATUS: PASS`), H200/Singularity CUDA check, direct plan over all 21
  cells, shell parsing, and `git diff --check`. A site-Python test attempt could
  not collect because that interpreter lacks PyTorch; rerunning with the
  verified Enformer Python passed.

## Full-176 protocol comparison prepared, 2026-08-29

- Work completed on branch `publication-audit-hpc` at commit
  `668dd8ab58a08bdd6418ef7dc752f435510c3e73`; the existing dirty worktree and
  all scientific artifacts were preserved. No training or cluster job was
  launched.
- The completed soft-clipped, sum-scale-1 full-176 checkpoint is now labelled
  explicitly as the current canonical **FP16-autocast, Adam-2e-4** model. It
  used historical trainer commit `d79f9033...`, batch 2, accumulation 8,
  warmup 625, clip norm 0.2, seed 42, a 100-epoch maximum, and patience 8. Its
  validation-selected epoch is 66 and termination epoch is 74.
- Added a fail-closed preservation manifest and verifier under
  `revalidation/full_176_protocol_comparison/`. Recomputed hashes passed for
  the canonical checkpoint (`52a66b1b...`), original training log
  (`61e72f9f...`), historical trainer (`b5e72624...`), target manifest,
  windows, and statistics. The existing checkpoint was not copied, renamed,
  overwritten, or otherwise modified.
- Added a collision-protected direct launcher for a candidate full-176 run
  matched to the subset scientific protocol: the identical frozen
  soft-clipped/sum-x1 TFRecords, current verified trainer lineage, BF16,
  Adam-1e-4, batch 2, accumulation 8, warmup 625, clip norm 0.2, seed 42,
  100 maximum epochs, patience 8/min-delta 0.001, reverse complement, 3-bp
  jitter, and recover-last-good nonfinite policy.
- The only intentional observability change relative to the already running
  subsets is reduced diagnostic frequency: boundary rather than
  every-microbatch gradient diagnostics, plus ordinary progress output every
  20 successful batches. Epoch summaries and numerical failure diagnostics
  remain. This is intended to remove diagnostic overhead without changing the
  model, loss, data order, optimizer, scheduler, augmentation, or checkpoint
  selection.
- Validation actually run: shell parsing; Python compilation; focused protocol
  and accumulation tests (`10 passed`); checksum verification of the preserved
  canonical artifacts (`STATUS: PASS`); and the real matched-full launcher
  preflight using the Enformer Conda Python (`STATUS: PASS`). The preflight
  created no output and launched no GPU work.
- Smallest next action requiring the user/HPC: run
  `revalidation/full_176_protocol_comparison/run_full176_matched_subset.sh
  --run` inside an existing one-GPU allocation or container, then evaluate the
  validation-selected candidate checkpoint on the same held-out test records.
  Do not change the canonical designation until the two completed models and
  their scientific comparability have been reviewed.

## Reproduction-command documentation policy, 2026-08-28

- Added `revalidation/PUBLICATION_COMMAND_LEDGER.md` as the durable record for
  exact executed paper commands and their runtime/input/output provenance.
- Final README reproduction examples must use the external Singularity form
  actually used for the paper, with `--nv` for GPU workflows. Conda commands
  remain explicitly labelled development or parity controls.
- Core scripts remain scheduler-, container-, and environment-agnostic; the
  Singularity wrapper belongs in documentation and the command ledger rather
  than inside scientific workflow code.
- Future commands are to be recorded at execution time with container hash,
  Git identity/dirty status, inputs, output path, exit status, and log/provenance
  location. Modification times are never accepted as workflow identity.

## Conda versus Singularity subset-runtime parity, 2026-08-28

- Repository state inspected on branch `publication-audit-hpc` at commit
  `668dd8ab58a08bdd6418ef7dc752f435510c3e73`; unrelated dirty worktree content
  was preserved.
- Added isolated, fail-closed parity wrappers under
  `revalidation/subset_finetune_frozen_preprocessing/parity_test/`; no canonical
  training/evaluation entry point or scientific configuration was changed.
- Rebuilt SIF SHA-256: `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`.
  Its protobuf 4.21.12 and TFRecord 1.14.6 imports now pass. On the H200, CUDA is
  unavailable without `--nv` and available with `--nv`; parity wrappers require
  `--nv` explicitly.
- Evaluated the same validation-selected rep1 checkpoint under the pinned Conda
  runtime and rebuilt SIF. Predictions (`46 x 896 x 2`), targets, per-track and
  aggregate Pearson/Spearman, and Poisson NLL were bitwise identical. Mean
  Pearson was 0.6289387643, mean Spearman 0.6459129426, and Poisson NLL
  7.1353013484 in both environments.
- Observed wall time including preflight/startup was 31.926 seconds for Conda
  and 31.119 seconds for Singularity (ratio 0.975). This single paired result
  shows no material container slowdown but is not a replicated benchmark.
- Optional full Singularity rep1 training remains unrun. Its isolated wrapper
  preserves the exact content-derived configuration and includes trajectory,
  checkpoint-selection, evaluation-metric, and prediction comparison tools.
- Commands actually run: environment reports with and without `--nv`; Conda and
  Singularity same-checkpoint evaluations; strict array/metric comparison;
  script syntax and Python compilation; comparator self-tests; `git diff
  --check`; and the optional Singularity training command in preflight-only mode.
  All completed outputs are under
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/conda_vs_singularity_parity/`.
- The reported failed rep3 run directory is absent at inspection time; no
  cleanup was performed. The deterministic rep3 path is presently available.

## Subset evaluator path-resolution repair, 2026-08-28

- Diagnosed a subset evaluation failure without changing its trained checkpoint,
  frozen dataset, or selected tracks. `run_manifest.json` correctly stored an
  absolute subset-manifest path, but `evaluate_subset.sh` prepended the repository
  root unconditionally, yielding `<repo>/mnt/...`.
- The wrapper now preserves absolute paths and resolves repository-relative paths
  explicitly. The strict evaluator also supports the one unambiguous legacy
  duplicated-prefix representation while refusing to overwrite evaluation output.
- Repinned the reviewed evaluator SHA-256 to
  `dd619886102da6cd76b4103d70263e13cb50b8a40974c5ab4d25376437423d17`.
- Validation actually run: Python compilation; shell parsing; 16 focused evaluator
  tests, including absolute, repository-relative, exact subset-name, and legacy
  duplicated-prefix cases; corrected subset preflight; and the actual 46-example
  H200 evaluation using the existing checkpoint with RC-TTA/BF16 evaluation.
- The original incomplete `evaluation/` directory was preserved. The successful
  rerun is `run_f6c8c815e811ecdc/evaluation_pathfix`: 2/2 finite tracks, mean and
  median Pearson 0.6289387643, mean and median Spearman 0.6459129426, and mean
  full Poisson NLL 7.1353013484. Post-run SHA-256 checks confirm the checkpoint,
  frozen targets, no-overlap windows, and selected-target manifest are unchanged.
  No training was launched.

## Portable subset command-line interface and evaluator lineage, 2026-08-28

- Confirmed by Git history and SHA-256 that the strict evaluator baseline before
  the path-resolution repair above was `revalidation/evaluate_publication_checkpoint.py`
  at SHA-256
  `91e95b7a44060d89a2a149fa41f2d5fe0465ef85f1a790dbf6c56a0886fb5cb5`,
  introduced in its strict form at commit `526b4efc...`. It is the same
  evaluator used for the completed full-176 and matched historical audit runs;
  the narrowly repaired and repinned version is documented above. Older
  development evaluators and legacy wrappers are non-authoritative.
- Converted the frozen subset workflow to ordinary command-line execution.
  Maintained training/evaluation scripts contain no resource-allocation,
  scheduler-submission, or container-runtime calls. Environment/container and
  compute allocation are caller responsibilities. Python and external roots
  can be selected with documented environment variables.
- Replaced the scheduler worker with `train_subset.sh`; the launcher now offers
  only preflight or direct `--run` execution. The subset maximum is 100 epochs,
  with validation early stopping unchanged.
- The first completed 100-epoch-configuration subset is
  `tair10_targets_1_rep1/run_f6c8c815e811ecdc`; the earlier
  `run_98124224ff7e38c5` is an abandoned 60-epoch attempt and must not be
  evaluated as the corrected subset result.
- Validation actually run: Python compilation; shell parsing; forbidden-call
  scan over every maintained executable (none found); pinned evaluator hash;
  corrected 100-epoch subset preflight; evaluator tests (19/19 passed); and
  `git diff --check`. No training or evaluation was launched in this change.
- Runtime follow-up: the existing `enformer-pytorch.sif` contains
  `tfrecord 1.14.6` but incompatible `protobuf 3.19.6` and fails before
  training because `google.protobuf.internal.builder` is absent. The verified
  `enformer` Conda environment has `tfrecord 1.14.6` plus `protobuf 4.21.12`
  and passes imports. A dependency-import gate now runs before new output is
  created, and the worker refuses to overwrite an existing training log.
- Updated `zero_shot/docker/Dockerfile` as the model-runtime recipe: CUDA 12.6
  PyTorch 2.7, Enformer 0.8.10, standalone TFRecord 1.14.6, and protobuf
  4.21.12, with TensorFlow/TensorBoard removed from this image and build-time
  `pip check` plus exact import/version smoke tests. This image has not yet been
  built in the current environment because only Singularity, not a Docker build
  daemon, is available. Basenji TFRecord construction remains in its separate
  TensorFlow-dependent preprocessing image.

## Frozen-preprocessing subset revalidation workflow, 2026-08-28

- Preprocessing is frozen for subset revalidation: ATAC soft-256, ChIP
  soft-608, CAGE soft-64, `sum_stat=sum`, scale 1, 176 ordered targets, and the
  exact corrected 473/46/46 no-overlap windows. No threshold optimization was
  reopened.
- Recovered the verified manuscript subset identities from explicit historical
  manifests: seven per-assay sizes (1, 2, 4, 8, 16, 32, 64), three fixed
  replicate selections each, equal ATAC/ChIP membership, and total output
  widths 2, 4, 8, 16, 32, 64, and 128. CAGE was not in this subset series.
- The production subset trainer is content-pinned to commit `8cf4e01d...`,
  trainer SHA-256 `732596f9...`, helper SHA-256 `6824c5b4...`, and the successful
  BF16/seed-42/Adam-1e-4/60-epoch protocol. This is distinct from the historical
  FP16 preprocessing-control trainer and the later 100-epoch full-model default.
- Added `revalidation/subset_finetune_frozen_preprocessing/`: deterministic
  dataset/subset/run IDs, corrected subset manifests, a fail-closed preflight,
  one reusable Slurm launcher/worker, and a strict subset evaluator command.
  Dataset ID is `dataset_403c3e65774b1253`.
- Validation actually run: Python compilation; shell syntax; exact historical
  ordered-identifier mapping; frozen-parent description/settings mapping; all
  21 subset preflights (21/21 PASS); full 565-record FASTA/order/geometry/finite
  target validation; deterministic/run-content identity checks; `git diff
  --check`; and Slurm `sbatch --test-only` parsing (accepted, no job submitted).
- No subset training/evaluation job was submitted and no historical/canonical
  dataset, checkpoint, model output, or figure was modified.
- Smallest next action requiring the user/HPC: review one preflight and submit
  `tair10_targets_1_rep1`; after it completes and evaluates successfully, submit
  the remaining 20 fine-tuning cells with the same launcher.

## Isolated revalidated-target preprocessing/training plan, 2026-08-28

- Branch/commit inspected: `publication-audit-hpc` at
  `14fda5419a33b608ee5b47c35f8cd53e0be32700`; the existing dirty worktree was
  preserved.
- Prepared audit-only execution artifacts under
  `revalidation/preprocessing_ab_20260828/` for an A/B dataset using ATAC
  soft-256, ChIP soft-608, CAGE soft-64, and `sum_stat=sum, scale=1`.
- Generated and validated a 176-row noncanonical manifest. It preserves all
  track indices, identifiers, BigWig paths, and curated descriptions from the
  accession-validated sum-x1 candidate; it removes hard `clip` and adds
  `clip_soft`. SHA-256: `90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d`.
- Revalidated the preserved no-overlap `sequences.bed` at the actual
  196,608-bp input footprint: train/valid/test 473/46/46; all cross-fold and
  within-fold overlap counts zero; duplicate count zero; reference identity
  byte-exact (`ddacc644...`). Status: PASS.
- Traced local Basenji behavior: `--restart` consumes the prewritten BED;
  `clip_soft` is passed to `basenji_data_read.py`; operation order is scale,
  128-bp pooling, soft clip, then float16/safety clipping. The wrapper refuses
  partial output before invoking the expensive job.
- The preserved historical full-176 run used trainer commit `d79f9033...`.
  Current HEAD has later numerical/diagnostic changes, so the A/B launcher
  exports and hash-pins that historical trainer plus `training_utils.py`.
- Commands actually run: code/provenance inspection; `py_compile`; `bash -n`;
  manifest generation; window/manifest validation; `git diff --check`.
- Not run: BigWig extraction, HDF5/TFRecord generation, Slurm submission, GPU
  inference, or fine-tuning.
- Smallest next action requiring the user/HPC: execute Steps 1-8 in the new
  README; submit fine-tuning only after post-TFRecord `STATUS: PASS`.

### Preprocessing execution completed

- The isolated BigWig-to-HDF5-to-TFRecord run subsequently completed in Slurm
  allocation `16486390` on `nfh-005`; it did not modify the corrected reference
  dataset or any canonical path.
- Live-command audit: 176 readers exactly—64 ATAC soft-256, 109 ChIP soft-608,
  and 3 CAGE soft-64—all `sum`, scale 1; no hard clipping, reported NaNs,
  traceback, or command error.
- Outputs: 176 HDF5 files and four TFRecord shards. Independent record-level
  validation checked finite `896 x 176` targets and exact FASTA-derived
  196,608-bp sequence/order correspondence.
- Final validation: train/valid/test 473/46/46, all interval-overlap counts
  zero, reference window identity MATCH, `STATUS: PASS`.
- Full hashes and execution evidence are recorded in
  `revalidation/preprocessing_ab_20260828/EXECUTION_20260828.md`.
- Training remains unrun. Smallest next action is the one-seed historical-code
  A/B fine-tuning preflight and launch already documented in the experiment
  README.

### Direct fine-tuning launcher repair

- Inspected `run_finetune_newpreprocess.sh` after its first GPU invocation
  exited at the experiment-directory gate. The attempt had safely created only
  `historical_code/` and an empty `seed42/`; both historical source files match
  their pinned SHA-256 values, and no checkpoint, training log, or provenance
  exists.
- Repaired the launcher to accept only this exact safe preparatory state while
  continuing to refuse any prior training output. Existing historical source
  files are hash-validated and no longer overwritten.
- Fixed an invalid indented Python heredoc terminator, added an executable
  shebang and line-specific error trap, unified the run timestamp, and added
  `PHYTOFORMER_PREFLIGHT_ONLY=1` for a validation-only GPU check.
- Validation actually run: `bash -n`, pinned historical-code checksums, empty
  output-state inspection, and `git diff --check`. `shellcheck` was unavailable.
  The development host had no CUDA device, so two validation-only H200 `srun`
  allocations were used (jobs `16487632` and `16487644`). The second exercised
  the exact historical trainer with `--epochs 0`: pinned base-model loading,
  new-TFRecord decoding, 176-track head construction, and the first GPU forward
  pass all succeeded with input/target/prediction shapes `(2,196608,4)`,
  `(2,896,176)`, and `(2,896,176)`. No optimizer step, checkpoint, training log,
  or provenance output was produced. Full training remains unrun.

### Fine-tuning maximum raised to 100 epochs

- The isolated new-preprocessing run completed all 60 configured epochs rather
  than stopping early, confirming that 60 was an active maximum rather than an
  incidental early-stopping endpoint. Its checkpoint, log, and provenance were
  preserved unchanged.
- At user direction, the maintained `finetune/finetune_enformer.py` CLI now
  defaults to 100 maximum epochs. The A/B launcher also defaults to 100 via
  `PHYTOFORMER_EPOCHS`, records the resolved value in provenance, and continues
  to use patience-8 early stopping.
- To prevent collision with the completed 60-epoch run, the launcher's default
  destination is now a distinct `_epochs100` experiment directory. Both epoch
  count and experiment directory remain explicitly overridable by environment
  variables, with positive-integer validation for the epoch count.
- Validation actually run: `bash -n`, `git diff --check`, AST verification that
  the maintained CLI default is exactly 100, and filesystem checks proving the
  old checkpoint remains present and the new destination is absent. No new GPU
  run was launched.

### New-preprocessing checkpoint and held-out evaluation preflight

- The isolated 100-epoch-maximum fine-tuning run completed with patience-8
  early stopping at epoch 74. Its validation-selected checkpoint was last
  saved at epoch 66 (validation Poisson loss 8.3791) and has SHA-256
  `52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`.
- Added `run_evaluate_newpreprocess.sh`, which binds the strict publication
  evaluator to that checkpoint and the isolated sum-x1/soft-clip dataset. It
  verifies the checkpoint, base model, targets, statistics, windows, and test
  TFRecord hashes; reruns the leakage/record validator; refuses output
  collisions; evaluates only `test-*.tfr`; and records the validation-only
  checkpoint-selection statement.
- Added a one-batch GPU-only preflight helper. On H200 allocation `16490252`,
  the preflight passed strict 176-track checkpoint loading, decoding of a real
  held-out test batch, and forward/reverse-complement averaged prediction with
  matching `(2, 896, 176)` target and prediction shapes. Dataset validation
  also passed with 473/46/46 records, zero cross-fold input overlap, and exact
  window identity to the corrected no-overlap reference.
- Validation actually run: `bash -n`; Python compilation; the focused
  publication evaluator test suite (15/15 passed); invalid-argument fail-closed
  check; and the H200 one-batch evaluation preflight. The full 46-example test
  evaluation has not yet been run.
- Smallest next action requiring the user/HPC: run
  `./run_evaluate_newpreprocess.sh` in a one-H200 allocation. The launcher will
  create a unique timestamped evaluation directory and preserve predictions,
  targets, per-track metrics, summary, provenance, log, and hashes.

### Figure 2C and full-176 preprocessing A/B revalidation completed

- The new checkpoint completed held-out evaluation with 46 examples and 176
  finite tracks: mean/median Pearson 0.737283/0.748722 and mean/median Spearman
  0.706916/0.721997.
- Revalidation outputs are isolated under
  `revalidation/fig2c_revalidation_20260828/`. No canonical figure, plotting
  script, checkpoint, dataset, evaluation, or README was overwritten.
- The current canonical Figure 2C contract was recovered exactly: held-out
  example 5; `Chr4:14,310,000-14,325,000`; ATAC/CAGE/H3K36me3 indices
  21/142/2; 128-bp evaluation bins displayed at 25 bp; per-trace 99.5th
  percentile visual cap; ATAC/CAGE/ChIP columns and zero-shot/fine-tuned/truth
  rows. The revalidation adaptation changes truth from raw BigWig to the actual
  decoded transformed evaluation target and adds SVG output.
- The canonical H3K36me3 locus is below both clip regions. A supplemental
  coherent H3K4me1 locus (`SRR15853528_avg2`, test example 21,
  `Chr3:13,589,000-13,604,000`) shows the historical artifact clearly: 27.97%
  of displayed truth bins equal hard ceiling 32, including a 31-bin plateau.
  New soft-clipped truth has graded heights, a unique maximum, and no
  clip-created plateau. The new prediction under-resolves that deliberately
  extreme region (display R 0.398 versus historical 0.705), which is local
  model behavior rather than target flat-topping.
- Across all test ChIP observations, 0.2154% are above the new soft threshold
  608. Soft clipping is monotonic (`T + sqrt(x-T)` above T) and therefore does
  not create a ceiling; float16 quantization and the figure's visualization-only
  99.5th percentile cap remain separate considerations.
- Against the current canonical historical BF16 full model, the new model
  improves Pearson on 121/176 tracks (mean delta +0.02994) and Spearman on
  120/176 (+0.03110). This is assay-specific: ChIP mean Pearson increases
  0.70831 to 0.75921 (88/109 improved) and all 109 ChIP Spearman values improve;
  all three CAGE tracks improve; ATAC mean Pearson falls 0.71370 to 0.70625 and
  mean Spearman falls 0.69004 to 0.67309.
- The older FP16 historical checkpoint was re-evaluated using the exact current
  strict evaluator because its legacy evaluation lacked explicit precision
  provenance. Its matched rerun passed strict loading, all 46 test examples,
  RC-TTA, BF16 evaluation autocast, and FP32 metrics. The FP16-to-FP16
  sensitivity shows the same pattern, with ChIP mean Pearson +0.09809 and ATAC
  -0.01766.
- Neither comparison is a pure causal preprocessing experiment: the canonical
  comparison changes training implementation/precision, while the closer FP16
  comparison changes the maximum training budget and selected epoch (26 versus
  66). Results are therefore descriptive evidence, not proof that preprocessing
  alone caused the differences.
- Validation actually run: evaluator provenance/identity inspection; current
  strict GPU evaluation of the historical FP16 checkpoint on H200; Python and
  shell syntax checks; exact track-identity and arithmetic validation; visual
  inspection of four PNG panels; SHA-256 verification; and a complete clean
  regeneration into an isolated temporary directory. Both the original output
  and clean rerun ended `OUTPUT VALIDATION: PASS` / `STATUS: PASS`.
- Smallest next action: review the vector/PNG panels and the largest ATAC
  declines. A truly causal preprocessing claim would require a historical-target
  control trained with the identical new trainer, precision, budget, seed, and
  checkpoint-selection rule; no such retraining was performed here.

## Clipping equivalence and training-dynamic-range audit completed, 2026-08-27

An audit-only follow-up was completed on branch `publication-audit-hpc` at
commit `14fda5419a33b608ee5b47c35f8cd53e0be32700`. Outputs are confined to
`revalidation/clipping_equivalence_audit_20260827`. No canonical manifest,
preprocessing default, BigWig, TFRecord, checkpoint, prediction cache, result,
or manuscript figure was modified, and no model inference or training ran.

Across all 46,195,072 ChIP training observations, corrected sum x1 equals
exactly 64 times historical mean x2. Historical hard clip 32 is therefore
exactly corrected hard clip 2048; corrected soft 1985.8 matches its fractional
mass compression. It is not numerically comparable to corrected 64 without
this conversion.

The statistical ChIP threshold remains raw 615.3/rounded 608, but 608 is not
supported as a frozen training clip. Relative to soft 64, soft 608 preserves
26.91% more raw ChIP mass, raises target variance 6.85-fold, and changes ChIP
target-mass share from 54.42% to 62.83% with ATAC256/CAGE64 fixed. Values above
608 are coherent: 99.9989% have neighboring signal and 87.90% recur in another
same-mark track. Thus the rationale for compression is optimization control,
not demonstrated artifact removal. Cached-prediction Pearson is highest near
384 but is evaluation-only; cached human zero-shot best-match mean changes
from 0.2314 at 64 to 0.1995 at 608, with 70/109 identities changing. The broad
transfer conclusion survives, while quantitative strength and identities do
not remain invariant.

ATAC256 affects 1.666% of bins and compresses 19.16% of mass, but affected
values are highly neighboring/recurrent rather than isolated artifacts. It is
a plausible controlled-training candidate, not a proven optimum. Generic
CAGE32 is again rejected as sparse-assay biased: 99.18% of affected bins are
within 1 kb of a TSS, 98.48% have neighboring signal, and 90.26% recur across
CAGE tracks. CAGE64 remains the morphology-aware prospective candidate;
historical 384 is effectively unclipped because the maximum is 172.30.

The minimum recommended experiment is three ChIP-only arms at soft 64, 128,
and 608, fixing ATAC256/CAGE64 and every model/training/split parameter. Choose
using validation-only loss, optimization stability, and predefined per-assay
diagnostics, not Figure 1/test performance. ChIP128 is the primary compromise
hypothesis, not an adopted setting. Afterward, one additional ATAC64 arm can
isolate ATAC64 versus 256 while reusing the selected ChIP128-or-other arm.

Validation completed: dry run, full rerun after one documented read-only
memmap-copy defect, output invariant validator, Python compilation, shell
syntax, and focused tests (`10 passed`). No called-peak files with authoritative
averaged-track mapping were available; existing predictions are calibrated to
historical targets and all loss/performance calculations are explicitly
diagnostic. Smallest next action: review and preregister the 64/128/608 ChIP
validation-only experiment before generating any canonical targets or jobs.

## Prospective `sum x1` target candidate prepared, 2026-08-27

`preprocess/scripts/make_targets.py` now defaults to `sum_stat=sum, scale=1`
for ATAC, ChIP, and CAGE. Existing assay-specific clip constants were retained
only to permit candidate generation and are explicitly provisional. A new
noncanonical candidate and all provenance are confined to
`revalidation/sumstat_scale_audit_20260827/final_targets_candidate`. No
canonical target manifest, BigWig, split, HDF5 target, TFRecord, checkpoint,
prediction, result, or figure was replaced or regenerated, and no model ran.

The generator produced 176 rows with zero missing BigWigs. The repository
manifest `preprocess/athaliana_tair10_targets.txt` was established as the
authoritative curated-description source from its Git history and publication
documentation. The no-overlap runtime manifest has identical indices,
identifiers, files, clips, scales, and pooling fields, but different automated
descriptions. All descriptions were transferred using exact reconstructed full
constituent SRR accession sets, never row position. Validation found 176/176
exact description copies, zero ambiguous/missing/duplicated mappings, stable
indices 0--175, and unchanged genome, identifier, file, clip, and description
fields. Only the intended 109 ChIP rows changed: scale 2 to 1 and mean to sum.

Hashes are preserved in `validation_summary.json`; the description-preserved
candidate hash is
`7a9468fcf943c71e3b306076a34769bdbe4176e2154940c31d0625302a71a23c`.
The raw generator output hash is
`2ea0fc5489cfa3bb97369fc59448816398dbc87cbe461195226307c60942e7ec`.
The focused generator/default, prior sum/scale, and threshold-selection tests
passed (`8 passed`), both changed Python scripts compiled, and the clipping
selector dry-run accepted the explicit candidate with the corrected 473/46/46
split contract.

Clipping remains unvalidated. The old saved training tensor must not be reused
because its ChIP channels encode mean x2. Smallest next action: run
`run_determine_softclip_thresholds.sh` with `PHYTOFORMER_TARGETS` pointing at
the candidate and a new output directory, without `--resume-training-tensor`;
then parameterize/revalidate the sparse-peak follow-up against that new tensor
instead of its old-scale hard-coded expected values.

## Target normalization follow-up completed, 2026-08-27

A CPU-only forensic follow-up was completed on branch
`publication-audit-hpc` at commit
`14fda5419a33b608ee5b47c35f8cd53e0be32700`. Outputs are confined to
`revalidation/sumstat_scale_audit_20260827/normalization_followup`. No
canonical BigWig, target manifest, TFRecord, checkpoint, prediction, result,
or figure was modified, and no model was run.

The exact executed Basenji image and byte-identical local scripts were traced.
The BAM pipeline uses deduplicated alignments, ten-iteration multimapper EM,
GC correction, and event-coverage output, but no CPM/RPM/RPGC, total-tag
division, downsampling, or spike-in normalization. Replicates are combined by
an unweighted basewise `np.nanmean`. All 409 source-run memberships for the 176
final targets were reconstructed; 44 curated groups whose manifest did not
survive were recovered and checked arithmetically against the stored averages.

Read-only BAM-index counts show mapped-record ranges of 5.81--105.96 million
for ATAC (159 runs), 1.29--229.84 million for ChIP (241), and 0.302--0.444
million for CAGE (9). These are proxies, not exact usable-fragment counts.
Final-track mean source depth correlates with unclipped training target mass at
Pearson 0.996 (ATAC), 0.994 (ChIP), and 1.000 for only three CAGE tracks. Thus
count scale gives depth-dependent Poisson leverage, but lack of CPM is faithful
to the recovered Basenji raw-BAM paradigm rather than a hidden implementation
error.

The priority scientific issue is ChIP control treatment. All 109 final ChIP
targets are simple GC-corrected ChIP event coverage; no matched input,
subtraction, fold enrichment, log fold-change, or pseudocount is used. The
metadata contain 27 input-labelled runs, but exact target-control relationships
are not preserved and remain UNKNOWN. ATAC `sum x1` is retained at moderate
confidence and CAGE `sum x1` at moderate-high confidence. ChIP `sum x1`
remains coherent only if simple event coverage is deliberately retained; its
overall recommendation is low-to-moderate confidence pending matched-control
review. No evidence supports ChIP `scale=2`.

Validation completed: wrapper syntax, Python compilation, focused activation/
Poisson-contract tests (`5 passed`, two dependency deprecation warnings), complete required
schemas, 409 source rows, 176 final groups, 109 ChIP rows, 176 Poisson rows,
and nonmissing indexed mapped counts. Exact primary/proper-pair/usable counts,
original duplicate rates, matched ChIP controls, and CAGE source/mapping
semantics remain unresolved. Smallest next action: recover ChIP experiment-to-
input accession relationships and decide prospectively whether ChIP should be
event coverage or control-normalized enrichment. Clipping must then be
re-audited on the frozen numerical representation.

## Target `sum_stat` and `scale` audit completed, 2026-08-27

A training-only preprocessing-semantics audit was completed on branch
`publication-audit-hpc` at commit
`14fda5419a33b608ee5b47c35f8cd53e0be32700`. Outputs are confined to
`revalidation/sumstat_scale_audit_20260827`. No target manifest, BigWig,
TFRecord, checkpoint, prediction, result, or canonical figure was modified,
and no model was run or retrained.

The executed preprocessing image was inspected read-only from its SquashFS.
The canonical SIF hash is
`00f9543d5b1cd3df0529c6f7db3982a942dc972ec372f50b98063ed7f9058e3`;
its reader exactly matches `preprocess/scripts/basenji_data_read.py`. The
mathematical target order is BigWig base values -> NaN baseline replacement ->
basewise scale -> exact 128-base sum/mean -> soft clip if supplied -> hard clip
if supplied -> float16/extreme safety handling -> HDF5 -> TFRecord. No reader
blacklist changes the mean denominator in the canonical command.

Plant BigWigs were generated with `bam_cov.py -m 10 -s 32 -g -f FASTA` and
then basewise averaged across 2--5 run-level BigWigs. They represent
float16-quantized, GC-corrected fractional alignment-end-event weight per base,
averaged across runs. No CPM/RPM/RPGC/RPKM, fold enrichment, library-depth
normalization, output smoothing, read-span coverage, or fragment-center shift
was found. Paired mates contribute separately. Exact group membership was not
preserved beyond the first identifier and encoded avgN.

All 176 tracks were evaluated over all 473 x 896 training bins. Independent
direct BigWig checks over four deterministic training windows per track found
zero missing values and `sum/mean = 128` exactly with zero deviation. Thus the
choice changes numerical units and Poisson weighting but not spatial shape.
Current ChIP `mean x2` equals `sum x1/64`; no unit conversion, replicate-count,
fragment, depth, or normalization evidence supports the factor two. Replicate
counts vary from two to five while every ChIP track receives the same scale.

Prospective recommendations are ATAC `sum x1` (moderate confidence), ChIP
`sum x1` (moderate confidence), and CAGE `sum x1` (high confidence for the
aggregation/scale choice). The ChIP recommendation follows the event-weight
source units and integrated 128-bp Poisson target interpretation, not human
target magnitude. The local human manifest itself is heterogeneous: 3,832
ChIP tracks are mean x2 while 159 are sum x1, so assay identity alone does not
explain the convention.

**Clipping must be re-audited.** Proposed ChIP sum x1 is 64 times the current
mean x2 representation, invalidating the provisional ChIP soft threshold 32.
ATAC/CAGE representations remain unchanged, but their 256/64 thresholds should
be verified in the final v2 manifest. A separate upstream normalization review
is also warranted because the plant tracks lack library-depth normalization
and ChIP input/control normalization. CAGE is not proven to retain
strand-specific true 5-prime events; its exact molecular unit remains an
explicit uncertainty.

Validation completed successfully: wrapper syntax, Python compilation, focused
tests (`3 passed`), required schemas/row counts, direct-BigWig invariants, and
SHA-256 manifest verification. Smallest next action: review/approve the
prospective all-assay `sum x1` representation and decide whether upstream
depth/control normalization requires its own audit before re-estimating ChIP
clipping. Do not generate preprocessing v2 until those decisions are frozen.

## Sparse-peak threshold validation completed, 2026-08-27

A training-signal-only follow-up was completed on branch
`publication-audit-hpc` at commit
`14fda5419a33b608ee5b47c35f8cd53e0be32700`. New artifacts are confined to
`revalidation/softclip_threshold_selection_20260827/sparse_peak_validation`.
No canonical target, prediction, checkpoint, result table, or manuscript figure
was modified, and no model was run or retrained.

The prior track-first positive-log outer-fence result reproduced exactly before
the follow-up proceeded: raw ATAC/ChIP/CAGE estimates
`271.3345002717392/1.7185668809994474/22.711603180710515`, rounded to
`256/32/32`. The saved 473 x 896 x 176 pre-clipping training tensor was used;
validation and test windows were excluded by an enforced 473/46/46 split
contract. The follow-up script accepts no predictions, metrics, validation
targets, or test targets.

CAGE=32 is not supported after accounting for sparse-peak morphology. Although
it affects only 0.1349% of all CAGE bins, it affects 0.9009% of nonzero bins
and contains 16.274% of signal mass. Of bins above 32, 99.18% are within 1 kb
of an annotated gene TSS, 98.50% have an immediately positive neighbor, 100%
are positive in another aligned CAGE track, and approximately 90.60% exceed
32 in another CAGE track. A track-first positive-peak-max log outer fence gives
58.1846 and median track p99.9(nonzero) gives 66.0848; both round to 64.
The revised prospective recommendation is therefore CAGE soft clip 64, which
affects 0.1072% of nonzero bins and 3.992% of signal mass. Historical hard 384
is exactly no clipping in the training regions because the maximum is 172.3002.

ATAC 256 remains supported. It affects 1.666% of pooled training bins versus
11.95% at 64, and 224/288 neighbors show no discontinuity. One shared ChIP 32
remains provisionally defensible: it affects 0.0258% of pooled bins, and all
evaluated robust assay-median concepts round to 32. ChIP mass consequences are
heterogeneous, however; two H3K36me3 tracks place 44.0--51.2% of their mass
above 32 despite fewer than 0.10% of bins being affected. This is documented
as a source-QC limitation rather than used to create mark-specific thresholds.

Decision: **CAGE THRESHOLD REQUIRES REVISION.** Provisional recommendations are
ATAC 256, ChIP 32, CAGE 64. They are not frozen. The proposed simple Methods
rule retains the positive-bin track-first log outer fence for dense ATAC/ChIP
and uses the same fence on within-window positive-peak maxima for sparse CAGE;
all use the verified Basenji soft transformation afterward.

Commands executed successfully included `bash -n` on the wrapper, Python
compilation, focused tests (`3 passed`), a CAGE-only reduced run, two full runs
(the second added recurrence and ChIP locus diagnostics), schema/row-count
validation, and checksum verification. Required TSVs, summary, provenance,
log, and seven SVG/PDF plot pairs are preserved in the follow-up directory.
Smallest next action: review the proposed morphology-aware CAGE rule and the
documented extreme ChIP tracks, then explicitly approve or revise the
prospective 256/32/64 specification before generating preprocessing v2. Any
source-level ChIP technical-QC review is a separate, non-model task.

## Figure 1 soft-clipping follow-up completed, 2026-08-27

An evaluation-target-only follow-up was completed on branch
`publication-audit-hpc` at commit
`14fda5419a33b608ee5b47c35f8cd53e0be32700`. Outputs are confined to
`revalidation/clipping_audit_20260827/fig1_softclip_followup`. No model was run
or retrained, and no canonical artifact was modified.

The canonical 5,313 x 176 Pearson matrix was independently reproduced from the
46 x 896 prediction/target tensors to maximum absolute difference `1.7e-14`,
with all 176 best-human identities exact. The Basenji soft function
`x` below threshold and `T-1+sqrt(x-T+1)` above threshold was applied only to
the pre-clipping plant evaluation targets, retaining canonical scaling,
pooling, windows, float16 behavior, predictions, and evaluator.

Canonical hard best-match mean/median `0.185335/0.179095` becomes
`0.161001/0.156055` under same-threshold soft clipping. Half-threshold soft,
double-threshold soft, and no-clipping values are respectively
`0.185438/0.182408`, `0.132832/0.119258`, and `0.058191/0.041209`.
Same-threshold soft clipping retains rank 1 for 143/176 tracks, the identical
top-three set for 106/176, and at least one canonical top-three candidate for
176/176. Among 33 changed rank-1 identities, 12 retain the same top-three set.

The mean-based category ordering remains Accessibility > Active histone >
Repressive histone > Transcription. Identity changes are concentrated among
near ties: 27/33 have canonical best-minus-second margin <=0.005, and change
frequency is 38.6% in the smallest-margin quartile versus 6.8% in the largest.
Representative audit plots distinguish plateau/dynamic-range effects from
peak-location loss.

Decision: **STORY MODIFIED BUT PRESERVED.** Same-threshold soft clipping lowers
headline Pearson magnitude and changes 18.75% of exact rank-1 labels, but
preserves the descriptive transfer signal, category hierarchy, and candidate
neighborhoods. This supports a clean, predeclared preprocessing revision and
retraining if soft clipping is chosen scientifically; it does not predict the
retrained result or justify selecting thresholds by these test metrics.
Validation and checksum verification passed. Smallest next action: specify the
soft-clipping preprocessing revision and retraining design prospectively,
including fixed thresholds, corrected splits, seeds, budgets, and model-
selection rules, before launching any training.

## Signal-clipping sensitivity audit completed, 2026-08-27

Read-only scientific audit completed on branch `publication-audit-hpc` at
commit `14fda5419a33b608ee5b47c35f8cd53e0be32700`. New artifacts are confined to
`revalidation/clipping_audit_20260827`; no canonical dataset, checkpoint,
prediction, result table, or figure was modified.

The canonical reader scales base-resolution signal, performs 128-bp pooling,
then applies symmetric hard clipping. Settings are ATAC `scale=1, sum, clip=64`,
CAGE `scale=1, sum, clip=384`, and ChIP `scale=2, mean, clip=32`. No canonical
soft/log/sqrt transform is selected. A separate default 99.99999th-percentile
float16 safety clip follows.

Existing prediction tensors permitted evaluation without inference or
retraining. Exact raw-BigWig reconstruction covered all 46 held-out windows,
896 bins, and 176 tracks; 175/176 tracks agreed with HDF5 targets within one
float16 ULP, with one maximum-bin exception explained by the global safety
clip. The independently stored fine-tune and Figure 1 target tensors equal the
HDF5 test rows exactly.

Assessment is **RED** under the predeclared rubric. Median clipped fraction is
7.67% for ATAC, 0.058% for ChIP, and zero for CAGE; 22 tracks exceed 10%.
Fine-tuned mean/median Pearson changes from `0.6822/0.7063` canonically to
`0.3282/0.3033` without assay-class clipping, while mean Spearman is stable
(`0.6840` versus `0.6852`). Canonical-minus-unclipped Pearson has mean/median
`+0.3540/+0.3616`; 164/176 tracks exceed `+0.05`, and fraction clipped versus
inflation has Spearman `0.781`. Doubling thresholds still lowers mean Pearson
by `0.0623`, with 101 tracks changing by more than `0.05`. Median assay ranking
changes from ATAC > ChIP > CAGE to CAGE > ChIP > ATAC without clipping.

For Figure 1, best-match Pearson mean/median changes from `0.1853/0.1791` to
`0.0582/0.0412` without clipping; 151/176 best-human identities change. Double
thresholds change 75 identities and soft clipping changes 33. Spearman
summaries remain essentially stable. Canonical Figure 3 A. lyrata evaluation
already reads raw, unscaled, unclipped target BigWigs, so evaluation-target
clipping did not inflate its `0.499986` best-match mean; sensitivity to
Arabidopsis training-target clipping remains unverified without retraining.

Validation command
`/mnt/home/john7932/anaconda3/envs/enformer/bin/python revalidation/clipping_audit_20260827/validate_clipping_audit.py`
passed, both scripts compiled, and the output checksum manifest verified.
Smallest next action: either narrow manuscript claims to the explicitly clipped
task and rank-based robustness, or predeclare and run canonical/soft/less-
aggressive retraining sensitivity with identical splits, budgets, and model
selection. No retraining was launched by this audit.

Branch: `publication-audit-hpc`

Commit at task start: `526b4efc30d4a30346d9a705ee78d3e488bf871f`

## Figure 1 canonical publication figure completed, 2026-08-26

Work completed on branch `publication-audit-hpc` at commit
`14fda5419a33b608ee5b47c35f8cd53e0be32700`. The final validated figure root
is `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v5`;
earlier `_v2`--`_v4` roots preserve failed or superseded assembly attempts.

Figure 1 now uses only the canonical 46-window, 5,313-human-track by
176-plant-track revalidation. Panels a and b report medians `0.0208457511`
and `0.1790948884`. Panel c groups all 176 plant tracks as Accessibility
(64), Active histone (67), Repressive histone (42), and Transcription (3),
using the Figure 3A violin/point/median style. Panel d uses human EP300 track
`ENCFF614KES` over `Chr3:21,196,544-21,206,784`; displayed plant matches are
`SRR13866939_avg3` (R=`0.6415647200`), `SRR23719427_avg2`
(R=`0.2985200838`), and `SRR8367101_avg2` (R=`0.0027603346`).

The full build and independent validator exited zero. The validator recomputed
panel a/b medians, category counts, and every displayed panel-d correlation;
confirmed canonical dimensions and absence of known legacy paths; parsed the
SVG; and hashed all outputs. Visual inspection confirmed exactly four
lowercase panel tags. Focused tests passed 15/15 before the final build; exact
commands and hashes are recorded in `revalidation/FIG1_REVALIDATION_20260826.md`
and the output root. No Figure 1 scientific or plotting blocker remains.
Smallest next action: use the final PDF/SVG and source manifest for manuscript
and caption reconciliation; do not reuse restricted-Chr4 values.

## Figure 1 canonical human-to-Arabidopsis regeneration completed, 2026-08-26

Work completed on branch `publication-audit-hpc` at commit
`14fda5419a33b608ee5b47c35f8cd53e0be32700`. The canonical recovery root is
`/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826`.
No existing scientific result, checkpoint, source dataset, or remote resource
was overwritten.

The original run had completed indices 0--33 but failed at index 34 because
the validator rejected the canonical chromosome-boundary input
`Chr3:-40960-155648`; the dataset writer correctly represents its 40,960-bp
out-of-bounds flank with `N` bases. A later recovery attempt was also rejected
because the resume guard compared the recorded `/mnt/home/...` checkpoint
path with the physical `/mnt/ffs24/home/...` path returned by `Path.resolve()`.
Earlier launcher failures were caused by Transformers importing unused
TensorFlow before `tfrecord`, producing duplicate protobuf descriptors.

The runner now reproduces canonical boundary padding, validates resumable rows
against the TFRecord target and finite/nonzero predictions, compares normalized
provenance option paths, and records exception details and progressively
available input hashes on failure. The launcher disables the unused TensorFlow
backend and uses a hash-pinned protobuf 3.20.3 overlay for `tfrecord` 1.14.6.
The plotting scripts for panels A--C now recognize the canonical TSV by its
extension while preserving their existing CSV interface.

The H200 boundary smoke through indices 34 and 35 passed, including strict
checkpoint reload and canonical left padding. The full recovery command
`FIG1_REGEN_ROOT=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826 bash revalidation/run_fig1_human_zero_shot.sh --resume`
then exited zero. Provenance reports `final_exit_status: 0`, all nine input
hashes, strict reload with no missing/unexpected keys, 46 examples, 5,313
human tracks, 176 plant targets, and 935,088 finite Pearson and Spearman pairs.
All generated checksum entries verify.

Canonical held-out-test results are: all-pairs Pearson mean `0.0388135853`
and median `0.0208457511`; all-pairs Spearman mean `0.0733588669` and median
`0.0725220536`; per-plant best Pearson mean `0.1853353640` and median
`0.1790948884`; and per-plant best Spearman mean `0.2946523168` and median
`0.2819839196`. Best-Pearson means (medians) by plant assay are ChIP
`0.1454679066` (`0.1497500843`), ATAC `0.2570982634` (`0.2322577497`), and
CAGE `0.1029111291` (`0.1023498562`). Canonical Figure 2C best matches are
ATAC `ENCFF498IQF`, R=`0.2583828612`; CAGE `ENCFF394UYP`, R=`0.1023498562`;
and ChIP `ENCFF146IXR`, R=`0.3691105706`.

Panels A--C were regenerated under `figure1_panels`; panel A contains all
935,088 pairs, panel C contains all 176 targets, and panel B's category table
is derived directly from the canonical pair table and current metadata.
Independent SciPy checks on five dispersed pairs agreed with stored Pearson
values within `1.4e-8` and Spearman values within floating-point precision;
direct array/matrix aggregation reproduced every summary value exactly.

Figure 1 is now computationally canonical for the human head on the corrected
46-window held-out split, but the manuscript/figure is not fully reconciled.
The historical `0.026` all-pairs median and `0.201` best-match median differ
from the regenerated `0.020846` and `0.179095`. Panel D still uses an
unproven legacy `.fixed.bw`, an unevaluated display locus, and literal
`0.46/0.2/0` labels. On the canonical test split its fixed `ENCFF033QAN`
channel correlates `0.07545`, `0.15523`, and `0.04984` with the three displayed
plant targets. Mouse-head evidence remains absent. Do not publish the existing
panel D or describe multi-mammal replication without a separately specified
regeneration and selection rule.

Commands and detailed validation are recorded in
`revalidation/FIG1_REVALIDATION_20260826.md`. Targeted tests passed 12/12;
the complete publication-readiness suite passed 111/111 with three documented
dependency/CUDA warnings. Smallest next action: choose a provenance-bound
representative panel-D locus/tracks from the canonical test windows and update
manuscript/table/caption values from these outputs; a mouse-head run is a
separate experiment if the claim is to remain human-and-mouse.

## Figure 1 chromosome-boundary failure diagnosed and repaired, 2026-08-26

Work continued on branch `publication-audit-hpc` at commit
`14fda5419a33b608ee5b47c35f8cd53e0be32700`. The interrupted canonical root
is `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826`.

The failure at zero-based test interval 34 was caused by the regeneration
validator, not by an invalid corrected test interval. Interval 34 is
`Chr3:0-114688`; the 196,608-bp input is `Chr3:-40960-155648`. The canonical
Basenji writer's `fetch_dna` function intentionally emits 40,960 leading `N`
bases before fetching `Chr3:0-155648`. The regeneration script instead
rejected every negative input start. Interval 42 (`Chr1:0-114688`) has the
same required left padding. The other 44 test examples need no boundary
padding, and no test example needs right padding. The 114,688-bp target span,
40,960-bp flank on each side, 196,608-bp input, 128-bp pooling, and 896-bin
output geometry are mutually consistent.

An independent read-only pass decoded all 46 corrected canonical TFRecord
examples and reconstructed their sequence from the ordered test BED and
hashed TAIR10 FASTA using the original writer semantics. Every reconstructed
196,608-byte sequence matched its TFRecord exactly; the only padded examples
were indices 34 and 42. TAIR10 chromosome lengths observed in the FASTA were
Chr1 30,427,671; Chr2 19,698,289; Chr3 23,459,830; Chr4 18,585,056; and Chr5
26,975,502 bp.

`regenerate_fig1_human_zero_shot.py` now reproduces the canonical writer's
explicit `N` padding rather than rejecting boundary windows. The runner also
supports `--resume`, validates prior failed-run provenance and current input
hash identity, verifies every TFRecord/FASTA sequence, and reuses a row only
when its stored target exactly matches the canonical TFRecord and its
prediction is finite and nonzero. Normal launches retain new-root collision
protection. A controlled `--stop-after-index` option permits validation of a
small resumed segment without completing the analysis.

The interrupted arrays were inspected read-only. They have the exact expected
shapes; indices 0-33 have canonical target equality and finite nonzero
predictions, while indices 34-45 are entirely unwritten zeros in both arrays.
Therefore 0-33 are safe to reuse under the new resume checks.

Commands executed successfully:

- all-46 TFRecord/TAIR10 byte comparison in the existing `enformer` Conda
  environment: 46 records, zero mismatches;
- interrupted-array recovery check: exactly 0-33 complete and 34-45 empty;
- `bash -n revalidation/run_fig1_human_zero_shot.sh`;
- Python compilation of the canonical runner;
- focused tests: `10 passed in 1.07s`.

The requested real inference test through intervals 34 and 35 was attempted
with the host launcher but could not start in the current execution context:
there is no visible NVIDIA driver, and this context's unprivileged Singularity
cannot mount or extract the SIF. The launcher failed during container setup,
before opening or modifying the interrupted output root. Thus the extraction
and resume logic are CPU-validated, but actual H200 predictions for 34 and 35
remain to be run in the same GPU-capable host context used for intervals 0-33.

Smallest next action on that host:

`FIG1_REGEN_ROOT=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826 bash revalidation/run_fig1_human_zero_shot.sh --resume --stop-after-index 35`

After that succeeds, complete the same root with:

`FIG1_REGEN_ROOT=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826 bash revalidation/run_fig1_human_zero_shot.sh --resume`

## Figure 1 host launcher repaired and GPU smoke-tested, 2026-08-26

Work continued on branch `publication-audit-hpc` at commit
`526b4efc30d4a30346d9a705ee78d3e488bf871f`. The full Figure 1 regeneration
was not launched and its canonical output root remains absent.

The second launcher failure was not another protobuf-version incompatibility.
Importing `enformer_pytorch` reaches Hugging Face Transformers, whose optional
backend detection imported the SIF's unused TensorFlow 2.11.0. TensorFlow first
registered `tensorflow.BytesList` and related messages from
`tensorflow/core/example/feature.proto`; `tfrecord` 1.14.6 then tried to
register its vendored, protoc-5.26.1-generated copies under the same fully
qualified names from `example.proto`. Reversing import order only reversed
which package raised the conflict. The external protobuf 3.20.3 overlay is
still required because the SIF's protobuf 3.19.6 lacks the generated code's
`google.protobuf.internal.builder`.

The minimal runtime fix is `USE_TF=0` in both launcher processes. This disables
only Transformers' unused TensorFlow backend; the canonical PyTorch Enformer,
checkpoint, BF16 inference, dataset, FASTA validation, metrics, and output
schema are unchanged. The launcher preflight now imports Enformer and
`tfrecord` together and asserts that TensorFlow was not loaded. The canonical
runner has a separate `--smoke-test` mode that performs the same metadata and
hash checks, strict checkpoint reload, real first-record TFRecord/FASTA byte
comparison, target validation, and one real human-head prediction, then exits
before the full 46-record analysis. Runtime selection and package versions are
recorded in provenance.

Commands actually executed successfully:

- `bash -n revalidation/run_fig1_human_zero_shot.sh`;
- `/mnt/home/john7932/anaconda3/envs/enformer/bin/python -m py_compile revalidation/regenerate_fig1_human_zero_shot.py`;
- focused CPU-safe tests: `9 passed in 1.93s`;
- actual H200/Singularity smoke:
  `FIG1_REGEN_ROOT=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_launcher_smoke_20260826 bash revalidation/run_fig1_human_zero_shot.sh --smoke-test`.

The smoke exited zero on NVIDIA H200 with PyTorch 2.7.0+cu126/CUDA 12.6 and
BF16; strict checkpoint loading reported zero missing and unexpected keys;
the first real input matched the hashed FASTA and ordered test BED; and the
finite prediction and target shapes were 896 x 5,313 and 896 x 176. Preserved
provenance, the compressed smoke tensors, and their checksum manifest are at
`/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_launcher_smoke_20260826`.

Smallest next action: run the unchanged full host command documented at
handoff. That full run remains required before Figure 1 numerical results are
canonical.

## Canonical manuscript-results inventory, 2026-08-26

A read-only inventory of the current manuscript and publication artifacts was
completed on branch `publication-audit-hpc` at commit
`14fda5419a33b608ee5b47c35f8cd53e0be32700`. No model, evaluator, plot, or
figure was rerun and no scientific artifact was modified.

- **Figure 1 has no publication-valid canonical numerical source.** Its
  historical TAIR10 human-head predictions/evaluations lack a pinned model
  and reconciled evaluator provenance, and mouse-head evidence is absent.
  Manuscript values 0.026, 0.201, 0.46, all Table 1 values, Figure 1D labels,
  the four repeatedly selected human tracks, and claims based on human and
  mouse together remain ambiguous and must not be used as canonical results.
- **Figure 2A** is sourced from the strict post-cleanup 176-track checkpoint
  SHA-256 `243084606...` and its corrected 46-window held-out evaluation.
  Canonical Pearson values are mean `0.7073465899`, median `0.7245913744`,
  range `0.4753482938`--`0.8737261891`, and 10th/90th percentiles
  `0.6113147438`/`0.7770349681`. Assay means (medians) are ATAC
  `0.7137026209` (`0.7272534370`), ChIP `0.7083146936` (`0.7169156671`),
  and CAGE `0.5365768274` (`0.5339491367`). Manuscript median 0.69, range
  0.42--0.79, assay means 0.70/0.67/0.57, and Table 2 values are stale.
- **Figure 2B** is sourced from the 42-cell corrected-grid completion manifest
  SHA-256 `ae7c7249...`, which enumerates every accepted checkpoint. For
  2/4/8/16/32/64/128 tracks, canonical fine-tuned mean replicate-median
  Pearson +/- SE values are 0.6074+/-0.0112, 0.7116+/-0.0491,
  0.6748+/-0.0106, 0.6622+/-0.0370, 0.6993+/-0.0143,
  0.6936+/-0.0133, and 0.6967+/-0.0104. Linear-probe values are
  0.3800+/-0.0320, 0.4296+/-0.0323, 0.4767+/-0.0141,
  0.4515+/-0.0165, 0.4418+/-0.0084, 0.4381+/-0.0044, and
  0.4351+/-0.0037. Manuscript Table 3, the 0.70+/-0.04 two-track claim,
  the linear-probe R=0.31 claim, and the statement that peak accuracy occurs
  with one ATAC/one ChIP track are stale; the observed maximum is the
  four-track fine-tuned point, with only three subset replicates.
- **Figure 2C's fine-tuned traces** are sourced from the canonical held-out
  evaluation NPZ and provenance-bound extraction: ATAC `0.7863976722`, CAGE
  `0.4624606367`, and ChIP `0.6661485554`. The recalculated displayed
  zero-shot correlations are ATAC `0.1098684462`, CAGE `0.0682747675`, and
  ChIP `0.1579791619`, but their prediction inputs are legacy human-head
  BigWigs affected by Figure 1's unresolved model/provenance lineage. They are
  numerically reproducible from those files but are not yet publication-valid
  canonical replacements. Manuscript/panel values 0.18 -> 0.78 and ChIP 0.79
  are stale; historical Figure 2C prediction BigWigs and manually entered
  labels must not be used.
- **Figure 3** is sourced from the isolated canonical regeneration using the
  same checkpoint SHA-256 `243084606...`. Best whole-genome Pearson values
  are H3K4me3 `0.5694104037` (prediction index 48) and H3K27me3
  `0.4305610114` (index 149); mean best-target Pearson is `0.4999857076`.
  Matched-mark group medians are `0.5165012106` and `0.3427981238`.
  Figure 3B selected-track values and the complete 12-threshold retrieval
  series are recorded under `figure3_canonical_20260826`; at 0.1%, H3K4me3
  recovery is `0.0846800259` with `84.08525337`-fold enrichment, whereas
  H3K27me3 recovery and enrichment are both zero. Manuscript 0.67/0.55,
  Figure 3B literal 0.59/0.63/0.66/0.67/0.31/0.33/0.55 labels, >160-fold
  H3K4me3 enrichment, and later unproven whole-genome/TSS Pearson/Spearman
  summaries are stale. All outputs under the historical A. lyrata
  `zero_shot` root must not be used for canonical values.

The unresolved canonical ambiguity is Figure 1 and, transitively, the
zero-shot comparator traces in Figure 2C. Figure 3's regenerated numbers are
canonical, but its existing Wilcoxon tests retain the documented
related-track/pseudoreplication limitation and should not be presented as
independent biological replication. The smallest next action is manuscript
text/table/caption reconciliation using this inventory; figure regeneration
was intentionally deferred.

## Figure 3 A. lyrata canonical regeneration completed, 2026-08-26

Work resumed on branch `publication-audit-hpc` at commit
`14fda5419a33b608ee5b47c35f8cd53e0be32700`. The interrupted candidate root
`/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_canonical_20260826`
did not exist at inspection time, so it was created once with collision
protection. All historical Figure 3 artifacts remained read-only. No cluster
job, commit, push, source-data modification, or checkpoint modification was
performed.

The canonical predictions used the post-leakage-cleanup 176-track checkpoint
`full_176_subset_protocol_bf16_lr1e-4_20260727/full_176_finetuned.pth`.
Its recomputed SHA-256 is
`243084606d092a8b53426bc5a8a9457f85b420392f2f2dc33f7509a3e4468c1a`.
Training diagnostics directly identify
`tair10_targets_no_overlap/tfrecords/train-0.tfr`; held-out provenance binds
the same no-overlap dataset family, 46 test examples, and target-manifest
SHA-256 `c7c8e41c...`. Prediction strictly loaded the single 176-track head
with zero missing or unexpected keys from pinned base-model revision
`affe5713ae9017460706a44108289b13c5fee16c` on an NVIDIA H200 with BF16
support.

Pre-execution review found and repaired two launcher defects. The initial
launcher selected an eight-scaffold FASTA even though both historical
predictions and observed targets have identical 14-scaffold geometry, and its
retrieval grid substituted 0.05% for the historical 0.25% threshold. It now
uses `Alyrata_384_v1_scaffolds1_15.fa` and the exact historical grid
0.1, 0.25, 0.5, 1, 2, 2.5, 5, 7.5, 10, 15, 20, and 30%. A resumable batch
retrieval helper was added after the single-threshold wrapper proved to
rasterize the same 1,546,064 bins separately for every threshold. The helper
uses the same metric functions, refuses partial or wrong-quantile outputs,
preserved the already complete H3K4me3 0.1% result, and loaded/rank-scaled
each focal pair once for its missing thresholds.

Completed canonical outputs and validation:

- 176/176 prediction BigWigs are readable, finite, coordinate-monotonic,
  isolated under the new root, ordered exactly like the 176-row A. thaliana
  manifest, and share the exact expected 14-scaffold geometry. All 176 hashes
  verify; none equals its same-named historical prediction BigWig.
- The corrected evaluator produced the complete unique 176 x 2 grid (352
  rows). All Pearson, MSE, MAE, explained-variance, R2, and calibration values
  are finite. Each target ranking is a complete permutation of indices 0--175.
- H3K4me3 and H3K27me3 each have exactly 12 finite retrieval summaries, plus
  their precision-recall curves, ROC curves, and five BED output classes.
- The regenerated best correlation is `0.4305610114` for A. lyrata H3K27me3
  (A. thaliana prediction index 149, replacing historical top index 81) and
  `0.5694104037` for A. lyrata H3K4me3 (index 48 remains top). Mean best-target
  Pearson is `0.4999857076`, versus historical `0.6074782310`.
- Direct historical comparison found 341/352 absolute Pearson changes over
  0.01, median delta `+0.0691763779`, maximum absolute delta `0.4263628780`,
  and one changed top track. Rank Spearman correlations are 0.9494 for
  H3K27me3 and 0.9624 for H3K4me3, although 169/176 and 170/176 integer ranks
  changed, respectively.
- Figure 3A's qualitative matched-mark enrichment remains but weakens. The
  H3K27me3 focal-group median changes from `0.5050321250` to `0.3427981238`;
  H3K4me3 changes from `0.6288892658` to `0.5165012106`. One-sided Wilcoxon
  p-values remain small (`5.20e-15` and `2.08e-10`), but the existing
  track-dependence/pseudoreplication caveat still applies.
- Figure 3B's literal correlation labels are stale for regenerated whole-genome
  values. For displayed tracks H3K36me3/H3K9ac/H3K27ac/H3K4me3/H2A.Z/
  H3K27me3, the applicable matched-target regenerated correlations are
  0.4274/0.5360/0.5409/0.5694, H2A.Z 0.3168 (H3K4me3) and 0.2406
  (H3K27me3), and 0.3947, rather than the hard-coded 0.59/0.63/0.66/0.67,
  0.31/0.33, and 0.55. The plot labels must not be retained as regenerated
  whole-genome values.
- Figure 3C H3K4me3 retrieval generally weakens: at 0.1%, recovery changes
  0.1648 to 0.08468 and fold enrichment 164.74 to 84.09; most thresholds are
  lower, though recovery is slightly higher at 15% and 20%. H3K27me3 improves
  modestly from 0.25% through 10%, is nearly unchanged at 15%, and weakens at
  20--30%; AUROC is lower at every threshold for both marks. The broad
  above-random retrieval conclusion remains, but magnitudes and curves change.

The reconciled decomposition evaluated immutable historical predictions with
the corrected evaluator. Evaluator semantics account for the larger shift
(median pair delta `+0.1027180597`, 346/352 over 0.01). Holding the corrected
evaluator fixed, changing from historical predictions to the canonical
post-leakage-cleanup checkpoint gives median delta `-0.0245425461` (285/352
over 0.01). Corrected-evaluator mean best-target Pearson is `0.5282540699`
for historical predictions and `0.4999857076` for regenerated predictions.
Thus historical-to-new changes cannot be interpreted as a pure checkpoint
effect.

Commands actually executed successfully (site pytest packages were exposed by
preserving the existing `PYTHONPATH`):

- `nvidia-smi` and `singularity exec --nv enformer-pytorch.sif ...`: H200,
  PyTorch 2.7.0+cu126, CUDA available, compute capability 9.0, BF16 supported;
- `PYTHONPATH=.:${PYTHONPATH:-} .../python -m pytest -q tests/publication_readiness/test_zero_shot_evaluator.py tests/publication_readiness/test_fig3_regeneration_contract.py`:
  final focused result `8 passed`;
- `PYTHONPATH=.:${PYTHONPATH:-} .../python -m pytest -q tests/publication_readiness`:
  final result `103 passed, 3 warnings`;
- `bash revalidation/run_fig3_canonical_regeneration.sh prepare`, then
  `predict`, `evaluate`, resumed `retrieve`, and `compare`, with
  `FIG3_REGEN_ROOT` set to the canonical regeneration root;
- the corrected evaluator was additionally run on an isolated absolute-path
  copy of the historical prediction manifest to decompose evaluator and model
  effects.

Preserved provenance includes `run_identity.tsv`, input/container/code hashes,
the prepare-time and post-amendment dirty-worktree diffs, hashes for all new
and historical prediction BigWigs, evaluation/retrieval output manifests,
exact command logs, the raw pair/rank/retrieval difference tables, and
`evaluator_vs_prediction_decomposition.tsv` under the canonical root.

Unresolved issues: the checkpoint used for historical predictions remains
unproven, the historical evaluator semantics differ, Figure 3A inferential
tests do not account for related tracks, and Figure 3B labels are literal and
not tied to a declared metric scope. The smallest next action is manuscript
review: decide whether Figure 3 should be regenerated from these canonical
rankings/retrieval tables and replace Figure 3B labels with programmatically
computed, explicitly scoped correlations. No additional HPC computation is
required for that decision.

## Interrupted-session recovery: full-model controls and A. lyrata audit, 2026-08-26

Work resumed on branch `publication-audit-hpc` at commit
`14fda5419a33b608ee5b47c35f8cd53e0be32700`. No training, evaluation,
plotting, containerized scientific computation, or cluster job was launched.
Canonical publication artifacts outside the repository were inspected
read-only.

The apparent three-seed, full-176-track pretrained-versus-random control is
real rather than an incomplete aggregation artifact. For each of the six
seed/initialization combinations, the checkpoint SHA-256 was recomputed from
the approximately 1-GB checkpoint and matched both training and evaluation
provenance. Every evaluation records a strict checkpoint load with no missing
or unexpected keys, the same corrected held-out dataset hashes, 46 test
examples, 896 bins, 176 tracks, one internal Softplus, and no evaluator-side
activation. All 1,056 Pearson and 1,056 Spearman track metrics are finite and
defined. The six-row aggregate table exactly reproduces the six evaluation
summaries. Mean replicate median Pearson is `0.7104738255` for pretrained
initialization and `0.5379536847` for random initialization; the mean paired
advantage is `0.1725201408` across seeds 42, 43, and 44. This supersedes the
stale control README, `STATUS.json`, results narrative, and integrity report,
which still state that only one random replicate completed. Those documents
and their checksum manifest must be regenerated before the control is cited.

The persisted A. lyrata Figure 3 artifact set is substantially more complete
than the original repository-only audit could establish. The canonical
`zero_shot/predictions` directory contains 176/176 readable BigWigs with
identical 14-scaffold geometry. The evaluation table contains the complete
176-prediction by two-target grid (352 rows), all reported numeric metrics are
finite, both per-target rankings contain 176 unique prediction indices, and
the summary reports two targets and mean best-target Pearson
`0.6074782310`. H3K4me3 and H3K27me3 each have 12 structurally complete
retrieval-threshold summaries. Canonical prediction BigWigs tested by hash
are distinct from the corresponding `track0_finetuned` and
`track1_finetuned` outputs, so the three output families were not silently
aliased.

Figure 3 is nevertheless not yet provenance-complete. The canonical
prediction directory has no prediction manifest or launch log recording the
checkpoint path/hash, selected head, input FASTA hash, target-manifest hash,
command, code commit, or environment. Directory separation and distinct
BigWig hashes support, but do not prove, the intended A. thaliana-only model
lineage. The external evaluator that generated the artifacts parses, but its
SHA-256 (`8559bc2e...`) differs from the repository evaluator
(`ea93aafb...`) and the implementations differ materially in region and
missing-value handling. The current committed `zero_shot/eval_zero_shot.py`
still fails to parse at line 644. Therefore the persisted Figure 3 values are
structurally validated but cannot yet be regenerated from the committed
canonical code or bound cryptographically to the intended checkpoint.

Commands actually executed:

- initial combined `pytest` with the site-default Python: failed during
  collection because NumPy/Torch and repository imports were unavailable;
- recorded Enformer Conda Python `-m pytest`: failed because that environment
  did not expose `pytest` on its own import path;
- Enformer Conda Python with the site pytest package and `PYTHONPATH=.`:
  `109 passed`, with two dependency deprecation warnings and one expected
  CUDA-unavailable autocast warning;
- read-only six-run JSON/TSV/hash audit: passed for all six checkpoints,
  evaluations, metric tables, and aggregate rows;
- repository `zero_shot/eval_zero_shot.py` compilation: failed at the known
  line-644 syntax defect; repository prediction and retrieval scripts parsed;
- AST parsing of the external prediction and evaluation copies: passed;
- read-only pyBigWig/table/retrieval inspection of A. lyrata artifacts:
  passed with 176 BigWigs, 352 pair rows, two complete rankings, and 12
  thresholds for each focal mark.

Preserved artifact roots:

- `publication_controls_20260727/runs`
- `publication_controls_20260727/tables/full176_pretraining_vs_random_replicates.tsv`
- `/mnt/gs21/scratch/john7932/enformer/alyrata/zero_shot/predictions`
- `/mnt/gs21/scratch/john7932/enformer/alyrata/zero_shot/eval_zero_shot`

The smallest next action for the control experiment is to regenerate its
status, results, integrity, and checksum documents from the six accepted
runs. The smallest scientifically decisive action for Figure 3 is a
collision-protected provenance-only regeneration or a new prediction run
from the canonical 176-track checkpoint, recording immutable checkpoint,
code, manifest, FASTA, and container identities before comparing the new
BigWigs/metrics with the preserved artifacts. No existing Figure 3 output
should be overwritten.

## Canonical full-model Figure 2A and 2C regeneration, 2026-07-27

The completed 176-track BF16 fine-tuning run under
`full_176_subset_protocol_bf16_lr1e-4_20260727` is now the canonical full-data
source for Figure 2A and Figure 2C. Its held-out evaluation uses checkpoint
SHA-256
`243084606d092a8b53426bc5a8a9457f85b420392f2f2dc33f7509a3e4468c1a`,
selected at epoch 32 by the lowest finite validation Poisson NLL
(`2.0375354756479678`). The run completed cleanly at epoch 40 with BF16
autocast, no recovered overflows, and a strictly loadable all-finite FP32
checkpoint.

Figure 2A now reads the evaluator's tab-separated per-track table directly.
All 176 finite tracks were retained and the plotted median Pearson correlation
is `0.725`.

Figure 2C no longer uses the old full-model prediction BigWigs or manually
entered correlation labels. The displayed Chr4 interval lies within corrected
held-out test example 5 (zero-based), so a fail-closed extraction script
selects the three named tracks directly from the canonical evaluation NPZ.
It records hashes for the NPZ, corrected `sequences.bed`, target manifest, and
extracted table. Display-region Pearson correlations are calculated from the
plotted 25-bp representations and written to a TSV. The new fine-tuned values
are ATAC `0.7863976722`, CAGE `0.4624606367`, and ChIP `0.6661485554`.
The corresponding recalculated zero-shot values are ATAC `0.1098684462`, CAGE
`0.0682747675`, and ChIP `0.1579791619`.

Canonical regenerated outputs:

- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/full_176_subset_protocol_bf16_lr1e-4_20260727/figure2_canonical_20260727/fig2a`
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/full_176_subset_protocol_bf16_lr1e-4_20260727/figure2_canonical_20260727/fig2c`
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/full_176_subset_protocol_bf16_lr1e-4_20260727/figure2_canonical_20260727/fig2c_extraction_provenance.json`
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/full_176_subset_protocol_bf16_lr1e-4_20260727/figure2_canonical_20260727/fig2c_finetuned_heldout_tracks.tsv`

Commands actually executed:

- `python -m py_compile revalidation/extract_fig2c_heldout_tracks.py`: passed;
- `revalidation/extract_fig2c_heldout_tracks.py` against the canonical
  evaluation NPZ: passed, producing 3 × 896 track-bin rows;
- publication plotting-container Figure 2A command: passed, 176/176 rows;
- publication plotting-container Figure 2C command: passed;
- visual inspection of both PNGs: passed;
- artifact row-count, SHA-256, and provenance inspection: passed;
- `git diff --check`: passed.

No checkpoint, evaluation bundle, prior plot, BigWig, source dataset, or
existing canonical output was overwritten. No training, evaluation, genome-
wide prediction, or cluster job was launched. The smallest next action is to
review manuscript Figure 2A/2C captions against the regenerated values and,
if desired, assemble Figure 2 using the existing completed Figure 2B panel.

## Figure 2B font-path repair and regeneration, 2026-07-26

The publication plotting container initially failed while sourcing
`plots/fig1_theme.R` because that file registered `./arial.ttf` and
`./ArialBold.ttf`. Those paths were interpreted relative to the caller's
working directory, although both font files are stored beside the theme under
`plots/`.

Font registration now resolves both files relative to the sourced
`fig1_theme.R` path. This is a plotting-only path correction and does not
change data selection, statistics, aggregation, or plotted numerical values.
The exact `phytoformer-plots.sif` Figure 2B command then succeeded, retained
all 14 aggregate rows, and produced the PDF, PNG, and plotted TSV under:

`/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_grid_lr1e-4_final_20260724/final_plotting_tables/figure2b`

The only runtime message was a non-failing ggplot2 deprecation warning for
numeric `legend.position`. `git diff --check` passed. No training or
evaluation was launched.

## Corrected subset-grid reevaluation completion, 2026-07-26

Work resumed on branch `publication-audit-hpc` at commit
`631a3f52878c3088de73e990218480cffa2edf3e` after an interrupted
`--force-reevaluate --amp-mode bf16` run. Read-only artifact inspection
established that the interrupted run had successfully regenerated all 21
fine-tuned evaluations (tasks 0--20) before failing at task 21, the
two-track, replicate-1 linear probe.

The failure occurred before the task runner created an evaluation stage.
The forced-reevaluation launcher recovered the accepted linear-probe
provenance value `amp_mode=not_applicable` and incorrectly passed it as
`run_subset_task.sh --amp-mode not_applicable`. That task-runner CLI accepts
only `fp16`, `bf16`, or `off`; it derives `not_applicable` internally for
linear-probe provenance. The exact error was:

```text
Invalid AMP mode: not_applicable; expected fp16, bf16, or off
```

This was runner argument propagation, not checkpoint loading, model
construction, frozen-trunk handling, state-dict keys, activation behavior,
BF16 autocast, output paths, or evaluator overwrite behavior. The smallest
repair converts the provenance-only value back to the launcher's valid
fine-tuning AMP argument at the task-runner boundary for tasks 21--41.
A regression test now makes the harness enforce the real task-runner AMP CLI
and covers a forced linear-probe evaluation plan.

The exact evaluation-only GPU command was then executed successfully:

```bash
singularity exec --nv \
  /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif \
  ./run_subset_grid_lr1e-4_final.sh \
  --force-reevaluate \
  --amp-mode bf16
```

It reported `eligible=42`, `skipped=0`, `failed=0`. The finalizer accepted all
42 cells: 21 fine-tuned and 21 linear-probe. Every cell uses the corrected
46-window held-out test set, a hash-verified accepted checkpoint, finite
outputs, explicit CUDA BF16 autocast with FP32 metric tensors, and exactly one
internal Softplus with no evaluator-side activation. Paired model types use
identical ordered selected targets. All Pearson correlations are finite:
1,524 finite track-level values across the grid and zero undefined values.

Regenerated result/provenance paths:

- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_grid_lr1e-4_final_20260724/final_plotting_tables/completion_manifest.json`
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_grid_lr1e-4_final_20260724/final_plotting_tables/subset_cell_metrics.tsv`
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_grid_lr1e-4_final_20260724/final_plotting_tables/subset_aggregate_metrics.tsv`

Validation actually executed:

- shell syntax checks for the task runner, sequential launcher, and top-level
  runner: passed;
- canonical Enformer Python focused tests for forced reevaluation, evaluator,
  and finalization: 43 passed with three non-failing environment/deprecation
  warnings;
- production task-21 forced-reevaluation plan: passed and resolved the
  accepted checkpoint SHA-256 and evaluation command without mutation;
- production 42-cell evaluation-only GPU run: passed, 42/42 complete;
- finalizer completeness and scientific contracts: passed, 42/42 valid;
- `git diff --check`: passed.

No model was retrained. Existing evaluation stages and plotting outputs were
archived transactionally before regeneration; the earlier valid task-21
bundle remains preserved under its cell's `interrupted_evaluations`
directory. No partial current evaluation output remains. A Figure 2B plotting
attempt was interrupted before producing files; the aggregate input remains
valid and the exact plotting command is recorded in the task handoff.

## Deterministic CuBLAS probe environment, 2026-07-26

The first replacement linear-probe attempt reached its forward pass and
failed because `--deterministic` enabled PyTorch deterministic algorithms
without the CuBLAS workspace configuration required for deterministic CUDA
matrix multiplication. Depending on the caller to export that variable was
not reproducible.

Linear-probe training commands now start with
`env CUBLAS_WORKSPACE_CONFIG=:4096:8` in the Conda runtime. The container path
uses the corresponding `SINGULARITYENV_CUBLAS_WORKSPACE_CONFIG` injection so
the value is present inside the clean environment before Python starts.
Runtime preflight and the stage runtime check assert that the in-process value
is one of PyTorch's supported deterministic values (`:4096:8` or `:16:8`).
The fixed publication value, resolved command, and training provenance all
record `:4096:8`. `--deterministic` remains enabled. Fine-tuning commands and
their non-deterministic behavior are unchanged.

The current task-21 failure directory has no accepted-attempt manifest or
evaluation and remains the sole current probe archive target. The existing
forced-probe preflight/transaction logic will move it to a new unique archive
only after fine-tuned eligibility, data/model, CUDA, and CuBLAS environment
checks pass. Historical archives remain untouched.

Validation actually executed:

- shell syntax checks for all three subset workflow scripts: passed;
- canonical Enformer Python compilation of the trainer, finalizer, and focused
  test module: passed;
- focused publication-readiness tests: 38 passed, with two non-failing
  dependency deprecation warnings;
- `git diff --check`: passed;
- production-root forced-probe plan: passed without filesystem mutation; all
  21 probe-training commands begin with
  `env CUBLAS_WORKSPACE_CONFIG=:4096:8`, retain `--deterministic`, and the
  current failed task-21 directory remains the sole archive target.

No GPU training or evaluation was launched.

## Forced-probe preflight failure and transactional repair, 2026-07-26

A real `--force-rerun-linear-probes` invocation failed before its trainer
command because `revalidation/run_subset_task.sh` executed
`python -c '... assert torch.cuda.is_available() ...'` without an available
CUDA device. The top-level wrapper had already moved the current task-21 cell
and, after the launcher returned nonzero, incorrectly invoked the 42-cell
finalizer. That finalizer used the top-level default FP16 identity against the
existing BF16 fine-tuned cells, classified all 21 as invalid, and printed the
misleading zero-completion report. The JSON was not produced by the CUDA
assertion.

Read-only inspection confirmed that the named archive
`rerun_archive/tair10_targets_1_rep1_linear_probe.20260726T125502Z.4038879`
contains a preserved earlier failed task-21 attempt, including its logs,
failure marker, and provenance. The reported invocation then created a new
task-21 preflight-failure directory containing selected targets, worktree
records, resolved command, dataset validation, an empty/failed CUDA check, and
a failure marker. No trainer stdout/stderr or evaluation stage exists for that
new attempt. It also rewrote `final_plotting_tables/completion_manifest.json`
and `.tsv`; the finalizer's incomplete-grid path removes stale aggregate
tables if present. No model training or evaluation command started.

The forced-probe workflow now resolves and validates every archive target
before mutation, detects the common AMP identity recorded by the fine-tuned
cells, performs a read-only fine-tuned eligibility check, snapshots critical
fine-tuned identity files, and runs data/model/CUDA runtime preflight before
moving any probe cell. Archive moves share one batch identifier and have
rollback protection. A launcher failure returns immediately without running
the finalizer. After successful probe work, the fine-tuned snapshot and
eligibility are rechecked, and finalization uses the recorded fine-tuned AMP
mode rather than the unrelated probe invocation default.

The already preserved archives are never restored, overwritten, or treated as
current acceptance. On the next GPU-capable run, the present failed task-21
cell will be archived under a new batch name; the named historical archive
and the earlier accepted-result archive remain distinct and intact.

Validation actually executed:

- shell syntax checks for the three workflow scripts: passed;
- Python compilation for the finalizer and focused test module: passed;
- focused publication-readiness tests: 36 passed, with two non-failing
  dependency deprecation warnings;
- `git diff --check`: passed;
- production-root
  `./run_subset_grid_lr1e-4_final.sh --force-rerun-linear-probes --plan`:
  passed without filesystem mutation, showing 21 training tasks, 21 future
  evaluation placeholders, and the current failed task-21 cell as the sole
  present archive target.

No GPU training or evaluation was launched during this repair.

## Forced linear-probe rerun identity audit, 2026-07-26

The production-root `--force-rerun-linear-probes --plan` originally showed
existing checkpoint paths and hashes for tasks whose old cells were still
present. Execution would have archived those complete cell directories before
launch, but the mixed plan representation was ambiguous.

Forced-probe plan evaluation now explicitly ignores all existing acceptance
artifacts and consistently prints future placeholders:
`attempts/ACCEPTED_ATTEMPT` and `DRY_RUN_CHECKPOINT_SHA256`. This mode is
valid only for dry-run evaluation and is passed only by the forced-probe plan.
Normal planning and execution retain their existing accepted-checkpoint
resolution.

The execution ordering was reviewed and regression-tested. Each complete old
linear-probe cell—including its `accepted_attempt.tsv`, attempts, checkpoint
hash, and accepted plotting outputs—is moved intact under `rerun_archive/`
before the sequential launcher starts. Probe training runs under `set -e`; a
nonzero training or metadata-validation result terminates before a new
acceptance manifest or evaluation. A zero result is returned only after the
task runner has checked the validation-selection metadata and recomputed and
recorded the new checkpoint SHA-256. The sequential launcher then writes the
new accepted-attempt identity, and evaluation rereads that manifest and
verifies its newly generated hash sidecar. No archived path is available
through this resolution chain.

Linear-probe plan summaries and provenance no longer report the unrelated
fine-tuning `learning_rate=0.0001` or
`gradient_clip_max_norm=0.2`. They instead record probe learning rate
`0.0003`, weight decay `0.0001`, maximum steps `5000`, validation interval
`200`, and probe gradient clipping `1.0`.

Validation actually executed:

- shell syntax checks for all three subset workflow scripts: passed;
- canonical Enformer Python compilation of `finetune/eval_enformer.py`:
  passed;
- focused publication-readiness tests: 34 passed, with two non-failing
  dependency deprecation warnings;
- `git diff --check`: passed;
- real production-root
  `./run_subset_grid_lr1e-4_final.sh --force-rerun-linear-probes --plan`:
  passed without GPU work; all 21 training and 21 evaluation tasks were
  printed, every evaluation used `ACCEPTED_ATTEMPT` and
  `DRY_RUN_CHECKPOINT_SHA256`, and the six currently existing probe cells
  were reported as future archive targets.

No production files were moved or created, and no GPU training or evaluation
was launched.

## Validation-selected linear probes, 2026-07-26

Implementation began on branch `publication-audit-hpc` at commit
`ef42e75cadcfb24439454c76f36b26161a742019`.

Subset linear probes still freeze the Enformer trunk, train only the new head,
use fixed seed 42, retain learning rate `3e-4`, and have a standardized
maximum budget of 5,000 optimizer steps. Training now evaluates the
unaugmented validation split every 200 optimizer steps (and at the final
step), atomically saves the checkpoint with the lowest finite validation
Poisson NLL, and strictly restores that checkpoint before probe completion.
Test data and test metrics are not involved in checkpoint selection. The
single internal `HeadAdapterWrapper` Softplus and the downstream canonical
test evaluator were not changed.

Probe training no longer uses `itertools.cycle`, which could retain every
example from an iterable dataset. Exhaustion creates a fresh iterator.
Training TFRecord/file order uses seed-derived bounded-buffer shuffling, and
the publication command enables deterministic per-example reverse-complement
augmentation for training only. Validation and test iteration remain
unaugmented. Training and validation fail closed on nonfinite numerical
values.

Each selected probe checkpoint has machine-readable metadata containing its
selected optimizer step, validation Poisson NLL, full validation trace, seed,
maximum steps, validation interval, learning rate, weight decay, shuffle
buffer, augmentation setting, checkpoint path and SHA-256, and an explicit
record that test data was not used. The task runner validates these fields and
the checkpoint digest before accepting probe training.

The top-level `--force-rerun-linear-probes` option targets only tasks 21–41.
It archives existing linear-probe cell directories under the production
root's `rerun_archive/` before retraining and reevaluating them. It does not
select, archive, retrain, alter, or reevaluate fine-tuned tasks 0–20. Normal
resume behavior is unchanged without the flag, and plan mode makes no
filesystem changes.

CPU-safe validation actually executed:

- `bash -n revalidation/run_subset_task.sh
  revalidation/run_subsets_no_overlap_sequential.sh
  run_subset_grid_lr1e-4_final.sh`: passed;
- canonical Enformer Python `-m py_compile finetune/eval_enformer.py`: passed;
- canonical Enformer Python `-m pytest -q
  tests/publication_readiness/test_linear_probe_selection.py
  tests/publication_readiness/test_final_subset_grid.py
  tests/publication_readiness/test_manual_subset_workflow.py`: 31 passed,
  with two non-failing dependency deprecation warnings;
- `git diff --check`: passed.

No GPU training, final evaluation, Slurm job, production-output mutation, or
full-grid execution was performed. CPU tests establish control flow and
artifact identity; actual numerical stability and reproducibility on the H200
remain unverified. The smallest next action is user review followed by a
side-effect-free plan:

```bash
./run_subset_grid_lr1e-4_final.sh --force-rerun-linear-probes --plan
```

## BF16 evaluation and forced reevaluation recovery, 2026-07-25

Work resumed after an interrupted Codex session on branch
`publication-audit-hpc` at commit
`8cf4e01d1d01b22d02d05e1a54641085d541a2ab`. The interrupted session had
already partially implemented explicit CUDA BF16 evaluator autocast,
precision provenance, accepted-attempt identity checks, and a
`--force-reevaluate` path. Those changes were retained and repaired rather
than discarded.

Evaluation now uses explicit `torch.bfloat16` CUDA autocast and converts model
predictions to FP32 before validation, Poisson NLL accumulation, NumPy
storage, correlations, and saved outputs. Runtime logging and output
provenance distinguish training AMP mode from the fixed evaluation precision.

Forced reevaluation resolves the accepted seed, attempt, run directory, AMP
provenance, checkpoint, and checkpoint hash from the existing accepted
attempt and training records. It requires a valid accepted terminal state,
finite strict checkpoint evidence for fine-tuned models, a checkpoint hash
matching both the hash sidecar and training provenance, and an explicit
record that test results were not used for selection. It archives existing
evaluation stage/output paths under `interrupted_evaluations`, continues
after individual failures, and never calls training. Plan mode is read-only
and prints eligibility, identity, archive targets, and the exact resolved
evaluation command.

CPU-safe validation actually executed:

- `bash -n revalidation/run_subsets_no_overlap_sequential.sh
  revalidation/run_subset_task.sh run_subset_grid_lr1e-4_final.sh`: passed;
- `python -m py_compile` on the evaluator and two focused test modules:
  passed;
- `python -m pytest -q
  tests/publication_readiness/test_force_reevaluate.py`: 6 passed;
- canonical Enformer Python `-m pytest -q
  tests/publication_readiness/test_publication_evaluator.py`: 14 passed
  with three non-failing environment/deprecation warnings;
- canonical Enformer Python `-m pytest -q
  tests/publication_readiness/test_final_subset_grid.py
  tests/publication_readiness/test_manual_subset_workflow.py`: 24 passed;
- `git diff --check`: passed;
- real production-root `--task 13 --force-reevaluate --plan`: task 13 was
  eligible, seed 42/attempt 1 and checkpoint SHA-256
  `2ed0efc52d4208c9876099f2edf13be9fda55a90cd4df3d73b52125d4464c36c`
  were recovered and verified, and no output was changed.

The default Python lacks NumPy, so the first combined focused pytest command
failed during evaluator-test collection; the evaluator suite was then run
successfully with the canonical Enformer environment. No fine-tuning, GPU
evaluation, Slurm job, checkpoint mutation, or production-output mutation was
performed.

The recovery audit found no active prior evaluator/subset workflow process and
no temporary `.tmp`, `.temp`, `.part`, or `.nfs` files. Two `train.lock`
directories remain inside already archived interrupted-attempt directories;
they were preserved because they are historical archive contents, not active
stage locks. Existing interrupted-attempt/evaluation archives were also
preserved.

Smallest next action requiring the user is review of this implementation,
followed—only if approved—by:

```bash
./revalidation/run_subsets_no_overlap_sequential.sh --task 13 --force-reevaluate
```

## User-selectable fine-tuning AMP workflow, 2026-07-25

The user-run final subset workflow now accepts `--amp-mode fp16|bf16|off`
at the top level and propagates it through the sequential launcher and task
runner to the resolved `finetune_enformer.py` command. FP16 remains the
default. Linear-probe trainer commands are unchanged and record AMP mode as
not applicable when newly generated.

Implementation began on branch `publication-audit-hpc` at commit
`4bd6b2e6749395be60036597db3220e7bf422cbb`.

Fine-tuning AMP mode is now part of artifact identity. It is recorded in
trainer checkpoint metadata and terminal summaries; task provenance and stage
markers; attempt status and accepted-attempt metadata; cell classification;
and final completion manifests. Fine-tuned training and evaluation stages are
skipped only when the recorded mode matches the requested mode. The finalizer
validates every fine-tuned cell against the requested grid mode. Existing
linear-probe completions remain reusable because fine-tuning AMP mode does not
apply to their established protocol.

`--force-rerun` retains its prior behavior: outside plan mode it moves the
selected cell intact under the fixed root's `rerun_archive/` before execution.
Plan mode performs no moves or writes and prints task ID, model type, output
root, effective AMP mode, and fully resolved command.

Validation actually executed:

- `bash -n` on the top-level, sequential, and task runners: passed;
- `python -m py_compile` on the trainer, finalizer, and focused test module:
  passed;
- `python -m pytest -q
  tests/publication_readiness/test_final_subset_grid.py
  tests/publication_readiness/test_manual_subset_workflow.py`: 24 passed;
- real top-level task-3 BF16 and off plans: passed, with each fine-tuning
  command containing the requested `--amp-mode`;
- real task-24 BF16-requested plan: its linear-probe command retained
  `--probe-lr 3e-4`, `--probe-weight-decay 1e-4`, and no `--amp-mode`;
- `git diff --check`: passed.

The first `pytest` executable invocation failed at collection because that
entry point did not put the repository on its import path. A subsequent
`PYTHONPATH=.` invocation used an environment lacking the `pytest` module.
The successful, exact validation command was `python -m pytest` as recorded
above. No training was launched and the production output root was not
modified.

## Task-3 exhausted-seed numerical audit, 2026-07-24

Audit-only inspection of the final fixed-`1e-4` root established that task 3
is `tair10_targets_2_rep1`: four selected targets (two ATAC and two ChIP),
with parent indices `105,70,32,165` and identifiers
`SRR21456840_avg2, SRR26098090_avg3, SRR18908786_avg2,
SRR29564191_avg2`.

All three predeclared attempts first became nonfinite in model outputs while
the input and target tensors, stored model parameters, and Adam state were
finite. Loss and backward were not reached on the failing microbatch:

- seed 42: epoch 4, optimizer step 100, raw batch 88, records 174–175 of
  `train-0.tfr`;
- seed 43: epoch 3, optimizer step 84, raw batch 195, records 132–133 of
  `train-1.tfr`;
- seed 44: epoch 9, optimizer step 251, raw batch 93, records 184–185 of
  `train-0.tfr`.

Each output had exactly 3,584 nonfinite values of 7,168, equivalent to one
example's complete 896-by-4 output, but the diagnostics do not record which
batch slot was affected. The three failing record pairs and raw batch
positions differ. This rules against a single recurrent corrupt record and
supports task-specific FP16 optimization/activation instability more strongly
than a data-specific defect. It does not establish a deterministic
implementation defect.

The three attempts ran inside Slurm job `13541300`. Slurm accounting reports
`MaxRSS=5,386,484 KiB` (reported by `seff` as 5.14 GB) against 300 GB
requested RAM. Each trainer exited intentionally with status 20 after writing
`recovered_from_nonfinite`; the enclosing workflow exited 23 only because all
predeclared retries were rejected. There is no OOM, SIGKILL, or CUDA-OOM
evidence. Peak GPU allocation was not recorded by the trainer, Slurm
accounting, or preserved `nvidia-smi` snapshots, so it cannot be reported
retrospectively.

The diagnostics preserve shard path, shard-local record indices, sequence and
target SHA-256 values, seed, epoch, batch, optimizer-step count, augmentation
configuration, and summaries of the failing tensors. They do not preserve the
exact jitter/RC decisions, RNG state at failure, the augmented tensor, the
affected batch slot, or the immediate pre-failure model and optimizer state;
only an earlier validation-selected model checkpoint is retained. They are
therefore sufficient to locate and verify the raw examples, but not to
bit-for-bit reproduce the offending forward pass.

The smallest publication-defensible next action is one controlled task-3
diagnostic using BF16 (supported by the allocated H200) with the same seed,
data, LR, clipping, warmup, batch, accumulation, and stopping settings,
alongside a successful task-0 or task-1 control. If BF16 removes the failures,
make BF16 a single global fine-tuning protocol and rerun every fine-tuned cell,
including the three already completed final-root cells, for protocol
consistency. Do not add a seed, accept the rejected epoch-8 checkpoint, or
alter LR/clipping/warmup/retry count before that diagnostic. No GPU run or
production change was made in this audit.

Commands actually executed: read-only inspection with `rg`, `find`, `sed`,
`jq`, and `git`; `sacct -j 13541300 ...`; and `seff 13541300`. The attempted
read-only `jobstats 13541300` command was unavailable. Current branch is
`publication-audit-hpc` at `4bd6b2e6749395be60036597db3220e7bf422cbb`;
pre-existing worktree changes (`AGENTS.md`, `run_subset_grid.sb`) were not
modified. The preserved task-3 root is
`/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_grid_lr1e-4_final_20260724/tair10_targets_2_rep1`.

## Approved final subset-grid workflow, 2026-07-24

Task-1 seed-42 fine-tuning at base learning rate `1e-4` completed cleanly
without an unrecoverable nonfinite event. Validation selected epoch 19 at
Poisson NLL `1.466862212056699`; the stored checkpoint is finite and strictly
loadable; normal early stopping occurred at epoch 27. This is the approved
global subset fine-tuning configuration.

The top-level user entry point is:

```bash
./run_subset_grid_lr1e-4_final.sh
```

Its immutable default output root is:

```text
/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_grid_lr1e-4_final_20260724
```

Fine-tuned tasks 0–20 use base LR `1e-4`, global gradient clipping `0.2`,
625-step warmup, batch 2, accumulation 8, 60 maximum epochs, patience 8, and
`min_delta=0.001` only for early stopping. Checkpoint selection remains the
lowest finite validation Poisson NLL. Seeds `42,43,44` remain the ordered
retry protocol for genuine early numerical failures. Linear-probe tasks
21–41 retain their existing seed-42, 5,000-step, LR `3e-4`, weight-decay
`1e-4` protocol.

The final runner is scheduler-independent, runs all 42 tasks sequentially,
trains and evaluates each cell, archives interrupted attempts/evaluations
before clean retries, skips only verified complete stages, preserves rejected
attempts, and produces a root-relative completion manifest. Aggregate plotting
tables are emitted only when all 21 fine-tuned and all 21 linear-probe cells
are complete and valid. No older audit root is read automatically.

Historical root inspection is recorded in
`revalidation/HISTORICAL_SUBSET_ROOTS_20260724.md`. No historical checkpoint,
log, metadata, or evaluation output was deleted: the new root and strict
root-relative finalizer make them non-contaminating. In particular, the
successful `1e-4` task-1 pilot and prior `2e-4` task-0 evidence are preserved
but cannot satisfy final-grid completion.

CPU-safe validation performed:

- shell syntax checks for the top-level, sequential, and task runners;
- Python compilation for the trainer, retry classifier, and finalizer;
- full `--plan` expansion: exactly 42 unique tasks, 21 per model type;
- 63 predeclared fine-tune attempt commands all contained LR `1e-4` and clip
  `0.2`;
- linear-probe commands retained probe LR `3e-4`, weight decay `1e-4`, and
  5,000 steps, without fine-tune LR arguments;
- focused tests covering complete and partial mock roots, strict final-root
  isolation, both model types in aggregation, resume/archive and validated
  skip contracts, retry behavior, checkpoint selection, and accumulation.

No full-grid GPU training was launched.

## Task-1 numerical-instability diagnosis, 2026-07-24

This diagnosis used only training and validation data. No test metric was read,
computed, or used, and no experiment cell beyond task 1 and task 0 as its
control was evaluated.

All three predeclared task-1 attempts (`101,102`) first became nonfinite in
model outputs while inputs, targets, stored model parameters, and Adam state
were finite:

- seed 42: epoch 5, raw batch 211, optimizer step 146, LR `4.672e-5`;
- seed 43: epoch 3, raw batch 88, optimizer step 70, LR `2.24e-5`;
- seed 44: epoch 5, raw batch 211, optimizer step 146, LR `4.672e-5`.

The failing output tensors each contained 1,792 nonfinite values out of 3,584.
The loss and gradients were not reached for those batches. The last ten finite
pre-clipping gradient norms were:

- seed 42: `0.889,0.353,0.324,0.596,1.422,0.748,0.340,0.643,21.979,0.384`;
- seed 43: `5.042,6.465,3.186,4.406,3.769,3.631,4.296,3.382,2.954,3.272`;
- seed 44: `0.323,0.828,0.245,0.403,1.910,1.014,0.788,0.692,19.956,0.929`.

The fixed global norm clip of `0.2` was already active in these attempts and
in the proven trainer. Therefore clipping alone at the proven predeclared
threshold is empirically unstable for task 1.

Across corrected train plus validation records, each track has 465,024 target
values. Population summaries `(mean, variance, maximum, zero fraction)` are:

- task-0 track 105: `(12.043115,135.218939,64,0.00390517)`;
- task-0 track 32: `(0.281955,0.344065,32,0.00185582)`;
- task-1 track 101: `(2.806268,29.389200,64,0.07244572)`;
- task-1 track 102: `(0.500783,0.471718,32,0.00017203)`.

In the short task-1 pilot, track 101 contributed 85.5% of the summed
per-track Poisson NLL over the last microbatch at each of 196 finite optimizer
updates and exceeded track 102 at every update. This is loss-scale dominance,
but task 0 was more imbalanced (track 105 contributed 95.6%) and remained
finite in the matched control, so dominance alone does not explain the
task-specific failure.

Two isolated H200 pilots retained seed 42, FP16, the dynamic scaler, Adam,
Poisson NLL, architecture/activation, batch size 2, accumulation 8, warmup
625, jitter 3, data split, and fixed clip `0.2`. The only optimization change
was base LR `2e-4 -> 1e-4`. Both were capped at 200 optimizer steps:

- task 1 (`101,102`) completed diagnostically at epoch 7/raw batch 160 with
  six finite validation epochs (`2.3296,2.0386,1.7264,1.6926,1.6582,1.6086`);
- task 0 (`105,32`) completed diagnostically at the same boundary with six
  finite validation epochs (`13.4457,11.3924,8.0883,4.3488,3.5013,3.1815`).

Both crossed the task-1 historical failure steps 70 and 146 without an
unrecoverable nonfinite event. Each experienced four ordinary GradScaler
overflow/backoff events and ended at scale 4096; these were handled by the
proven skip-and-backoff path. Task-1 finite output maxima across 196 updates
had median 3.2261, p99 6.6021, and maximum 7.1024; task 0 had median 3.6287,
p99 16.9406, and maximum 17.2656. Task-1 gradient norms before clipping had
median 3.6135, p99 23.8921, maximum 29.0017; task 0 had median 30.4654,
p99 83.3455, maximum 87.4582.

Proposed global stabilization configuration for user review: base learning
rate `1e-4` and global gradient-norm clipping `max_norm=0.2`, identically for
every fine-tuned subset; retain the existing 625-step linear warmup and all
other settings. This is supported only through 200 optimizer steps, not a full
training completion. The full grid was not restarted.

Temporary reproducible pilot paths:

- `/tmp/phytoformer_task1_lr1e4_clip02_seed42_20260724`
- `/tmp/phytoformer_task0_lr1e4_clip02_seed42_20260724`

Production workflow behavior was not switched to the proposed LR pending user
review. The trainer gained explicit, default-preserving
`--learning-rate`/`--gradient-clip-max-norm` controls and diagnostic-only
output/target quantiles plus per-track loss reporting.

Commands actually executed for this diagnosis included read-only artifact and
configuration inspection; a CPU train+validation-only TFRecord target scan;
Python compilation; `pytest -q
tests/publication_readiness/test_training_accumulation.py` (7 passed); the two
200-step GPU commands recorded in the temporary stdout/diagnostic artifacts;
and `git diff --check`. The smallest next action, after user approval, is to
make `1e-4` and `0.2` explicit in the canonical subset runner and run one
normal task-1/task-0 gate before any grid resume.

## Predeclared numerical retry protocol

The sequential epoch-based fine-tuning workflow now predeclares ordered seeds
`42,43,44`, isolates every attempt, and rejects any nonfinite termination
before epoch 10 as `failed_early_nonfinite`. Rejected checkpoints are preserved
but cannot feed evaluation or accepted plotting outputs. A nonfinite event at
epoch 10 or later is `recovered_pass` only with a finite, strictly loadable
validation-selected checkpoint. Normal completion is `clean_pass`. At most
three attempts are made, without test metrics in retry, acceptance, or
checkpoint selection.

The audit identifies force-reruns for task 1 (`tair10_targets_1_rep2`,
termination/checkpoint epochs 5/4), task 3 (`2_rep1`, 7/6), task 4 (`2_rep2`,
3/2), and task 5 (`2_rep3`, 8/7). Task 0 (`1_rep1`, 26/23) remains eligible;
task 2 (`1_rep3`) completed cleanly. The killed task-6 output was moved intact
to `tair10_targets_4_rep1/interrupted_attempt_seed42_legacy_layout`. Nothing
was deleted; no trainer process remained; the only Slurm entry was the current
interactive allocation `13518600`.

Exact resume command:

```bash
./revalidation/run_subsets_no_overlap_sequential.sh \
  --start-task 1 --end-task 20 \
  --output-root /mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/manual_subset_grid_v1
```

Commands executed for this change: shell syntax checks; Python compilation of
the retry auditor; targeted workflow tests (12 passed); the audit command
against the current accepted root; plan-only expansion for seeds 42, 43, and
44; local process inspection; and read-only Slurm queue inspection. GPU
training and evaluation were not run.

Pilot status: **recovered_pass**. The corrected instrumented rerun preserved
and canonically evaluated its validation-selected epoch-23 checkpoint after a
later unrecoverable nonfinite model-output event. The first local rerun remains
correctly classified as `failure`; it has not been relabelled.

The subsequent direct comparison with successful full-width job `13425368`
showed that the first-boundary event was an ordinary AMP overflow at scale
65536 that the proven trainer would have passed to `GradScaler.step` and
`GradScaler.update`. The failed pilot's added diagnostic check instead
terminated before those calls. The audit trainer now preserves the proven
skip-and-backoff control flow while retaining per-parameter and
per-micro-batch diagnostics. This correction has not yet been validated by a
GPU pilot; the later rerun described below supplied that validation.

The corrected local pilot subsequently produced `recovered_pass`: epoch 23
was the run's lowest finite validation Poisson NLL (2.0602524850679482), its
finite strictly loadable checkpoint was preserved after epoch-26 model outputs
became nonfinite, and canonical evaluation completed. Before broader execution,
checkpoint saving was tightened so every fine-tuned cell saves the strictly
lowest finite validation loss observed, while the unchanged
`min_delta=0.001` applies only to early stopping. This avoids fixing any cell
to epoch 23 or omitting a smaller validation improvement below `min_delta`.

## Current pilot: two tracks, replicate 1

- Corrected no-input-overlap dataset:
  `/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap`
- Selected parent target indices: `105,32` (one ATAC and one ChIP track).
- Original run: seed 42, batch size 2, accumulation 8, 60 maximum epochs,
  validation-only early stopping with patience 8 and `min_delta=0.001`.
- Epoch 23 had the lowest logged validation Poisson loss, 2.0603. The
  training command contained only train and validation TFRecord globs and the
  training log contains no test reference. Epochs 24, 25, and 26 had validation
  losses 2.1425, 2.1044, and 2.1016.
- A nonfinite batch was skipped during epoch 26 after 100 successful batches.
  The original log did not identify whether the first nonfinite value was in
  model output or loss and did not retain example or optimizer diagnostics.
- Because this was the first skipped batch and successful-batch counting did
  not advance on a skip, the failed raw batch was batch 101: zero-based records
  200 and 201 of `train-0.tfr`. The independently validated TFRecord/BED order
  maps these to `Chr5:6094848-6209536` and
  `Chr5:24669440-24784128` (zero-based half-open target intervals).
  Their sequence SHA-256 values are
  `eb78cfc38776afaa9247ebbbb928c5ca2b78a0a388ec7c85501149d9f7401cbc`
  and
  `e3762f28d58a7fcf906233fe59de42b862684542d09d1554205e564798d4fc22`;
  target-buffer SHA-256 values are
  `242605ad0bb584de5dd68d7ea547877546dda2d1ee05c217b2e17bd076fc9c34`
  and
  `03c45521a2e7b09600b026bc264ebcbe71115ad37319c9b042d75fc5f828565e`.
  Direct inspection confirms finite selected targets for both records. Thus
  the original evidence rules out stored inputs and targets, but cannot
  distinguish model-output nonfiniteness from loss computation.
- The original run was interrupted later and has exit status 130. It must not
  be treated as a completed pilot.

## Preserved epoch-23 checkpoint

- Preserved path:
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/pilot_epoch23_preserved_20260724/tair10_targets_1_rep1_finetuned_epoch23.pth`
- SHA-256:
  `450ebcff1e64d1e7b4cb598f3df23cc6932098713103196bb844a6ffb3a89ee0`
- Structural inspection: an ordered state dictionary with 572 tensors,
  481,132,362 parameters, a two-output adapter, and no nonfinite floating
  tensors.
- Canonical evaluation Slurm job: `13511679`, completed with exit status 0.
- Strict load: succeeded with zero missing and zero unexpected keys against
  pinned base revision `affe5713ae9017460706a44108289b13c5fee16c`.
- Evaluation inputs: only corrected `test-0.tfr`, 46 examples, 896 bins, two
  selected tracks, reverse-complement test-time averaging, one internal
  Softplus activation.
- Results: mean Pearson 0.6341124624; mean Spearman 0.6943158559; mean full
  Poisson NLL 2.0323755820. ATAC Pearson 0.7685212493; ChIP Pearson
  0.4997036755. No correlation was undefined.
- Evaluation/provenance:
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/pilot_epoch23_preserved_20260724/publication_eval`

These test results were produced only after the epoch-23 checkpoint was fixed
from validation history. They were not used for checkpoint selection.

## Numerical diagnostics and manual rerun

### Failed local pilot, 2026-07-24

The local task-0 pilot under
`/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/pilot_rerun_seed42_20260724`
terminated at epoch 1, raw batch 8, before global optimizer step 1. Inputs,
targets, model outputs, and FP32 Poisson loss were finite. The accumulated
gradient norm was nonfinite after AMP unscaling. The initial GradScaler scale
was 65536. No validation-selected checkpoint existed, recovery verification
therefore failed closed, and the run returned exit 22 with status `failure`.
There is no checkpoint and no evaluation or pilot classification. It must not
be relabelled `recovered_pass`.

Raw batch 8 contained `train-0.tfr` records 14 and 15, mapping in the verified
TFRecord/BED order to zero-based half-open target intervals
`Chr3:5724928-5839616` and `Chr2:4985216-5099904`. Their selected two-track
targets are finite. The existing artifact did not record individual gradient
names and inspected only at the accumulation boundary, so it cannot establish
which of micro-batches 1–8 first introduced overflow.

Code audit of the executed version established:

- every micro-batch used `scaler.scale(loss / 8).backward()`;
- the first eight micro-batches all had size 2, so the accumulated gradient is
  the mean over the effective batch of 16;
- `scaler.unscale_(optimizer)` occurred once at the boundary;
- the reported scalar norm was based on unscaled gradients;
- however, `clip_grad_norm_` both computed and applied clipping before the code
  checked whether that norm was finite;
- no individual gradient or per-micro-batch gradient state was recorded;
- `scaler.step`, `scaler.update`, and `zero_grad` were not reached after the
  detected failure.

The first failure is now attributed to the audit policy intercepting AMP's
normal recovery path. The affected parameters and exact first offending
micro-batch remain unknown until the corrected GPU pilot records the enhanced
diagnostics.

The trainer now supports FP16/BF16/off autocast modes, explicit scaler
parameters, per-micro-batch gradient inspection, controlled TFRecord-file
ordering, and diagnostic truncation by optimizer step. Individual affected
gradients are inspected without mutation and report parameter name, shape,
dtype, NaN/+Inf/-Inf counts, finite maximum absolute value, scaling state, and
first observed accumulation micro-batch. Boundary order is now unscale,
inspect, then either normal clipping/update or the proven overflow path:
`scaler.step` skips Adam, `scaler.update` backs off, gradients are cleared, and
training continues. The full set of micro-batch identities in the accumulation
group is recorded.

An isolated AMP overflow is not a training failure. The fixed audit policy
fails after eight consecutive overflowed boundaries or if the post-backoff
scale reaches 1.0. A finite update resets the consecutive count. Nonfinite
outputs/loss, nonfinite gradients without AMP, inconsistent scaler/gradient
state, and other unrecoverable numerical conditions remain terminal. The
existing `fail` and `recover-last-good` policies apply only after such an
unrecoverable event.

The first manual diagnostic command is:

```bash
./revalidation/run_amp_pilot_diagnostic.sh --variant fp16-current-reproduce
```

Its output directory is:

```text
/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/pilot_amp_diagnostics_20260724/fp16-current-reproduce
```

This short run reproduces the same first eight sequential micro-batches and
does not create or approve a scientific checkpoint. Lower-scale FP16,
short dynamic FP16, FP32, BF16, and reversed-file-order variants are prepared
in `revalidation/run_amp_pilot_diagnostic.sh`.

`finetune/finetune_enformer.py` fails explicitly at the first nonfinite stage
among inputs, targets, model outputs, loss, gradients, or validation analogues.
Its JSONL record includes the TFRecord path and zero-based record index for each
example, sequence and target SHA-256 hashes, tensor summaries, epoch and raw
batch, learning rate, accumulation state, global optimizer step, unscaled
gradient norm, clipping threshold, AMP scaler state, and model/optimizer state
inspection when output or loss first becomes nonfinite.

Explicit policies are available:

- `fail`: no recovery; terminal status is nonzero.
- `recover-last-good`: stop immediately, perform no further optimizer step,
  verify the most recent validation-selected pre-event checkpoint by strict
  load, finite stored tensors, metadata, and SHA-256, then return distinct
  status 20 and mark `recovered_from_nonfinite`.

The publication subset workflow uses `recover-last-good`. Recovery never
creates an ordinary clean completion marker. It may be canonically evaluated,
and is classified `recovered_pass` only after evaluation succeeds. A run with
no nonfinite event is `clean_pass` only after both training and canonical
evaluation succeed.

At the single read-only scheduler inspection on 2026-07-24:

- `13511681_0` was `PENDING (Priority)`;
- `13511683_0` was `PENDING (Dependency)`.

Codex did not cancel, submit, or wait for another job in the manual-workflow
task. If the user elects to cancel both old jobs, the exact command is:

```bash
scancel 13511681 13511683
```

The manual pilot command from the repository root is:

```bash
./revalidation/run_local_two_track_pilot.sh
```

Its stable output root is:

```text
/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/pilot_rerun_seed42_amp_recovery_20260724
```

The runner requires the corrected dataset and pinned base model, checks CUDA
directly, and does not require Slurm variables. Optional Slurm identifiers are
recorded only when already present. It retains separate stdout/stderr, resolved
commands, Git/environment/GPU provenance, input hashes, split validation,
selected metadata, epoch metrics, diagnostics, checkpoint metadata/hash,
canonical evaluator outputs, final status, and machine-readable markers.

The local grid launcher is
`revalidation/run_subsets_no_overlap_sequential.sh`. It supports one task, an
inclusive range, or all tasks 0–41; has plan-only mode; isolates model types and
cells; acquires per-stage locks; verifies completion before skipping; refuses
partial output reuse; requires usable checkpoints; and invokes the canonical
strict evaluator. Full-grid execution remains prohibited until the manual
pilot output has been inspected and approved.

## Commands actually executed

- Before the remaining-grid launch attempt, inspected the trainer and local
  orchestration gates, confirmed 82 planned train/evaluate stages for tasks
  1–41, and ran the targeted CPU-safe suite (34 passed, 3
  dependency/CUDA-disabled warnings). CUDA visibility was checked directly:
  `torch.cuda.is_available()` was false and the device count was zero.
  Therefore no remaining training/evaluation process was launched and no
  partial experiment directory was created. The smallest next action is to run
  the prepared tasks 1–41 command from an interactive GPU allocation.
- For the AMP-control-flow correction: Python and shell syntax checks;
  `/mnt/home/john7932/anaconda3/envs/enformer/bin/python -m pytest -q
  tests/publication_readiness/test_training_accumulation.py
  tests/publication_readiness/test_publication_evaluator.py
  tests/publication_readiness/test_subset_dataset_validation.py
  tests/publication_readiness/test_manual_subset_workflow.py` (33 passed,
  3 dependency/CUDA-disabled warnings);
  task-0 train/evaluate plan mode using an output path containing spaces; and
  `git diff --check`. No GPU training or scheduler command was run.
- Repository/status/path and run-artifact inspection with `rg`, `find`, `sed`,
  `tail`, `git status`, and `git rev-parse`.
- `sha256sum` on the original and preserved checkpoint.
- CPU `torch.load(..., weights_only=True)` structural and finite-value
  inspection of the checkpoint.
- `python3 -m py_compile finetune/finetune_enformer.py
  revalidation/evaluate_publication_checkpoint.py`
- `bash -n revalidation/run_subset_task.sh
  revalidation/slurm/eval_preserved_epoch23_pilot.sb
  revalidation/slurm/train_subsets_no_overlap_array.sb`
- `/mnt/home/john7932/anaconda3/envs/enformer/bin/python -m pytest -q
  tests/publication_readiness/test_training_accumulation.py
  tests/publication_readiness/test_publication_evaluator.py`:
  18 passed, 3 warnings.
- Dry runs of task 0 training and evaluation through
  `revalidation/run_subset_task.sh`.
- Submitted only jobs `13511679`, `13511681_0`, and `13511683_0`.
- Read the current state of the two pre-existing pending jobs once; no job was
  submitted, cancelled, or waited on during the manual-workflow update.
- Ran shell and Python syntax checks for the manual runner, grid launcher,
  pilot wrapper, trainer, probe trainer/evaluator, and canonical evaluator.
- Ran task-0 and full-grid plan modes without GPU execution. The full plan
  resolved exactly 84 stage commands (train plus evaluate for 42 tasks),
  including an output-root path containing spaces.
- Final targeted test command:
  `/mnt/home/john7932/anaconda3/envs/enformer/bin/python -m pytest -q
  tests/publication_readiness/test_training_accumulation.py
  tests/publication_readiness/test_publication_evaluator.py
  tests/publication_readiness/test_subset_dataset_validation.py
  tests/publication_readiness/test_manual_subset_workflow.py`: 28 passed, 3
  dependency/CUDA-disabled warnings.
- Final `bash -n`, `python3 -m py_compile`, task-0 plan, and
  `git diff --check` all completed successfully.
- Repository hygiene inspection found no staged files, no generated file over
  10 MB under `revalidation/` or `tests/publication_readiness/`, and no
  checkpoint, log, dataset, or secret staged. `AGENTS.md` remains a pre-existing
  user modification and is not part of the proposed audit commit.

## Manual-workflow changed files

- `finetune/training_utils.py`: explicit, CPU-testable consecutive-overflow and
  minimum-scale failure state.
- `finetune/finetune_enformer.py`: stage-specific diagnostics, atomic
  validation-selected checkpoints, explicit fail/recover policies, strict and
  finite checkpoint verification, proven GradScaler skip/backoff behavior,
  per-micro-batch overflow attribution, epoch metrics, and terminal JSON
  status.
- `finetune/eval_enformer.py`: pinned base-model support and fail-closed,
  finite, strictly reloaded linear-probe training.
- `revalidation/evaluate_publication_checkpoint.py`: caller-supplied auditable
  checkpoint-selection statement instead of an incorrect hard-coded epoch.
- `revalidation/run_subset_task.sh`: scheduler-independent single-cell
  train/evaluate runner, locks, provenance, hashes, logs, markers, checkpoint
  gates, and canonical evaluation.
- `revalidation/run_subsets_no_overlap_sequential.sh`: one-cell, range, full,
  and plan modes with clean/recovered/failure classification.
- `revalidation/run_local_two_track_pilot.sh`: fixed task-0 manual GPU pilot
  wrapper and stable output handoff.
- `revalidation/MANUAL_GPU_WORKFLOW.md`: user commands, recovery policy,
  outputs, and pilot gate.
- `tests/publication_readiness/test_manual_subset_workflow.py`: static
  publication-workflow contract tests.
- `revalidation/slurm/eval_preserved_epoch23_pilot.sb`: retained provenance for
  the already completed epoch-23 canonical evaluation; it is not used by the
  manual pilot.
- `PUBLICATION_STATUS.md`: publication state, preserved epoch-23 result,
  pending-job state, manual workflow, validation, and next action.
- `revalidation/run_amp_pilot_diagnostic.sh`: GPU-user-run, one-update/short
  numerical matrix with exact reproduction, lower-scale FP16, short dynamic
  FP16, FP32, BF16, and reordered-input variants.

### Validation after failed-pilot investigation

- Inspected the failed pilot diagnostics, separate stdout/stderr, resolved
  command, provenance, training summary, and failure marker read-only.
- Verified raw batch-8 TFRecord identities, BED coordinates, hashes, and finite
  selected-target statistics using CPU-only reads.
- Planned all six AMP diagnostic variants using `--plan`; no GPU execution or
  output directory creation occurred.
- `bash -n` passed for the AMP diagnostic runner and all local publication
  launchers.
- `python3 -m py_compile` passed for the fine-tuner, probe/evaluator, and
  canonical evaluator.
- Targeted CPU-safe tests: 30 passed, 3 dependency/CUDA-disabled warnings.
- A CPU GradScaler construction confirmed the expected scaler state keys for
  scale, growth/backoff factors, growth interval, and growth tracker.
- Final `git diff --check` passed. No file is staged and no generated file over
  10 MB was found under `revalidation/` or `tests/publication_readiness/`.

## Unresolved and next action

In a usable interactive GPU allocation, the user should first run only
`./revalidation/run_amp_pilot_diagnostic.sh --variant
fp16-current-reproduce`, then provide Codex its output directory. Codex must
identify the first affected parameter and micro-batch before selecting the
next numerical-only diagnostic. Do not rerun the full pilot, approve the pilot,
or run any other experiment cell until the numerical failure is understood.
Do not mark the pilot passed solely because epoch 23 or any recovered
checkpoint evaluates well.
# Figure 1 human-Enformer canonical regeneration prepared (2026-08-26)

The canonical Figure 1 / Figure 2C zero-shot regeneration is prepared but has
not yet been executed.  The scientifically fixed evaluation unit is the 46
held-out windows in the post-cleanup
`tair10_targets_no_overlap/tfrecords/test-0.tfr`, not genome-wide bins.  This
gives 41,216 values per track and 5,313 human-head channels x 176 plant targets
= 935,088 Pearson and Spearman pairs.  Direct TFRecord inference also avoids a
window-phase mismatch between the audited examples and genome tiling.

New collision-refusing code:

- `revalidation/regenerate_fig1_human_zero_shot.py` strictly reloads the pinned
  pretrained state dict; checks its expected SHA-256; validates all 46 TFRecord
  sequences byte-for-byte against the hashed TAIR10 FASTA and ordered test BED;
  retains the complete float32 prediction and target tensors; treats constant
  columns as undefined; refuses vector-length mismatch; writes the complete
  Pearson/Spearman table and matrices, per-target best matches, Figure 2C
  best-match track identities and region tables, provenance, and output hashes.
- `revalidation/run_fig1_human_zero_shot.sh` pins the snapshot, dataset, FASTA,
  container, precision, and command and refuses an existing output root.
- `tests/publication_readiness/test_fig1_human_zero_shot.py` independently
  checks the matrix orientation and Pearson/Spearman calculations with SciPy,
  constant handling, length mismatch failure, and Figure 2C region selection.

Pinned human checkpoint:
`/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c/pytorch_model.bin`,
SHA-256 `99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c`.
This is the immutable pretrained human Enformer, not the leakage-cleaned
A. thaliana fine-tuned checkpoint used for Figure 3.

Commands actually run:

- focused: `PYTHONPATH=.:${PYTHONPATH:-} /mnt/home/john7932/anaconda3/envs/enformer/bin/python -m pytest -q tests/publication_readiness/test_fig1_human_zero_shot.py tests/publication_readiness/test_zero_shot_evaluator.py`
  -> `7 passed in 1.38s`;
- complete: `PYTHONPATH=.:${PYTHONPATH:-} /mnt/home/john7932/anaconda3/envs/enformer/bin/python -m pytest -q tests/publication_readiness`
  -> `106 passed, 3 warnings in 30.29s`;
- `nvidia-smi` is unavailable in the agent sandbox (`couldn't communicate with
  the NVIDIA driver`); the regeneration itself requires and verifies an H200;
- container execution is likewise unavailable in the restricted agent sandbox.

Smallest next action: from an H200 allocation, run
`FIG1_REGEN_ROOT=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826 bash revalidation/run_fig1_human_zero_shot.sh`.
That root was confirmed absent immediately before handoff.  Do not use it if it
has since appeared; choose a new collision-protected name.  Canonical numerical
values and historical comparisons remain pending this run.  Historical
`/mnt/gs21/scratch/john7932/enformer/athaliana/zeroshot` and the three legacy
Figure 2C comparators (`ENCFF133IZI`, `ENCFF006FZE`, `ENCFF967TSR`) remain
preserved and noncanonical.

## Figure 1 container runtime compatibility repair (2026-08-26)

The first host launch stopped before creating the collision-protected output
root when the immutable SIF's `tfrecord==1.14.6` imported its generated
`example_pb2.py`. The image contains `protobuf==3.19.6`, which does not
provide `google.protobuf.internal.builder`, so no inference or scientific
output was produced.

The launcher now installs only the universal, hash-pinned
`protobuf==3.20.3` wheel into an external Figure 1 runtime overlay and runs
with `PYTHONNOUSERSITE=1` and that overlay first on `PYTHONPATH`. It verifies
both `protobuf==3.20.3` and the unchanged SIF package `tfrecord==1.14.6`
before requesting a GPU. The scientific runner records both resolved package
versions and the path and SHA-256 of
`revalidation/fig1_runtime_requirements.txt` in `provenance.json`. This
changes no model, checkpoint, input, precision, evaluation, or output schema.

Validation actually run after the repair:

- `bash -n revalidation/run_fig1_human_zero_shot.sh`: passed;
- focused Figure 1 plus canonical zero-shot evaluator CPU-safe tests:
  `9 passed in 2.34s`;
- `python -m py_compile revalidation/regenerate_fig1_human_zero_shot.py`:
  passed;
- final `git diff --check`: passed;
- direct container import without the overlay could not be rerun in the agent
  sandbox because its Singularity installation cannot perform unprivileged
  SIF extraction; host environment validation remains required.

The canonical output root remained absent at inspection. The smallest next
action remains the single documented host launcher command; it performs the
short compatibility preflight before beginning the H200 run and refuses an
existing output root.

## Frozen-preprocessing linear-probe forensic audit (2026-08-29)

Branch/HEAD inspected: `publication-audit-hpc` at
`668dd8ab58a08bdd6418ef7dc752f435510c3e73`. This was an audit-only task: no
code, model, TFRecord, result table, or figure was changed or regenerated.

The current 21 probes and the corrected July 2026 grid used the same probe
training implementation and arguments: original pinned mammalian Enformer,
3072-to-T linear head plus Softplus, frozen/eval trunk, FP32 AdamW at 3e-4 and
weight decay 1e-4, batch 2, 5000 steps, deterministic bounded shuffle, training
reverse complement, validation every 200 steps, and validation-loss checkpoint
selection. Historical training provenance hashes the executed code as
`6751b196...`; current code is `93df139d...`, whose diff affects strict loading
for the unrelated fine-tuned mode and added summary fields, not probe training.
Both use the same strict publication evaluator and the same base weights SHA
`99b09d60...`. The September 2025 legacy outputs predate validation selection,
shuffle, and training RC and used per-subset 492/47/46 TFRecords; they are not a
matched comparator.

All 21 current subset accession lists and order exactly match both the July
2026 manifests and the legacy per-subset target manifests. Labels 2--128 mean
total tracks; source subset names encode 1--64 per assay, with equal ATAC and
ChIP counts and no CAGE. Parent indices differ from subset-local row indices as
intended; current evaluation provenance records the correct parent indices.

A read-only decode of every old/new TFRecord established identical record and
sequence order for 565 windows (473/46/46) and quantified the preprocessing
change. Old/new pooled Pearson was 0.7822 for ATAC, 0.9853 for CAGE, and 0.9323
for ChIP. Median per-track variance ratios (new/old) were 6.43 ATAC, 0.883 CAGE,
and 2287.94 ChIP. ChIP mean changed 0.5164 to 32.2205 and ATAC mean 24.3761 to
32.3760; zero fractions were unchanged. This follows the manifest change from
mixed historical hard clips/scales/statistics (notably ChIP mean/scale2/hard32)
to sum/scale1/assay soft clips.

All 21 current checkpoints selected optimizer step 5000; 19/21 validation
traces decreased at every recorded point and the other two attained their best
value at 5000. No nonfinite/failed evaluation entered the aggregate. All 21
current per-track TSVs reproduce their summary mean/median exactly, every track
has defined Pearson, and the final Figure 2B SHA manifest passes. The plotted
statistic is the arithmetic mean of the three run-level median per-track
Pearsons with sample-SD/sqrt(3) SE.

Conclusion: no evidence supports a current implementation, subset, checkpoint,
metric, or plotting bug relative to the matched July 2026 grid. The best-supported
cause is the target preprocessing change interacting with a now-underbudgeted
fixed probe optimization schedule; target-scale/nonlinear-transform changes may
also alter Pearson directly. The current measurements are valid for the stated
5000-step protocol but should not be interpreted as converged probe capacity.
Smallest confirmatory action, not executed: one 16-total-track replicate using
one frozen feature cache and identical initialization, trained against matched
old versus new targets while extending only the optimization budget (and
recording a target-scale-aware LR comparison).
## Full-176 second forensic audit, 2026-08-29

- Audit performed on branch `publication-audit-hpc` at commit
  `668dd8ab58a08bdd6418ef7dc752f435510c3e73`. Existing dirty-worktree
  changes and all model/data/evaluation artifacts were preserved. No training,
  inference, cluster job, scientific-output modification, deletion, or
  canonical-designation change was performed.
- The current canonical run is
  `/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100`;
  its FP16/Adam-`2e-4` checkpoint was validation-selected at epoch 66
  (Poisson NLL `8.3791`) and training stopped at epoch 74. The matched-subset
  control is
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/full_176_matched_subset_bf16_lr1e-4`;
  its BF16/Adam-`1e-4` checkpoint was validation-selected at epoch 45
  (`9.5995127222`) and training stopped cleanly at epoch 53.
- Hash/provenance inspection confirmed identical dataset
  `dataset_403c3e65774b1253`, ordered 176-target manifest, 473/46/46 windows,
  train/valid/test TFRecords, geometry, base Enformer revision/weights, and
  held-out evaluator. The substantive training differences are FP16 autocast
  plus dynamic GradScaler versus BF16 autocast without a scaler, base LR
  `2e-4` versus `1e-4`, historical skip-on-nonfinite behavior versus current
  fail-closed/recover-last-good diagnostics, and historical checkpoint
  improvement coupled to `min_delta` versus strict lowest-finite checkpoint
  selection. Batch 2, accumulation 8, Adam/no weight decay, warmup 625, clip
  0.2, scheduler, patience, augmentations, seed, and loss are matched.
- Existing held-out outputs show canonical versus matched-subset mean Pearson
  `0.7372829225` versus `0.6621030168`, median Pearson `0.7487221062` versus
  `0.6801000535`, mean Spearman `0.7069162977` versus `0.6572886570`, median
  Spearman `0.7219973701` versus `0.6704367742`, and Poisson NLL
  `8.2835867407` versus `9.2648009253`. The canonical Pearson and Spearman are
  higher for every one of 176 tracks; mean Pearson advantages are `0.053756`
  ATAC, `0.108332` CAGE, and `0.086847` ChIP.
- The canonical log contains two early skipped NaN/Inf-loss batches but then
  converged normally; its historical trainer did not preserve scaler scales or
  skipped scaler-step counts. The matched BF16 run recorded 1,590 successful
  optimizer updates, zero overflows/recoveries, finite checkpoints, and normal
  early stopping. Earlier July FP16 subset failures were genuine nonfinite
  model-output events, while later BF16 grids completed cleanly, but no
  controlled precision-only experiment establishes BF16 as the causal fix.
- Model retention is supported without test-driven selection: the canonical
  recipe/run was established before the matched control completed, and its
  validation-selected loss is lower by `1.2204127` (12.7% relative to the
  control). Precision and LR are confounded, so the audit attributes the
  poorer control to the combined recipe, with the halved LR/optimization path
  the best-supported contributor, not to BF16 alone.
- The isolated `revalidation/linear_probe_optimization_study/` remains
  appropriate unchanged. Full-model BF16 behavior does not justify changing
  an FP32 frozen-trunk linear-head study; its `1e-4,3e-4,1e-3` grid, 40,000-step
  ceiling, validation-only selection, and cached-feature design still isolate
  the known probe undertraining question.
- Read-only commands actually executed included `rg`, `find`, `sed`, `git`,
  `sha256sum`, and Python parsing of logs, JSONL diagnostics, metadata, and
  per-track TSVs. No evaluator rerun was needed because complete, hashable
  outputs from the same evaluator already existed. Smallest next action:
  retain the canonical full model and, when approved, run the already prepared
  linear-probe optimization study without alteration.

## Figure 2c shared-test-locus selection, 2026-08-31

- Branch/HEAD: `publication-audit-hpc` at
  `a314a046237d4cf322d58ae98cc9b628ef39fd89` (dirty scientific-publication
  worktree preserved).
- The assay-global plant targets and their whole-test rank-1 human channels
  remained fixed. A deterministic scan evaluated all 35,788 phase-matched
  15-kb windows contained in the 46 canonical test target intervals; 22,865
  passed an observed-only information filter.
- The predeclared joint score was maximum IQR-normalized absolute local/global
  zero-shot-R deviation plus 0.25 times the mean normalized deviation. It did
  not use fine-tuned R. The rank-1 shared locus is canonical test record 8,
  `Chr2:681968-696968`, inside target interval `Chr2:648576-763264`.
- Local/global zero-shot R is ATAC `0.345758/0.395599`, CAGE
  `0.073970/0.105846`, and ChIP `0.418302/0.411993`; the respective local-R
  percentiles are `81.15`, `36.95`, and `99.13`. The ChIP percentile is high,
  but its local R differs from global by only `0.00631`. Constraining all three
  assays to the 10th-90th percentiles gives a best candidate at joint rank 783
  and understates ChIP by `0.18842`, so the minimax/global-fidelity winner was
  retained and the trade-off is explicit in the audit.
- Full ranked results and the top 50 are under
  `revalidation/figure2_publication/shared_locus_audit_20260831_final_v2/`;
  canonical source data are under
  `revalidation/figure2_publication/canonical_fig2c_shared_locus_20260831_v2/`.
  The prior figure/pipeline snapshot remains at
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831.pre_shared_locus_selection`.
- Final vector/raster inspection artifacts are under
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_shared_locus_final_v3`.
  Figure 2a/2b source tables and SVG panels are byte-identical to the prior
  output. The Figure 2 workflow, SHA manifests, Python compilation, shell
  syntax, `git diff --check`, PDF/SVG font/vector checks, and visual PNG
  inspection passed. The final PDF is 182.739 x 149.225 mm, contains embedded
  Arial/Arial Bold, and contains no raster images; the SVG contains editable
  text and vector polygons.
- Commands actually executed: the shared-locus Python scanner; canonical
  Figure 2c data builder; `bash revalidation/figure2_publication/run_figure2.sh`;
  SHA-256 verification for audit/source/figure outputs; Python `py_compile`;
  `bash -n`; `git diff --check`; and visual inspection of `Fig2.png`.
- No training or model inference was run. The first render attempt stopped
  before artwork generation because the R plot retained stale old-locus
  constants; that partial collision-protected output remains preserved at
  `.../figure2_publication_20260831_shared_locus_final`. The final dynamic
  shared-coordinate renderer is fail-closed against assay-coordinate mismatch.

## Figure 2c preferred Chr4 restoration, 2026-08-31

- At the user's explicit direction, the publication-canonical Figure 2c was
  restored to the preserved earlier-today panel at held-out test record 5,
  `Chr4:14310000-14325000` (119 bins). The subsequently generated shared-locus
  alternatives remain preserved and were not deleted.
- Restored plant/human pairs are ATAC `SRR12362023_avg4` / `ENCFF133IZI`,
  CAGE `SRR10881981_avg3` / `ENCFF006FZE`, and ChIP
  `SRR31357470_avg2` / `ENCFF967TSR`. Displayed zero-shot/fine-tuned Pearson R
  values are respectively `0.077670344/0.960311368`,
  `0.108935276/0.739291171`, and `0.195296035/0.831215964`.
- The restored output is
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final`.
  Its `Fig2.svg` SHA-256 is
  `acbd108fd0cbac1c4d966c1af7b2d73dbf3a0db2523aea15ea1f71d95f8b5001`,
  exactly matching the preserved pre-best-match SVG. Figure 2a/2b source
  tables and panel SVGs are also byte-identical to that preserved version.
- `FIG2_RESULTS_DATA_SUMMARY.md` and `.tsv` were written alongside the figure
  from the existing full-model summary, converged-probe subset aggregate,
  Figure 2c provenance contract, and audited local-correlation table. No model
  training, inference, track selection, or new scientific analysis occurred.
- Commands actually run: publication preparation/rendering/validation through
  `bash revalidation/figure2_publication/run_figure2.sh`; the source-backed
  summary writer; SHA-256 manifest regeneration/check; Python compilation;
  shell syntax; `git diff --check`; byte-level panel/source comparisons; and
  visual inspection of the final PNG. All passed. The output remains fully
  vector in SVG/PDF with embedded Arial and no raster panels.

## Figure 2c canonical-TFRecord recheck and vertical-edge polish, 2026-08-31

- Independently decoded canonical dataset `dataset_403c3e65774b1253`,
  `tfrecords/test-0.tfr` record 5 (TFRecord SHA-256
  `04f30a43dad957dff541cb68055a4a637db653c5f70bfd9d96e4edf6d8f7bfc0`).
  For all three displayed targets and all 119 bins, plotted observed values
  equal the decoded canonical float16 targets exactly (`max_abs=0`), plotted
  fine-tuned values equal the canonical RC-TTA archive exactly, and plotted
  zero-shot values equal the provenance-complete human tensor exactly.
- Independently recomputed displayed R values are ATAC
  `0.0776703437014085/0.9603113683760413`, CAGE
  `0.10893527622141921/0.7392911714580331`, and ChIP
  `0.1952960348411336/0.8312159637299038` for zero-shot/fine-tuned.
- SVG inspection established that the faint coloured side hairlines were not
  axes or strokes: all nine signal polygons already had `stroke:none`; the
  marks were anti-aliasing at the mandatory vertical polygon closures. The R
  renderer now covers only those closures with two 0.5-pt white vector
  segments per track while preserving each lower horizontal baseline and all
  signal vertices/values. Validation requires exactly 18 masks.
- Final output:
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v2`.
  The complete scientific/vector validator, visual PNG inspection, SHA-256
  manifest, Python compilation, shell syntax, and `git diff --check` passed.
  Figure 2a/2b and every source-data value remain unchanged.

## Nature Plants Figure 2 frozen canonical for submission, 2026-08-31

- **CANONICAL/FROZEN:**
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v2`.
- Machine-readable authority:
  `revalidation/figure2_publication/CANONICAL_NATURE_PLANTS_FIG2.json`;
  human marker: `CANONICAL_NATURE_PLANTS_FIG2.md`. The same designation is
  recorded at the top of `PUBLICATION_AUDIT.md` and in
  `PUBLICATION_PATHS.local.yaml`.
- The canonical contract binds the dataset, full-model checkpoint/evaluation,
  converged subset/probe results, Figure 2c test record and track identities,
  final artwork, source tables, validation report, exact script hashes, and
  explicit list of historical noncanonical alternatives.
- The output directory contains source-backed
  `FIG2_RESULTS_DATA_SUMMARY.md/.tsv`, a complete checksum manifest, and a copy
  of the canonical marker. Files were made read-only after final checksum
  verification; the generation workflow also refuses an existing output root.
- This canonical designation may be changed only by a new explicit audited
  canonicalization record. No historical Figure 2 directory is acceptable for
  Nature Plants submission or manuscript values.
- Final freeze verification passed with canonical-contract SHA-256
  `da967b4115a76bb9408b748f0609b423c3a02819879af4d87ae5c2751034910a`.
  The canonical root is mode `dr-xr-xr-x`; final artwork, source tables,
  summaries, markers, and manifests are mode `-r--r--r--`. The adjacent pointer
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/NATURE_PLANTS_FIG2_CANONICAL.txt`
  has SHA-256
  `291200374deb3d1ad23e10b687b25ecc8732f6b84b7ac8cdc12a3ea58399fe19`.
  `verify_canonical_nature_plants_fig2.py` and the complete output
  `sha256sum -c SHA256SUMS` both passed after permissions were frozen.

## Nature Plants Figure 2 lowercase-italic Pearson r polish, 2026-08-31

- At the user's direction, the frozen Figure 2 was superseded only to render
  Pearson correlation symbols as lowercase italic *r* in both axis titles and
  all six Figure 2c annotations.
- New canonical root:
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3`.
  Frozen v2 remains preserved as historical, noncanonical provenance.
- The v2 and v3 Figure 2a, Figure 2b, and Figure 2c source-data tables and the
  displayed-region correlation table compare byte-for-byte equal. Therefore
  no scientific value, track, test locus, coordinate, or model output changed.
- Artwork validation passed and found exactly eight lowercase italic `r` text
  elements: two axis-title symbols and six Figure 2c annotation symbols. It
  also rejected any residual literal `Pearson R` or `R =` label.
- Commands actually executed: the complete `run_figure2.sh` publication build;
  the Results-summary writer; byte-level `cmp` checks of all four source tables
  and the correlation table; JSON, Python, shell, and `git diff --check`
  validation; complete `sha256sum -c SHA256SUMS`; and the canonical-contract
  verifier. All passed. Visual inspection confirmed italic lowercase *r* and
  no unrelated visible change.
- Final SVG/PDF SHA-256 values are respectively
  `b29e937c156d7452ed8c7f1dc46a08770626d258b18f9ecebdcd58ae3a068a8a`
  and `9f5ff85001e579e5f65e807e6ae356ecabc966f53dfbebe9628230b1dacfeca2`.
  The canonical-contract SHA-256 is
  `72c331b2a45eb3dfbb99c28392f38547464023f4099db0080d58a56f673557ca`.
  The root and files are read-only; the smallest next action is manuscript
  insertion of these v3 artifacts. No HPC job or further analysis is needed.

## Nature Plants Figure 2 source-file delivery package, 2026-08-31

- Created the download-ready folder
  `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/nature_plants_figure2_source_files_20260831_v3`
  and compressed archive with the same path plus `.tar.gz`.
- The package contains canonical editable SVG/PDF artwork, individual vector
  panels, exact plotted source-data TSVs, provenance/validation records,
  Results summaries, and the exact plotting/theme/preparation/validation code.
- Canonical artwork and all four source tables were compared byte-for-byte to
  frozen v3. The package's 29 payload files pass its internal `SHA256SUMS`;
  `gzip -t` passed; the archive SHA-256 is
  `db4b345a072f50496825c86dcb97448a48fc2586c20c55be405185424b6f969a`.
- This is a delivery copy only. The submission-canonical authority remains the
  frozen v3 root and `CANONICAL_NATURE_PLANTS_FIG2.json`; no scientific output
  or canonical figure was modified.
## Figures 1–3 fail-closed TFR cross-figure provenance audit, 2026-09-03

- Branch/commit frozen before audit: `publication-audit-hpc` / `00ea925273ae1e73b6330e69519c705425fc5248`; initial worktree captured in `publication_audit/tfr_cross_figure_audit/GIT_STATUS.txt`.
- Completed independent lineage, hashes, target-order assertions, upstream numeric preprocessing spot checks, cache audit, and 18 clean-room Pearson reproductions for Figures 1–3.
- Command executed successfully: `/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_audit/tfr_cross_figure_audit/run_audit.py`.
- Result: fail closed. Figures 1/2 share A. thaliana dataset `dataset_403c3e65774b1253` and manifest SHA-256 `90b6a1ed...`, with sum/scale1/softclip ATAC256/CAGE64/ChIP608. Figure 3 uses the validated regenerated A. lyrata dataset, but its procedural ChIP threshold is 192 rather than the requested 608.
- Figure 1 changes are explained: old panels 1a–c consumed superseded hard-clipped/mean×2 targets; current values independently reproduce from the Fig2 canonical archive. Panel 1d additionally changed intentionally to new displayed-window-specific 25-kb examples.
- Preserved report/provenance: `PUBLICATION_TFR_CROSS_FIGURE_AUDIT.md` and `publication_audit/tfr_cross_figure_audit/`. No figure was regenerated or overwritten.
- Unresolved material issue: decide whether A. lyrata must use the A. thaliana numeric ChIP threshold 608 or its species-specific procedurally derived 192 threshold. Smallest next action is a scientific contract decision; if 608 is required, regenerate A. lyrata in a new immutable root and only then regenerate Figure 3 and rerun assertions.

### Amendment: species-specific clipping contract confirmed, 2026-09-03

- The scientific contract was clarified: sum aggregation, scale 1, and the programmatic soft-clipping procedure are invariant across species; numerical thresholds are dataset/species/assay-specific. The preceding universal-608 concern is therefore resolved and superseded.
- Independently reran `derive_alyrata_softclip.py` from the two upstream A. lyrata ChIP BigWigs over all 761 training windows. Per-track candidates 312.67705572743 and 81.35966853960616 yielded assay median 197.01836213351808 and nearest-32 threshold 192.
- The fresh per-track thresholds, assay summary, and final target-manifest TSVs were byte-identical to the preserved 20260831 outputs. Assertions linked that manifest (SHA-256 `587e7f9d...`) through regenerated TFR coverage and exact observed BigWigs to the paths consumed by Figure 3.
- Revised result: Figures 1–3 all PASS the cross-species methodological contract. The 192-versus-608 difference is dynamic-range compression, not scaling; both species use scale 1. The previous Figure 1 remains correctly classified as superseded preprocessing.
- Updated `PUBLICATION_TFR_CROSS_FIGURE_AUDIT.md`, `AUDIT_SUMMARY.json`, duplicate-dataset status, audit assertions, and added `ALYRATA_THRESHOLD_REAUDIT.json`. No figure output was regenerated or modified.

## Figure 1a near-zero Pearson spike audit, 2026-09-03

- Independently reproduced the complete canonical 5,313 × 176 Pearson matrix (935,088 pairs; 46 held-out windows and 41,216 bins per track) with maximum absolute difference `1.69e-14` from the Figure 1 source matrix.
- The spike is continuous: zero exact-zero correlations, 189,169 distinct values among the 189,169 pairs with `|r|<0.01`, no nonfinite inputs/results, and no constant or near-constant tracks. Low-variance/sparsity QC retained 97.86% of pairs and left the median essentially unchanged.
- The positive tail is strongly asymmetric and alignment-dependent: 9.374% versus 0.894% beyond ±0.1; whole-window shuffling reduced `r>0.1` to 0.00941% and eliminated `r>0.2` in 935,088 null pairs.
- Assay composition matters: mammalian CAGE supplies 45.30% of the central `|r|<0.01` component despite 12.01% of pairs; mammalian ChIP supplies 83.91% of `r>0.1`; plant ATAC supplies 53.42% of `r>0.1` and 82.15% of `r>0.2`.
- The upstream basewise `<0.003` floor cannot be exactly reversed from retained averaged BigWigs. It creates neither exact-zero correlations nor constant tracks; there is no evidence it strongly drives the spike, but its exact contribution to central width remains unquantified.
- Report: `publication_audit/FIG1A_ZERO_SPIKE_AUDIT.md`; machine-readable outputs and audit-only plots: `publication_audit/fig1a_zero_spike/`. Command executed successfully: `env MPLCONFIGDIR=/tmp/phytoformer_mplconfig /mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_audit/fig1a_zero_spike/run_audit.py`.
- No publication figure, canonical target, prediction, or source table was changed. Smallest next action: review the qualified biological wording; no recomputation is required by this audit.

## Figure 1 targeted labeling/category/browser refinement, 2026-09-03

- On branch `publication-audit-hpc` at frozen starting commit `00ea925273ae1e73b6330e69519c705425fc5248`, generated a new immutable Figure 1 package at `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v3`; the preceding v2 package was not overwritten.
- Panel 1a y-axis is now `All comparisons`; panel 1b is `Best-matched comparisons`. Panel 1c omits the one-target `Other ChIP` display category and orders retained violins by descending median: Active histone 0.221238, Accessibility 0.171720, Repressive histone 0.163528, Transcription 0.102350. The underlying 176-target statistics remain unchanged.
- Panel 1d fixes human channel 550 (`ENCFF268XHZ`, DNase) and all four tracks to `Chr1:16803840-16828840`. Top-to-bottom: zero-shot DNase; observed H2A.Z `r=0.8400915508`; observed root ATAC `r=0.5333841960`; observed leaf H3K9ac `r=0.0354872151`. Each correlation independently validates over the same 196 displayed 128-bp values.
- Exact outputs: SVG SHA-256 `d65aabd5c90d3ac6e564f423a40957766fa7dc06a6f53afc2ba8dbc84f00168c`; PDF `6ec59b1e006eedfa48dc600c05d3e516ba6cccc52f12457bba5fa591bb943b99`; PNG `dae296bc5f3e54d6196a112228472137b4f434446341bcbdd08fd7a9c48c4b2f`.
- Commands executed: publication wrapper to fresh `/tmp` candidates and final v3; independent validator (PASS); `pytest -q tests/publication_readiness/test_fig1_human_zero_shot.py tests/publication_readiness/test_zero_shot_evaluator.py` (17 passed); `pdfinfo`, `pdffonts`, `pdfimages`, and `git diff --check` (PASS). PDF is one 518 × 447 pt page, embeds subsetted Arial/Arial Bold, and contains no raster images.
- Remaining issue: none identified. Smallest next action is manuscript placement review of v3.
# 2026-09-04 — Figure 3 regenerated with final canonical A. thaliana checkpoint

- Branch/commit at launch: `publication-audit-hpc` / `72bbb14680dc55e894288e7f0fbb80a5e5765f98` (working tree changes captured in run provenance).
- New immutable result root: `/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2`.
- Regenerated 176 genome-wide A. lyrata prediction BigWigs in BF16 using only checkpoint SHA-256 `52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`; strict load reported zero missing/unexpected keys.
- Recomputed the whole-genome 176 x 2 metric grid against canonical sum/scale1/clip192 observations.
- Figure 3c methodology changed to validation-only same-mark channel selection (92 windows) followed by independent test-window retrieval (95 windows; 85,120 bins). No A. lyrata optimizer/training step was run.
- Regenerated and validated `Fig3.svg`, `Fig3.pdf`, and source/provenance tables. Final chain audit excludes historical checkpoint/prediction paths.
- Commands executed successfully: `bash revalidation/run_fig3_final_canonical_checkpoint.sh prepare|predict|evaluate|retrieve|figure|audit|seal`; focused test command `/mnt/home/john7932/anaconda3/envs/enformer/bin/python -m pytest -q tests/publication_readiness/test_fig3_regeneration_contract.py` (`7 passed`); `bash -n ...`; `git diff --check`.
- Preserved failed preflight only (no predictions): `/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_final_canonical_ath_checkpoint_20260904`; it mislabeled the observed-manifest expected hash and is not part of the final chain.
- Remaining manuscript action: update Figure 3c Methods/caption to state validation-window channel selection and held-out test-window retrieval; old and new retrieval numbers are not like-for-like because their evaluated regions and selection rules differ.
- Smallest next action: use only the `_v2` root for manuscript/source-data review and Zenodo manifest preparation; exclude checkpoint SHA `243084606d092a8b53426bc5a8a9457f85b420392f2f2dc33f7509a3e4468c1a` and all A. lyrata-fine-tuned checkpoints.

## 2026-10-01 — Figure 1c equal larger dots, two-line labels, wider axis candidate

- Branch/commit: `publication-audit-hpc` / `11bb642ebe9b1d897c22149f474cad4e9004e0fc`; existing working-tree changes preserved.
- New candidate only: `publication_figures_20261001_fig1c_larger_wider_v1/`; SVG/PDF/PNG complete. Equal ggplot size 0.75→1.30, fixed-y strips preserved, centered two-line category/n labels. Full-figure c x-axis 76.95–269.16→58.17–269.16 SVG pt (9.77% wider), identical numerical limits. Panels a/b/d unchanged.
- Actual gray/blue rendering audited: 100 deterministic linear empirical quantiles per category at probabilities (i+0.5)/100; full canonical category-specific pairwise tables, not shuffled maxima or random samples. Raw colored points are exact observed maxima per target. Counts/category mapping/source hashes/statistics unchanged. Three transcription points overlap because their exact x values are close.
- Commands executed: candidate `code/render.sh` (sandbox container extraction failed; approved external rerun succeeded); Enformer environment Python `validate.py` and `code/audit_layers.py` (PASS). Full and isolated c PNG visually inspected. Validation checks canonical byte identity, complete pair grids, independent quantile interpolation, all 15 summaries, 15 fixed-y strips, size equality, a/b/d SVG byte equality and unchanged pixels outside c, vector PDF/embedded Arial.
- Provenance: candidate `AUDIT.md`, `GRAY_BLUE_BEST_AUDIT.tsv`, `axis_geometry.json`, `validation.json`, retained full statistics and input/preserved hashes. No canonical/prior candidate overwritten; no statistics recalculated for production or inference changed.
- Remaining note: caption should distinguish quantile dots from raw best matches; current annotation retained. Smallest next action: user review at publication size; no HPC job needed.

## 2026-10-01 — Figure 1 observed-versus-null mean/variance analysis

- Branch/commit: `publication-audit-hpc` / `11bb642ebe9b1d897c22149f474cad4e9004e0fc`; existing working-tree changes preserved.
- New analysis-only package: `FIG1_OBSERVED_VS_NULL_STATS_20261001/`. Used full v7 canonical observed/shuffled pairwise tables (935,088 each), observed/shuffled best-match tables, and unchanged canonical categories; no quantile dots used for statistics and no figures/manuscript edited.
- Observed/shuffled mean 0.02983701970037738 / 0.001106677182792377; delta 0.028730342517585. Population variance 0.0027635097786444375 / 0.00017747652274734422; ratio 15.571128709674873. IQR ratio 4.280566060038094. All five classes have larger observed means, medians, variances and IQRs; active histone has the smallest center shift.
- Broadening is not mainly confined to r>0.1: that region contributes 35.77% of observed variance; negative and central portions also broaden. Full tail, quantile and variance-decomposition diagnostics retained. Transcription still comprises only three plant datasets.
- All 14 requested Results claims reproduced at stated rounding. Reconstructed existing 100,000-label category-median permutation using canonical 175-target inputs and historical RNG sequence: four exceedances, P=4.999950000499995e-5. No new all-pairs significance framework. Existing September 14 paired target-block bootstrap CIs verified against archived replicates and reused, not re-estimated.
- Commands successfully executed using `/mnt/home/john7932/anaconda3/envs/enformer/bin/python`: new directory `analyze.py`, `validate_independently.py`, `write_reports.py`. Checks passed: complete unique finite pair grids, exact matrix and maxima equality, categories, independent math.fsum moments/sorted quantiles/counts, all 15 prior summaries, preserved canonical and candidate hashes.
- Outputs: requested OVERALL/CATEGORY TSVs, CLAIM_VERIFICATION.tsv, RESULTS_TEXT_OPTIONS.md, ANALYSIS_SUMMARY.md, scripts, diagnostics, validation/provenance and hashes. Current `publication_figures_20261001_fig1c_larger_wider_v1/` unchanged in full.
- Smallest next action: review proposed Results/caption wording; quantile-explicit header recommended but not applied. Limitations: one genomic shuffle, shared outputs/targets and uncertain study independence; no HPC job or further figure action required.

## 2026-10-04 — Corrected Figure 1c best-match versus matched-selection null candidate

- New candidate `publication_figures_20261004_fig1c_best_match_null_v1/` contains full Figure 1 SVG/PDF/PNG and standalone c. The interrupted `publication_figures_20261004_fig1c_paired_violins_v1/` all-pairs attempt is abandoned: wrong statistic for the user's corrected intent; no exports were present at correction.
- Panel c now uses only canonical observed best matches and shuffled best matches, joined by target index AND identifier: 56/11/64/41/3 per layer. Grouped violins gray left/category-color right; all raw points, black medians, two-line n labels. Transcription uses points/medians without KDE. No all-pair or quantile-dot layer in c.
- Commands: candidate `code/render.sh` (sandbox failed; approved external run succeeded), Enformer Python `validate.py` PASS. Both observed and shuffled values exactly reproduce maxima of the full 5,313-output grids. Plotted values/medians/category counts unchanged; canonical/prior hashes unchanged; a/b/d SVGs and full-figure pixels outside c unchanged; Arial embedded. Full PNG visually inspected.
- Source/provenance: candidate AUDIT.md, source_data copies, plotted_best_match_values.tsv, best_match_summary.tsv, validation.json, preserved/output hashes. Only panel c presentation and required status entry changed; no manuscript or other figure edits.
- Existing all-pair mean/variance conclusions remain applicable to panel a, not the quantity displayed in revised c. Next: review candidate and corresponding caption. No HPC computation needed.

## 2026-10-04 — Figure 1 presentation polish v2

- New candidate `publication_figures_20261004_fig1_polish_v2/`: c uses shared Arial 6-pt y title/5-pt assay labels and black dotted zero line; a legend lowered and stacked Observed above Shuffled; b shuffled-median annotation raised to align with observed median. User's reference to those labels in c was interpreted as b and stated before implementation.
- No source/statistical/category changes; d SVG unchanged; parent preserved. Existing plotting-container render succeeded after sandbox extraction failure and approved external rerun. `python3 publication_figures_20261004_fig1_polish_v2/validate.py` PASS: preserved hashes, byte-identical sources/plotted values/summaries, annotation alignment and legend order. Full PNG visually inspected.
- Exports SVG/PDF/PNG and AUDIT.md/validation.json in new candidate. Next: user review; no HPC computation needed.

## 2026-10-04 — Figure 1 legend spacing and paired-violin key v3

- New candidate `publication_figures_20261004_fig1_legend_key_v3/` (SVG/PDF/PNG). Panel a legend baseline gap 4.63→8.62 pt; c text header replaced with compact inside-panel gray-left/green-right Shuffled/Observed schematic violin key.
- Exact c data violin/point/line/text positions preserved (blank subtitle retains layout); data and statistics unchanged. b/d SVGs byte-identical to parent. Parent and canonical outputs preserved.
- Existing-container render succeeded with approved external execution after sandbox extraction failure; `python3 publication_figures_20261004_fig1_legend_key_v3/validate.py` PASS; full PNG visually inspected. Audit, validation and parent hashes retained in candidate. Next: user review.

## 2026-10-04 — Figure 1c smaller paired-violin key v4

- New `publication_figures_20261004_fig1_legend_key_v4/` SVG/PDF/PNG: only c schematic key refined, smaller lobed/tapered violin shapes, closer spacing, black internal median bars; Shuffled left, Observed right.
- Exact main c data geometry/text retained; a/b/d SVGs byte-identical, source/plotted values/statistics unchanged, parent preserved. Existing-container render succeeded after sandbox failure and approved external retry; `python3 publication_figures_20261004_fig1_legend_key_v4/validate.py` PASS. Panel PNG visually inspected. Audit/provenance retained; next action user review.

## 2026-10-04 — Figure 1 legends and Measured track labels v5

- New `publication_figures_20261004_fig1_legends_measured_v5/` full SVG/PDF/PNG: b copies a Observed/Shuffled legend styling and normalized (.80,.77) position; c key separation .56→.48; d three Observed labels changed to Measured. a unchanged; data/statistics preserved.
- Existing-container render succeeded after sandbox extraction failure and approved external retry. `python3 publication_figures_20261004_fig1_legends_measured_v5/validate.py` PASS: preserved hashes/sources, plotted-value identity, a SVG identity, unchanged b histogram/c data/d track geometry, aligned a/b legend y/style, Measured labels. Full PNG visually inspected.
- Candidate audit and validation retained; previous/canonical outputs untouched. Next: user review.

## 2026-10-04 — Compact c key and no-legend b, v6

- New `publication_figures_20261004_fig1_compact_key_v6/` full SVG/PDF/PNG. c schematic icons brought substantially closer (.48→.22), shifted down, labels above with .48 separation; same small icons/black bars. b redundant legend removed by restoring v4 b script. a/d unchanged.
- Data/statistics/main c geometry preserved; source/parent hashes unchanged; a/d SVGs byte-identical, b SVG byte-identical to pre-legend v4. Existing-container render succeeded after sandbox failure and approved retry; python3 candidate validate.py PASS. Full PNG visually inspected. Audit retained; next user review.

## 2026-10-04 — Final c legend gap alignment v7

- New `publication_figures_20261004_fig1_key_alignment_v7/` SVG/PDF/PNG. Right-anchored Shuffled and left-anchored Observed symmetrically about icon-gap center; no icon/data/main-layout movement.
- Existing-container render passed after sandbox failure/approved retry; python3 candidate validate.py PASS. Text/icon gap centers agree within 0.005 SVG pt rounding. All c geometry unchanged; a/b/d SVGs byte-identical; parent hashes/plotted values/statistics preserved. Audit retained. Next: user review.

## 2026-10-04 — Figure 1c text-gap spacing v8

- New `publication_figures_20261004_fig1_key_spacing_v8/`: text gap widened symmetrically .036→.076 category units, center fixed at 4.47. Icons, bars and data geometry unchanged. Full SVG/PDF/PNG exports; parent preserved.
- Existing-container render used approved external execution after sandbox extraction failure; validation script checks hashes, unchanged a/b/d, c geometry and aligned gap centers. Next: review wider text spacing.

## 2026-10-04 — Figure 2c label-only Measured SVG

- Updated copy `publication_figures_20261004_fig2c_measured_v1/Fig2.svg` and standalone Fig2c.svg. Only Observed→Measured in c y-label text (visible plus existing invisible duplicate); every other SVG byte unchanged. Canonical August 31 v3 source hash verified and original preserved.
- `python3 publication_figures_20261004_fig2c_measured_v1/update_labels.py` PASS for exact inverse replacement/source preservation. No re-rendering, data changes, or other panel edits. Audit/validation saved; no commit requested. Next: use updated SVG.

## 2026-10-04 — Figure 2 Measured-label PDF/PNG exports

- Added `publication_figures_20261004_fig2c_measured_v1/Fig2.pdf` and `Fig2.png`, plus standalone c PDF/PNG, from the unchanged label-edited SVG. System librsvg/Cairo with existing Arial font configuration; PNG 450 dpi (3242×2644), PDF 518.74×423.02 pt with embedded Arial.
- Executed `env -u LD_LIBRARY_PATH /usr/bin/python3 publication_figures_20261004_fig2c_measured_v1/export_formats.py` successfully after resolving a child-process Cairo library-path conflict; pdfinfo/pdffonts verified; full PNG visually inspected. Source SVGs and canonical originals unchanged. No commit requested.

## 2026-10-04 — Exploratory Figure 3a metadata heatmap v1

- Branch/commit: `publication-audit-hpc` / `a69088b7f81d1bbd3f5e78b30092ac2d95b20f46`; pre-existing worktree changes preserved.
- New candidate only: `publication_figures_20261004_fig3a_metadata_heatmap_v1/`; standalone panel and composite SVG/PDF/450-dpi PNG, complete `rows.tsv`, `ambiguities.tsv`, `AUDIT.md`, input snapshots, provenance hashes, code, and validation record.
- All 352 existing `pearson_raw` values reused exactly from final canonical checkpoint whole-genome rankings. No statistics/inference recomputed. Fixed assay blocks, focal marks sorted by matching column; other assays by maximum; index tie-breaker; no metadata sorting/clustering/testing. Preserved the additional H3 channel in n=1 block to retain all 176 outputs.
- Conservative description-only annotation with per-row assignment reasons and ambiguity flags; guard cell/mesophyll/whole rosette remain other; germination alone unknown. Explicit ambiguous experimental shorthand remains unclear. Standard means no explicit perturbation, not verified untreated control.
- Current Fig3 and all source files hash-unchanged. Original b/c SVG artwork embedded with unchanged vector coordinates/styles/labels and scale, translated 180 pt. Same-renderer lower-panel pixel check: all pixels identical except 878 within italic-r annotation glyph bounds (translation antialiasing); raster identity is not claimed. Composite is taller (180 × 229.50 mm); exploratory rather than submission size.
- Commands executed successfully: `FONTCONFIG_FILE="$PWD/plots/fontconfig-phytoformer.conf" python3 publication_figures_20261004_fig3a_metadata_heatmap_v1/code/build.py`; `/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20261004_fig3a_metadata_heatmap_v1/code/validate.py` (PASS); `fc-match`, `pdfinfo`, `pdffonts`, SVG parse/source checks, pixel comparison, and visual inspection. Initial R rsvg/cairosvg/fitz dependency probes failed; used existing system librsvg/Cairo instead, no installs.
- Qualitative view: assay contrast visible; metadata strips heterogeneous/unbalanced, no obvious additional pattern established. Source model/metric scientific correctness inherited from canonical provenance rather than independently revalidated here.
- Smallest next action: compare candidate with current violin at publication size; no HPC job or user authorization needed for remaining technical work. No canonical promotion performed.

## 2026-10-04 — Compact Figure 3a tissue heatmap v2

- Branch/commit: `publication-audit-hpc` / `a69088b7f81d1bbd3f5e78b30092ac2d95b20f46`; pre-existing worktree retained. New-only `publication_figures_20261004_fig3a_tissue_heatmap_v2/`: standalone/full SVG/PDF/450-dpi PNG, exact inherited rows.tsv, audit, input snapshots, full parent/canonical hashes and validation.
- Horizontal 180 × 52.21 mm panel: concise observed-MN47-young-leaf super-header, two mark headers, wider contiguous matrix, one narrow Tissue strip, integrated right-side legends. Experimental strip/title/growth sentence/bottom legends removed. No ordering/classification/data changes or metadata tests.
- Shared zero-centered limits −0.65/+0.65, maximum absolute observed r rounded upward to 0.05 (observed −0.1202987193/+0.6297852342). No clipped values. All 176 outputs including H3 retained; 352 exact source values verified.
- Full copy 180 × 168.82 mm. Original b/c vector artwork unchanged in scale/content, translated down 8 pt; same-renderer lower-panel pixel comparison at 450 dpi is exactly identical (zero differences). Current/prior artifacts hash-unchanged.
- Successfully ran candidate `code/build.py` with existing fontconfig, existing Enformer Python `code/validate.py` (PASS), pdfinfo/pdffonts/fc-match, source/SVG checks and visual inspection. Initial inherited v1 raster-difference expectation failed because actual v2 pixels were equal; corrected check requires zero. No HPC jobs/packages/production changes/commits.
- Next: assess candidate at publication width beside violin and review caption. Tissue remains qualitative context; no tissue-effect inference. No technical blocker or HPC action remains.

## 2026-10-05 — Figure 3a saturated PuOr typography polish v3

- Branch/commit: `publication-audit-hpc` / `a69088b7f81d1bbd3f5e78b30092ac2d95b20f46`; existing worktree retained. New-only `publication_figures_20261005_fig3a_puor_heatmap_v3/` includes panel/full SVG/PDF/450-dpi PNG, exact rows.tsv, audit/provenance, snapshots, checksums and validation.
- True global r minimum −0.12029871926759503, maximum +0.629785234172928; shared normalization exactly ±0.629785234172928 (no rounded limit or independent stretch). Requested #542788/#F7F7F7/#E66101 interpolation; zero neutral. Endpoint display rounded to 10 decimals; unobtrusive observed-range note to 3 decimals.
- Exact assay-matched target header colors, italic A. lyrata/r, Arial 7-pt bold a/6-pt headers/5-pt labels, narrower closer Tissue strip and aligned right legends. Data, tissue, ordering, grouping, biology and wide geometry unchanged. No metadata tests or inference.
- Successful commands: candidate `code/build.py` with existing fontconfig; Enformer Python `code/validate.py` (PASS), pdfinfo/pdffonts, visual inspection, checksums and git diff check. Initial syntax error corrected before successful exports. Independent color/limit verification; all 352 source values and 176 rows exact; prior/canonical hashes preserved; lower b/c pixels exactly unchanged under aligned same-renderer comparison.
- Next: review v3 against violin at publication size. No HPC work, source modifications or canonical promotion.

## 2026-10-05 — Transposed Figure 3a heatmap v4

- Branch/commit: `publication-audit-hpc` / `a69088b7f81d1bbd3f5e78b30092ac2d95b20f46`. New `publication_figures_20261005_fig3a_transposed_heatmap_v4/`: panel/full SVG/PDF/450-dpi PNG, identical rows.tsv, column_geometry.json, audit, snapshots/hashes/validation. Original/prior artifacts preserved.
- Two observed A. lyrata target rows × 176 A. thaliana output columns; exact prior grouping/order/values/tissues/colors. Separate species headings, rectangular 9 pt-high horizontal tissue cells, centered vertical colored assay/n labels, A. thaliana tissue legend, ticks −0.630/0/0.630; range note removed. Exact limits ±0.629785234172928 and PuOr palette unchanged.
- Existing-fontconfig build and Enformer Python validator passed; per-cell transpose/target/ID/tissue checks and independent colors passed. SVG b/c content/scale unchanged; same-renderer raster comparison differs at only 79 pixels, documented rather than claiming pixel identity. Initial inherited exact-pixel check failed and bounded check records the difference. pdfinfo/pdffonts/visual inspection/checksums/git diff checks completed.
- Geometry stays 180 × 168.82 mm full figure. No source/statistical changes, jobs, installs or canonical promotion. Next: publication-size visual review and caption update for inherited range/normalization; no HPC action needed.

## 2026-10-05 — Figure 3a diagonal charcoal labels / explicit tissue audit v5

- Branch/commit `publication-audit-hpc` / `a69088b7f81d1bbd3f5e78b30092ac2d95b20f46`; new-only `publication_figures_20261005_fig3a_diagonal_heatmap_v5/` panel/full SVG/PDF/450-dpi PNG, audit TSV, rows, provenance/snapshots/code/validation. Original/prior hashes preserved.
- Removed top title and MN47; conventional −90° italic-species y-axis title A. lyrata (young leaf), charcoal −58° two-line assay/n labels. Legends tightened; all heatmap/tissue geometry/colors and 176-track order unchanged; H3 n=1 included. Exact r values/normalization unchanged.
- Printed/saved pre-recoding audit of eight other tracks. Explicit metadata supports guard cell (5), mesophyll (2), whole rosette (1); three specific categories, no guessed leaf source or age-based identity. All eight original gray colors retained under explicitly named shared-gray key; unknown retained. No generic other category remains.
- Build and independent validator passed: every source cell/ID/order, controlled metadata differences, all correlation/tissue SVG cell attributes exactly equal parent, n sum176, H3 n1, intact b/c SVG and parent hashes. Lower raster differs at79 pixels, recorded; no exact raster identity claim. Full geometry 180 ×164.03 mm; b/c unscaled, moved upward with reduced panel whitespace.
- Actual commands: existing-fontconfig candidate code/build.py; Enformer Python code/validate.py; pdfinfo/pdffonts, visual inspection, checksums and git diff check. No scientific recomputation, installs, jobs, production changes, commits or canonical promotion. Next: final-width visual/caption review, no HPC work required.

## 2026-10-05 — Figure 3a enlarged matrix / top legends v6

- Branch/commit `publication-audit-hpc` / `a69088b7f81d1bbd3f5e78b30092ac2d95b20f46`. New-only `publication_figures_20261005_fig3a_top_legends_heatmap_v6/`: panel/full SVG/PDF/PNG, rows/reclassification table, column geometry, audits/provenance/snapshots/checksums/code/validation; originals/prior files hash-preserved.
- Top tissue key in two tidy rows with top-right Pearson bar; bottom keys removed. Centered two-line −58° assay/n labels, black5pt row labels, explicit italic-species strip label. Matrix starts x65 instead of80; cells2.35 instead of2.25pt wide and23 instead of14pt tall. All separators, assay/column order,176 tracks and352 values/colors preserved; H3n1 retained.
- User-directed broad display merge leaf/rosette leaf37 + whole rosette1 → rosette38 (original descriptions preserved; not an assertion all sampled leaves were rosette leaves). Separate guard cell5 brown and mesophyll2 yellow-green; shoot9, seedling91, root10, reproductive/seed20, unknown1. No other/shared-gray key. Audit explicitly documents display alias and original metadata.
- Existing-fontconfig build and Enformer Python validator PASS for exact correlations/order/colors, authorized metadata edits, per-track tissue mapping, centered labels/counts, parent hashes, b/c SVG identity. Lower raster differences79 recorded. pdfinfo/pdffonts, visual inspection, checksums/git diff checks completed. Full geometry180×168.82mm; no HPC jobs/installs/production changes/commits/canonical promotion.
- Next: publication-size top-key/label review and caption wording for broad rosette class. No HPC work required.

## 2026-10-05 — Figure 3a specific tissue identities / grid legend v7

- Branch/commit `publication-audit-hpc` / `a69088b7f81d1bbd3f5e78b30092ac2d95b20f46`; new-only `publication_figures_20261005_fig3a_specific_tissues_heatmap_v7/` panel/full SVG/PDF/PNG, rows/source-context recoding table, geometry, audit, provenance/checksums/code/validation; current/prior artifacts preserved.
-23 original-description classes, with separate leaf/cauline leaf/rosette leaf/rosette; seed/germinating seed/endosperm; flower/bud; pollen/sperm cell types/microspore; root subtypes; guard cell/mesophyll; shoot/seedling/unknown. Only obvious naming normalization, no age-based inference or external metadata lookup; no coarse reproductive or leafcatch-all grouping.
- Regular5-column grid aligned with matrix left edge; stacked italic-species/tissue strip label; top-rightPearson bar aligned with header. Matrix moved left5pt, width enlarged to2.38pt/cell, same23pt row heights, labels moved to accommodate grid. SAME v6 panel/full dimensions (180×52.21 /180×168.82mm), Arial hierarchy, assay gaps/order/counts and all352 values/heatmap colors; H3n1 retained.
- Build and independent validator PASS, including explicit metadata sentinels,23 unique classes/colors, all176 columns, canonical value strings, parent hashes and original b/c SVG. Lower raster79differences documented; pdfinfo/pdffonts/visual inspection/checksums/gitdiff checks completed.23-color discrimination limitations disclosed; no unsupported formal accessibility claim.
- Next: final-width23-category key/caption review; no HPC/installation/production changes/commit/canonical promotion.

## 2026-10-05 — Figure 3a muted broad tissue groups v8

- Branch/commit `publication-audit-hpc` / `a69088b7f81d1bbd3f5e78b30092ac2d95b20f46`; new-only `publication_figures_20261005_fig3a_broad_tissues_heatmap_v8/` panel/full SVG/PDF/PNG, per-track recoding/rows, audit/provenance/snapshots/geometry/code/validation/checksums. Original/prior sources/artifacts preserved.
- Exactly requested11 classes: leaf37 (incl cauline/rosette leaf), whole rosette1, shoot9, seedling91, root10(incl non-hair), flower7, seed6, pollen7, guard cell5, mesophyll2, unknown1. Muted colors; seedling sage not orange; tissue qualitative only. No biological inference beyond explicit user display merges.
- Four-column three-row top key aligned x55 to matrix, upper-right Pearson unchanged. Left margin reduced5pt; column width2.4084,23pt rows, same2.8pt assay gaps; diagonal centered5pt labels unchanged. Panel shortened4pt to144pt; full180×167.41mm. All176 outputs/H3n1 and352 original r values/colors/order preserved.
- Successful existing-fontconfig build and Enformer validator; explicit full mapping/sentinels, exact source strings/IDs/order/colors, parent hashes and b/c SVG preserved; lower raster79differences documented. pdfinfo/pdffonts, visual inspection, checksums/git diff checked. No source changes/statistical recomputation/installs/jobs/commits/canonical promotion. Next: publication-size review and broad-group caption wording; no HPC needed.

## 2026-10-05 — Figure 3a bottom annotation hierarchy v9

- Branch/commit `publication-audit-hpc` / `a69088b7f81d1bbd3f5e78b30092ac2d95b20f46`; new-only `publication_figures_20261005_fig3a_bottom_annotations_heatmap_v9/` panel/full SVG/PDF/PNG, byte-identical rows, geometry, audit/provenance/input snapshots/code/validation/checksums; sources/prior artifacts preserved.
- Matrix expands left x55→50pt,width454.0768pt; unchanged2.8pt assay gaps/176column order,23pt rows. Data moved to top;10pt tissue strip directly below. Centered diagonal assay/n labels, centered italic A. thaliana x-title, two-row compact bottom tissue key and91pt bottom-right Pearson bar with centered title and close edge/midpoint ticks. No strip label/redundant annotations.
- All352 values/heatmap fills,11 tissue assignments/colors/counts remain exact; H3n1 retained. Actual limits±0.629785234172928 (±0.630 display only). Full180×166mm, b/c original SVG intact/unscaled at original positions;79raster differences reported rather than claiming exact raster identity.
- Existing-fontconfig build and Enformer validator PASS, including byte-table identity, source strings/order/colors, below-strip placement and title/legend geometry, original/prior hashes. pdfinfo/pdffonts/visual inspection/checksums/git diff complete. No metric recomputation/recoding/installs/jobs/commits/canonical promotion. Next: final-width bottom-hierarchy/caption review; no HPC needed.

## 2026-10-05 — Fig. 3a single top legend candidate v10

Branch `publication-audit-hpc`, commit `a69088b7f81d1bbd3f5e78b30092ac2d95b20f46`. Created `publication_figures_20261005_fig3a_single_top_legend_v10/` without overwriting canonical or prior figures. All 11 tissue keys now occupy one compact top row beside the compact Pearson bar. Expanded-left matrix, below-matrix tissue strip, diagonal centered assay/count labels, and italic bottom species title are preserved; body moved down 18 pt with unchanged panel dimensions.

Executed the candidate `code/build.py` with repository fontconfig and `code/validate.py` using the existing Enformer environment: PASS; exact correlations, track ordering, tissue assignments, colors, and 176 tracks including H3 n=1 preserved. Input hashes/snapshots, row table, geometry, audit, validation, and SVG/PDF/PNG panel/full-figure outputs are retained in the candidate directory. Canonical lower SVG remains intact/unscaled; raster comparison has 79 differing pixels, so pixel identity is not claimed. No scientific calculations changed. Next action: visual review of candidate; no HPC work required.

## 2026-10-05 — Fig. 3a centered frequency-ordered top legend v11

Branch `publication-audit-hpc`, commit `a69088b7f81d1bbd3f5e78b30092ac2d95b20f46`. Created `publication_figures_20261005_fig3a_centered_top_legend_v11/`, preserving canonical/prior outputs. Added italic-species tissue heading, sorted legend keys by descending frequency (stable ties), doubled legend/bar separation to32pt and centered combined composition across510.24pt width. Canonical shared-theme legend title6pt/entry5pt; panel key7pt explicitly preserved per user. All body geometry,176tracks/H3n1,352correlations, colors/assignments/order unchanged.

Executed existing-fontconfig build and Enformer validator: PASS. PDF size/font checks and panel visual inspection completed. Original b/c SVG intact/unscaled;79lower-raster differences inherited, pixel identity not claimed. Audit, source/theme snapshots/hashes, rows/geometry/provenance/validation and panel/full SVG/PDF/PNG retained. No scientific changes or unresolved computational blockers. Next: visual review; no HPC work required.

## 2026-10-05 — Fig. 3a distinct tissue palette / optical alignment v12

Branch `publication-audit-hpc`, commit `a69088b7f81d1bbd3f5e78b30092ac2d95b20f46`. New-only `publication_figures_20261005_fig3a_distinct_tissues_v12/` panel/full SVG/PDF/PNG, audit, source snapshots/hashes, rows/geometry/provenance/validation/checksums. User selected optical alignment: tissue legend shifted right12pt to leave20pt gap before fixed Pearson bar; heading centered over tissue keys. Exact requested11-color palette applied to legend and strip, unknown darker gray. Canvas/body/fonts, all176tracks including H3n1,352correlations, ordering/assignments/group boundaries and heatmap colors unchanged.

Executed existing-fontconfig build and Enformer validator: PASS. Panel visually inspected; pdfinfo/pdffonts confirm existing dimensions and embedded non-Type-3 fonts; git diff check passed. Original b/c vector content intact/unscaled;79lower-raster differences inherited and disclosed. No scientific recomputation, canonical promotion, installs or jobs. Next: candidate visual review; no HPC work required.

## 2026-10-05 — Fig. 3a pastel tissue colors v13

Branch publication-audit-hpc, commit a69088b7f81d1bbd3f5e78b30092ac2d95b20f46. New-only publication_figures_20261005_fig3a_pastel_tissues_v13/ with panel/full SVG/PDF/PNG, audit, inputs, provenance/geometry/rows/validation/checksums. Tissue colors softened by25% white blend; hue families retained and unknown gray. All176tracks/H3n1,352Pearson values, order/assignments/boundaries, heatmap colors, typography and geometry unchanged. Existing-fontconfig build and Enformer validator PASS; panel visually inspected; original lower SVG intact/unscaled with79inherited raster differences disclosed. No scientific changes/jobs/installs/canonical promotion. Next: visual review; no HPC required.

## 2026-10-05 — Fig. 3a right-aligned assay labels v14

Branch publication-audit-hpc, commit a69088b7f81d1bbd3f5e78b30092ac2d95b20f46. New-only publication_figures_20261005_fig3a_right_aligned_labels_v14/ panel/full SVG/PDF/PNG with audit/provenance/inputs/rows/geometry/validation/checksums. Two-line −58° assay labels right-align as blocks at assay midpoint, baseline95pt (six below strip), retaining centered n; shorter labels now sit close to strip. All176tracks/H3n1,352correlations, pastel colors/assignments/order/matrix geometry and remaining artwork unchanged. Existing-system-Python build and Enformer validator PASS; visual inspection completed. Initial Enformer render library-discovery failure corrected using established system renderer; no environment changes. Original b/c vector intact/unscaled,79inherited raster differences. Next: visual review; no HPC required.

## 2026-10-05 — Fig. 3 draft finishing v15

Branch publication-audit-hpc, commit a69088b7f81d1bbd3f5e78b30092ac2d95b20f46. New-only publication_figures_20261005_fig3a_finishing_v15/ panel/full SVG/PDF/PNG with audit/inputs/rows/provenance/geometry/validation/checksums. Matrix expands from same upper-left: columns2.4668pt(+1.23%), rows25pt(+8.7%), strip11pt. Top combined legend centered over matrix,20pt gap preserved. Group-label positions updated; H3 inset4pt avoids clipping. X-title moves up3pt; row/y-title positions recentered. All176tracks/H3n1,352values, order/boundaries/assignments/colors/fonts unchanged; b/c original vectors and positions intact,79inherited raster differences disclosed. Existing-fontconfig build and Enformer validator PASS; final panel visually inspected; no scientific recalculation/jobs/installs/promotion. Next: draft review; no HPC required.

## 2026-10-05 — Figure 3 all-panel provenance audit; cosmetic work stopped

- Branch `publication-audit-hpc`, commit `a69088b7f81d1bbd3f5e78b30092ac2d95b20f46`; pre-existing dirty state preserved. Audit only: no canonical input/result/artwork, production code, configuration, checkpoint or remote changed; no rendering/inference/Slurm job/commit/freeze.
- Evidence/report: `audit/figure3_provenance_20261005/REPORT.md`; individual source paths/UTC mtimes/sizes/SHA256 in `file_inventory.tsv`; matrix entries/groups, independently reconstructed browser arrays/correlations, all recovered enrichment summaries/implementations, BED-set checks and pre-touch comparison retained alongside audit scripts.
- User-specified violin fingerprints identify August31 `figure3_canonical_targets_20260831` results and `canonical_figure3_sum1_softclip192_20260831` artwork. Heatmap v1–v15 explicitly inherited September4 `figure3_final_canonical_ath_checkpoint_20260904_v2`, previously designated canonical by repository status. This is an unresolved scientific authority conflict, not permission to silently revert/promote either result set.
- Panel a: same176 IDs/two targets, all352 correlations unequal; maximum absolute difference0.3088363466976425. Heatmap parsed float64 values exactly equal September4 rankings. Reference matched H3K4me3 median0.5185897464; H3K27ac0.5373165222, H3K9ac0.4597887160, H3K36me3 0.3518095323;21/176 >0.5. H3K27me3 median0.3450090862/max0.4323219426. Supplied H2A.Z0.31–0.33 does NOT match reference median0.133946/max0.255955; September4 selected-track value0.315354 must not be mixed into reference assertions.
- Panel b: independently reproduced seven old/new local correlations directly from BWs to <5.56e-16. Same scaffold4 inclusive21900000–21950000 and2001 display bins; all prediction bins differ for six distinct channels, observed arrays identical. Cause: checkpoint/prediction replacement (recorded old243084… vs new52a66…). Browser input BWs match archived prediction hashes.
- Panel c: reference whole-genome channels164/33,1,546,064 bins gives H3K4me3 84.085253/29.996112/22.412613/16.294413 at0.1/0.5/1/2%; H3K27me3 0/8.225827/11.803892/10.056180. Current validation-selected channels42/81 on95 held-out test windows,85,120 bins gives H3K4me3 0/6.097556/12.868468/13.463565. Checkpoint/channel/population all differ.98 recovered overlap-enrichment rows checked independently from counts;48 plotted summary BED sets/intersections validated.4/8/16/32% absent; no interpolation or generation.
- Root cause: explicit source-root choice following earlier canonical-status promotion, not latest-file/mtime discovery. Lower heatmap SVG structurally equals September4 archived artwork.397 sources match pre-touch hashes/sizes despite changed September28 timestamps; historical source chronology retained in audit. Latent first-existing-path, broad c-summary regex and insufficient threshold-cache provenance risks documented separately.
- Commands executed successfully: existing Enformer Python `-B audit/figure3_provenance_20261005/{audit,supplement,chronology,report}.py`; read-only git/rg/cat/head/sed/ls and inline CSV/JSON analysis. Full checkpoint/model loading, all176 BW-to-Pearson recalculation, whole-genome rank/quantile recalculation, preprocessing/TFRecords and cache contents were not rerun. No pytest/figure regeneration claim.
- Smallest next action: review recovered reference versus documented September4 scientific authority change and resolve intended H2A.Z statistic before selecting/freezing any inputs. No HPC job required for review. Cosmetic editing remains stopped; no production fix or canonical freeze implemented.
- Final audit-only verification executed: existing Enformer Python `-B audit/figure3_provenance_20261005/verify.py`: PASS (352 matrix entries,7 browser comparisons,98 enrichment rows,48 BED checks,412 source hashes/sizes stable). Audit package SHA256SUMS written. Historical code checksum comparison retains14 entries/3 mismatches; current dirty scripts are not treated as exact historical revisions.

## 2026-10-05 — Scientific Fig3 canonical-choice audit (no promotion)

- Branch `publication-audit-hpc`, commit `a69088b7f81d1bbd3f5e78b30092ac2d95b20f46`. New audit only: `audit/figure3_canonical_choice_20261005/REPORT.md`, authority occurrences/git evidence, source hashes, independent validation-channel choice, historical median-channel/H2A.Z rows, verification and package checksums. No pointers, production plotting scripts, figures, result files, manuscript or checkpoints changed; no regeneration/inference/Slurm/commit.
- Recommendation B: September4 scientific lineage for all3panels because its52a66… checkpoint is byte-identical to finalFig2 model; Aug31 uses separate July27 training run243084… with old mean/scale2/hard-clipped ChIP targets. Recomputed both complete checkpoint hashes. Final frozenFig2a 176-row table is byte-identical to designated Aug28 evaluation. New model selectedepoch66/completed74; historical epoch32/completed40. Performance/date/canonical filename was not the selection criterion.
- Promotion records: Sep4 status explicitly chooses_v2/excludes old checkpoint; untracked final wrapper encodes exact model/manifest and validation→test stages; run identity created2026-09-04T21:44:41Z. Status promotion is uncommitted, not attributed to launch-base commit72bbb…. Committed Sep10 table provenance11bb642 explicitly endorses_v2. Stale target-preprocessing README still callsAug31 downstream canonical. Intentional scientific implementation is evidenced; original human approval/rationale prose is not recovered.
- Panelc: historical manuscript note says median-representative same-mark outputs; channels164/33 independently equal medians in pre-Aug26 table. Aug31 inherited those IDs although actual median channels changed144/23. Sep4 deliberately optimizes validationPearson among27/41same-mark candidates and evaluates85,120bins in95test windows; independent selector reproduces42/81. It is held-out signal retrieval, not genome-wide retrieval scoring or median-output performance. Model weights are zero-shot, but output selection uses A.lyrata validation observations and must be disclosed.
- H2A.Z origin recovered: historical zero_shot/eval_zero_shot/pairwise_metrics.tsv, individualindex139/SRR11680167_avg2 givesactive0.3120985909/repressive0.3306716361. Copied legacyR script has literal0.31/0.33; git label present at3eda127(June23). Values are not category medians or proven locus correlations. Earliest original checkpoint/region identity remains unsealed; currentSep4global0.315354 is a separate value, not origin ofJune label.
- User clarified supplied manuscriptPDF is obsolete. It is retained only as historical evidence of median-channel rationale/H2A.Z wording; no current manuscript inconsistency asserted. Updated manuscript alignment remains unverified. RecommendationB follows model/design evidence independently of thatPDF; actual protocol finalAdam2e-4/FP16/warmup625/max100epochs should be used when reviewing current manuscript.
- Executed pdftotext extraction, sha256sum of both checkpoints, git/rg/context/source inspection and existing EnformerPython `-B audit/figure3_canonical_choice_20261005/collect.py` and `verify.py`. VerificationPASS: modelhashes, finalFig2table equality, epoch66/74, selector42/81, historicalH2A.Z values and184unchanged source hashes. No pytest/model-execution claim. Preserved earlier numerical audit unchanged.
- Next smallest action: review recommendationB and updated manuscript's retrieval objective/wording before canonical freeze. No HPCjob needed for review. If median-representative whole-genome retrieval is still required, separately authorize a newfinal-model analysis; do not mix oldmodelc with finalmodela/b. Canonical promotion and cosmetic work remain stopped.

## 2026-10-24 conservative final integration

- Start: `publication-audit-hpc` / `f678cc4c16814d051f9d3cfc4839ee97f09236c1`.
  Existing `main` at `b415e11` was a direct ancestor; fast-forwarded 29 existing commits and switched
  to `main` with all dirty files preserved. User explicitly authorized committing this integration.
  No new branch, history rewrite, push, external publication, job submission or package install.
- Reviewed the six pre-existing code/test edits against the saved original diff and canonical script
  identities; all retained unchanged. No new threshold-grid points or scientific values were introduced.
  Existing reorganization, path/syntax fixes, UUID exceptions, skills, aliases and audit evidence integrated
  together. Local raw data, weights, containers, path configuration, transient logs and manuscript extraction
  remain ignored. The two pre-existing large Figure1 frozen source tables remain tracked.
- Additional safe repair: `tools/audit_repository_static.py --output-dir NEW_DIR` preserves earlier
  evidence, excludes original broken-source backups, distinguishes omitted local aliases from broken
  links and returns failure for actual syntax/link errors. Added a detecting regression test.
  Corrected Figure1 reproduction instructions: its frozen assembler writes beside source inputs,
  so use a full package copy. No original scientific bytes or frozen checksum records were changed.
- Executed `python tools/audit_file_preservation.py --output /tmp/phytoformer-final-20261024/preservation_final.json`:
  4618 identical,10 documented repairs,7 backed-up doc/config changes,58 caches; all4693 accounted.
  `python tools/validate_repository_structure.py --include-local-artifacts`:3041 retained files PASS;
  portable staged snapshot:2083 files PASS. `python analysis_records/20261022/verify_record.py`:72 PASS.
- Existing scientific Python source-only pytest command over tests/publication_readiness, tests/h2az_only,
  tests/reorganization, tests/integration with `-m 'not hpc' -q`:206 passed,1 deselected,10 warnings.
  After the final static-alias repair, `python -m pytest tests/integration -q`:5 passed.
  Exact interpreter, commands, prior failed attempts and outcomes: `docs/integration_audit/final_validation.json`.
  All3 frozen package validators pass in staged sources; all13 formerly ignored UUIDs are in the index.
- Figure1/2 frozen R assemblers executed into temporary outputs with hostR4.3.2 plus the existing user
  library and libraries extracted locally from the retained plottingSIF. No install; SIF execution itself
  still fails for missingFUSE/setuid. Figure1 labels/dimensions and two summary tables agree; Figure2
  histogram counts/local annotations agree, but builder emits Observed rather than frozenMeasured labels.
  No replacement artwork approved. The first Figure1 attempt produced one new diagnostic beside its
  source inputs; that workflow-created file was retained in /tmp and full-copy rendering was rerun.
  All pre-existing frozen package bytes still pass their seals.
- Figure3 build with existing systemPython and explicitFONTCONFIG_FILE: rows,2SVGs,2PNGs byte-identical.
  ScientificPython validatorPASS176tracks/352cells/lower-artwork preservation; PDFs differ in bytes.
  Output copies/logs are under `/tmp/phytoformer-final-20261024/`; no canonical artwork overwritten.
- Figure3 scientific audit: `python tools/audit_figure3_sources.py --output NEW.json` PASS33identities,
  352cells,24count formulas. ScientificPython `tools/audit_figure3_lineages.py --output
  docs/integration_audit/figure3_lineage_comparison.json` PASS48old/current count formulas,
  24held-out BED intersections,24actual SVG points,7local BW correlations. The84.085× result is
  August31 genome-wide131overlaps/N1546064; current test0overlaps/N85120. Checkpoint/channels/population
  differ; exact effect attribution is confounded. Current manifest already records acceptedSeptember4v2
  authority. The40-row provenance table prepares corrections without editing manuscript/results.
- Five skill frontmatters/references and byte-preserving copy installation from portable sources pass;
  actual client discovery remains unverified because `.agents/` is explicitly read-only. Procedure documented.
- Blockers: reconcile current draft Figure3/Methods, review separate missing-threshold work and freeze,
  decide supplement inclusion/numbering; resolve original-code/Arial/third-party rights and public artifact
  deposition before release. Existing Arial embedded notices do not establish general redistribution rights.
  No clean-environment build, new inference, full genomic reranking or raw-read reconstruction claimed.
- Smallest next action after commit/clone check: edit the current manuscript using section10 of
  `docs/FINAL_INTEGRATION_AUDIT.md`, preserving September4v2 authority and explicit validation-guided
  selection. Repository integration does not confer manuscript-submission or public-release approval.

### Final commit and fresh-clone verification — 2026-10-24

- Integration committed on existing `main`: `7f97ed597e823856354d42ce9ea857b7f5a60826`,
  `Finalize Phytoformer repository integration and validation`. Working tree clean after commit;
  no push. The following verification-record commit changes documentation/evidence only.
- Actual fresh local clone: `git clone --no-hardlinks --single-branch --branch main
  /mnt/gs21/scratch/john7932/test_phytoformer/phytoformer /tmp/phytoformer-final-20261024/clone`.
  From that clone, existing scientific Python `-m pytest -m 'not hpc' tests/publication_readiness
  tests/h2az_only tests/reorganization tests/integration -q`:206 passed,1 deselected,10 warnings,40.15s.
  Separate `-m pytest -m hpc tests/publication_readiness/test_fig3_local_window_correlations.py -q`:
  1 passed,1.67s (historical data-dependent CPU check, no model/GPU execution).
- All7 clone checks PASS: portable structure2083files, Figure1/Figure2/ExtendedData2 unchanged seals,
  Figure3 artwork176tracks/352cells,72portable records,378Python/133shell syntax.29R sources also
  parse in staged sources. All8 CLI help checks passed.5skills copied/frontmatters validated from clone;
  actual client discovery remains unverified.13requiredUUIDs verified byte-for-byte in `git archive` output.
  Archive is internal review evidence, not a licensed release package. Local config/full manuscript
  extraction excluded; clone stayed clean after validation.
- Exact commands/results, failed-attempt explanations and limits are in
  `docs/integration_audit/final_validation.json::postcommit_clone`. Source artifacts and raw logs remain
  under `/tmp/phytoformer-final-20261024`; portable scientific evidence is in the integration audit JSON.
- Repository integration complete; ready for continued manuscript work. Manuscript submission and
  public release are not ready. Next action remains the verified Figure3/Methods manuscript correction
  and separate threshold/supplement/artwork review, followed by rights/deposition decisions.


## 2026-10-24 Figure 3c measured-threshold completion (v17)

- Branch `main`, starting/current commit `bbbef0752a7d28114ec752482dff8edab7931ada`; initial tracked tree clean. User explicitly authorized missing-threshold calculations and short Slurm jobs. New package `manuscript/figure3_candidate_v17/`; no original data/results/figures, production script, scientific manifest, or manuscript text overwritten. No commit/push/branch change/freeze.
- Independently audited the actual R tick list0.1/0.2/0.5/1/2/4/8/16/32%, both12-point SVG curves, all24 original summaries and source identities. Before: both marks4/9 labeled ticks computed;0.2/4/8/16/32 absent. Eight other calculated points per mark already plotted, none omitted; all preserved. Earlier curve had only connecting segments at0.2/4/8/16 and stopped at30 before32.
- Confirmed accepted September4v2 science: channels42/81 selected using92 validation windows;95 test windows/85120 bins; enrichment K/(n_true*n_pred/N), separate same-q predicted/observed rank sets, inclusive ties, actual-count random baseline. The manuscript84/30/22.4/16.3 and8.2/11.8 fingerprint older whole-genome channels164/33/checkpoint/population, not current held-out results. No incompatible lineage merged. Exact sources/differences and proposed unapplied text in `manuscript/figure3_candidate_v17/REPORT.md` and `audit/lineage_comparison.tsv`.
- Submitted exactly one CPU job19787276 with `sbatch --parsable manuscript/figure3_candidate_v17/code/compute.sb`;2CPUs/4GB/20min/noGPU. Site added general-long; `scontrol update JobId=19787276 Partition=general-short TimeLimit=00:20:00` restricted it before execution (partition-only attempt rejected by scheduler). `sacct -j 19787276 --format=JobID,JobName,Partition,State,ExitCode,Elapsed,AllocCPUS,ReqMem,MaxRSS -P`: job/batch/extern COMPLETED/0:0, general-short,2:41, batch RSS461592K. Logs/ID/parameters/accounting retained under package `logs/`.
- Job reused four saved BigWigs with the unchanged historical retrieval/threshold/selection functions (all three script hashes match original executed provenance). It loaded/ranked once per mark, wrote only ten missing-threshold result sets, and reproduced all24 prior numerical summaries (fold max delta0; all fields tolerance rtol1e-10/atol1e-12). Independent whole-window extraction matches original per-bin values; independent count arithmetic and all34 predicted/observed/intersection BED-set checks pass. Full-context split overlap zero across761/92/95 windows. Both marks have real zero overlap at0.1and0.2; H3K4me3 original0.25=5.550339 retained without smoothing.
- New labeled-tick values0.2/4/8/16/32%: H3K4me3=0/10.481840430739108/6.941795549995186/3.456229427295543/1.5620089548100202; H3K27me3=0/7.378770225602086/4.769746230688093/2.9771261168460197/1.934889198635269. All18 labeled-tick rows complete;34 total retained/computed rows in `results/enrichment_all_thresholds.tsv`, with counts/denominator/source hashes/status/generation and validation job IDs. Historical generation job ID not recorded; explicitly labeled, not invented.
- Explicit inherited missing policy:960 uncovered predicted bins and1 partial bin per mark; all-NaN bins become0, partial bins use covered mean; no missing observed bins or infinite bases. Policy preserved, coverage masks/caches saved; zero enrichment distinguished from missing result. No changed mask/background, raw preprocessing, model inference or replicate uncertainty claim. Validation-guided channel choice is target-informed despite zero-shot weights.
- Exported `Fig3c_v17.{svg,pdf,png}` and integrated `Fig3_v17.{svg,pdf,png}` via existing system Python/librsvg/Cairo/Arial configuration. Nine subtle markers per mark,17 actual curve vertices per mark, green/purple retained, accurate x label `Top predicted / observed bins (%)`, baseline `Random = 1`. Original scales/dimensions sufficient. Panelsa/b pixels identical; reversing five targeted SVG substitutions recovers original bytes. Both PNGs visually inspected. All278 protected source/artifact hashes unchanged; inverse SVG fold error max6.04e-8.
- Executed: `python analysis_records/20261022/verify_record.py` PASS72; `python tools/validate_repository_structure.py` PASS2083 portable relocated files (958 declared local artifacts not requested,33 caches excluded); scientific Python `-B manuscript/figure3_candidate_v17/code/audit.py` PASS24existing/10missing; `-B .../test_completion.py`4PASS; `-m pytest tests/publication_readiness/test_fig3_regeneration_contract.py -q`7PASS; `-m pytest -m 'not hpc' tests/publication_readiness tests/h2az_only tests/reorganization tests/integration -q`206PASS/1deselected/10existingwarnings; `FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf python manuscript/figure3_candidate_v17/code/render.py` PASS; scientific Python `.../code/validate.py` PASS; local `.../code/coverage.py` saves independently checked coverage masks; `bash -n .../code/compute.sb`, PDF metadata/text checks and `git diff --check` PASS. Full exact executable/env commands/outcomes and failed-attempt explanations in package `COMMANDS.md`; initial isolated pytest lacked pytest, successful rerun used existing site path without installation.
- No compute/artwork blocker or active job. Upstream raw-read/replicate processing, complete checkpoint/container/GPU validation and biological null challenges not rerun. Scientific completion does not resolve unrelated manuscript issues or automatically promote/freeze the candidate. Smallest next action: select v17 deliverables and apply the report's verified Results/caption/Methods corrections after editorial review; manuscript remains unmodified.
- Completion addendum: coverage-mask audit finished successfully for both marks, exactly matching cached arrays; initial local attempt interrupted for repeated NPZ decompression overhead, with code/log preserved and load-once fix rerun. No additional Slurm job or enrichment recalculation. Final per-package SHA256 inventory written and verified.


## 2026-10-24 Figure 3 v18 style-only revision

- Branch `main`, commit `bbbef0752a7d28114ec752482dff8edab7931ada`. User approved the v18 style plan. Preserved pre-existing dirty `PUBLICATION_STATUS.md` and untracked v17 package. New files are confined to `manuscript/figure3_candidate_v18/` plus this required status append; no original artwork/data/manuscript/registry changed.
- Started from `manuscript/figure3_candidate_v17/Fig3_v17.svg`. Only352 heatmap-cell fills,200 color-bar fills and two panel-b words changed. Negative/zero/positive palette=#D98C86/#F7F7F4/#72B7AD, linear RGB, unchanged symmetric range±0.629785234172928. `Observed`→`Measured` above both focal marks at unchanged Arial size/position; removed old fixed word-width attributes. Typography, geometry, ordering, tissue palette, correlations, tracks, c curves/markers and other content preserved.
- Outputs: `Fig3_v18.{svg,pdf,png}`, `Fig3a_v18.{svg,pdf,png}`, `Fig3b_v18.{svg,pdf,png}`, `Fig3c_v18.{svg,pdf,png}` in the new package. Native librsvg/Cairo export with repository fontconfig,450dpi previews. Standalone c files byte-identical to v17. Full figure510.24×470.55pt retained; panel b cropped at native scale.
- Executed `python analysis_records/20261022/verify_record.py`:PASS72; `python tools/validate_repository_structure.py`:PASS2083 portable files (958 local artifacts not requested,33 caches excluded). `FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf python -B manuscript/figure3_candidate_v18/code/build.py`:PASS. `PYTHONDONTWRITEBYTECODE=1 /mnt/home/john7932/anaconda3/envs/enformer/bin/python manuscript/figure3_candidate_v18/code/validate.py`:PASS352 unchanged values, byte-identical data tables, exact SVG restriction to552 fills/two words,147 protected source hashes unchanged, integrated c pixels identical, all pixel differences inside allowed style-edit areas. `Rscript manuscript/figure3_candidate_v18/code/palette_check.R`:existing colorspace2.1.0 protan/deutan severity1 previews produced and visually inspected; initial default R lookup lacked colorspace, used existing extracted library without installation. All four PDFs verified single-page/expected dimensions; integrated PDF text has two Measured and zero Observed labels. `git diff --check`:PASS.
- Evidence:package README, source_data/, provenance.json, validation.json, export_validation.json, logs/, qc/palette_simulations.{svg,pdf,png,tsv}, SHA256SUMS. Integrated PNG visually inspected. No Slurm/inference/numerical recomputation or broad scientific-test rerun for this presentation-only change. No blocker. Smallest next action:review/use v18 exports; no manuscript edit or automatic freeze performed.

## 2026-10-24 Figure 3 v19/v20 tissue-color and mark-label candidate

- Branch `main`, commit `bbbef0752a7d28114ec752482dff8edab7931ada`. Continued from v18; preserved pre-existing dirty status and v17/v18 artifacts. New versioned packages `manuscript/figure3_candidate_v19/` (tissue palette) and `manuscript/figure3_candidate_v20/` (requested A. lyrata label qualifiers); no historical or accepted artwork overwritten, no manuscript text/data/registry changed.
- v19 changed only tissue strip/legend colors: Leaf `#B55F6C`, Root `#9B7A56`, Guard cell `#81718F`; swapped Seed and Pollen original colors (`Seed #E6D999`, `Pollen #A9A96F` before swap). Other tissue colors unchanged. Original colors and final assignments captured in provenance. v20 retained the v19 palette and added `(active)` below H3K4me3 and `(repressive)` below H3K27me3 in A. lyrata labels.
- v20 outputs: integrated `Fig3_v20.{svg,pdf,png}`; panel `Fig3a_v20`, `Fig3b_v20`, `Fig3c_v20` each in SVG/PDF/PNG under `manuscript/figure3_candidate_v20/`. Panels b/c are byte-identical to v19. Panel a preserves all352 Pearson values and tissue colors. Package source code, provenance, validation, and SHA256 inventories accompany the files.
- Commands: `FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf python -B manuscript/figure3_candidate_v20/code/build.py` PASS; `FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf python -B manuscript/figure3_candidate_v20/code/validate.py` PASS (7,575 changed pixels confined to the two requested label regions; unchanged 352 correlations/tissue palette/source tables; panels b/c byte-identical;31 parent artifacts protected); SHA256 inventory checks PASS (v19 31 files, v20 28 files); `git diff --check` PASS. PDF dimensions/text were checked. `python tools/validate_repository_structure.py` PASS (2,083 relocated files hashed; 958 declared local artifacts not requested; 33 regenerable caches excluded). No scientific calculation or Slurm job was needed.
- Next action: complete the repository structure validator, then review the versioned v20 candidate. No candidate promotion/freeze was performed.

## 2026-10-24 Figure 3 v21/v22 annotation refinements

- Branch `main`, commit `bbbef0752a7d28114ec752482dff8edab7931ada`. Continued versioned candidates from v20; preserved prior dirty state and all preceding candidate packages. Added v21 for Leaf color contrast, then v22 for the requested A. thaliana count formatting. No original/accepted artwork, source data, manuscript text, or scientific values overwritten.
- v21 changes only the37 Leaf strip fills and one legend swatch from `#B55F6C` to deeper burgundy `#873F50`, distinct from negative-correlation heatmap red `#D98C86`. SVG reverse-transform and pixel comparison validated; only the tissue strip/legend changed. v22 changes all10 A. thaliana track count labels to `(n=x)` while retaining track names/counts and v21 Leaf color. Panels b/c remain byte-identical to their respective parents.
- Versioned SVG/PDF/PNG exports: integrated and panels a/b/c in `manuscript/figure3_candidate_v21/` and `manuscript/figure3_candidate_v22/`. Provenance, source TSVs, build/validation code, and SHA256 inventories are included.
- Commands/results: v21 `FONTCONFIG_FILE=.../plots/fontconfig-phytoformer.conf python -B manuscript/figure3_candidate_v21/code/build.py` PASS; `python -B manuscript/figure3_candidate_v21/code/validate.py` PASS (37 cells,1 legend, SVG reversal exact, panels b/c byte-identical, data TSVs exact, pixel differences confined to strip/legend,29 parent artifacts protected). v22 corresponding build PASS; validator PASS (10 count annotations, track names/counts preserved, panels b/c byte-identical, TSVs identical,19 parent files protected). SHA256 inventory checks PASS (19 files per candidate). `python tools/validate_repository_structure.py` PASS (2,083 relocated files;958 local artifacts not requested;33 caches excluded). Preview visually inspected and `git diff --check` PASS.
- No analysis or manuscript text changed. Next action: review/select the latest v22 exports; no promotion or freeze performed.

## Figure 3 v22 artwork freeze and Git commit preparation — 2026-10-24

- Branch `main`, starting commit `bbbef0752a7d28114ec752482dff8edab7931ada`. User explicitly approved freezing v22. Frozen only Figure 3 artwork bytes; canonical September 4 v2 scientific lineage and stored enrichment/correlation values are unchanged. Results/Methods manuscript discrepancies and supplementary numbering remain pending and are stated in the freeze record/readiness doc.
- `manuscript/figure3_candidate_v22/FREEZE.json` binds all12 integrated/panel PDF/SVG/PNG outputs and both numerical source tables by SHA256; package `SHA256SUMS` and `verify_freeze.py` seal/verify package content. Canonical scientific manifest now identifies the approved v22 artwork, preserves old v16 candidate artifact hashes for history, and retains all3 scientific panel records. The navigation index, reproduction guide, readiness document, and this status log reflect the artwork-only freeze.
- Checks already completed: v22 build PASS; `python -B manuscript/figure3_candidate_v22/code/validate.py` PASS (10 parenthesized track counts, data preserved, b/c exact); `python manuscript/figure3_candidate_v22/verify_freeze.py` PASS; `python analysis_records/20261022/verify_record.py` PASS72; `python tools/validate_repository_structure.py` PASS2083 distributed files; `git -c core.whitespace=-blank-at-eol diff --cached --check` PASS; default whitespace checking flags TSV trailing tabs for intentionally empty final columns, which were preserved to retain source bytes/schema. No Slurm/inference/scientific recomputation. `PUBLICATION_PATHS.local.yaml` remains ignored and unchanged.
- Commit scope is the complete versioned v17–v22 Figure3 candidate/provenance chain plus the manifest/docs/status records needed to locate and verify the approved artwork. No push performed. Smallest next action after commit: push `main` with `git push origin HEAD`; manuscript reconciliation remains separate.

## Final bounded Figure 3c source-only versus promoter assessment — 2026-10-31

- Branch/commit: `main` / `00baa99d33ef09fa1a83aefb3d42f383e2eb998c`, unchanged. New self-contained package: `revalidation/fig3c_final_source_only_assessment_20261031/`. Preserved all pre-existing dirty work, manuscript files, frozen Figure3, previous analyses, raw data, predictions, references and weights. No inference, fitting, training, acquisition, peak calling, installation, job submission, commit, push or external change.
- **Final recommendation: DROP the optional Figure3c annotation demonstration.** This supersedes the October29 qualified inclusion recommendation for that claim, after the explicitly requested promoter comparison. At approximately10% callable base coverage, source-only channel11 yields631/1854 matched predictions and844 reference cores:34.03% precision/74.76% recall; coverage-matched promoters yield697/1504,46.34%/82.58%. Reciprocal50% favors the model238 versus146 matches (12.84%/28.20% versus9.71%/17.30%), but absolute agreement is weak and interval widths differ. BP precision/recall are21.47%/43.55% versus21.13%/42.91%. Of639 unrestricted model-recovered cores,596 also overlap promoters,43 are model-only and141 are promoter-only. Model top1% has61 intervals and zero core overlaps; top5% P/R41.62%/56.75% versus promoter43.07%/78.79%. No figure generated and no rescue analysis proposed.
- Corrected an important scope description: October29 channel11 counts concern196,749,312bp scaffold-wide coverage, not95 held-out windows. Original33366 candidate coordinates and TP12715/5085 against16755 cores independently reproduced exactly (inclusive q90 cutoff78.0, actual15.295% coverage). Primary assessment now uses the requested95-window population:84,160 bins/10,772,480bp,844 reference cores, fixed1/5/10% inclusive thresholds404/104.5/78.5 with actual1.0029/5.0143/10.0178% coverage. Predictions and references share the same mask;122,880 requested bp lack predictions, no additional experimental exclusions,11 reference cores clipped at boundaries, no difficult predictions dropped.
- Fixed channel11 from prior source metadata; caller/quantiles/merge policy hashed before new evaluation. No target outcomes enter channel selection, caller or promoter radii. Annotation-only symmetric promoter radii33/171/349bp match actual selected budgets to within1198bp; full ties retained. Interval counts/widths and a separate fixed500bp-radius baseline are reported. One seed20261031 circular-shift context control, uniform-BP and within-component-BP expectations are descriptive only. No significance/independent-validation claim. This is a repeatedly examined, retrospectively specified dataset.
- Verified source target order, corrected prediction/merge binding, checkpoint and assembly FASTA hashes, genomic dictionaries, complete GFF-derived30301 TSSs, canonical95-window identity and zero cross-split overlap of expanded196608bp contexts (761/92/95). Reconstructed original16841 reciprocal replicate cores from hash-verified MACS3 inputs; inherited mask retains16755 and requested windows intersect844. Original strict single-head176-output/bf16 inference and terminal correction records inspected; weights were not loaded anew. Original IP/input alignment differences, shared input, assay/tissue mismatch, incomplete annotation/reference and local v1-sequence/v2.1-annotation contract remain limitations, not repaired biological provenance.
- Runtime: existing allocation20195297 on nfh-003; SingularityCE4.1.2; exact SIF `/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif`, actual SHA256 `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`; in-image Python3.10.12/NumPy1.26.4/pyBigWig0.3.22; CPU only, one numerical thread. Restricted mount startup intermittently failed; approved direct SIF execution succeeded in the existing allocation. No native scientific fallback or container release-validation claim.
- Exact successful scientific commands, with `SIF=/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif`, `TASK=revalidation/fig3c_final_source_only_assessment_20261031`, and common prefix `singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 "$SIF"`: `python -m unittest discover -s "$TASK/tests" -v` (7 PASS); `python -u "$TASK/assess.py"` (PASS fixed analysis and historical reproduction); `python -u "$TASK/verify.py"` (20 independent metric rows PASS, reference reconstruction/identities and12 frozen artwork artifacts PASS); `python "$TASK/run_checks.py"` (26 PASS including relevant existing caller/boundary/merge suites); `python "$TASK/replay.py" --out "$TASK/replay"` (20 primary rows byte-identical from package-local cached inputs). Exact commands and redirection destinations are documented in README/logs. Initial verifier failed only because it looked up symmetric-MAPQ30 peaks in the older pre-MAPQ30 input manifest; preserved `logs/verify.initial_wrong_manifest.log`, corrected lookup and successful replay changed no scientific outputs. Initial targeted tests' resource-handle warning was fixed before assessment.
- `python tools/validate_repository_structure.py`: PASS2083 relocated hashes,958 local artifacts not requested,33 caches excluded. `git diff --check`: PASS. No fresh BAM/TFRecord processing, peak calling, model/GPU inference, full scientific suite, public sequence-identity validation or updated-container release verification was performed; none is claimed.
- Deliverables: root `RESULTS.tsv`, `README.md`, `DECISION_REPORT.md`, optional negative-result `MANUSCRIPT_WORDING.md`; scripts/tests/frozen algorithm snapshots; `run/{inputs,additional_input_checks,coverage,environment,candidates_frozen_before_reference,verification}.json`, threshold/clipping/context/pair/window/recovery/random/historical tables, all BEDs and portable prediction-bin cache; `replay/` and raw logs. Provenance/runtime and original channel/inference/correction records under `provenance/`. No blocker remains for this bounded assessment. Smallest next action: editorially omit the optional annotation panel/positive claim when a separately approved manuscript/figure revision is assembled; no further experiment is recommended or required by this decision.

## Figure 3c diagnostic audit of continuous signal and interval geometry — 2026-10-31

- Branch/commit unchanged: `main` / `00baa99d33ef09fa1a83aefb3d42f383e2eb998c`. User explicitly requested diagnostic follow-up before accepting DROP. New isolated package `revalidation/fig3c_signal_geometry_diagnostic_20261031/`. No manuscript/frozen-artwork changes, new model inference/training/fitting/calibration, channel selection, threshold/caller/promoter/reference/mask changes, installs, job submissions, downloads, commits or external changes. All61 files in the prior assessment seal remain byte-identical; its numerical results stand.
- **Interpretation qualifies the earlier broad DROP rationale:** useful continuous localization exists, especially within fixed promoter sequence; interval fragmentation/narrow calls make it appear worse. This does not establish accurate peak annotation or global superiority over promoter information. No automatic KEEP/DROP label is assigned by the diagnostic audit. Recommended claim scope, if editorially retained, is continuous promoter-region prioritization with explicit upper-tail specificity limitations; no further optimization is proposed.
- Exact old population/thresholds retained:84160 full128bp bins/10772480bp,844 input-controlled cores/532061positivebp; pooled global quantiles404/104.5/78.5 for1/5/10% inclusive budgets. All cached scores exactly match actual channel11 BigWig records; origin alignment, observed coverage/dictionaries and old masks verified. Top1 remains61intervals/108032bp, zero core overlap and zero overlap with either original controlled replicate peak set. Scaffolds13/14 account for478/844top1bins. Only14592top1bp intersect the known terminal correction. No off-by-one/crop/channel/matcher issue was found.
- Top1 is not absent experimental coverage:843/844bins have positive observed signal, mean58.575/median43.116, predicted mean586.332/median584/range404–836. Highest prediction on any reference-positive base is304. Read-only indexed MAPQ30 IP/input overlap-RPM ratios are0.688/0.701 on the unchanged top1 union versus5.081/4.287 on reference cores. Supports coverage/background-versus-input-controlled-enrichment mismatch; differing read lengths/aligner histories/shared input and incomplete references prevent declaring definitive biological absence. BAM headers/indexes/regional counts inspected; full BAM bytes not freshly rehashed; no reads or peaks written. Top1GC/nonACGT41.9%/1.38% versus rest33.0%/8.46%, descriptive only.
- Continuous exact BP-weighted AUROC/AP: global0.840917/0.170393 against prevalence0.049391; fixed500promoter0.804332/0.457552 against0.214408; existing349promoter0.773824/0.406815 against0.211329.1000 paired scaffold-cluster bootstrap replicates, seed20261031, resample all10 represented scaffolds, retaining all windows/bins. GlobalAUROC95%0.779–0.884/AP0.095–0.275; fixed500AUROC0.789–0.818/AP0.413–0.496. No IID-bin p-values or biological-replicate uncertainty claim. AUROC/AP independently reproduce with sklearn including partial-bin labels/ties.
- Model mean score inside/outside reference77.48/41.34(1.87x), within fixed promoters83.09/45.65. Experimental normalized signal bin-mean Pearson/Spearman global0.456/0.062, within fixed500promoters0.534/0.532; descriptive, not input-controlled accuracy. Additional prespecified annotation ranking (negative midpoint-to-existing-TSS distance, no new promoter definition) globalAUROC/AP0.874/0.190; model-minus-distance intervals includezero globally. Within fixed500promoters distanceAUROC/AP0.475/0.197, model AP advantage0.260[0.230,0.284]. Adds information beyond promoter membership/simple distance within promoters, without proving global promoter superiority. Exact existing binary-promoterAP0.151 versus model0.170 has uncertain paired AP difference0.020[-0.043,0.116].
- Geometry diagnosis preserves old BP endpoints exactly. At10%,877/1854 predictions overlap cores(47.3%), versus631 one-to-oneTP(34.0%);236cores overlap multiple predictions(max3),13predictions span multiple cores(max2). Unrestricted core recovery639/844(75.7%) versus631/844(74.8%) one-to-one:205cores remain unrecovered.222positive overlap edges are predictions entirely inside a core but covering<half its width. Thus geometry penalizes precision/reciprocal matching substantially, while missed cores and734464reference-negative selectedbp(68.1%) are not matcher artifacts.
- Six-category diagnostic SVG/PDF/PNG under `figures/`: median-score top1 failure, earliest-coordinate top1 on different scaffold, median-IoU reciprocal success, median-degree fragmented core, median-width merged call and median-width missed core. Policy specified before outcomes; category selection is explicitly outcome-stratified illustration, not random/independent validation. Actual unsmoothed prediction/experimental steps, all fixed cutoffs, cores and calls; fixed8kb views clipped only at existing callable boundaries. All366plotted bins/39interval segments checked; PDF embeds Arial regular/bold, vector outputs visually inspected. First overlapping-legend layout preserved separately; no data/locus change.
- Runtime: existing allocation20195297/nfh-003, CPU only, cleanenv/one numerical thread; Enformer SIF `/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif` freshly rehashed to `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`. Python3.10.12/NumPy1.26.4/pyBigWig0.3.22/SciPy1.15.2/matplotlib3.10.0/samtools1.13. Pysam probe unavailable; standard-library BAM header/BAI readers and in-image samtools sufficed. No host scientific fallback or updated-Dockerfile release revalidation claim.
- Exact commands: set `TASK=revalidation/fig3c_signal_geometry_diagnostic_20261031`, `SIF=/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif`; common prefix `singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 "$SIF"`. Executed `python -m unittest discover -s "$TASK/tests" -v`(final5PASS), `python -u "$TASK/audit.py"`(PASS), `python "$TASK/background_check.py"`(PASS), `python "$TASK/geometry_details.py"`(PASS), `python "$TASK/verify.py"`(six sklearn rankings/three fixedBP counts/old seal/three independent BAI totals PASS), `python "$TASK/run_checks.py"`(31PASS). `python "$TASK/plot_diagnostics.py"` with additional env`MPLCONFIGDIR=/tmp/phytoformer-signal-diagnostic-mpl`(PASS). `pdffonts "$TASK/figures/signal_geometry_diagnostics.pdf"`(embeddedArial/noType3). Regional `samtools view -c -M -L BED BAM` and normalizations recorded exactly in `background/commands.json` and tables. Commands/stdout/stderr and actual failures retained in package.
- New AP implementation initially mishandled leading score groups with zero conditional/bootstrap weight, yielding NaN; a deterministic fifth test reproduced the defect before minimal arithmetic correction. Preserved `run.initial_zero_weight_AP/`, original log and failing-test log; corrected `run/` is authoritative. This repair changed no previous biological output, model or evaluation procedure. No remaining computational blocker. Remaining uncertainty:10scaffold clusters, previously examined population, non-input-corrected coverage versus peak specificity, tissue/aligner/input/reference limitations and no fresh public sequence/mappability validation. No new alignment/peak calling, weights/GPU tests or independent biology was performed.
- Outputs/provenance: `AUDIT_REPORT.md`, `README.md`, `POLICY.json`, scripts/tests; `run/{RANKING,GEOMETRY,TOP1_INTERVALS,paired_ranking_differences,paired_binary_promoter_comparison,score_distributions,continuous_correlations,ranking_curves,overlap_edges,overlap_degrees,geometry_failure_summary,widths_by_reference_overlap,scaffold_diagnostics,window_diagnostics,sequence_context,selected_loci}.tsv`, `bins.npz`, input/verification JSONs; `background/` and `figures/`, with failed attempts preserved. Smallest next action: editorially choose whether the manuscript needs the narrower continuous-prioritization claim; do not describe this audit as either precise annotation validation or a general failure to localize H3K4me3. No further experiment/tuning is needed to interpret these diagnostics.

## Figure 3c assessment and diagnostic commit — 2026-10-31

- User explicitly authorized a local commit and requested the push command; no push was performed. Starting branch/commit: `main` / `00baa99d33ef09fa1a83aefb3d42f383e2eb998c`. Commit scope is the two October31 Figure3c packages and their status entries only. Earlier unrelated dirty source/docs/status changes remain in the worktree.
- Preserved both complete checksum-bound packages, including the diagnostic vector figures, small numerical caches, logs and initial failed attempts:61 sealed files/3217530 bytes in `revalidation/fig3c_final_source_only_assessment_20261031/` and83 sealed files/18689869 bytes in `revalidation/fig3c_signal_geometry_diagnostic_20261031/`, plus each package's existing seal. No raw BAMs, model weights, large external inputs, source predictions, manuscript edits or shared runtime changes are included.
- Precommit checks: recomputed every sealed file SHA256 (144/144 PASS); Git index was empty before scoped staging. Existing scientific validation remains31 relevant CPU tests PASS, six independent sklearn rankings PASS, three unchanged BP endpoints PASS and three independent IP/input library totals PASS, as recorded in the diagnostic package. This commit does not rerun or broaden scientific validation.
- Commands: scoped `git add --force --pathspec-from-file ... --pathspec-file-nul` for the sealed package inventories; stage only the three relevant appended status entries using a separate index blob; inspect `git diff --cached --stat` and staged whitespace; then `git commit` on the existing branch. Final commit identifier is reported in the response. No blocker to committing the completed work. Smallest next action: user may push with `git push origin HEAD`; no remote update was executed by this session.

# Reproduce the Phytoformer manuscript

This directory is the manuscript-specific entry point. General software remains in
[preprocess](../preprocess/README.md), [zero_shot](../zero_shot/README.md),
[finetune](../finetune/README.md) and [annotation](../annotation/README.md).
Production code and frozen packages are invoked in place; no duplicate evaluation implementation is created.

Frozen manifests preserve execution-time paths. Resolve old names with the
[legacy path crosswalk](../docs/LEGACY_PATHS.md); historical builders may need explicit alias
restoration in a disposable reproduction copy. Maintained workflows use physical stage paths.

## Scientific authority and current manuscript

**One cross-figure authority:** [CANONICAL_SCIENTIFIC_MANIFEST.json](manifests/CANONICAL_SCIENTIFIC_MANIFEST.json).
Figure3 is the approved November12 freeze; ED1/2/3/4/6 are the November14 freezes.
The historical scratch-comparison package named ED2 is **current ED5**.
The [Figure1](manifests/CANONICAL_MANUSCRIPT_FIG1.json) and
[scratch-comparison](manifests/CANONICAL_MANUSCRIPT_EXTENDED_DATA_FIG2.json) JSONs are preserved component
contracts, not competing cross-figure authorities. Earlier explanatory Markdown is retained as
[dated history](../docs/reorganization/historical_root/README.md); its unfrozen/numbering statements
must not override the current JSON. All scientific JSON bytes remain unchanged after relocation.

The panel records bind datasets, channel order, geometry, heads, checkpoints, inputs, scripts, outputs,
statistics and limitations. Older package manifests remain generation-time evidence.
The [dependency coverage report](../docs/release_preparation_20261114/DEPENDENCY_COVERAGE.md)
is a derived availability/hash check, not another authority or a recomputation of results.
The [data-release manifest](manifests/data_release.json) is a download-layout inventory, not a panel approval.

## Choose a reproduction level

| Level | What is reproduced | Requirements and current boundary |
|---|---|---|
| 0: verify retained bytes | Checksums of figures, numerical records, source and artifacts | Native Python standard library; no scientific reproduction implied |
| 1: render frozen numerical results | Plots from exact saved tables/arrays | Exact plotting/model runtime, source packages, fonts and historical parent builders; several wrappers retain local paths |
| 2: numerical evaluation | Statistics/controls from saved predictions and fixed experimental labels | Model analysis runtime; full predictions, held-out windows, target order, peak/GFF/mask records; CPU/RAM depends on analysis |
| 3: inference | Predictions from the frozen model and exact genome | Compatible CUDA image, upstream base snapshot, model head, reference and geometry; preserve panel-specific grids |
| 4: preprocessing and fitting | Raw-data processing, serialized splits, fine-tuning and controls | Accession metadata, alignment/preprocessing runtime, reads/references, CUDA training resources, exact configs/seeds and selected-checkpoint policy |

Levels1–4 were not rerun during release preparation. Stored outputs and prior successful audits do not
certify a fresh independent reproduction. [Current environment boundaries](../docs/CONTAINER_EXECUTION.md)
and [test evidence](../docs/release_preparation_20261114/TEST_REPORT.md) distinguish the actual checks.

## Find a figure or result

| Manuscript item | Canonical producer / frozen package | Frozen inputs and dependencies |
|---|---|---|
| Fig.1a–d | `manuscript/figure1_canonical_20261004/`; `revalidation/run_fig1_human_zero_shot.sh`; `run_fig1_canonical_figure.sh` | Pinned human5313-output base model; TAIR10 46 test windows;176 targets; observed and matched whole-window-null matrices; local human channel550 examples |
| Fig.2a | `manuscript/figure2_canonical_20261012/`; `revalidation/figure2_publication/prepare_figure2.py` | Validation-selected full176 plant checkpoint plus separately selected scratch checkpoint; paired176 held-out track correlations |
| Fig.2b | Same Figure2 package; `revalidation/subset_finetune_frozen_preprocessing/`; `linear_probe_converged_final/` |21 subset fine-tunings and21 converged frozen-trunk heads; exact nested indices and distinct optimizer/precision configs; mean of3 subset medians with SD/√3 |
| Fig.2c | Same Figure2 package; `revalidation/extract_fig2c_heldout_tracks.py` | Test record5, Chr4:14310000–14325000;119 displayed bins; matched observed/fine-tuned/zero-shot profiles |
| Fig.3a/b | `manuscript/figure3_canonical_20261112/`; historical `revalidation/run_fig3_final_canonical_checkpoint.sh` | Original September4v2 predictions,176 plant channels,2 observed A.lyrata targets; global and selected-locus evaluations remain distinct |
| Fig.3c | Same November12 package; `audit/fig3c_annotation_aware_evaluation_20261109/code/{prepare,analyze,common}.py`; final artwork `audit/fig3c_top_axis_title_20261112/code/build.py` | Corrected terminal-grid predictions; primary TSS±2kb/gene-body units, GFF, q30 experimental peak consensus, common eligibility mask; position controls and equal BioProject weighting |
| ED1 | `manuscript/extended_data_figure1_canonical_20261114/code/build_ed1.py` | Approved cropped schematic, BASE_SOURCE, fonts/theme; schematic values are not a new experiment |
| ED2/3/4 | `manuscript/extended_data_figures_2_3_4_6_canonical_20261114/code/figures.py` | `revalidation/fig1_donor_structure_20261022/results_v2/`; exact observed/null matrices, donor class definitions and saved balanced-resampling tables |
| ED5 | `manuscript/extended_data_figure2_canonical_20261004/` | Historical folder name is preserved; current manuscript identity is ED5; paired scratch/fine-tuned176 table and original rendering chain |
| ED6 | November14 ED package `code/render_ed6.py` | `research/experiments/h2az_only/runs/three_single_track_summary_v1/` metrics, enrichment and3 locus tables; underlying3 trained single-track models remain archival dependencies |
| Supplementary Tables1/2 | `manuscript/publication_tables_20260910/` | Ordered176 A.thaliana and2 A.lyrata target definitions; current Word contains both tables |
| Supporting seed/control/runtime results | `analysis_records/20261022/`, [dated additional-analysis index](../analysis_records/20261022/CURRENT_ANALYSIS_RESULTS.md), named manifest records | Distinct seed41/42/43 evidence, donor analyses, H2A.Z controls and recorded resource observations; not automatic replacement of main figures |

Current Fig.3c is **regional annotation-aware AP**, not the historical top-q enrichment panel.
Its scoring is distinct from genome-pooled correlations. Positions/genes are spatially dependent;
source-group summaries are not independent recipient biological replicates. No inferential uncertainty
interval is added during packaging. Historical validation-guided channel selection used recipient labels;
zero-shot weights do not make such selection label-free. Preserve it where historical results use it.
Do not unify original Fig.3a/b and corrected Fig.3c prediction grids.

For result-by-result producer/config/input/output records, see the22-unit dependency table in
[the derived result dependency table](../docs/release_preparation_20261114/RESULT_DEPENDENCIES.md).
This derived table retains producer/input/output routes without carrying forward the older audit's
manuscript edit recommendations. Use it together with the current manifest and frozen source records.

Commands and hardware boundaries are in [the detailed reproduction guide](../docs/MANUSCRIPT_REPRODUCTION.md).
The private model/data record is described in [distribution](../docs/DATA_DISTRIBUTION.md).
Runtime records already in this directory are historical evidence, not a lockfile for the updated recipe.

## Start with saved records

These source-only checks need Python3.11+ and no model/data download:

```bash
python -B tools/validate_repository_structure.py
python -B analysis_records/20261022/verify_record.py
python -B tools/legacy_paths.py --resolve CANONICAL_SCIENTIFIC_MANIFEST.json
```

They verify identities/locations, not numerical correctness or independent reproduction.
Scientific JSON paths remain repository-root-relative, including their historical spellings; moving
the JSON files does not make those paths relative to `reproducibility/manifests/`.

Frozen verifiers/builders still read some original root filenames. In a **separate disposable copy
of this source revision**, run `python -B tools/legacy_paths.py --restore` before the exact frozen
commands. Never edit their source or hash records to accommodate the new layout. The
[migration guide](../docs/LEGACY_PATHS.md) explains collision handling and input/output protection.

Included: saved artwork, many source tables, frozen generation code and portable provenance records.
External: checkpoints, full prediction/observed tracks, TFRecords, complete references/annotations,
some donor/H2A.Z render inputs and exact runtimes. The [artifact inventory](manifests/data_release.json)
records expected identities; unavailable downloads are not implied to exist.
Use [data access](../docs/DATA_DISTRIBUTION.md) and the detailed commands to resolve prerequisites.
Rendering/evaluation can be CPU work with substantial memory and licensed historical fonts;
inference/fitting require their documented CUDA environment. No measured end-to-end runtime or memory
minimum is claimed. Workstation use requires the same scientific contracts, not an arbitrary environment.

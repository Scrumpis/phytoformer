# Manuscript reproduction

Use the hash-bound scientific manifest for complete panel-level data, coordinate, checkpoint, track-order,
parameter and result identities. This guide routes operations; it does not replace the recorded protocols.
The adjacent current PDF is identified in `reorganization/manuscript_identity.json`; Methods discrepancies
are recorded in [publication readiness](PUBLICATION_READINESS.md).

## Panel-to-result map

| Panel | Claim / calculation | Canonical code |
|---|---|---|
| 1a | All 5313 human outputs x 176 plant targets; observed and shuffled pairwise correlations | `manuscript/figure1_canonical_20261004/code/fig1a_overall_distribution_histogram.R` |
| 1b | Maximum human-output correlation per plant target, with max-selected shuffled control | `manuscript/figure1_canonical_20261004/code/fig1b_best_match_histogram.R` |
| 1c | 175 recipient best matches across five classes; Total H3 excluded; observed and shuffled maxima | `manuscript/figure1_canonical_20261004/code/fig1c_best_match_categories.R` |
| 1d | Illustrative selected local profiles, human output550; not representative performance estimates | `manuscript/figure1_canonical_20261004/code/fig1d_genomic_tracks.R` |
| 2a | Matched 176-track held-out Pearson distributions: fine tuning versus scratch training | `revalidation/figure2_publication/prepare_figure2.py` |
| 2b | Fine-tuning vs converged frozen-trunk probes; mean of three subset medians +/- SE | `revalidation/figure2_publication/prepare_figure2.py` |
| 2c | 119 displayed bins at Chr4:14310000-14325000; test record5; local Pearson | `revalidation/figure2_publication/prepare_figure2.py` |
| 3a | 176-output x two measured-target global Pearson distributions | `manuscript/figure3_candidate_v16/code/build.py`; `plots/fig3a_alyrata_transfer_violin.R` |
| 3b | Selected browser profiles and local Pearson at scaffold_4:21900000-21950000 (1-based inclusive) | `plots/fig3b_genomic_tracks.R` |
| 3c | Cumulative top-q predicted/observed128bp-bin overlap enrichment; validation-guided same-mark output selection | `annotation/regulatory_retrieval_metrics.py`; `revalidation/run_retrieval_threshold_grid.py`; `revalidation/select_fig3c_channels.py`; `plots/fig3c_threshold_recovery.R` |

Figure 3 artwork was frozen by explicit user approval as `manuscript/figure3_candidate_v22/`; its freeze
record and SHA256 verifier are in that package. This freezes artwork only; the September4v2 science lineage
and manuscript reconciliation notes remain authoritative.

`reorganization/panel_index.json` retains the full current per-panel manifest entries, including
input results, final outputs, exact checkpoint hashes, geometry, metrics and known limitations.
It is a navigation snapshot, not a new approval authority. Old paths resolve through compatibility aliases.

## Original inputs through final artifacts

1. Curated SRA/GEO assay metadata → alignment/coverage → replicate-average BigWigs → target manifests:
   `preprocess/scripts/`, `preprocess/*targets*.txt`. Raw processing provenance must be checked against
   actual executed versions; target manifests alone do not prove raw-read or replicate identity.
2. TAIR10 reference and frozen sum/scale1 targets → leakage-filtered full-context windows →
   dataset `dataset_403c3e65774b1253`: 473 train, 46 validation, 46 test. Input 196608 bp,
   central 114688 bp target, 40960 bp crop per flank, 896 bins ×128 bp, 176 ordered outputs.
   Soft clips ATAC256/CAGE64/ChIP608. The dataset manifest is
   `revalidation/subset_finetune_frozen_preprocessing/dataset_manifest.json`.
3. Mammalian initialization is `EleutherAI/enformer-official-rough`, revision
   `affe5713ae9017460706a44108289b13c5fee16c`. Figure 1 uses all 5313 human outputs,
   pooled over 46 held-out windows, and matched whole-window-shuffled controls.
   Use `revalidation/run_fig1_human_zero_shot.sh` for prediction/evaluation and
   `revalidation/run_fig1_canonical_figure.sh` for original figure preparation. October artwork
   must use the frozen package code/source tables, not whichever plotting script was edited last.
4. Full fine-tuning uses `finetune/finetune_enformer.py`; strict evaluation uses
   `revalidation/evaluate_publication_checkpoint.py`. Final 176-output adapter: Softplus once,
   `post_transformer_embed=False`. Checkpoint SHA256
   `52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`;
   validation-selected epoch66, stopped74; Adam2e-4, warmup625, maximum100 epochs.
   Recorded full protocol: `revalidation/full_176_protocol_comparison/canonical_fp16_lr2e-4.json`.
5. Figure2b uses its own subset checkpoints and converged frozen-trunk probe heads, not the
   full176 checkpoint. Follow `revalidation/subset_finetune_frozen_preprocessing/` and the
   per-subset identities in panel2b. Summary unit is three subset medians; SE is across subsets.
6. Figure2a/Extended Data2 pair all176 tracks from fine-tuned and scratch evaluations.
   Figure2c uses test record5, Chr4:14310000–14325000,119 displayed bins; local correlations
   are not whole-track estimates. Current scratch-overlay artwork is in the October12 package.
7. A.lyrata MN47 uses the final Arabidopsis checkpoint and
   `revalidation/run_fig3_final_canonical_checkpoint.sh`, with its pinned scaffolds1–15 reference,
   processed observed manifests and September4v2 lineage. Global evaluation, local browser
   profiles and held-out retrieval are distinct analyses. Panel3b reports a one-based inclusive
   display interval scaffold_4:21900000–21950000; BED evaluation remains zero-based half-open.
8. Figure3c chooses same-mark channels42/81 using92 validation windows, then evaluates95 test
   windows (85120 bins). It is validation-guided signal retrieval: no target-species weight training,
   but target-species observations enter channel selection. Report top-q overlap enrichment with its
   precise background/threshold semantics, not average-precision or unbiased all-output prediction.
9. Intermediate tables and final paths are listed per panel in the JSON index. Preserve manifests,
   logs, failed attempts and exact source code alongside any newly reproduced run.

## Commands and runtime

Run all commands from repository root. The actual recorded Singularity subset command and image hash
are in `revalidation/PUBLICATION_COMMAND_LEDGER.md`; full protocol configs and Figure3 wrapper
encode material arguments. Example from that ledger (GPU/HPC work; **not run during cleanup**):

```bash
singularity exec --nv /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif \
  env PYTHON_BIN=/usr/bin/python \
  PHYTOFORMER_SUBSET_OUTPUT_ROOT=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_frozen_preprocessing \
  bash revalidation/subset_finetune_frozen_preprocessing/run_subset_finetune.sh \
  --subset tair10_targets_1_rep3 --seed 42 --run-direct
```

Do not execute this against existing results: select a new output root and preserve all parameters.
No full fresh end-to-end reproduction was performed by this cleanup. Figure builders can write into
their own package directories: reproduce in a separate copy/new output directory after inspecting
their arguments. Do not run frozen builders in place. Recorded commands take priority over a
reconstructed generic command. Source-data-only plotting is distinct from raw-read reproduction.

## Available checks and missing dependencies

```bash
python tools/validate_repository_structure.py
python analysis_records/20261022/verify_record.py
python -m pytest tests/publication_readiness tests/h2az_only
```

These validate structure, portable records and bounded scientific contracts. The environment-specific
validation log records actual commands/results. Full reproduction also needs external TFRecords,
FASTA/BigWig/GFF files, mammalian weights, subset/probe caches/checkpoints, fonts and exact SIFs.
Availability is measured in `reorganization/dependency_availability.json`; existence alone does not
verify content. This audit does not recompute every external hash or certify raw-read provenance.
Extended Data1 diagram and S1–S3 supplementary naming/layout need manuscript reconciliation;
donor/runtime/H2A.Z records exist but a complete final supplement assembly is not certified.

## Post-reorganization validation and safe plotting

See [final integration audit](FINAL_INTEGRATION_AUDIT.md) for corrected Figure3 discrepancy analysis,
clone checks and environment limits. `python tools/validate_repository_structure.py` now checks
repository-distributed files; add `--include-local-artifacts` for all retained moved scientific artifacts.
The initial all-files assertion was unsuitable for fresh clones and has been corrected without suppressing
missing required source. Excluded paths/hashes remain explicit in `integration_audit/artifact_policy.json`.

For a new source-table Figure2 candidate, the frozen assembler requires **all three arguments**:

```bash
Rscript manuscript/figure2_canonical_20261012/code/assemble_fig2_vector.R \
  --source-dir=manuscript/figure2_canonical_20261012/source_data \
  --scratch-paired=manuscript/figure2_canonical_20261012/source_data/paired_176_tracks.tsv \
  --outdir=/tmp/phytoformer_fig2_new_candidate
```

This is a proposed source-table rendering command, not an executed paper command or an exact
recreation of the later Measured-label artwork edit. Choose a non-existing output directory.
Do not run frozen Figure1 `code/render.sh` or its assembler against the original source directory.
The assembler writes diagnostic tables beside the source tables **even with a new outdir**.
Copy the entire package first, then use only copied inputs and outputs:

```bash
candidate=$(mktemp -d /tmp/phytoformer-fig1.XXXXXX)
cp -a manuscript/figure1_canonical_20261004/. "$candidate/"
Rscript "$candidate/code/assemble_fig1_vector.R" \
  --source-dir="$candidate/source_data" --outdir="$candidate" \
  --pairwise="$candidate/source_data/fig1_pairwise_metrics.tsv" \
  --shuffled-pairwise="$candidate/source_data/fig1_shuffled_pairwise_metrics.tsv" \
  --shuffled-best="$candidate/source_data/fig1_shuffled_best_matches.tsv"
```

Set `FONTCONFIG_FILE` to the absolute path of `plots/fontconfig-phytoformer.conf` and use the
recorded R libraries. On October 24 both frozen assemblers rendered successfully using host R4.3.2,
the existing user library and R libraries extracted locally from the retained plotting SIF into `/tmp`.
This mixed-runtime smoke is not the original container runtime: the container still cannot mount here.
Figure1 labels/dimensions and Figure2 histogram counts agree; SVGs are not byte-identical.
Figure2's frozen assembler emits two `Observed` labels preceding the approved `Measured` artwork edit.
Do not replace frozen artwork with these outputs. See the final integration audit for exact limits.

A Figure3-only development smoke succeeded using the existing system Python/native Cairo/librsvg
in a separate copy. It produced byte-identical SVG/PNG outputs; PDFs differ in bytes. The scientific
interpreter's native Cairo lookup failed. This does not resolve R-based Figure1/2 rendering or the
Figure3 builder's inherited absolute historical-provenance dependencies; see the final audit.
The October 24 rerun again matches rows/SVG/PNG bytes when `FONTCONFIG_FILE` is set. Build with
the existing system Python/native Cairo and validate with the scientific Python providing Pillow.
An interpreter lacking Pillow cannot execute the validator. PDF byte differences remain unsealed.

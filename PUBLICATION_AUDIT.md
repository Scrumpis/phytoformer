> **Current Extended Data Figures 2/3/4/6 freeze — 14 November 2026:**
> author-approved formatting revisions are canonical at
> `manuscript/extended_data_figures_2_3_4_6_canonical_20261114/`. Registry entries
> and hashes bind exact approved PNG/SVG/PDF and generation source. The historical
> scratch-comparison package named extended_data_figure2 is current manuscript ED5;
> its unchanged registry record is now under ED5. No manuscript or result changed.

> **Current Extended Data Figure 1 freeze — 14 November 2026:** author-approved
> cropped scripted ED1 is canonical at
> `manuscript/extended_data_figure1_canonical_20261114/`. The canonical manifest,
> `FREEZE.json` and hashes bind exact approved PNG/SVG/PDF and reusable source.
> Earlier ED1 missing-source/staging statements are historical. Word is unchanged.

> **Current Figure3 freeze —12November2026:** explicit user approval promotes
> `manuscript/figure3_canonical_20261112/` as the current canonical Figure3.
> `FREEZE.json`, SHA256SUMS and CANONICAL_SCIENTIFIC_MANIFEST.json bind the exact
> approved artwork. Panels3a/3b retain their existing lineage; primary3c now uses
> independently audited annotation-aware AP. Older v22/enrichment authority statements
> below are historical. Manuscript wording reconciliation remains separate.

> Current cross-figure scientific authority: `CANONICAL_SCIENTIFIC_MANIFEST.json` (12 October 2026; Nature Genetics). September 4 v2 supplies all Figure 3 panels/statistics; August 31 downstream Figure 3 references below are historical. Existing component provenance remains valid where retained by the manifest.

# Current canonical manuscript Figure 2 — 2026-10-04

The approved Measured-label Figure 2 is frozen in `manuscript/figure2_canonical_20261004/`. The authoritative `revalidation/figure2_publication/CANONICAL_NATURE_PLANTS_FIG2.json` now points there. This is a label-only artwork promotion; data and statistics remain the August 31 canonical analysis. The older submission-canonical section below is historical and its artwork path is superseded; its scientific provenance remains valid.

# Phytoformer publication-readiness audit

## SUBMISSION-CANONICAL Nature Plants Figure 2 (frozen 2026-08-31)

The sole canonical Figure 2 and associated Results data for Nature Plants
submission are frozen at:

`/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3`

The machine-readable authority is
`revalidation/figure2_publication/CANONICAL_NATURE_PLANTS_FIG2.json`; the
human-readable marker is `CANONICAL_NATURE_PLANTS_FIG2.md`. The output root
contains the final SVG/PDF/PNG, source tables, panel files, validation report,
complete `SHA256SUMS`, and manuscript Results summaries in Markdown and TSV.

Canonical identity:

- dataset `dataset_403c3e65774b1253` (473/46/46 leakage-safe split;
  sum/scale1; ATAC/CAGE/ChIP soft clips 256/64/608);
- canonical validation-selected full-model checkpoint SHA-256
  `52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`;
- converged linear-probe subset results from
  `subset_frozen_preprocessing/figure2b_converged_probes_20260830`;
- Figure 2c held-out test record 5, `Chr4:14310000-14325000`, using ATAC
  `SRR12362023_avg4`/`ENCFF133IZI`, CAGE
  `SRR10881981_avg3`/`ENCFF006FZE`, and ChIP
  `SRR31357470_avg2`/`ENCFF967TSR`.

The observed Figure 2c arrays were re-decoded from the canonical TFRecord and
matched exactly; fine-tuned and zero-shot arrays matched their canonical
prediction tensors exactly. Artwork validation passed with embedded Arial,
editable vectors, no raster panels, and the intentional removal of vertical
polygon-edge hairlines while retaining lower baselines.

The final typography-only v3 polish renders every Pearson correlation symbol
as lowercase italic *r* (two axis titles and six Figure 2c annotations). All
four scientific source tables and the Figure 2c correlation table are
byte-identical to frozen v2; no value, data selection, or geometry changed.

A download-ready Nature Plants source-file package is stored at
`/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/nature_plants_figure2_source_files_20260831_v3`,
with a compressed companion archive at the same path plus `.tar.gz`. It
contains the canonical assembled and panel-level vector artwork, exact plotted
TSVs, provenance and validation records, Results summaries, and the exact
plotting/theme/validation code. Its internal `SHA256SUMS` verifies all files;
the archive SHA-256 is
`db4b345a072f50496825c86dcb97448a48fc2586c20c55be405185424b6f969a`.

All best-match, global-plant, shared-locus, earlier Chr4, and failed Figure 2
directories are retained only as audit provenance and are explicitly
noncanonical. They must not supply submission artwork or manuscript numbers.
Changing this designation requires a new explicit audit record and new hashes;
it must never occur by silently changing a symlink or plotting default.

## Nature Portfolio main-figure production standard (2026-08-30)

The authoritative, project-wide standard for Figures 1--3 is recorded in
`revalidation/FIGURE_PRODUCTION_STANDARD.md` and implemented in
`plots/fig1_theme.R`. It was checked against the current Nature Research Figure
Guide URLs listed in that document. All future authoritative main figures use
Arial, editable embedded vector text, 5--7 pt ordinary typography, 8 pt bold
upright lowercase panel labels, 89/183 mm column widths, a 170 mm height
ceiling, RGB, visible axes/ticks, no background grids, 0.25--1 pt strokes, and
canonical SVG plus PDF outputs. Raster compatibility assemblers are explicitly
non-authoritative.

Audit date: 2026-07-17

Repository commit: `6091e699a08706e12ee7366ca43dd391f34358f5` (`main`, commit date 2026-07-12)

Mode: audit only; no production code, tests, configuration, environments, data, checkpoints, result tables, or figures were changed.
Worktree note: `AGENTS.md` was already untracked when the audit began and was read but not modified; `PUBLICATION_AUDIT.md` is the only file created by this audit.

## Evidence notation

- **Verified (V):** observed directly in this checkout or established by a read-only structural calculation over committed files.
- **Inferred (I):** the most likely data flow from filenames, documentation, defaults, and compatible interfaces, but not proven by a run manifest or artifact.
- **Unresolved (U):** cannot be established from the repository and current environment.

Line references below describe the audited commit. The manuscript and captions were not supplied, so the wording and scope of the four conclusions are inferred from the repository README files, panel labels, and output names.

## Executive determination

**This checkout is not yet publication-ready as a self-contained, auditable computational record.** It contains substantial pipeline code and target manifests, but none of the checkpoints, TFRecords, prediction BigWigs, metric tables, run manifests, or final figures needed to verify the reported values. More importantly, the audit found several issues that require artifact recovery and recomputation before submission:

1. **The committed evaluator used by both cross-species conclusions does not parse.** `zero_shot/eval_zero_shot.py:644-645` contains a line-broken `args.progress` identifier. Therefore Figure 1 and Figure 3 result tables cannot have been generated by this exact file. A different or locally repaired evaluator must have been used, but that version and its equivalence are unavailable.
2. **The nominal largest minimal-track subsets are internally inconsistent.** With the committed Arabidopsis metadata, the current selector can choose only 61 unique ATAC descriptions, so each nominal `64 ATAC + 64 ChIP` subset has 125 tracks. Its manifest claims 128, training counts 125, and evaluation derives 128 from the filename.
3. **Fine-tuning evaluation likely applies Softplus twice.** Training consumes `HeadAdapterWrapper` output directly, while the historical evaluator applied `F.softplus` again. The repository pins `enformer-pytorch==0.8.10`, and the upstream wrapper documents/defaults to a Softplus output activation. The exact installed 0.8.10 source is unavailable locally, so this must be confirmed inside the publication container and the metrics recomputed.
4. **The A. lyrata “zero-shot” artifact identity is ambiguous.** The same zero-shot README documents both a pure A. thaliana checkpoint and checkpoints trained with one A. lyrata track to predict the other. The prediction manifest does not record checkpoint hash, selected head, or training lineage, and the result artifacts are absent.
5. **Dataset separation in the archived preprocessing output is violated by input context.** Subsequent HPC artifact recovery established that the 114,688-bp target regions do not overlap across splits, but their 196,608-bp inputs contain 18 cross-split overlaps after adding 40,960 bp of context per side: 9 train–validation, 8 train–test, and 1 validation–test pair. A deterministic filtered-manifest correction is now provided, but publication fine-tuning and evaluation must be regenerated from that corrected manifest.

These findings do **not** by themselves prove that the biological conclusions are false. They mean that the current repository cannot establish which exact computations support them, and at least the minimal-track maximum point is inconsistent under the committed workflow.

### Conclusion-level readiness

| Conclusion | Directly traceable source path | Publication artifact status | Readiness judgment |
|---|---|---|---|
| Mammal-to-A. thaliana zero-shot | Base Enformer human head → Arabidopsis sequence → all-pairs BigWig evaluation → Figure 1 | No FASTA/BED/BigWigs/tables/panels; evaluator has a syntax error | **Blocked.** Human-head path is traceable, but values and exact evaluator version are not. Separate mouse evidence is not present. |
| A. thaliana fine-tuning | Averaged Arabidopsis tracks → Basenji TFRecords → 176-track adapter training/evaluation → Figure 2A/2C | Corrected split manifest, coverage HDF5, metadata, and TFRecords recovered and validated externally; no corrected checkpoint/metrics/predictions/panels yet | **Corrected training prepared; blocked pending execution and downstream recomputation**, including checkpoint identity and hard-coded panel-value replacement. |
| Minimal-track fine-tuning | Target subset construction → per-subset TFRecords → fine-tuned and linear-probe evaluations → Figure 2B | No subsets/runs/summaries/table/panel; verified 125-versus-128 inconsistency | **Not valid under the current top-size workflow.** All points require completeness/provenance checks; the largest point must be reconstructed or relabelled. |
| A. thaliana-to-A. lyrata zero-shot | 176-track A. thaliana checkpoint → A. lyrata sequence → two observed A. lyrata ChIP tracks → Figure 3 | No checkpoint/predictions/rankings/retrieval tables/panels; evaluator has a syntax error; checkpoint lineage ambiguous | **Blocked.** Pure zero-shot status and all displayed values are unresolved. |

## Repository evidence boundary

### Present and directly inspectable

- Source code and shell/R wrappers for preprocessing, fine-tuning, zero-shot prediction, evaluation, retrieval analysis, and figure construction.
- Three committed target manifests:
  - `preprocess/targets_human.txt`: 5,313 contiguous indices (`0..5312`), comprising 3,991 ChIP, 674 DNase, 638 CAGE, and 10 ATAC descriptions.
  - `preprocess/athaliana_tair10_targets.txt`: 176 contiguous indices (`0..175`), 176 unique identifiers and file paths, comprising 109 ChIP, 64 ATAC, and 3 CAGE tracks.
  - `preprocess/alyrata_targets.txt`: two tracks, H3K27me3 at index 0 and H3K4me3 at index 1.
- Container/environment recipes and snapshots, but not immutable container digests tied to individual runs.
- Static syntax evidence: all 17 R files parsed; all 29 shell/Slurm files passed `bash -n`; 47 of 50 Python files parsed. The three Python syntax failures were:
  - **publication-relevant:** `zero_shot/eval_zero_shot.py:645`;
  - non-promoted helper: `preprocess/scripts/optional/tfr_peek.py:5`;
  - development script: `finetune/scripts/dev/finetune_enformer_pytorch.py:89`.

### Absent from this checkout

No `.pth`, `.pt`, `.ckpt`, `.tfr`, `.bw`, `.bigWig`, `.h5`, `.npz`, result `.csv`, figure `.png/.pdf/.tiff`, run log, source FASTA/GFF/BED, or result directory is committed. In particular, the following publication-critical items are absent:

- filtered source metadata and the manually curated replicate-group table;
- raw/aligned reads, BAMs, source BigWigs, and averaged BigWigs;
- exact TAIR10 and A. lyrata FASTA/GFF/gap files and checksums;
- `contigs.bed`, `sequences.bed`, `statistics.json`, copied target tables, coverage HDF5 files, and TFRecords;
- base-model snapshot/revision and every fine-tuned checkpoint;
- prediction BigWigs and `preds_list.tsv` from the publication runs;
- `pairwise_metrics.csv`, `pairwise_metrics_updated_targets.csv`, per-target rankings, fine-tuning metric CSV/JSON files, subset summaries, and retrieval summaries;
- panel files and assembled Figures 1–3.

The root README points to a Zenodo deposit, but no archive manifest or checksums are included locally, and the deposit contents could not be validated in this environment.

## Shared upstream data and model lineage

### Arabidopsis signal preparation

The documented route is:

`SRA/GEO metadata → filter/manual curation → FASTQ → TAIR10 alignment/deduplication → coverage BigWig → replicate grouping/averaging → target manifest`.

Relevant code:

- `preprocess/scripts/align_dedup.sh`: BWA-MEM2 alignment, coordinate sort, duplicate removal, and BAM indexing.
- `preprocess/scripts/slurm/bam_cov.sb` and `preprocess/docker/basenji_minimal/bam_cov.py`: TAIR10 coverage generation with `-m 10 -s 32 -g`.
- `preprocess/scripts/group_by_geotitle.py` plus the manual procedure in `preprocess/README.md`: replicate grouping.
- `preprocess/scripts/avg_bw_groups.py`: basewise `np.nanmean` over groups of at least two BigWigs; group metadata are inherited from the first row.
- `preprocess/scripts/make_targets.py`: target manifest construction. The committed rules are ATAC `(clip=64, scale=1, sum)`, CAGE `(384, 1, sum)`, and ChIP `(32, 2, mean)`.

**V:** Every committed A. thaliana target identifier is an averaged signal: 134 `_avg2`, 29 `_avg3`, 11 `_avg4`, and 2 `_avg5`.

**V:** `make_targets.py` can resolve multiple `{SRR}*.dedup.bw` matches by greatest `_avgN` and then file modification time. This makes source-directory state part of target provenance.

**U:** The source metadata, group membership, excluded runs, and underlying BigWigs are absent, so biological replicate membership and averaging cannot be reconstructed.

There is also a scope inconsistency to resolve. `preprocess/README.md:70-72` says metadata were filtered to non-mutant reference genotypes, but the committed A. thaliana manifest includes explicit mutant/perturbation descriptions, including `H1866K_mutant` (index 44), `ddm1` (indices 100 and 103), `hta6712` (index 102), and infection/treatment tracks. This may be a documentation error rather than a data error, but manuscript population claims must match the actual manifest.

### Arabidopsis TFRecord geometry and splits

The promoted full-data configuration is `preprocess/scripts/slurm/basenji_data.sb`; minimal subsets use the same geometry in `evaluation/basenji_data_subset_serial.slurm`.

| Setting | Committed value |
|---|---:|
| DNA input length | 196,608 bp |
| Crop/context per side | 40,960 bp |
| Central target span | 114,688 bp |
| Pool/bin width | 128 bp |
| Target bins | 896 |
| Train and test stride | 196,608 bp |
| Validation fraction | 0.10 |
| Test fraction | 0.10 |
| Split seed | Basenji default 44 |
| Long-contig break threshold | Basenji default 786,432 bp |
| Target serialization | float16, GZIP TFRecord |

**V:** `basenji_data.py` creates 114,688-bp central target intervals; `basenji_data_read.py` reads and pools signal over those intervals; `basenji_data_write.py` extends DNA by 40,960 bp on both sides to make the 196,608-bp input. Target channels are written in target-manifest row order.

**V:** The proportional split path recursively breaks long contigs, randomly assigns the resulting pieces to train/valid/test, and rejoins only adjacent pieces assigned to the same fold. It is not a chromosome holdout.

**V:** Recovered `sequences.bed` contains 492 train, 47 validation, and 46
test target windows. There are no target-region overlaps across splits.
Expanding each interval by 40,960 bp per side and clipping only to FASTA
chromosome boundaries identifies 9 train–validation, 8 train–test, and 1
validation–test full-input overlap pairs. Implementation validation on
2026-07-23 also identified two train–train full-input overlap pairs, on Chr2
and Chr4. This contradicts the earlier premise that within-split full inputs
were disjoint.

The correction in
`preprocess/scripts/filter_split_input_overlaps.py` applies fixed priority
`test > valid > train`: it removes all 17 implicated training windows and the
one validation window that overlaps test, while preserving all 46 test windows.
After cross-split filtering, the correction applies maximum-cardinality greedy
interval scheduling independently within each split and chromosome, ordered by
full-input end, full-input start, and original source-line number. This removes
two additional training windows. A within-test overlap is a hard failure rather
than permission to remove test data. Final expected counts are 473 train, 46
validation, and 46 test. Cross-split and within-split removals are written to
separate BED files, and `sequences.bed` is written only after all six overlap
checks pass. Lightweight validation against the recovered FASTA and manifest on
2026-07-23 confirmed 17 cross-split train removals, 1 cross-split validation
removal, 2 within-train removals, final counts of 473/46/46, and zero overlap
pairs in all six categories.

`preprocess/scripts/slurm/basenji_data_no_split_overlap.sb` then invokes the
unmodified container `basenji_data.py` with `--restart`, which reads the
filtered manifest from the new output directory. Corrected preprocessing
completed on 2026-07-23. Independent validation confirmed:

- 473 train, 46 validation, and 46 test examples agree exactly among
  `sequences.bed`, TFRecord framing, and `statistics.json`;
- zero train–train, validation–validation, test–test, train–validation,
  train–test, and validation–test full-input overlap pairs;
- zero duplicate target intervals and zero duplicate full-input intervals;
- all 565 target intervals are 114,688 bp;
- every TFRecord sequence is 196,608 bytes and every target is 315,392 bytes,
  corresponding to 896 × 176 float16 values;
- all expected coverage files `seqs_cov/0.h5` through `175.h5` exist, are
  readable, nonempty, and total 176;
- corrected `targets.txt` has SHA-256
  `c7c8e41c54beb6626272133f44244f0bea21aed0ecebbea2985516d638d82543`,
  identical to the supplied runtime target manifest;
- no target interval intersects `gaps_tair10_clean.bed`; 10 distinct
  full-input windows intersect assembly gaps in their flanking context (12
  window–gap pairs), consistent with the existing target-exclusion behavior.

The corrected dataset is structurally ready, but the original checkpoint is
not valid evidence for it. A new 176-track checkpoint must be trained from the
corrected TFRecords and bound to the corrected manifest and run provenance.

### Shared model identity

Historical prediction and fine-tuning load
`from_pretrained("EleutherAI/enformer-official-rough")` without a pinned
revision. The publication fine-tuning wrapper pins the resolved cached revision
`affe5713ae9017460706a44108289b13c5fee16c` and its
`pytorch_model.bin` SHA-256
`99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c`,
and requires offline loading from that snapshot. The base architecture exposes
human and mouse heads with 5,313 and 1,643 outputs in the [upstream Enformer-PyTorch documentation](https://github.com/lucidrains/enformer-pytorch). The repository provides the 5,313-row human metadata but no 1,643-row mouse metadata or mouse channel map.

The fine-tuned model is constructed with `HeadAdapterWrapper(enformer=..., num_tracks=T, post_transformer_embed=False)`. Training saves only `model.state_dict()`. The checkpoint therefore does not self-describe:

- base-model revision/hash;
- head size and target-manifest checksum/order;
- training data/splits;
- command/configuration/seed;
- code commit and environment;
- optimizer, epoch, best validation loss, or warning/restart history.

## Conclusion 1: mammal-to-A. thaliana zero-shot transfer

### Generating path

| Stage | Script | Inputs/configuration | Intermediates | Expected output | Evidence |
|---|---|---|---|---|---|
| Optional regional extraction | `zero_shot/split_genome_region.sh` | TAIR10 FASTA/GFF; README example splits Chr4 in half | regional FASTA header such as `Chr4:9292529-18585056`; shifted GFF | half-chromosome FASTA/GFF | V code; U exact publication files |
| Prediction | `zero_shot/run_zero_shot.py` | `preprocess/targets_human.txt`; base mode; default `--base-head human`; TAIR10/Chr4 FASTA; 196,608 bp input; 896×128-bp center; 896-bin stride | in-memory human-head channel selection, default channel = manifest index | `predictions/{identifier}.pred.bin128.bw`; `preds_list.tsv` | V code; I publication command from `zero_shot/README.md`; U artifacts/model revision |
| TSS-window generation | `evaluation/make_windows.sh` | GFF and FASTA; 4,096-bp TSS-centered windows; greedy non-overlap | 1-based GFF TSS converted to BED0; regional names shifted by `start-1` | `*.win4096.nonoverlap.bed` | V code; U exact BED/command |
| Evaluation | `zero_shot/eval_zero_shot.py` via `zero_shot/slurm/eval_zero_shot.sb` | predicted manifest; Arabidopsis target manifest; half-Chr4 BED; 512-bp evaluation bins; target `sum_stat` | cached binned vectors; per-target rankings | `pairwise_metrics.csv`, per-target `rankings.tsv`, prioritized/numeric summaries, `summary.json`, optional plots | V intended code/wrapper; **V current syntax failure**; U executed version and all outputs |
| Figure panels | Figure 1 R scripts | metric table(s), observed/predicted BigWigs | panel-specific TSVs and raster panels | Figure 1A–D and assembled Figure 1 | V plotting code; U inputs/outputs |

The prediction geometry is internally coherent at default settings: `196608 - 896×128 = 81,920`, so the central output begins 40,960 bp into each input. `run_zero_shot.py` forces a final window at a chromosome end and drops overlapping output bins when windows overlap.

The prediction manifest records only index, copied genome value, identifier, output path, sum statistic, and description. It omits command, code commit, model revision/hash, selected base head/channel map, FASTA hash, geometry, dtype, and software versions. Out-of-range base channels are only warned and skipped after BigWig writers have already been opened, so a manifest can include empty outputs.

### Figure 1 panel provenance

| Panel | Plot script | Direct inputs | Computation | Final outputs | Audit finding |
|---|---|---|---|---|---|
| 1A overall distribution | `plots/fig1a_overall_distribution_histogram.R` | `pairwise_metrics.csv` | finite `pearson` values over all prediction-target pairs; median and histogram | `fig1a_overall_pairwise_correlations.tsv`; `fig1a_overall_pairwise_correlation_histogram.{png,pdf}` | For 5,313×176 complete pairing, 935,088 rows are expected. Input is absent and completeness is not asserted. |
| 1B biological-category heatmap | `plots/fig1b_biological_category_heatmap.R` | `pairwise_metrics_updated_targets.csv` | reparses descriptions into classes, excludes generic groups, aggregates pair rows by category | `fig1b_global_biological_category_summary.csv`; `fig1b_global_biological_category_heatmap.{png,pdf}` | The “updated targets” table is absent and no script derives it from `pairwise_metrics.csv`; metadata edits are untraceable. Pair-weighted means are not equal-weighted biological units. |
| 1C best-match distribution | `plots/fig1c_best_match_histogram.R` | same undocumented updated table | maximum `pearson` among 5,313 human tracks for every Arabidopsis target | `fig1c_best_matches_by_target.tsv`; `fig1c_best_match_correlation_histogram.{png,pdf}` | No null/max-statistic control; the maximum of 5,313 autocorrelated signals can look strong by selection alone. |
| 1D genomic tracks | `plots/fig1d_genomic_tracks.R` | hard-coded human prediction `ENCFF033QAN.pred.bin128.fixed.bw`; observed A. thaliana H2AZ, H3K27me3, and ATAC BigWigs | fixed Chr4 interval; each trace independently capped/scaled | `fig1d_human_zeroshot_athaliana_tracks.{png,pdf}` | No script creates `.fixed.bw`; `R = 0.46/0.2/0` are literal labels, not table-derived. Coordinate “fix,” metric scope, and displayed values are unresolved. |
| Assembly | `plots/assemble_fig1.R` | four panel PNGs | raster composition | `fig1_assembled.{png,pdf}` | No final artifacts/checksums. |

### Claim scope

**V:** The repository’s executable example uses only `targets_human.txt`; the CLI defaults to the human head; panels label “Human” and “Best human match”; the human manifest has the required 5,313 channels.

**V:** `plots/README.md` calls Figure 1 “Human and mouse zero-shot,” but no mouse metadata, mapping, command, output, or mouse-specific panel is present.

**Conclusion:** A human-to-A. thaliana analysis is traceable. A claim of replication across both human and mouse, or general mammalian-head behavior, is unsupported by this checkout. Calling human “mammal” is taxonomically true but should not imply evidence from multiple mammalian heads.

### Evaluation semantics requiring validation

- Missing BigWig coverage is rasterized as zero, including partial bins.
- Constant vectors return approximately `r=0` because an epsilon is added to the denominator, rather than being marked undefined.
- Prediction and target vectors of different lengths are silently truncated to the shorter length.
- The shared cache key hashes bin size, region count, first region, and last region, but not interior BED intervals; two different BEDs can collide. Cache identity uses path and integer mtime rather than content hash, and concurrent writes are not atomic.
- Optional linear calibration changes the `pearson` column, while `pearson_raw` remains uncalibrated. The committed Slurm wrapper does not request calibration, but the actual publication command is missing.
- The evaluator currently cannot start because of the syntax error. Any published result necessarily used another code state.

## Conclusion 2: A. thaliana fine-tuning

### Generating path

| Stage | Script | Inputs/configuration | Expected intermediates/outputs | Evidence and gaps |
|---|---|---|---|---|
| Signal/manifest creation | preprocessing scripts described above | curated A. thaliana SRRs and TAIR10; 176-track runtime target table | averaged BigWigs and target manifest | V committed candidate manifest; U source/grouping data and equality to runtime `/data/tair10_targets.txt` |
| Split/TFRecord construction | `preprocess/scripts/slurm/basenji_data_no_split_overlap.sb` → unmodified container `basenji_data.py`, `_read.py`, `_write.py` | filtered manifest and geometry above | corrected `targets.txt`, `sequences.bed`, 176 HDF5 files, `statistics.json`, 565 TFRecord examples | V code and independently validated artifacts |
| Training | `revalidation/slurm/finetune_full_176_no_overlap.sb` → `finetune/finetune_enformer.py` | pinned base snapshot; corrected TFRecords; 176 outputs; seed 42; batch 2; accumulation 8; Poisson NLL; 60 epochs; patience 8; warmup 625 optimizer updates; RC; ±3-bp sequence-only jitter | job-specific logs/provenance and corrected-data checkpoint | V prepared code; U execution/checkpoint |
| Evaluation | `finetune/eval_enformer.py` | train/valid/test globs; default test; checkpoint; optional RC TTA | `per_track_metrics.csv`, `summary.json`, `plot_pairs.npz`, diagnostic plots | V canonical code; I Figure 2A generator; U command/results |
| Genome-wide/track prediction | `zero_shot/run_zero_shot.py --checkpoint ...` | fine-tuned checkpoint; A. thaliana target manifest; TAIR10 FASTA | 176 prediction BigWigs and `preds_list.tsv` | I likely Figure 2C generator; U command/manifest/checkpoint |
| Figure panels | Figure 2A and 2C scripts, then `assemble_fig2.R` | metric CSV and selected BigWigs | plotted TSVs/panels/assembled figure | V plotting logic; U artifacts |

The canonical publication entry points are `finetune/finetune_enformer.py` for
training and `finetune/eval_enformer.py` for evaluation. Historical and masked
implementations under `finetune/dev/` are not canonical publication workflows.

### Training behavior

**V:**

- All parameters returned by `model.parameters()` are optimized with Adam; this is full fine-tuning plus a new 176-track head, not a frozen-backbone adapter.
- The publication trainer now accepts `--seed` (default 42) and seeds Python,
  NumPy, PyTorch CPU, and all visible PyTorch CUDA generators before model
  construction. DataLoaders are iterable, unshuffled, and explicitly use
  `num_workers=0`, so no worker seeding is required. Deterministic algorithms
  are not forced: CUDA kernels, mixed precision, and enabled TF32 may retain
  platform-dependent nondeterminism, which the wrapper records rather than
  silently changing performance behavior.
- `--reverse_complement` is declared as `store_true` with `default=True`, so the command line cannot disable it.
- RC reverses/complements DNA and reverses target bins without permuting track channels.
- Jitter shifts and zero-pads only the input sequence by up to ±3 bp while leaving targets fixed. This may be intentional regularization, but its alignment contract is not independently tested.
- NaN/Inf and CUDA-OOM batches are skipped. Counts are not placed in a run summary; the README recommends restarting if skips become common.
- Gradient accumulation counts only batches that successfully contribute
  gradients. Full groups step after eight batches; a final partial group is
  rescaled by `8 / actual_batches` before stepping, so all 473 training
  examples can contribute. NaN/Inf skips do not increment the accumulation
  count, and CUDA OOM clears both gradients and accumulation state.
- Publication warmup is 625 accumulation-adjusted optimizer updates,
  approximately the prior 5,000-batch intent divided by eight. With 473
  examples and batch size 2, each epoch has 237 batches and 30 optimizer
  updates, for at most 1,800 updates over 60 epochs.
- The canonical trainer requires CUDA and fails rather than silently falling
  back to CPU.
- Validation can skip invalid batches; if all are skipped, the divisor fallback produces an apparent zero loss. Only `valid-0.tfr` is used by the default/wrapper even if more validation shards exist.

### Evaluation and metric behavior

**V:**

- The evaluator reconstructs the model and loads checkpoints with `strict=False`; missing and unexpected keys are printed but do not fail the run.
- `per_track_metrics.csv` contains numeric track indices and metrics but no identifier/description, target-manifest hash, checkpoint hash, or file list.
- Pearson pools all evaluated examples and bins per track using streaming sufficient statistics. It has no finite-value mask; constant tracks are returned near zero rather than explicitly undefined.
- Summary means use `nanmean`; Figure 2A filters nonfinite rows without asserting that all 176 tracks are present.
- “Explained variance” uses squared residual sum rather than `Var(residual)`, and its denominator aggregates within-batch variances. “R²” also uses per-batch rather than global target means. Spearman uses double `argsort` without tie correction and averages per-batch estimates. Any reported non-Pearson metric requires independent recomputation.
- The mean-Pearson confidence interval bootstraps tracks as independent units, although tracks include related assays, conditions, and replicate-derived signals.

**High-priority activation contract:** `HeadAdapterWrapper` is constructed without overriding `output_activation`. Training feeds `model(seq)` directly to Poisson NLL. Evaluation calls `model(seq)` and then applies `F.softplus` before every metric; the linear probe does the same during its training. The pinned environment says `enformer-pytorch==0.8.10`; the [current upstream implementation](https://github.com/lucidrains/enformer-pytorch/blob/main/enformer_pytorch/finetune.py) documents/defaults to a Softplus output head. If the publication environment matches that implementation, fine-tuned evaluation applies a second nonlinear Softplus, whereas checkpoint selection used one. This changes Pearson as well as scale-sensitive metrics, and gives fine-tuned and linear-probe optimization different effective contracts.

### Figure 2 panel provenance

| Panel | Direct inputs and script | Computation/output | Audit finding |
|---|---|---|---|
| 2A per-track correlation | `eval_out_finetuned/per_track_metrics.csv` → `plots/fig2a_track_correlation_histogram.R` | finite `pearson_r`, median, histogram → `fig2a_per_track_correlations.tsv` and `fig2a_per_track_correlation_histogram.{png,pdf}` | Input/checkpoint/split/TTA absent. No assertion for exactly 176 unique tracks and no metadata join. Likely affected by the output-activation issue. |
| 2B minimal tracks | Separate conclusion, mapped below | mean Pearson versus track count for fine-tuning and linear probe → `fig2b_subset_track_count_performance.tsv/.png/.pdf` | Current maximum subset is inconsistent; aggregate can silently omit runs. |
| 2C example tracks | `plots/fig2c_genomic_tracks.R` with hard-coded BigWigs over `Chr4:14,310,000-14,325,000` | human zero-shot, fine-tuned, and observed tracks for ATAC/CAGE/ChIP → `fig2_tracks_zeroshot_finetuned_true_by_assay.{png,pdf}` | Six `R` labels (`0.18/0.78`, `0.22/0.57`, `0.27/0.79`) are literal. The exact checkpoint, metric scope, and selection rule are absent. Each track uses its own 99.5th-percentile y scale; observed raw BigWigs are displayed at 25 bp without applying the training target transformation. Empty imports become zero traces. |
| Assembly | `plots/assemble_fig2.R` | combines A/B/C PNGs | Searches fallback directories and takes the first match, so stale panels can be selected. No assembled artifact/checksum is present. |

The A. thaliana manifest maps the Figure 2C fine-tuned/true tracks to ATAC index 21 (`SRR12362023_avg4`), CAGE index 142 (`SRR10881981_avg3`), and ChIP index 2 (`SRR31357470_avg2`, H3K36me3). The human zero-shot files are three separately selected human ChIP channels. The rationale for those human matches and whether the literal `R` values are genome-wide, interval-specific, raw, or calibrated is unresolved.

## Conclusion 3: minimal-track fine-tuning

### Generating path

| Stage | Script | Inputs/configuration | Expected output | Evidence/gap |
|---|---|---|---|---|
| Balanced subset selection | `evaluation/subset_targets.py` | full target table; sizes 1,2,4,8,16,32,64 per assay; ATAC+ChIP only; seed 43; README requests 3 replicates | 21 subset TSVs, per-replicate ATAC/ChIP orders, `manifest.json` | V code/current metadata defect; U publication subsets |
| Per-subset preprocessing | `evaluation/basenji_data_subset_serial.slurm` | same FASTA/gaps and Basenji geometry/split seed 44 | per-subset target copy, split BEDs, HDF5, TFRecords, statistics | V wrapper; U artifacts; wrapper accepts partial prior directories |
| Per-subset full fine-tuning | `evaluation/finetune_subsets.sb` → external HPC copy of `finetune_enformer.py` | actual target row count; only valid-0; batch 2; accumulation 8; 100 epochs; RC/jitter | `{subset}_finetuned_enformer.pth` and log | V wrapper; U identity of externally copied trainer/checkpoints/runs |
| Fine-tuned and linear-probe evaluation | `evaluation/eval_subset.sb` → external HPC copy of `eval_enformer.py` | **track count derived as filename N×2**; test split; RC TTA; fine-tuned checkpoint or 5,000-step frozen-trunk probe | per-baseline `summary.json`, `per_track_metrics.csv`, diagnostics | V wrapper; U external script identity/results |
| Aggregation | `evaluation/compare_subsets.py` | every available summary under matching subset folders | `overall_compare/overall_compare_subsets.csv`, PNG/PDF | V code; U exact command/contributing runs |
| Figure 2B | `plots/fig2b_subset_track_count_performance.R` | `overall_compare_subsets.csv` | plotted TSV, PNG/PDF | V plot logic; U table/panel |

### Verified maximum-subset defect

`subset_targets.py` always de-duplicates by `group_key`. When `--group_by_regex` is empty, the group key is the entire description, so exact duplicate descriptions are still suppressed. Its preflight check counts raw modality rows rather than unique keys.

The committed A. thaliana manifest has:

- 64 ATAC rows but **61 unique ATAC descriptions**;
- three duplicate ATAC-description pairs:
  - `ATAC:seedling (12d) 16_8h 22C`;
  - `ATAC:flower (28-35d) 16_8h 23C 2d_strat_4C`;
  - `ATAC:leaf 22C`.

A read-only in-memory execution of the selector’s current logic with seeds 43, 44, and 45 produced 61 ATAC + 64 ChIP = **125 rows** for every nominal `N=64` replicate.

The consequences are:

1. the generated filename says `tair10_targets_64_repN.txt`;
2. the generated manifest declares `ATAC_count=64`, `ChIP_count=64`, although the ATAC description list has only 61 entries;
3. training counts the actual table and builds a 125-channel checkpoint;
4. evaluation derives `NUM_TRACKS=64×2=128` from the filename;
5. the evaluator and checkpoint/TFRecord channel counts therefore disagree. With the current model loader this is expected to fail on head-size mismatch or otherwise be scientifically invalid; it was not executable locally because dependencies/artifacts are absent;
6. missing size-128 summaries can then be silently omitted by aggregation.

Thus any published “128-track” point must have used different metadata/code, failed and been omitted, or been mislabeled. The absent subset and run artifacts are necessary to decide which.

### Replicate and aggregation semantics

**V:**

- Subsets are cumulative within each replicate seed, but different replicate seeds select different target compositions.
- These “replicates” are random subset draws, not biological replicates and not repeated optimization seeds. Each selected track is already a replicate-averaged signal.
- Training itself has no fixed seed, so subset composition and optimization noise are conflated.
- Each subset is evaluated only on the tracks used to train that subset. Mean Pearson therefore changes both with track count and with the difficulty/composition of the evaluated track set. A curve cannot be uniquely attributed to the number of training tracks without a fixed-anchor analysis.
- `eval_subset.sb` exits with status zero when data/checkpoints are missing. Submission skips any existing summary without checking its split or provenance.
- `compare_subsets.py` skips missing, unreadable, or nonfinite summaries; does not require all three replicates or both baselines; and does not filter evaluation split unless explicitly requested. The output contains `n_reps`, but Figure 2B does not enforce or display completeness.
- Figure 2B uses fixed y limits 0.25–0.8, which can omit points/error bars outside that range.

### Minimal-track intermediates and outputs

For each intended subset, a publication bundle should contain:

- immutable subset TSV plus its SHA-256;
- actual modality/track count, original full-manifest indices, descriptions, and cumulative order;
- `manifest.json` with actual rather than requested counts;
- common split manifest hashes (`contigs.bed`, `sequences.bed`) and `statistics.json`;
- every TFRecord hash;
- fine-tuning command/config/seed, warnings, log, checkpoint hash, and strict load report;
- linear-probe command/seed/checkpoint or reproducible state;
- run-level metrics with exact split and contributing file hashes;
- an aggregation manifest requiring three subset draws × both baselines at every valid size;
- the aggregate CSV and plotted TSV.

None are present.

## Conclusion 4: A. thaliana-to-A. lyrata zero-shot transfer

### Generating path

| Stage | Script | Inputs/configuration | Intermediates | Expected output | Evidence/gap |
|---|---|---|---|---|---|
| Source model | A. thaliana preprocessing/training path above | 176-track A. thaliana checkpoint and matching manifest | raw state dict | `fine_tuned_enformer.pth` | I intended checkpoint; U artifact/hash/training lineage |
| Cross-species prediction | `zero_shot/run_zero_shot.py --checkpoint ...` | A. lyrata FASTA; A. thaliana target manifest; selected fine-tuned head; 196,608/896×128 geometry | 176 A. thaliana-track predictions on A. lyrata sequence | prediction BigWigs and `preds_list.tsv` | V code; I pure-zero-shot README command; U actual command/checkpoint/head/FASTA |
| Observed A. lyrata targets | preprocessing path plus `preprocess/alyrata_targets.txt` | H3K27me3 index 0 and H3K4me3 index 1; averaged BigWigs | two observed tracks | target list | V metadata; U source replicates/BigWigs |
| Whole-genome evaluation | `zero_shot/eval_zero_shot.py` | prediction list; two-target list; shared whole-genome coverage; 128-bp bins; target sum statistic | per-target 176-track rankings | all-pairs table, rankings, summary | V intended code; **V current syntax failure**; U executed version/results |
| Figure 3A | `plots/fig3a_alyrata_transfer_violin.R` | A. thaliana metadata plus renamed H3K4me3/H3K27me3 ranking TSVs | metadata-joined/grouped correlations | violin PNG/PDF | V code; U rankings and rename/copy provenance |
| Figure 3B | `plots/fig3b_genomic_tracks.R` | hard-coded predicted/observed BigWigs and A. lyrata FASTA index | scaffold 4 interval tracks | PNG/PDF | V plot code; U data/values |
| Retrieval | `annotation/regulatory_retrieval_metrics.py` and `annotation/retrieval_wrapper.sh` | predicted and true BigWigs; shared genome; 128-bp bins; rank scaling; peak fractions | per-threshold summaries/curves/BEDs | Figure 3C input summaries | V algorithm/wrapper; U H3K4me3 generator and all outputs |
| Figure 3C/assembly | `plots/fig3c_threshold_recovery.R`, `plots/assemble_fig3_vector.R` | H3K4me3/H3K27me3 summary TSVs and panels A/B | parsed fold-enrichment TSV | panel and assembled Figure 3 PNG/PDF/TIFF | V code; U inputs/outputs |

### Zero-shot lineage ambiguity

The README documents three materially different checkpoint lineages:

1. an A. thaliana-only checkpoint applied to A. lyrata sequence (the intended pure zero-shot conclusion);
2. an A. thaliana base head plus A. lyrata track 1 fine-tuning, used to predict A. lyrata track 0;
3. an A. thaliana base head plus A. lyrata track 0 fine-tuning, used to predict A. lyrata track 1.

The latter two are cross-track/held-out-target transfer, not species-level zero-shot. They use the same generic A. thaliana target metadata and can produce the same `{identifier}.pred.bin128.bw` filenames. `run_zero_shot.py` loads single/dual/multi-head checkpoints with `strict=False`; in dual-head mode an invalid selected head only warns and defaults to `base`. Its `preds_list.tsv` does not record checkpoint hash, model kind, selected head, training species/tracks, or command.

**U:** Without publication prediction manifests, checkpoint manifests, and hashes, Figure 3 cannot be proven to use the A. thaliana-only checkpoint.

The two-row A. lyrata manifest also records `genome=2`, the same numeric genome value used by A. thaliana, despite comments elsewhere suggesting a distinct species index. The current BigWig evaluator does not use this column for coordinates, so this is primarily provenance ambiguity, not a demonstrated numerical error.

### Figure 3 panel provenance

**Figure 3A**

- Reads two per-target rankings, joins `pred_idx` to the 176-row A. thaliana metadata, derives assay/mark groups, removes groups with fewer than three tracks, and plots `pearson_raw`.
- The README expects `alyrata_h3k4me3_track1_rankings.tsv` and `alyrata_h3k27me3_track0_rankings.tsv`, but the evaluator emits nested `per_target/.../rankings.tsv`; no committed copy/rename manifest links them.
- A one-sided Wilcoxon test compares the focal mark group with all other predicted track groups. Tracks are not independent biological replicates, and two focal tests are not adjusted. If inferential p-values support the conclusion, assay/study dependence and multiplicity must be handled.
- The shared displayed group order omits some groups that the verbose statistical summary can include.

**Figure 3B**

- Plots A. lyrata scaffold 4 around 21.9–21.95 Mb using selected A. thaliana prediction tracks: indices 111 H3K36me3, 115 H3K9ac, 116 H3K27ac, 48 H3K4me3, 139 H2AZ, and 81 H3K27me3, plus both observed A. lyrata marks.
- Labels `R = 0.59, 0.63, 0.66, 0.67, 0.31/0.33, 0.55` are literal strings. Their metric scope and source table are not linked.
- Each signal is independently scaled, so shape can be compared but amplitude/calibration cannot.

**Figure 3C**

- `regulatory_retrieval_metrics.py` bins shared chromosome extents, converts nonfinite/all-missing values to zero through the binning path, rank-scales predicted and true signals, calls the same top fraction in each, and reports observed overlap divided by random expected overlap.
- The committed wrapper generates only H3K27me3 summaries, using predicted A. thaliana index 33 (`SRR18908798_avg2`) against observed A. lyrata H3K27me3. Figure 3B instead displays index 81 as its H3K27me3 example. The difference may be intentional but is undocumented.
- No committed wrapper generates the H3K4me3 summary series required by the plotting script.
- The panel’s illustrative schematic internally constructs top 10%, 5%, and 1% thresholds while display relabeling refers to different values in parts of the script. This is a presentation issue; the actual curves are parsed from summary files.

## Ranked failure modes

The ranks below follow the requested materiality scale. A higher-ranked item is not asserted to have occurred unless marked verified; it is ranked by the realistic consequence if present.

### Rank 1 — could materially change or invalidate a scientific conclusion

| ID | Affected conclusion/panel | Failure mode and evidence status | Why it matters |
|---|---|---|---|
| S1 | Figures 1 and 3 | **V:** committed zero-shot evaluator has a syntax error; **U:** exact executed replacement and equivalence | Both cross-species quantitative tables necessarily came from another code state. Coordinate, binning, missing-value, or ranking differences could change the conclusions. |
| S2 | Figure 2B | **V:** nominal 128-track subsets are 125 tracks with current metadata; training and evaluation derive conflicting channel counts | The largest minimal-data point can fail, disappear, or be mislabeled. A published size-128 result is not reproducible from this workflow. |
| S3 | Figure 3 | **U/high risk:** pure A. thaliana checkpoint versus A. lyrata-target-informed checkpoint cannot be distinguished from outputs | Use of either target-informed checkpoint would invalidate a strict A. thaliana-to-A. lyrata zero-shot claim. |
| S4 | Fine-tuning and minimal tracks | **V:** the recovered archived split has 18 cross-split and 2 within-train full-input overlap pairs; the deterministic correction removes 19 train and 1 validation windows while preserving test | Published metrics from the original TFRecords remain affected until preprocessing, training, and evaluation are rerun from the corrected manifest. |
| S5 | Figures 2A/2B | **V code + external-version check required:** likely double Softplus in evaluation, with different training/evaluation contracts | Nonlinear post-processing changes Pearson and can change the ordering/gap between fine-tuning and the linear-probe baseline. |
| S6 | All model conclusions | **V:** target order is assumed from row/index order; checkpoint/prediction loading is permissive; no target/checkpoint hashes | A wrong head or reordered manifest can retain plausible aggregate correlations while assigning results to the wrong assays/tracks. |
| S7 | Figure 2B | **V design:** every size is evaluated on a changing track set | Track difficulty/composition is confounded with number of tracks. A curve alone does not isolate a sample-size effect. |
| S8 | Figure 2B | **V code:** missing runs exit successfully and aggregation does not require all replicates/baselines/splits | Survivorship or mixed-split summaries can create a misleading minimal-track curve. |
| S9 | Figure 1C | **V design:** best of 5,313 human tracks is selected per plant target without a null/max-statistic correction | Genomic autocorrelation and extreme-value selection can mimic biologically specific transfer. |
| S10 | Figure 1 scope | **V:** only the human-head path is evidenced; no mouse manifest/output | A human-and-mouse or broad multi-mammal conclusion is not supported. |
| S11 | A. thaliana dataset scope | **V:** manifest includes mutant/perturbed tracks despite “non-mutant reference” documentation | If the manuscript claims an unperturbed/reference-only training corpus, the modeled biological population is misstated. |

### Rank 2 — could materially change a reported quantitative result

| ID | Affected area | Failure mode | Consequence |
|---|---|---|---|
| Q1 | Zero-shot evaluation | Cache signature omits interior regions; path/integer-mtime identity and non-atomic writes | Stale or colliding cached vectors can silently change correlations. |
| Q2 | Zero-shot evaluation | Unequal vectors are truncated to `min(lengths)` rather than rejected | Coordinate/coverage errors can be hidden behind plausible correlations. |
| Q3 | All metrics | Missing coverage becomes zero; constant tracks become `r≈0`; promoted fine-tune evaluator has no finite mask and summaries drop NaNs | Missingness/coverage can alter means and medians without a valid-bin/exclusion count. |
| Q4 | Fine-tuning metrics | EV/R² formulas are not standard global definitions; Spearman lacks tie correction and averages batches | Any non-Pearson reported value can be materially wrong. |
| Q5 | Zero-shot regional analysis | Regional-header/start-1 handling, forced final windows, lattice seams, crop margins, and undocumented `.fixed.bw` transformation are unvalidated | One-base, bin-phase, or half-chromosome offsets can change correlations and shown loci. |
| Q6 | Training | NaN/Inf/OOM batches are reported but not summarized in a machine-readable run result; GPU deterministic algorithms are not forced | The seed and accumulation contract are now explicit, but hardware-level variation or extensive skipped data can still affect a run and must be reviewed from its log. |
| Q7 | Target preprocessing | Replicate groups are manual; `nanmean` and first-row metadata are used; source file resolution can depend on mtime | Wrong group membership/metadata or source choice changes targets and all downstream values. |
| Q8 | Figures 1B/C | Undocumented `pairwise_metrics_updated_targets.csv`; category parsing/exclusions and pair-weighted aggregation | Metadata edits or aggregation unit choices can change category summaries and best matches. |
| Q9 | Figures 1D, 2C, 3B | Correlations are hard-coded strings, not generated from a checked table | Displayed values can be stale, use a different region/metric, or refer to different artifacts. |
| Q10 | Figure 2A | Nonfinite rows are silently filtered and track count/order are not asserted | An incomplete output can produce a plausible histogram/median. |
| Q11 | Figure 2B | Subset-draw SE also contains uncontrolled optimization noise; `n_reps` can be less than three | Error bars do not cleanly represent biological, subset, or training uncertainty. |
| Q12 | Figure 3A | Wilcoxon treats related tracks as independent and does not adjust the two focal tests | Nominal significance can be overstated if used for interpretation. |
| Q13 | Figure 3C | Peak overlap depends on missing-as-zero, shared-chromosome extents, tied ranks, and same-size top-fraction calls | Fold-enrichment curves can change with coverage/missing/tie policy. |
| Q14 | Example-track panels | Independent y scales and inconsistent raw/processed display units | Visual similarity can be overstated; amplitudes cannot be compared. |
| Q15 | TFRecord loaders | Float16 is tried whenever byte length is divisible by `2×tracks`; float32 buffers also satisfy that condition | Alternate float32 TFRecords would be silently decoded incorrectly. The committed writer is float16, so this is not demonstrated for the intended data. |

### Rank 3 — affects reproducibility or provenance without likely changing the conclusion

- Publication artifacts and run manifests listed in the evidence boundary are absent.
- The base Hugging Face model revision and weight checksum are not pinned.
- Checkpoints contain only a state dict and no target/data/config/code/environment manifest.
- Slurm wrappers execute hard-coded copied scripts on external HPC paths, so equality to the committed scripts is unproven.
- Runtime aliases such as `data/tair10_targets.txt` differ from committed filenames such as `preprocess/athaliana_tair10_targets.txt`.
- Preprocessing containers and plot containers are referenced by mutable tags or paths without digests; several packages are unpinned. The conda YAML and recorded container freeze are not a single immutable environment record tied to a run.
- The A. lyrata and A. thaliana manifests both use `genome=2`.
- Figure scripts use absolute personal/HPC paths and figure assembly can select the first stale fallback panel.
- The Zenodo reference is not tied to per-conclusion files/checksums in the repository.
- There is no committed scientific test suite or CI gate.

### Rank 4 — maintainability or presentation only

- Two non-promoted Python helpers also contain line-broken string literals.
- The stale fine-tuning Slurm wrapper calls an obsolete missing evaluator.
- Figure assembly rasterizes panels in some paths, and font/theme resolution depends on working directory.
- The Figure 3C explanatory schematic’s displayed threshold labels are not fully consistent with its internal toy thresholds. This does not change the parsed retrieval curves.

## Minimal proposed validation suite

No tests were created or executed during this audit. Each proposed test below is tied to a realistic failure mode and is the smallest set that covers the requested scientific contracts.

### Unit tests

| ID | Proposed test | Contract/assertion | Realistic failure detected |
|---|---|---|---|
| U1 | Scientific-script parse/import smoke test | Every promoted Python/R/shell entry point parses; optional dependency failures are distinguished from syntax failures | The verified zero-shot evaluator syntax break or a publication script that cannot start. |
| U2 | Target-manifest and head-order contract | Require unique contiguous indices, unique identifiers/files, expected row count/head dimension, manifest hash in checkpoint, and sentinel index→identifier mappings for human, A. thaliana, subsets, and A. lyrata | Wrong head, reordered channels, duplicated/gapped indices, or mislabeled outputs. |
| U3 | Subset cardinality/nesting/manifest contract | On a fixture with repeated descriptions, either produce exactly requested per-assay counts or fail; record actual counts; assert cumulative nesting and seeds 43–45 | The verified 61-versus-64 ATAC and 125-versus-128 defect, non-nested subsets, or false manifest counts. |
| U4 | Sequence/target transformation contract | With asymmetric sequence and bin sentinels, test RC twice, complement channel order, target-bin reversal, and explicit ±3-bp jitter direction/padding | Reverse orientation, target/channel permutation, or sequence-target misregistration. |
| U5 | Crop/bin/coordinate contract | Place impulses at first/last central bases and assert bin `j` is `[input_start+40960+j×128, +128)`; test partial last bins and BED0/GFF1 conversion | Off-by-one, crop, pooling, target-span, or genomic-coordinate error. |
| U6 | Regional-name and window round trip | Round-trip full `Chr4` and a header such as `Chr4:9292529-18585056` through extraction, TSS BED generation, evaluator normalization, and displayed coordinates | Half-chromosome/start-1 error or undocumented coordinate “fix.” |
| U7 | BigWig rasterization and metric edge cases | Compare mean/sum and Pearson/MSE/MAE/EV/R² to an independent implementation for partial coverage, missing, NaN/Inf, constant, unequal-length, and tied values; require valid counts and reject unequal coordinates | Missing-as-zero bias, `r=0` substitution, silent truncation, wrong sum semantics, or incorrect metric formulas. |
| U8 | Cache-content identity test | Two BEDs with the same count/first/last interval but different middle intervals must have different keys; concurrent writes must be atomic and content-verified | Stale/colliding/corrupt binned vectors. |
| U9 | Output-activation contract | Instantiate the exact pinned `HeadAdapterWrapper`, feed known logits, and assert training, fine-tuned evaluation, linear-probe training, and BigWig prediction apply one explicitly declared activation | Double Softplus or inconsistent baseline/evaluation transformations. |
| U10 | Strict checkpoint identity test | Missing/renamed trunk/head keys, unexpected keys, wrong head size, wrong target hash, and wrong base revision must fail unless a reviewed exact migration accounts for all keys | Partially random/pretrained or wrong-head evaluation accepted by `strict=False`. |
| U11 | TFRecord dtype/shape decoder test | Decode known float16 and float32 896×T tensors using `statistics.json`/explicit dtype; reject ambiguous byte-length inference | Float32 interpreted as float16, wrong bin count, reshape, or channel scrambling. |
| U12 | Run-aggregation completeness test | Require expected sizes × 3 subset draws × 2 baselines, unique run IDs, one evaluation split, finite metrics, matching target/checkpoint counts, and exact contributor list | Silent missing runs, split mixing, duplicate summaries, survivor bias, or mislabeled x-axis. |

### Integration tests

| ID | Proposed test | End-to-end assertion | Realistic failure detected |
|---|---|---|---|
| I1 | Tiny FASTA + sentinel BigWigs → Basenji TFRecords | Verify exact 196,608-bp DNA, 40,960-bp central offsets, 896×128 targets, clip/scale/sum behavior, copied manifest hash, and track order | Sequence-target, crop/bin, dtype, coordinate, or channel-order error across preprocessing. |
| I2 | Actual split separation gate | From archived `contigs.bed`/`sequences.bed`, assert no target overlap; expand to full model inputs without clipping to fold contigs; quantify cross-fold overlap/minimum distance and exact/similar sequences | Dataset leakage or overly local separation hidden by central-target-only checks. |
| I3 | Deterministic prediction → BigWig → evaluation fixture | Use a mock model with known channel signals and known `r=1/-1`; cover forced final windows, regional headers, BED windows, whole genome, and independent evaluator output | Output-head interchange, seam/offset errors, BigWig interval errors, cache errors, or metric mismatch. |
| I4 | Fine-tune checkpoint round trip | Train a tiny deterministic adapter fixture, save it, load strictly, and require identical pre-save, post-load, evaluator, and BigWig predictions before metrics | Wrong architecture/checkpoint mapping, missing keys, nondeterminism, or activation mismatch. |
| I5 | Minimal-subset full matrix | Generate all subset manifests, reuse identical split hashes, run both baselines for all three draws, and fail the pipeline on any absent/mismatched result before aggregation | The 125/128 defect, independent split drift, failed jobs hidden by exit zero, or incomplete Figure 2B. |
| I6 | Pure cross-species provenance gate | Prediction must be unchanged if A. thaliana/A. lyrata observed target BigWigs are removed/permuted; manifest must prove checkpoint trained on A. thaliana only and record head/hash | A. lyrata target leakage, target-informed checkpoint use, or wrong selected head presented as zero-shot. |
| I7 | Source-to-figure provenance test | Regenerate every panel from immutable inputs; require panel TSV values, hard-coded labels, paths, track IDs, region, metric, and assembly inputs to match a machine-readable figure manifest | Unscripted updated table, stale/manual R labels, wrong ranking copy, wrong BigWig, or stale assembly panel. |

### Scientific validation tests

| ID | Proposed test | Scientific comparison | Realistic failure detected |
|---|---|---|---|
| SVal1 | Zero-shot negative controls and held-out regions | Compare real transfer with sequence shuffles, one-bin/large coordinate shifts, chromosome swaps, dinucleotide-preserving sequence controls, and other held-out chromosomes; evaluate both all-pair and best-of-5,313 statistics | Autocorrelation, TSS selection, regional bias, or extreme-value selection mistaken for transfer. |
| SVal2 | Fine-tuning split and baseline validation | Compare the current random-contig split with chromosome-held-out or sequence-similarity-blocked tests; evaluate fine-tuned, frozen linear probe, unmodified/random-head controls on identical immutable test regions across recorded seeds | Leakage/local similarity, chance initialization, wrong baseline, or selective restart driving improvement. |
| SVal3 | Fixed-anchor minimal-track analysis | Within each cumulative subset draw, score a fixed common anchor panel across every size, stratified by assay, in addition to changing-set means; repeat optimization seeds and include failures | Track-composition/difficulty or a lucky training seed masquerading as a track-count effect. |
| SVal4 | Cross-species specificity and lineage validation | For A. lyrata H3K4me3/H3K27me3, compare matched marks with unrelated A. thaliana marks, coordinate-shift/shuffle controls, a pure A. thaliana checkpoint, and separately labelled target-informed cross-track checkpoints | Generic smooth-signal similarity or A. lyrata adaptation mistaken for species zero-shot transfer. |
| SVal5 | Replicate/metadata reconstruction | Validate every SRR’s species/genotype/treatment/assay, ensure no SRR appears in multiple groups, independently average representative groups basewise, and assess per-replicate rather than averaged-only results | Mutant/scope mismatch, duplicate/leaked samples, wrong grouping/metadata inheritance, or one replicate driving a conclusion. |
| SVal6 | Independent real-artifact recomputation | On a preregistered subset of loci/tracks, independently bin raw BigWigs and recompute every displayed Pearson/retrieval value; reconcile to archived raw prediction arrays before plotting | Shared implementation errors, missing policy, wrong region/metric, or stale manual values. |
| SVal7 | Figure 3 statistical unit analysis | Re-evaluate focal-mark enrichment using study/condition-aware resampling or hierarchical/block bootstrap and adjust the two focal comparisons | Pseudoreplication or related-track dependence producing overstated significance. |

## Minimum publication artifact bundle

Before the conclusions can be considered reproducible, archive one immutable bundle per conclusion containing:

1. repository commit and exact command lines;
2. source-model identifier **and revision/hash**;
3. all input manifests plus SHA-256, including original and averaged replicate membership;
4. genome assembly/GFF/gap/region BED identifiers and SHA-256;
5. split manifests, `statistics.json`, and TFRecord file hashes;
6. training configuration, all RNG seeds/determinism settings, warnings/restarts, log, checkpoint hash, and strict architecture/key report;
7. prediction manifest with checkpoint/head/channel map, FASTA, geometry, dtype, and every BigWig hash;
8. metric configuration, valid/missing/constant counts, input vector coordinate identity, raw run-level tables, and cache provenance;
9. scripted transformation from raw result tables to any “updated” tables;
10. figure manifest linking each displayed value/track/region to exact table rows and input hashes;
11. container image digests and package lock/freeze tied to the run;
12. final panel and assembled-figure checksums.

For Figure 2B, additionally archive all expected run cells, including failed runs, and make aggregation fail unless the declared replicate matrix is complete.

## Facts, inferences, and unresolved questions

### Verified directly

- Code/data paths, defaults, file naming, output schemas, plotting transformations, and hard-coded values described above.
- Human and A. thaliana manifest counts and contiguous indices; A. lyrata’s two tracks.
- A. thaliana assay counts, averaged-replicate suffix counts, duplicate descriptions, and mutant/perturbation labels.
- 61 unique ATAC descriptions and 125 actual tracks in all three nominal maximum subsets under current selection logic.
- 196,608/40,960/114,688/128/896 geometry and split algorithm.
- Missing-value, metric, cache, checkpoint-loading, augmentation, training-skip, and aggregation behavior in committed code.
- The zero-shot evaluator syntax failure and two non-promoted Python syntax failures.
- Absence of publication data/model/result/figure artifacts in the checkout.

### Inferred behavior

- `finetune_enformer.py` is the canonical full A. thaliana trainer.
- `eval_enformer.py` is the canonical Figure 2A evaluator.
- `run_zero_shot.py --checkpoint` generated Figure 2C and Figure 3 prediction BigWigs.
- The tracked `athaliana_tair10_targets.txt` is identical to runtime files named `tair10_targets.txt`.
- Half-Chr4, TSS-centered evaluation underlies Figure 1.
- The Figure 3A ranking inputs are renamed copies of evaluator per-target rankings.
- The publication’s pinned `HeadAdapterWrapper` has the same default Softplus behavior as the upstream implementation. This is strongly supported externally but was not confirmed from an installed 0.8.10 module.

### Unresolved questions requiring artifacts or author confirmation

1. What are the exact manuscript claims, captions, reported numerical values, and inferential units?
2. Which exact script revision fixed `zero_shot/eval_zero_shot.py`, and did any other behavior differ?
3. Was Figure 1 human-only, human+mouse, or described as generic mammalian transfer? Where are the mouse metadata/results?
4. What transformation created `pairwise_metrics_updated_targets.csv`?
5. What created `ENCFF033QAN.pred.bin128.fixed.bw`?
6. Which FASTA/GFF/BED assemblies and intervals, with hashes, were used?
7. Did full input sequences overlap across train/valid/test in any A. thaliana or subset dataset?
8. Which runtime target manifest/order was bound to each checkpoint?
9. Which base-model revision and exact `enformer-pytorch` source were used?
10. How many training batches were skipped, which runs were restarted, and how was the final checkpoint chosen?
11. Was evaluation performed with the extra Softplus, and which split/TTA configuration generated Figure 2A/B?
12. Which runs and replicate counts contributed to every Figure 2B point? What happened to nominal size 128?
13. Was Figure 3 generated with an A. thaliana-only checkpoint or either A. lyrata-target-informed checkpoint?
14. What tables and metric scopes produced the literal R labels in Figures 1D, 2C, and 3B?
15. Which H3K4me3 retrieval command produced Figure 3C, and why does the H3K27me3 wrapper use index 33 while Figure 3B displays index 81?
16. Where are the final result tables, panels, assembled figures, and checksums?

## Inspection record

### Files and directories inspected semantically

- Root: `AGENTS.md`, `README.md`, Git metadata/status/log/remote.
- `annotation/`: README, `regulatory_retrieval_metrics.py`, `retrieval_wrapper.sh`.
- `evaluation/`: README and every subset/window/preprocessing/training/evaluation/aggregation wrapper:
  `subset_targets.py`, `basenji_data_subset_serial.slurm`, `finetune_subsets.sb`,
  `finetune_subsets_submitter.sh`, `finetune_all_subsets_local.sh`,
  `eval_subset.sb`, `eval_subsets_submitter.sh`, `compare_subsets.py`,
  `make_windows.sh`, and `make_tss_promoters.sh`.
- `finetune/`: README, `enformer-pytorch.yaml`,
  `finetune_enformer.py`, `eval_enformer.py`,
  `scripts/eval_enformer_v6_masked.py`, `scripts/eval_enformer.sb`, and the development README/relevant broken script.
- `plots/`: README, shared theme, all Figure 1/2/3 panel scripts, all assembly scripts, and the legacy `plot_zero_shot_transfer_panels_v2.R`.
- `preprocess/`: README; all three target manifests; metadata/filter/group/average/target, alignment, coverage, Slurm, optional overlap-checking, and container recipe paths relevant to these conclusions; in particular `basenji_data.py`, `basenji_data_read.py`, `basenji_data_write.py`, `bam_cov.py`, and `basenji/dna_io.py`.
- `reproducibility/`: environment/container and GPU/driver snapshots.
- `zero_shot/`: README, `run_zero_shot.py`, `eval_zero_shot.py`, `filter_rankings.py`, `split_genome_region.sh`, Slurm wrapper, and Docker recipe.

All tracked paths were inventoried with `rg --files`. Every Python, R, shell, Slurm, and batch script was read by a static syntax check; semantic review was focused on the files listed above.

### Commands actually run

No preprocessing, training, model inference, metric evaluation, plotting, container build/run, Slurm submission, GPU job, or test suite was executed. The audit used only read-only inspection and static calculations, followed by creation of this file.

The shell command families actually run were:

```text
pwd
rg --files ... | sort
find ... -type f / -type d
sed -n '<range>p' <file>
nl -ba <file> | sed -n '<range>p'
rg -n '<pattern>' <files>
head -n ... <target-manifest>
tail -n ... <target-manifest>
wc -l <files>
awk -F '\t' ... <target-manifest>
git status --short
git rev-parse HEAD
git log -1 ...
git show ...
git blame ...
git ls-tree ...
git remote -v
git ls-files
shasum -a 256 <committed-file>
python -B -c '<read-only structural calculation>'
command -v Rscript docker singularity sbatch nvidia-smi
```

The following substantive read-only command forms were also run; `...` marks the inlined calculation body, while the executable, options, globs, and inspected scope are literal:

```bash
python3 -c 'import ast, pathlib; files=sorted(pathlib.Path(".").rglob("*.py")); ...'
rg --files -0 -g '*.R' | xargs -0 -n 1 Rscript -e 'invisible(parse(file=commandArgs(trailingOnly=TRUE)[1]))'
rg --files -0 -g '*.sh' -g '*.sb' -g '*.slurm' | xargs -0 -n 1 bash -n
python3 -c 'import csv, collections, pathlib; ...'  # assay and duplicate-description counts
python3 -c 'import importlib.util, sys; ...'        # dependency availability
find . -type f \( -name '*.pth' -o -name '*.pt' -o -name '*.ckpt' -o -name '*.tfr' -o -name '*.bw' -o -name '*.bigWig' -o -name '*.h5' -o -name '*.npz' -o -name '*.csv' -o -name '*.pdf' -o -name '*.png' -o -name '*.tiff' \) -print
git diff --no-index --check /dev/null PUBLICATION_AUDIT.md
shasum -a 256 PUBLICATION_AUDIT.md
python3 -c 'from pathlib import Path; s=Path("PUBLICATION_AUDIT.md").read_text(); ...'  # final fence/marker/newline integrity check
```

Additional read-only structural calculations checked target index continuity, uniqueness, assay counts, replicate suffixes, sentinel identifier/index mappings, and current subset-selection cardinality for seeds 43–45. Official upstream `enformer-pytorch` GitHub/PyPI pages were inspected to assess the wrapper activation contract; no external code was installed.

Exploratory checks that failed without changing files were also retained in the audit record: the first Python AST one-liner stopped at the first broken development script, so it was rerun with failure collection over all 50 files; an initial target-count one-liner assumed a nonexistent `assay` column, raised `KeyError`, and was rerun by parsing the assay prefix from `description`; one delegated R invocation found a broken alternate R installation (`libreadline.6.2.dylib`), while the final `/usr/local/bin/Rscript` syntax pass succeeded for all 17 R files.

### What could not be validated in the current environment

- The available Python (3.8.10 in the audit shell) lacks PyTorch, `enformer_pytorch`, TensorFlow, `tfrecord`, `pyBigWig`, pandas, and NumPy.
- There is no Singularity/Apptainer, Slurm client, visible GPU, or `nvidia-smi`; Docker is present but was not run.
- There are no input genomes/annotations/regions, source or averaged BigWigs, split manifests, TFRecords, checkpoints, prediction BigWigs, metric tables, logs, or figures.
- Consequently, checkpoint loading, architecture/key identity, exact dependency behavior, TFRecord decoding, split leakage, numerical metrics, cross-species predictions, retrieval curves, and displayed values could not be run or validated.
- R and shell files were syntax-checked only; plots were not rendered because their input artifacts and package/container environment are absent.
- The exact archived Zenodo contents, manuscript text, and publication container source/digests were unavailable.
> Update 12 October 2026: user-approved recovered Figure 2 is frozen in
> `manuscript/figure2_canonical_20261012/`, retaining both176-track distributions
> and Measured in c. The October4 single-distribution artwork is historical.
> Figure3 v15 heatmap is the active manuscript candidate, explicitly **unfrozen**;
> September4v2 remains its scientific lineage. Follow the central manifest.

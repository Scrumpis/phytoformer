# Figure 1 human-to-Arabidopsis canonical revalidation

Date: 2026-08-26  
Branch: `publication-audit-hpc`  
Commit: `14fda5419a33b608ee5b47c35f8cd53e0be32700`  
Output: `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826`

## Scientific scope

This regeneration tests transfer from the pinned pretrained Enformer human
head to the 46 non-overlapping windows in the corrected TAIR10 held-out split.
Each of 5,313 human channels is correlated across 41,216 values with each of
176 transformed Arabidopsis targets. It validates a human-head result only;
no mouse-head input or result exists in this workflow.

## Failure and repair

The initial inference wrote valid rows 0--33 and stopped at test index 34.
The target is `Chr3:0-114688`, whose 196,608-bp model input begins at -40,960.
The canonical writer pads that flank with `N`; the old validator rejected the
negative coordinate. Index 42 has the same valid boundary geometry. The
runner now reconstructs the writer's padding and compares every reconstructed
sequence byte-for-byte with its actual TFRecord sequence.

The runtime image contains protobuf 3.19.6, TensorFlow 2.11.0, and tfrecord
1.14.6. `tfrecord` requires protobuf's internal builder, while importing the
unused TensorFlow backend alongside it registers duplicate `tensorflow.*`
descriptors. The launcher uses the hash-pinned protobuf 3.20.3 overlay and
`USE_TF=0`; TensorFlow is not part of the scientific computation. The plotting
SIF contains the required R/readr/rtracklayer environment and is not used for
TFRecord parsing or inference.

A resume attempt then exposed a provenance bug: the recorded checkpoint used
the `/mnt/home` mount alias, while `Path.resolve()` returned `/mnt/ffs24/home`.
Resume now retrieves values by their command flags and compares normalized
paths. Failed runs also retain exception type, message, traceback, and any
input hashes computed before failure.

## Commands actually run

- `PYTHONPATH=.:${PYTHONPATH:-} /mnt/home/john7932/anaconda3/envs/enformer/bin/python -m pytest -q tests/publication_readiness/test_fig1_human_zero_shot.py tests/publication_readiness/test_zero_shot_evaluator.py` — `12 passed`.
- `/mnt/home/john7932/anaconda3/envs/enformer/bin/python -m py_compile revalidation/regenerate_fig1_human_zero_shot.py` — passed.
- `bash -n revalidation/run_fig1_human_zero_shot.sh` — passed.
- `git diff --check` — passed.
- `FIG1_REGEN_ROOT=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826 bash revalidation/run_fig1_human_zero_shot.sh --resume --stop-after-index 35` — exited 0 after real H200 inference for indices 34 and 35; aggregate processing was intentionally skipped and provenance retained status 1 for the incomplete analysis.
- `FIG1_REGEN_ROOT=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826 bash revalidation/run_fig1_human_zero_shot.sh --resume` — exited 0 after completing all 46 examples and postprocessing.
- `sha256sum -c OUTPUT_SHA256SUMS.txt` in the output root — every entry passed.
- Independent NumPy/SciPy array, table, shape, finiteness, and summary audit — passed; five dispersed Pearson pairs agreed within `1.4e-8`, and Spearman pairs agreed within floating-point precision.
- Figure 1 plot scripts A, B, and C in `phytoformer-plots.sif` using canonical `pairwise_metrics.tsv` — passed with 935,088 panel-A rows and 176 panel-C rows.
- `PYTHONPATH=.:${PYTHONPATH:-} /mnt/home/john7932/anaconda3/envs/enformer/bin/python -m pytest -q tests/publication_readiness` — `111 passed, 3 warnings` (two dependency deprecations and one expected CUDA-unavailable warning in a CPU test).

## Validated results

All primary arrays are nonempty and finite. Prediction shape is
`(46, 896, 5313)` and target shape is `(46, 896, 176)`. Pearson and Spearman
matrices are `(5313, 176)` and all 935,088 entries in each are finite.
Provenance parses, has `final_exit_status == 0`, records all input/container/
checkpoint hashes, reports strict checkpoint reload with no missing or
unexpected keys, and records NVIDIA H200, BF16, PyTorch 2.7.0+cu126, and CUDA
12.6.

| Statistic | Canonical value |
|---|---:|
| All-pairs Pearson mean | 0.0388135853 |
| All-pairs Pearson median | 0.0208457511 |
| All-pairs Spearman mean | 0.0733588669 |
| All-pairs Spearman median | 0.0725220536 |
| Best Pearson per plant, mean | 0.1853353640 |
| Best Pearson per plant, median | 0.1790948884 |
| Best Spearman per plant, mean | 0.2946523168 |
| Best Spearman per plant, median | 0.2819839196 |

Best-Pearson mean/median by plant assay: ChIP 0.145468/0.149750 (109
tracks), ATAC 0.257098/0.232258 (64 tracks), and CAGE 0.102911/0.102350
(3 tracks). Panel B's strongest category mean is human transcription
machinery versus plant accessibility (0.127544); category summaries remain
pair-weighted descriptive statistics, not independent biological replicates.

The Figure 2C best human matches selected from the complete canonical matrix
are `ENCFF498IQF` for ATAC (R=0.258383), `ENCFF394UYP` for CAGE
(R=0.102350), and `ENCFF146IXR` for ChIP (R=0.369111). Their output tables use
test interval 5 and the declared `Chr4:14,310,000-14,325,000` locus.

## Remaining discrepancies

- Manuscript values 0.026 (all-pairs median) and 0.201 (best-match median) do
  not reproduce; canonical values are 0.020846 and 0.179095.
- Existing panel D cannot be regenerated from the canonical outputs without a
  scientific selection decision. It uses a legacy `ENCFF033QAN...fixed.bw`,
  a different locus, independent y scaling, and literal R labels. Canonical
  held-out correlations for that channel against its H2A.Z, H3K27me3, and
  ATAC tracks are 0.075451, 0.155227, and 0.049837, not 0.46, 0.2, and 0.
- Selecting maxima across 5,313 correlated human tracks inflates the
  best-match distribution. The existing null/max-statistic controls were
  computed from legacy inputs and must be regenerated against this canonical
  matrix before making inferential claims from maxima.
- The biological category parser is deterministic and now runs directly on
  canonical metadata, but categories are heuristic and its pair-weighted
  means should not be described as biological replication.
- No mouse-head analysis was regenerated or located. Claims must be scoped to
  the human head unless a separately pinned mouse workflow is run.

The smallest next action is a manuscript-level choice of a canonical panel-D
selection rule and locus within the held-out windows, followed by regenerated
labels and a new null/max-statistic analysis from this matrix.

## Legacy-value reconciliation

The legacy values were located under
`/mnt/gs21/scratch/john7932/enformer/athaliana/zeroshot/eval_zero_shot`.
The complete archived `pairwise_metrics.csv` and
`pairwise_metrics_updated_targets.tsv` each contain all 5,313 x 176 = 935,088
pairs and reproduce an all-pairs median Pearson of `0.0258845792`. Taking the
numeric maximum over all 5,313 human tracks separately for each of the 176
plant targets reproduces mean `0.2140619226` and median `0.2005447987`.
The plotting export excludes one generic H3 target and consequently reports
175 targets and median `0.2008808624`. Thus the manuscript's rounded 0.026
and 0.201 values are directly accounted for by these artifacts.

The Slurm log identifies the evaluation population as 1,416 non-overlapping
4,096-bp TSS windows from
`athaliana.Chr4_9292529-18585056.win4096.nonoverlap.bed` (SHA-256
`3b2b71dfae46bbad1851c37a4ec307212fc0d585c9ffc825b91fcb197cbb199d`).
These windows span 5,799,936 bp in the second half of Chr4 and were each
rasterized to eight 512-bp bins, giving 11,328 concatenated values per track.
Predictions came from the 5,313 regional BigWigs in `zeroshot/predictions`,
whose chromosome is `Chr4:9292529-18585056`; observed values came from the
176 whole-genome averaged plant BigWigs. The executed evaluator's log wording
matches the absolute-coordinate implementation preserved as
`eval_zero_shot_v2.py`: it converts regional prediction coordinates to
absolute Chr4 coordinates, uses mean or sum according to each manifest,
treats missing coverage as zero, concatenates all bins before one Pearson
calculation per pair, uses an epsilon denominator for constant vectors, and
did not request linear calibration. Rerunning that exact rasterizer for the
top pair gives `0.45779985051894106`, identical to the archived table.

The legacy top pair is human channel 4151, `ENCFF033QAN`
(`CHIP:ZBTB33:K562`), versus plant target 24, `SRR11685306_avg2` (H2A.Z), at
R=`0.4577998505`. Its canonical correlation across all 46 held-out TFRecord
windows is only `0.0754506318`. On the two canonical Chr4 test windows alone,
the legacy and canonical predictions correlate R=`0.9701808665`; using the
canonical prediction gives R=`0.4527387` against the TFRecord target, while
the legacy prediction gives R=`0.4763457`. The corresponding raw target
BigWig and scaled/clipped TFRecord target correlate R=`0.9999999196`, and
the declared scale/clip reconstruction differs by at most `0.000298` from
the float16 TFRecord. Target representation therefore does not explain the
legacy-to-canonical shift.

The controlled region comparison establishes evaluation scope as the
dominant difference. Canonical predictions and TFRecord targets over all 46
windows give all-pairs/best-target medians `0.0208457511`/`0.1790948884`.
Restricting the same canonical tensors to the only two Chr4 test windows
changes them to `0.0251837975`/`0.2606540857`; restricting further to 1,185
128-bp bin centers falling in the legacy TSS windows gives
`0.0334038993`/`0.2903866367`. These restricted canonical calculations are
diagnostics rather than replacements for the legacy calculation because the
legacy 1,416-window population is much larger and has different Enformer
tiling/context. They show that selecting Chr4/TSS positions materially changes
both distributions and that the old and new numbers are not estimates of the
same evaluation population. The remaining small shared-region difference is
consistent with the different prediction window phase/context and 512-bp
rasterization; it is not caused by targets or activation.

Both workflows consume the pretrained human-head output directly under BF16
autocast and apply no evaluator-side activation. An artificial extra Softplus
changes the legacy top-pair value from `0.457800` to about `0.455221` and the
canonical full-test value for that pair from `0.075451` to `0.073441`; this
operation was used by neither workflow and cannot account for the discrepancy.
Pearson is also invariant to positive affine target scale in the absence of
clipping, and observed clipping has negligible effect here.

The maximum of the complete canonical 5,313 x 176 matrix is
R=`0.6189219718`: human `ENCFF614KES` (EP300, index 1914) versus plant
`SRR13866939_avg3` (ATAC, index 126). Therefore the legacy statement “up to
R approximately 0.46” does not describe the canonical maximum, and its
specific 0.46 example does not generalize to the complete held-out split.
Publication summary numbers should ultimately use the canonical full-test
medians and, if an extreme is reported, the canonical maximum with an explicit
best-of-5,313 multiple-selection caveat. The legacy values remain valid only
as a separately labeled restricted-Chr4/TSS BigWig analysis and must not be
presented as full held-out-test performance.

## Canonical Figure 1 rebuild

The publication figure was rebuilt end-to-end at
`/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v5`.
Its manifest binds every panel to the successful canonical regeneration.
Panel a contains all 935,088 finite matrix entries (median
`0.020845751149308006`); panel b contains all 176 per-plant maxima (median
`0.17909488838736262`). Panel c uses deterministic metadata categories:
Accessibility (64), Active histone (67), Repressive histone (42), and
Transcription (3); no track was discarded and no Other ChIP track occurred.

Panel d uses human EP300 output `ENCFF614KES` (index 1914) and a declared
deterministic selection rule. Its 80 displayed 128-bp bins are
`Chr3:21,196,544-21,206,784`. Against that same prediction, plant tracks are
`SRR13866939_avg3` (high, R=`0.6415647200155554`),
`SRR23719427_avg2` (intermediate, R=`0.29852008381213`), and
`SRR8367101_avg2` (near zero, R=`0.002760334645999096`). Their full-test
correlations are `0.6189219717747`, `0.31185994069404605`, and
`0.0008080259930571725`. Display R values were independently recomputed from
the exact values plotted.

Final outputs are `figure1_canonical.pdf`, `figure1_canonical.svg`, and the
600-DPI `figure1_canonical.png`. The wrapper exited zero and
`figure1_validation.json` reports `status: passed`, `canonical_only: true`.
Known legacy restricted-Chr4 paths are absent from the manifest and selection.
Visual inspection confirmed exactly four lowercase tags (`a.`--`d.`), correct
panel order, readable tracks, and no recursive subplot tags. PDF and SVG are
vector graphics; showtext represents SVG glyphs as vector paths.

Commands actually executed:

- `FIG1_FINAL_ROOT=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v5 bash revalidation/run_fig1_canonical_figure.sh` (passed);
- `PYTHONPATH=.:${PYTHONPATH:-} /mnt/home/john7932/anaconda3/envs/enformer/bin/python -m pytest -q tests/publication_readiness/test_fig1_human_zero_shot.py tests/publication_readiness/test_zero_shot_evaluator.py` (15 passed);
- Python compilation, R parsing in `phytoformer-plots.sif`, shell syntax, SVG
  XML parsing, checksum generation, and `git diff --check` (passed).

The authoritative publication inputs and values are these canonical full-test
outputs. Archived 0.026/0.201/0.46 values remain audit history for the
restricted-Chr4/TSS BigWig evaluation.

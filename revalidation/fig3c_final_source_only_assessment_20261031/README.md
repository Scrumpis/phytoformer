# Final source-only Figure 3c assessment

**Completed 31 October 2026. Recommendation: DROP.** Start with
[`DECISION_REPORT.md`](DECISION_REPORT.md). This is the final bounded assessment
of the optional H3K4me3 annotation demonstration, not a new regulatory annotation
pipeline. No manuscript files or previous results were changed and no figure was generated.

## Contents

- `RESULTS.tsv`: complete primary comparison, 20 rows: channel 11, coverage-matched
  promoters and one circular shift at each of three budgets, plus fixed ±500-bp
  promoters; each has both overlap criteria. Identical to `run/RESULTS.tsv`.
- `POLICY.json`, `POLICY.sha256`: procedure fixed before new experimental evaluation.
- `assess.py`: full BigWig/provenance-backed analysis and historical consistency check.
- `verify.py`: independent production matching, two-pointer BP arithmetic, original
  reference reconstruction, input hashes, checkpoint/FASTA checks, and frozen-figure seal.
- `replay.py`: reproduce all 20 primary metric rows using only package-local inputs.
- `run_checks.py`, `tests/`: seven focused tests plus existing caller/coordinate/merge tests.
- `lib/`: unchanged snapshots of the existing percentile caller (first 96 lines of
  `annotation/chromatin_caller.py`), independent matcher/interval helpers (first 85
  lines of `revalidation/fig3c_promoter_distal_audit_20261028/scripts/audit.py`), and
  complete `make_replicate_consensus.py`. These make numerical replay self-contained.
  The verifier checks snapshot identity against the repository originals.
- `run/prediction_bins.tsv.gz`: 84,160 exact channel-11 prediction bins with window IDs
  (about 697 KiB), extracted from the hash-verified BigWig. The raw scores are neither
  calibrated probabilities nor experimental measurements.
- `run/beds/`: frozen prediction-only calls, all evaluated predictors, complete GFF
  TSS coordinates, callable masks, test windows and clipped reference cores.
- `run/thresholds.tsv`: cutoff/tie/coverage accounting; `coverage.json`: common coverage,
  missing sequence, reference clipping and split counts.
- `run/context.tsv`, `model_vs_promoter_recovery.tsv`, `window_summary.tsv`: descriptive
  context and shared versus unique recovery; no context-based prediction selection.
- `run/matched_pairs.tsv`: all one-to-one pairs for both rules and every predictor.
- `run/random_offsets.tsv`, `clipping_and_budget_matching.tsv`: fixed random placements,
  coverage deviations and interval clipping. One random seed is not an empirical null distribution.
- `run/historical_consistency.tsv`: separate genome-wide reproduction; never mix these
  rows with the primary held-out-window comparison.
- `run/inputs.json`, `additional_input_checks.json`, `environment.json`,
  `candidates_frozen_before_reference.json`, `verification.json`: executed provenance.
- `replay/`: independently executed local-input numerical replay and PASS record.
- `provenance/`: source selection, original inference command, inherited terminal
  correction report, runtime identity and current branch/commit.
- `logs/`: actual commands' stdout/stderr, including the preserved initial verifier
  manifest-lookup failure. `MANUSCRIPT_WORDING.md` supplies optional negative-result
  text only; no positive insertion is recommended.

## Scientific method

Use the existing corrected 128-bp `SRR19784279_avg5` predictions from the frozen
176-output source-species checkpoint. Channel **11** is fixed by the user and the
preceding metadata-only rule (largest averaged-library count, then smallest output
index among the 27 source H3K4me3 targets). No alternative output or aggregate is tested.

For each requested budget (1%, 5%, 10%), calculate the NumPy linear upper-tail quantile
over finite, original full-width prediction bins wholly inside the existing 95 test
windows. Include all ties and merge directly adjacent qualifying bins only within
their original window. This uses target DNA-derived predicted scores, without target
experimental calibration. There is no smoothing, extension, width cap, background
subtraction or gap filling. Save candidate hashes before experimental input access.

Intersect candidate coverage and fixed experimental valid coverage with the test
windows. Clip predictions and existing reference intervals to this same coverage,
without dropping boundary crossers, filtering predictions, or rethresholding. Here
experimental coverage removes no model bases or intervals; 11 reference intervals
are clipped. The original inherited core set already uses its historical whole-core
containment mask; that existing reference definition is preserved. The 122,880 bp
without prediction coverage are outside all comparisons, including promoters.

From every in-bounds GFF gene, convert TSS as `start-1` on the plus strand and
`end-1` on the minus strand (GFF is 1-based inclusive; BED is 0-based half-open).
Promoters are unions of `[TSS-r, TSS+r+1)` clipped to the common mask. Binary search
chooses the integer radius with nearest selected BP coverage, breaking equal-error
ties toward smaller radius. This adjustment uses annotation and model-selected base
budget only. It does not optimize H3K4me3 recovery. All equal-distance shells remain
whole; exact base matching is not forced through arbitrary per-base/bin tie-breaking.
The largest primary coverage deviation is 1,198 bp (0.0111 percentage points of
eligible coverage). Also report a fixed radius of 500 bp, without using its mismatched
14.14% budget to establish superiority. Interval widths/counts are explicitly different.

For random context, circularly shift the model-selected base union independently
inside each callable window component with NumPy `default_rng(20261031)`. All
budgets use the same component offsets. Preserve BP coverage; wrapping can split
intervals (q05: 1,151→1,153; q10: 1,854→1,858), and tables report the altered geometry.
There is one realization, no p-value or uncertainty estimate.

For positive overlap and ≥50% of **both** interval lengths, report maximum-cardinality
one-to-one bipartite matching: `TP=matched predictions=matched references`,
`precision=TP/n_pred`, `recall=TP/n_ref`, `FP=n_pred-TP`, `FN=n_ref-TP`.
Touching endpoints have zero overlap. Unrestricted positive-overlap counts are separate:
`overlapping_predictions_any` and `recovered_references_any` count each interval once
regardless of partner multiplicity and are repeated on both matching-rule rows.
`reference_recovery_any` is the unrestricted recovered-reference fraction.

BP precision/recall use union intersection divided by predicted/reference union BP;
Jaccard divides by union-of-both BP. Uniform-base enrichment is
`intersection_bp / (pred_bp * ref_bp / eligible_bp)`.
Within-component expected overlap is `sum(pred_bp_component * ref_bp_component /
component_bp)`, the exact expected base overlap for uniform independent circular
offsets within components. These are descriptive base enrichment definitions, not
interval accuracy, promoter-adjusted significance, or experimental replication.
Width quantiles and TSS-distance strata are descriptive; missing annotation is reported
as unknown and never causes model prediction exclusion. Undefined metrics are blank.

## Inputs and provenance

Absolute paths and SHA256 values are recorded in `run/inputs.json` and
`run/additional_input_checks.json`. Important bindings:

| Input | Location / identity |
|---|---|
| Corrected model prediction | `/mnt/gs21/scratch/john7932/phytoformer_fig3_boundary_corrected_20261025/corrected_full/predictions/SRR19784279_avg5.pred.bin128.bw`, SHA256 `084d18231befca8ed295f2cb248ad68879940a4acba883ca62d17174abed3194` |
| Frozen checkpoint | Source-species seed42 `model.pth`, SHA256 `52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`; rehashed without loading |
| Ordered source targets | `tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap/targets.txt`, SHA256 `90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d` |
| Test windows | September 4 v2 `partitions/test_windows.bed`, SHA256 `f77588626dab98ffa6df827f2e72b6b50ba35f1a712cc58cb87905fdb8e62bb1` |
| Reference cores / mask | `revalidation/fig3c_readiness_20261028/results/H3K4me3.controlled.consensus.bed` / `H3K4me3.common_mask.bed` |
| Replicate peak sources | `revalidation/matched_assay_20261028/symmetric_mapq30/controlled/H3K4me3.SRR1162929_peaks.narrowPeak` and `SRR1162930`; existing source hashes checked |
| Genome annotation | `/mnt/gs21/scratch/john7932/enformer/alyrata/preprocess/Alyrata_384_v2.1.gene.gff3`, SHA256 `dc7b530c2a3ea48c42a8e8618efb58c905d12b144f44f9344e533a56dd1b25b5` |
| Coordinate reference | `Alyrata_384_v1_scaffolds1_15.fa` and its index, local 14-scaffold subset; FASTA SHA256 `b5875028bc45727df0fd9755c1d9c8228a30b5caf10d5515eed563f39ee551a5` |

Original inference logs record strict single-head loading, 176 outputs, bf16, 196,608-bp
inputs and forward genomic coordinates. Current loader uses a single intended Softplus;
the inference command/code has no RC/TTA operation. Predictions have 114,688-bp output
contexts and the prior verified terminal-grid overlay. New checks exercise bin orientation,
cropping, forward coordinates and non-destructive terminal merging; they do not re-run
model inference. The 761/92/95 train/validation/test full input contexts are disjoint.

References are existing MAPQ≥30, input-controlled MACS3 3.0.1 localized calls:
`callpeak -f BAM -g 200000000 --nomodel --extsize 150 -q 0.01`, using IPs
SRR1162929/30 and common input SRR1162935 (GSE54727/GSE54728, young leaves).
One-to-one ≥50%-reciprocal replicate pairs define intersection cores. The saved
algorithm reconstructs 16,841 full cores and the inherited masked set of 16,755.
The present common held-out mask intersects 844 cores. No new peak calls or outcome
definitions were introduced. Original IP/input aligner differences and shared input
remain limitations. v1 sequence/v2.1 annotation compatibility follows the prior
documented local-reference contract, without new public sequence-digest validation.

The previously quoted 38.1% / 75.9% channel-11 values are **genome-wide masked**
results, reproduced separately here; they are not 95-window results. Target-informed
channel-42 and regression-based historical outcomes are neither primary rows nor
eligible alternative choices. The dataset was repeatedly examined: procedural
target-outcome independence does not confer prospective or biological independence.

## Runtime and exact reproduction

Use the existing authorized HPC allocation; no new job was submitted. Execution here
used Singularity CE 4.1.2 on `nfh-003`, allocation `20195297`, **CPU only**, one numerical
thread, no installation. Verified SIF:

`/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif`

SHA256: `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`.
In-image Python **3.10.12**, NumPy **1.26.4**, pyBigWig **0.3.22**. No pytest needed:
tests use `unittest`. The SIF's existing project-wide release/Dockerfile revalidation
limitation remains; successful CPU execution here is not full container release validation.
The restricted tool namespace intermittently lacked FUSE; approved direct execution
in the existing allocation succeeded. No native/Conda fallback was used.

Exact successful commands from the repository root (all numerical commands ran in the SIF):

```bash
TASK=revalidation/fig3c_final_source_only_assessment_20261031
SIF=/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif
sha256sum "$SIF"
singularity exec --cleanenv "$SIF" python -c \
  'import sys,numpy,pyBigWig; print(sys.version); print(numpy.__version__,pyBigWig.__version__)'

singularity exec --cleanenv \
  --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  "$SIF" python -m unittest discover -s "$TASK/tests" -v

# Actual initial assessment command: completed, output protected against rerunning.
singularity exec --cleanenv \
  --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  "$SIF" python -u "$TASK/assess.py"
singularity exec --cleanenv \
  --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  "$SIF" python -u "$TASK/verify.py"
singularity exec --cleanenv \
  --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  "$SIF" python "$TASK/run_checks.py"
singularity exec --cleanenv \
  --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  "$SIF" python "$TASK/replay.py" --out "$TASK/replay"

# Documented native structural check only; no scientific calculation on host.
python tools/validate_repository_structure.py
git diff --check
```

Actual stdout/stderr were redirected to corresponding files in `logs/`. Initial
seven tests passed; a resource-handle warning was corrected before assessment.
Final combined suite: **26 passed**. Verification: **20 rows PASS**, source/reference
identities and all **12 frozen Figure 3 artifacts PASS**. First verifier attempt used
the older input manifest instead of the symmetric-MAPQ30 output manifest and stopped
with a lookup `KeyError`; its log is preserved as `verify.initial_wrong_manifest.log`.
Correcting only that verification lookup changed no candidates, metrics or reference.
The final local-input replay is **byte-identical for all 20 rows**.

For a fresh provenance-backed rerun, add `--out /tmp/fig3c-final-new` to `assess.py`,
then run `verify.py --run /tmp/fig3c-final-new` to generate its small cache, followed
by `replay.py --source /tmp/fig3c-final-new --out /tmp/fig3c-final-new-replay`.
Choose nonexistent output directories; completed assessments are never overwritten.
On another machine, the main numerical comparison can be replayed from this package
alone with `replay.py --out /tmp/fig3c-portable-replay` in the same supported image;
full provenance checks require the original external HPC inputs. No claim is made
that absolute paths or the unpublished SIF are publicly distributable.

## Final disposition

See the decision report for all numerical comparisons and limitations. **DROP**
the optional panel: any-overlap recovery favors promoters, stringent model predictions
fail, reciprocal localization remains weak, and base-level gains are small. There is
no unfinished numerical check requiring another experiment, and no further scientific
optimization is recommended. Manuscript editing/artwork replacement was not performed.

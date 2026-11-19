# H2A.Z-only supplementary transfer experiment

This namespace contains the three single-track adaptation/analysis protocols supporting ED6.
It is not a replacement for the full176 model. Reviewed metrics are retained under
`reproducibility/records/20261022/h2az/`; the current final renderer is
`reproducibility/figures/ed6/render_ed6.py`. Generated runs stay outside tracked source.
The methods below describe their original frozen execution, including original prediction geometry;
do not substitute new inference defaults for the recorded runs. No new experiment is launched.

## Fixed primary design

Original mammalian Enformer is loaded from the existing local snapshot
`EleutherAI/enformer-official-rough`, revision
`affe5713ae9017460706a44108289b13c5fee16c`, weights SHA-256
`99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c`.
The plant checkpoint is never an initialization source. The new adapter is
`HeadAdapterWrapper(num_tracks=1, post_transformer_embed=False, Softplus)`:
a randomly initialized 3072-to-1 linear layer and Softplus. Trunk fine-tuning,
including the wrapper's established BatchNorm freezing, matches the canonical
trainer. The unused mammalian output heads do not enter the adapter loss.
Local-snapshot positional-feature behavior is retained exactly as in canonical
training/inference; no upstream-library changes are made.

Supervision is source channel **139**, `SRR11680167_avg2`: wild-type Col-0,
14-day seedlings, 22°C. The existing curated group 297 identifies
`SRR11680167` and `SRR11680168` as replicate 1 and 2. The original pipeline
averages base-resolution coverage across these runs. The target manifest alone
does not establish whether they are technical or biological replicates; no new
claim about their independence is made here. This standard-condition single
track was fixed from metadata before transfer evaluation. Other H2A.Z tracks
include rosette leaves, seedlings of other ages, temperature/alcohol treatments,
hta6712/ddm1 and 35S_SUC2; none enter primary supervision.

Canonical full-width TFRecords are read without regeneration: float16 target
shape 896×176; only column 139 is sliced **before augmentation and loss**. The
training and validation loaders have no access to A. lyrata targets. The loss
receives shape batch×896×1. Reading other columns in the serialized source is
not supervision; the exclusion invariant is tested by changing all those columns
while executing the actual canonical dataset class.

TAIR10 input 196,608 bp, target crop 40,960 bp on both sides, 896 bins×128 bp;
canonical 473/46/46 partitions; sum128, scale1, ChIP softclip608 with canonical
extreme clipping and quantization already baked into the TFRecords. No pooling,
clipping or normalization is recalculated for the selected assay. Preparation
checks hashes, all record geometries/counts and input-window split separation.

Training matches the canonical full-176 FP16 protocol: Adam β=(0.9,0.999),
eps=1e-8, LR2e-4; batch2, accumulation8; 625 boundary warmup; plateau factor0.5,
patience2, minLR1e-6; gradient norm clip0.2; max100 epochs; early-stop patience8,
min_delta0.001; RC augmentation, sequence jitter±3 bp; seed42. Minimum finite
**A. thaliana H2A.Z validation Poisson NLL** selects the checkpoint. Early-stop
min_delta governs stopping independently. FP16 scaler calibration skips are
recorded. OOM skipping, incomplete loading and unrecoverable numerical failures
terminate the experiment; there is no silent recovery to an earlier checkpoint.

## Data flow and analysis contract

`config.json` → `prepare.py` verifies original mammalian weights, canonical
TAIR10 data and A. lyrata references, records hashes and snapshots all executable
source/fonts → canonical trainer → strict publication held-out evaluator
(46 test examples, RC TTA, BF16 inference, pooled SciPy Pearson/tie-aware Spearman)
→ canonical genome-wide zero-shot inference (BF16, batch8, no RC TTA, as Fig3)
→ `analysis.py` → saved TSV/CSV-compatible tables → `figure.py`.

The A. lyrata genome is MN47 `Alyrata_384_v1_scaffolds1_15.fa`. Reuse all
95 canonical Fig3c test target windows, 896 bins/window; the 92 validation
windows are recorded but never used to select this output or threshold. Inference
uses exactly the Fig3 genome tiling/crop, including its last-window behavior.
Both models' BigWigs are averaged over identical absolute coordinate bins.
The full model reference is its same channel139 H2A.Z output, fixed by metadata,
not a best cross-feature match selected using A. lyrata observations. Its
checkpoint hash is `52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`;
it received 176 plant assays and is **not** a matched single-assay control.

The canonical observed manifest contains H3K4me3 (`SRR1162929_avg2`) and H3K27me3
(`SRR1162931_avg2`), young leaves of MN47, 16h light/8h dark at22.5°C. It contains
**no observed A. lyrata H2A.Z**, so direct H2A.Z transfer accuracy is unavailable.
Canonical observed BigWigs already implement float16 base quantization,
float32 sum128, scale1, softclip192 and the0.9999999 extreme cap. They are
pretransformed per-bin values: reading their mean must not sum or softclip again.

Primary observed mark membership is positive signal at or above its upper10%
quantile; all ties are included. Prevalence is recorded. Prespecified5%/20%
sensitivities are reported without selecting the most favorable definition.
These are **signal-defined 128-bp bins, not called peaks or biological states**.
Contiguous bins retain each mark's genomic breadth; no equal-width peaks are
imposed. Equal-tail fractions do constrain mark coverage, so the supplement
cannot establish peak-level specificity or compare absolute assay prevalence.
The four labels are neither, H3K4me3-only, H3K27me3-only and both.

Primary population uses the same mask for both predictions and both observations:
complete finite BigWig coverage and ACGT-only sequence. Unannotated scaffolds
remain in correlations and category prevalence, but their targets have no
supported match in promoter analyses and reduce the reported matching fraction.
Missing/partial coverage is excluded rather than converted to zero;
region-level excluded counts are saved. This is an explicit stricter validity
rule than the older evaluator's zero fill. GC is the fraction of G/C bases in
the128-bp bin. Mappability is unavailable; the ACGT mask is not a substitute.

High predictions use a fixed upper10% cutoff per model (ties included).
Neither-mark background is standardized to each target category's distribution
over chromosome and absolute nearest-gene-TSS distance strata
[0,500),[500,1000),[1000,2000),[2000,5000),[5000,10000),[10000,∞) bp;
an additional comparison also matches GC strata bounded by0.30,0.35,0.40,0.45,0.50.
Shared-support fractions are reported; unsupported strata are not assigned
fabricated backgrounds. GFF1-based closed coordinates become zero-based TSS
(start−1 on+, end−1 on−). Annotation v2.1 on v1 scaffolds follows repository
conventions and remains an annotation-version limitation.

Uncertainty uses200 fixed-seed percentile bootstrap replicates of approximately
1-Mb blocks (1,000,064 bp, divisible by128), sampled within chromosomes.
Thresholds stay fixed; matching is recomputed within each resample. This is a
conditional, single-training-seed uncertainty estimate, not training variability.
No bin-independent significance tests or fitted classifiers are used.

Strand-oriented TSS profiles ±4096 bp require flanks inside the same held-out
window and complete signal coverage. TSS category comes from the containing
evaluation bin. These profiles are descriptive, without a claim of context
discrimination. Figure3b's fixed locus is exactly
`scaffold_4:21900000-21950000` (0-based half-open); the final incomplete128-bp
plotting bin is omitted and the locus is labeled illustrative.

## Run and monitor

All H200 submissions use `general-short` with a limit of **1:59:00** or less.
The active design is three single-track runs, sources139/38/99, with distinct
SRR groups and a shared BF16/seed42 protocol; see `REPLICATE_DESIGN.md`.
The alternative three-track-by-three-run design is deferred and not launched.
Keep assay adaptations distinct from random-seed repeats. Choosing poor/intermediate/good full-model
A.lyrata transfers is a deliberate exploratory selection and must be labeled
as such; it is not independent replication of the original zero-shot test.
Prefer metadata-fixed standard-condition wild-type assays or a recorded random
selection for broader replication. Additional standard-condition WT assays
are fixed from metadata, without transfer-score selection.

Use the existing enformer environment; do not install dependencies or download weights.
From repository root, using a fresh output directory:

```bash
PY=/mnt/home/john7932/anaconda3/envs/enformer/bin/python
$PY -m unittest discover -s tests/h2az_only -v
$PY reproducibility/experiments/h2az_only/prepare.py --out reproducibility/experiments/h2az_only/runs/primary_seed42_v2
sbatch reproducibility/experiments/h2az_only/submit.sb "$PWD/reproducibility/experiments/h2az_only/runs/primary_seed42_v2"
```

GPU smoke: prepare a different directory with `--smoke`, then run its snapshotted
`code/reproducibility/experiments/h2az_only/run.py --run /absolute/run/path` inside an allocation.
It must show a real optimizer update at positive LR, not just a completed scaler
boundary. Smoke outputs cannot enter the analysis. Do not rerun a used directory.

`execution.json` records the current stage, completion/failure and elapsed time.
Every stage retains its exact argv and complete log with `/usr/bin/time -v`.
`environment.json` records versions, host and scheduler metadata; `run_manifest.json`
records hashes and supervision; code snapshots include the actual dirty sources.
Scheduler exits on completion/failure and creates no persistent background shell.
OOM is a hard failure. No automatic restart, test-based selection or Phase3 jobs.

Expected outputs in the run directory: `model.pth`, checkpoint metadata,
training metrics/logs and learning-curve SVG/PDF/TSV; `ath_test/` strict held-out
metrics/paired arrays/provenance; `prediction/` BigWig; `analysis/metrics.tsv`,
`categories.tsv`, `thresholds.tsv`, `enrichment.tsv`, `signal_distributions.tsv`,
`bins.tsv.gz`, TSS tables and validity/provenance tables; vector
`analysis/Supplement_H2AZ.{svg,pdf}` and companion QC figures.

Interpret enrichment as transferable association only. Distinguishable profile
shapes require separate evidence; no independent H3K4me3/H3K27me3 heads exist in
this model. Pretraining benefit remains unresolved until matched scratch and
frozen-trunk controls run after the primary result. Manuscript inclusion requires
review of effect sizes, uncertainties, matching coverage and threshold sensitivity.

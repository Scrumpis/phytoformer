# Figure 3c threshold completion — 24 October 2026

Completed on branch `main`, starting commit `bbbef0752a7d28114ec752482dff8edab7931ada`.
New v17 files only; original figures, data, results, source scripts and manifest remain unchanged.
No manuscript text or scientific registry was edited; this package is not an automatic artwork freeze.

## Outcome and completeness

The existing R plot explicitly labels **0.1, 0.2, 0.5, 1, 2, 4, 8, 16, 32%**, with a log2 x axis
and limits 0.075–36%. All 12 existing values per mark were used in the v16 SVG. No existing result
was omitted. At 0.2/4/8/16%, the old plot had only a straight segment between calculated values
(straight in log-x coordinates); there was no numerical estimate stored for those ticks. Its curve
ended at 30%, so there was no value or extrapolation at 32%.

| Mark | Before: calculated labeled ticks | Before: absent labeled ticks | After |
|---|---|---|---|
| H3K4me3 | 0.1, 0.5, 1, 2% (4/9) | 0.2, 4, 8, 16, 32% | 9/9 calculated and marked |
| H3K27me3 | 0.1, 0.5, 1, 2% (4/9) | 0.2, 4, 8, 16, 32% | 9/9 calculated and marked |

Both marks also had calculated 0.25, 2.5, 5, 7.5, 10, 15, 20 and 30% points. All remain curve
vertices. Thus each new curve has **17 calculated vertices**, with visible markers at its nine
labeled ticks. No smoothing, numerical interpolation, monotonicity constraint or imputed enrichment
was used. The connecting segments are visual guides between measured points.

The H3K4me3 0.2% result is **0**, whereas the previous connecting segment suggested a positive value.
The 0.25% value remains 5.550339-fold. That abrupt change is retained.

## Scientific definition and authority

For each mark, the same nominal top fraction q is applied **separately to the prediction and
observation ranks** over the evaluated bins. These are cumulative high-signal bin sets, not
independently called biological peaks and not observed signal amplitude percentages.

If P and T are the selected predicted and observed sets, N the number of evaluated bins, and
K their intersection count:

`enrichment = K / (|P| × |T| / N)`.

The denominator is the analytical overlap expectation for independent random sets of the **actual
selected sizes** in the same population. It is not nominal q²N when ties change set sizes, mean
observed signal, or a spatially matched empirical null. Random enrichment equals 1.

The original implementation reads each 128-bp BED-local bin as the mean of covered BigWig bases,
keeps finite pairs, uses pandas average percentile ranks, the linearly interpolated (1−q) quantile
cutoff, and inclusive `>=` comparisons. Quantile-cutoff interpolation is part of the original
rank-set definition; **enrichment values are actual intersection calculations**, not interpolated
between thresholds. Ties are retained, so selected counts can exceed nominal qN.

The accepted `CANONICAL_SCIENTIFIC_MANIFEST.json` panel 3c and current v16 artwork bind the
September 4 v2 analysis: **95 held-out windows, 85,120 bins, ten scaffolds**. Same-mark outputs
42 and 81 were chosen by maximum Pearson on **92 separate validation windows**, from 27 and 41
candidate channels respectively. The selection was reproduced from the saved validation metrics.
All 761/92/95 training/validation/test full input contexts were checked for overlap: zero.
Each target interval spans 114,688 bp; adding 40,960 bp per flank gives the 196,608-bp input context.
The same names, BED origins, coordinate orientation and 128-bp bin order were retained.

Model weights are zero-shot for A. lyrata, but output selection uses A. lyrata labels and observed
preprocessing is target-informed. This distinction must remain in the caption/Methods.

## Exact source chain

Absolute paths for all source rows, used BigWigs, partition masks, provenance and hashes are in
`audit/existing_results.tsv`, `audit/manifest_panel3c.json` and `audit/protected_sha256.json`.
The following shorthand identifies the two original result roots:

```text
CURRENT=/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2
HISTORICAL=/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_canonical_targets_20260831
OBSERVED=/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_target_preprocessing_20260831/canonical_observed_bigwigs_exact_extremeclip
```

| Mark | Prediction under CURRENT/prediction_stage/predictions | Observation under OBSERVED | Channel |
|---|---|---|---|
| H3K4me3 | SRR31283454_avg2.pred.bin128.bw | SRR1162929_avg2.sum1.softclip192.bin128.bw | 42 |
| H3K27me3 | SRR25249657_avg2.pred.bin128.bw | SRR1162931_avg2.sum1.softclip192.bin128.bw | 81 |

- Population: `CURRENT/partitions/test_windows.bed`.
- Selection: `CURRENT/channel_selection_validation.tsv` and
  `CURRENT/evaluation_validation/pairwise_metrics.csv`.
- Existing numerical outputs: `CURRENT/retrieval_test/H3K*_test_top*_retrieval.summary.tsv`,
  with saved predicted/observed/overlapping BED sets and PR/ROC intermediates.
- Original execution: `CURRENT/provenance/retrieval_commands.txt`, `prediction_command.txt`,
  `run_identity.tsv`, input checksums and final inventories. Recorded retrieval commands use the
  existing `/mnt/home/john7932/anaconda3/envs/enformer/bin/python`, `--bin-size 128 --scale rank
  --write-bed --bed .../test_windows.bed --region-label test` and the twelve historical percentages.
- Computation: `annotation/regulatory_retrieval_metrics.py`,
  `revalidation/run_retrieval_threshold_grid.py`, `revalidation/select_fig3c_channels.py`.
  All three current script hashes exactly match the original execution's `input_checksums.sha256`.
- Original plotting: `plots/fig3c_threshold_recovery.R` through `plots/assemble_fig3_vector.R`.
  Current presentation: `manuscript/figure3_candidate_v16/code/build.py`, which embeds the
  September 4 lower panels from `inputs/current_Fig3.svg`.
- New plotting: `code/render.py` makes only two curve replacements, two baseline label replacements,
  and one x-axis label replacement within the v16 SVG, then exports through the established
  system librsvg/Cairo workflow using repository Arial font configuration.

Assembly is A. lyrata MN47 / `Alyrata_384_v1_scaffolds1_15.fa`, not the obsolete scaffolds1–8 local
configuration. The recorded 176-channel model checkpoint SHA256 is
`52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`; its full path and pinned
mammalian initialization are retained in `audit/manifest_panel3c.json`. Original prediction was BF16,
with strict checkpoint loading and one intended Softplus output activation. The inspected prediction
path writes the central output bins in forward genomic orientation; it does not introduce RC-TTA.
No new model loading, inference, training, RC augmentation or prediction precision change occurred.

Observed inputs are precomputed two-replicate-average coverage tracks, transformed through float16
base reads, float32 sum128, scale1, softclip192, extreme quantile cap0.9999999, and float16 serialization.
The exact observed manifest is recorded in the panel manifest; source averaged BigWig paths and hashes
are there. This analysis pools test bins from one selected output and one averaged observed track per
mark; it does not estimate replicate-level uncertainty.

## Manuscript discrepancy

The manuscript numbers match the **older August 31 whole-genome summaries** under
`HISTORICAL/retrieval/H3K*_genome_top*_retrieval.summary.tsv`, not the current test-window analysis.
`audit/lineage_comparison.tsv` records both exact source filenames and numerical fingerprints.
The older plot used the same overlap formula but a different checkpoint, selected output channels
164/33 and population of **1,546,064 bins**. The historical model checksum is
`243084606d092a8b53426bc5a8a9457f85b420392f2f2dc33f7509a3e4468c1a`; its training target
representation differs from the current sum/scale1/softclip model. The observed BigWigs are shared.
See the preserved lineage evidence in `docs/FINAL_INTEGRATION_AUDIT.md` and
`audit/figure3_provenance_20261005/REPORT.md`; these historical audits are not themselves substituted
for the direct source checks in this package.

| Mark | Threshold | Draft | Historical source | Current verified result |
|---|---:|---:|---:|---:|
| H3K4me3 | 0.1% | 84 | 84.085253 | **0.000000** |
| H3K4me3 | 0.5% | 30.0 | 29.996112 | **6.097556** |
| H3K4me3 | 1% | 22.4 | 22.412613 | **12.868468** |
| H3K4me3 | 2% | 16.3 | 16.294413 | **13.463565** |
| H3K27me3 | 0.1% | negligible | 0.000000 | **0.000000** |
| H3K27me3 | 0.5% | 8.2 | 8.225827 | **6.970193** |
| H3K27me3 | 1% | 11.8 | 11.803892 | **13.359537** |

For example, the old active 0.1% row has N=1,546,064, |T|=1,547, |P|=1,557 and K=131;
the current row has N=85,120, |T|=86, |P|=87 and K=0. The difference is a documented change
in model, selection and evaluated population, not rounding, a plotting error or a new denominator.
The contributions of those changes cannot be separated from these records; doing so requires a
separate controlled analysis. There is no unresolved authority ambiguity preventing this completion.

**Recommendation:** update Results, caption and Methods for the current held-out analysis. Suggested
Results wording, not applied to the manuscript:

> Using model weights transferred without A. lyrata training and assay-matched outputs selected on
> A. lyrata validation windows, we evaluated top-ranked predicted and observed 128-bp bin overlap on
> 95 held-out test windows. H3K4me3 enrichment was zero at the top 0.1% and 0.2%, 6.10-fold at 0.5%,
> 12.87-fold at 1%, and reached 13.46-fold at 2% among the evaluated thresholds. H3K27me3 enrichment
> was also zero at 0.1% and 0.2%, 6.97-fold at 0.5%, and reached 13.36-fold at 1%. Enrichment is
> relative to the expected overlap of independent random sets with the same selected bin counts.

Remove the interpretation that active enrichment is strongest at the most stringent threshold.
These are descriptive pooled-bin values; adjacent bins are dependent and the baseline is analytical.

## Missingness and numerical checks

Both predictions have **960 entirely uncovered 128-bp bins** (1.128% of N) and one partially
covered bin. The inherited code assigns all-NaN bins zero and averages available bases in the partial
bin. The observed tracks have no uncovered bins. There are no infinite bases or dropped pairs in
the evaluated population. This missing-as-zero policy is preserved, explicitly recorded, and is an
inherited limitation of the background population; no new finite-coverage mask was introduced.

Zero enrichment at 0.1% and 0.2% means **nonempty selected sets with zero intersections**, not absent
calculations. At 0.2%, H3K4me3 has |T|=171, |P|=181, K=0; H3K27me3 has |T|=171, |P|=171, K=0.
Missing predictions are separately recorded in `results/validation.json` and the companion per-bin
coverage masks (`results/cache/*_test_coverage.tsv.gz`), so uncovered bins remain distinguishable from
covered bins with numerical zero. A lightweight local coverage audit matched these masks and
whole-window means exactly to the Slurm-generated caches; it did not rerank or recalculate enrichment.

- Independent whole-window block extraction exactly matched the original per-bin loader for all
  prediction and observation values; no bin-origin, order, chromosome or crop change.
- All 24 existing summaries reproduced across all numerical fields within rtol1e-10/atol1e-12;
  maximum previous fold difference **0**. Existing rows are reused in the unified numerical table.
- NumPy quantile/set counting independently agreed with the production computations and all
  predicted, observed and intersection BED sets for all 34 rows.
- All 18 labeled-tick values exist, are finite, and have SVG markers. Every curve vertex is sourced
  from the unified table. Inverting SVG coordinates gives maximum fold error **6.04e-8**, due only
  to six-decimal SVG coordinate serialization.
- The two original y ranges remain sufficient (upper data limits16/15); x positions/scale are shared.
  Green `#2E8B57`, purple `#7B3294`, line style, Arial typography and original full figure dimensions
  are retained. Random labels are centered to avoid intersecting the low-q curve.
- Panels a and b are **pixel-identical** to v16 at450dpi. Reversing the five targeted SVG edits recovers
  the entire original SVG byte-for-byte. All **278 protected inputs and prior artifacts** rehashed unchanged.
- Panel and full PNGs visually inspected; vector PDFs are one page, respectively156.24×330.55pt and
  510.24×470.55pt. Original files were not replaced.

## Job, code and validation

One Slurm job, **19787276**, completed on `general-short`, exit **0:0** for job/batch/extern;
elapsed **00:02:41**, two CPUs, requested4GB, peak batch RSS461592K (~451MiB), no GPU.
Queue was empty for this user before submission. The site's submission plugin added `general-long`;
the job was explicitly restricted to `general-short` before execution. A partition-only update was
rejected by Slurm; specifying the same20-minute limit with the partition succeeded.
No duplicate or follow-up calculation job was submitted.

Only the five absent percentages per mark produced new retrieval outputs. Existing thresholds were
recomputed in that same job for validation, not substituted with a new lineage. Cached model prediction
and observed BigWigs were used; existing whole-genome/validation caches do not directly represent the
test-only ranks. New exact test-only ranked TSV/NPZ caches are saved for future reuse.

New scripts are confined to this package: `code/audit.py`, `compute.py`, `compute.sb`, `render.py`,
`validate.py`, `coverage.py`, `test_completion.py`. Production algorithms, CLIs and historical output schemas are
unchanged. The new unified schema adds provenance/status/denominator/aggregation information.

Exact commands and outcomes are in `COMMANDS.md`, with raw stdout/stderr and scheduler records in
`logs/`. Four new deterministic tests passed (ties/actual-size denominator, valid zero overlap,
nonfinite rejection, BED bin origin); seven existing Figure3 contract tests passed; broader CPU
suite **206 passed,1 deselected**, with ten existing CUDA/NVML warnings. The initial isolated pytest
attempt lacked pytest; using the existing site Python path succeeded without installation.
Portable record verification passed72 files; repository structure validation passed2083 relocated
files, with958 declared local artifacts not requested and33 regenerable caches excluded.

Not rerun: raw-read processing, upstream replicate aggregation, full model/container/weights/GPU
validation or new biological null experiments. Recorded upstream identities are distinguished from
the directly rehashed used BigWigs and independently recomputed retrieval arrays. The computation
used the existing scientific Python; export used the existing system Python/librsvg/Cairo, not a
claim of recreating the historical plotting container.

## Deliverables

- `Fig3c_v17.svg`, `Fig3c_v17.pdf`, `Fig3c_v17.png`: updated panel.
- `Fig3_v17.svg`, `Fig3_v17.pdf`, `Fig3_v17.png`: integrated figure with unchanged a/b.
- `results/enrichment_labeled_ticks.tsv`:18 rows at requested ticks.
- `results/enrichment_all_thresholds.tsv`:34 rows, including every retained historical threshold.
- `results/completeness_before_after.tsv`, `existing_result_reproduction.tsv`, `validation.json`.
- `results/missing_thresholds/`:ten new summaries plus PR/ROC and exact BED sets.
- `results/cache/`:two test-only per-bin/rank caches in TSV.gz and NPZ form.
- `audit/`:before-table, original results, lineage comparison, manifest copy and protected hashes.
- `plot_provenance.json`, `artwork_validation.json`, `logs/`, `SHA256SUMS`.

The numerical TSVs include the requested `chromatin_mark`, `threshold_pct`, `enrichment_fold`,
`data_source`, `computation_status`, `job_id`, plus actual counts, expected overlap, source hashes,
selected channel, binning, missing policy and replicate aggregation. Historical result generation
has no recorded Slurm ID in the inspected execution files and is explicitly labeled
`historical_not_recorded`; `validation_job_id=19787276` identifies the current reproduction.

Smallest next action: review and apply the proposed manuscript corrections and select the v17
deliverables for the manuscript. No calculation or submitted job remains pending.

## Complete calculated enrichment table

All values below are fold enrichment; full precision, counts, source paths and job provenance are in the TSV. New rows used job19787276; retained rows were verified in that job.

| Threshold (%) | H3K4me3 | H3K27me3 | Status |
|---:|---:|---:|---|
| 0.1 | 0.000000 | 0.000000 | existing, reproduced |
| 0.2 | 0.000000 | 0.000000 | new calculation |
| 0.25 | 5.550339 | 0.000000 | existing, reproduced |
| 0.5 | 6.097556 | 6.970193 | existing, reproduced |
| 1 | 12.868468 | 13.359537 | existing, reproduced |
| 2 | 13.463565 | 10.904722 | existing, reproduced |
| 2.5 | 12.662942 | 9.719101 | existing, reproduced |
| 4 | 10.481840 | 7.378770 | new calculation |
| 5 | 9.258480 | 6.416589 | existing, reproduced |
| 7.5 | 7.310015 | 4.919275 | existing, reproduced |
| 8 | 6.941796 | 4.769746 | new calculation |
| 10 | 5.799531 | 4.136880 | existing, reproduced |
| 15 | 3.737192 | 3.100787 | existing, reproduced |
| 16 | 3.456229 | 2.977126 | new calculation |
| 20 | 2.615705 | 2.538570 | existing, reproduced |
| 30 | 1.658793 | 1.987270 | existing, reproduced |
| 32 | 1.562009 | 1.934889 | new calculation |

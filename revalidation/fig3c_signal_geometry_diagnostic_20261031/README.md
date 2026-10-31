# Figure 3c continuous-signal and interval-geometry diagnostic audit

Completed 31 October 2026 on branch `main`, commit
`00baa99d33ef09fa1a83aefb3d42f383e2eb998c`. Start with
[`AUDIT_REPORT.md`](AUDIT_REPORT.md) and the [diagnostic PDF](figures/signal_geometry_diagnostics.pdf).

**Useful continuous promoter-region prioritization is present.** Fragmentation and
narrow-call penalties depress interval metrics, but do not explain the top-1%
enrichment-specificity failure. The earlier broad interpretation of the DROP rationale
requires qualification. No automatic KEEP/DROP choice, manuscript edit, replacement
artwork, alternative model/channel/caller, threshold optimization or new reference
definition is made here.

## Frozen inputs and diagnostic specification

`POLICY.json` was written and hashed before the diagnostic outcomes. It fixes all
metrics, populations, bootstrap, annotation comparison and six locus-selection
categories. The complete previous assessment is preserved and checked against its
61-file SHA256 seal. All existing model calls and thresholds (404/104.5/78.5), 95
windows, 844 reference cores, coverage masks and promoter BEDs are unchanged.

Most inputs come from
`../fig3c_final_source_only_assessment_20261031/run/`: the exact 84,160-bin prediction
cache, windows/mask, reference cores, calls at all three budgets, complete TSSs,
fixed500 and matched349 promoter unions, previous results and matched pairs.
`run/input_provenance.json` records hashes and external paths, including actual
channel-11 BigWig, normalized experimental BigWig, assembly FASTA and individual
replicate coverage BigWigs/controlled narrowPeak calls. Cached prediction scores
are compared exactly to the original BigWig. The assembly dictionaries match and
all original bins are 128-bp/origin-aligned with finite experimental coverage.
Previous source/checkpoint/split/reference provenance remains as documented in the
prior assessment; no weights were reloaded or inferred here.

Additional read-only background diagnostics use the existing MAPQ30 IP BAMs and
shared input BAM. `background/libraries.json` records their paths, sizes and index
hashes. BAM headers/indices and regional read counts were inspected; full BAM bytes
were not freshly hashed. Prior reference-creation provenance is reused. No reads
were aligned, filtered or written, and no peaks were recalled.

## Methods

- Rank reference-positive and negative **bases**, using their exact counts within
  each constant-score model bin. AUROC gives half credit to tied scores. AUPRC is
  **noninterpolated average precision**, pooling tied-score groups before integration.
  This creates no new binary bin-label cutoff. Prevalence and AP/prevalence are reported.
- Report global scores and conditional scores within both existing fixed500 promoters
  and existing matched349 promoters. Within-promoter membership itself is constant
  (AUROC 0.5; AP = prevalence). An additional descriptive annotation score is negative
  distance from original bin midpoint to the same TSSs, at 128-bp resolution; promoter
  definitions and interval baselines remain fixed. No outcome selects a comparator.
- Use 1,000 paired scaffold-cluster bootstrap resamples, seed20261031, keeping whole
  scaffolds and all their windows/bins. **10 scaffolds** occur in this evaluation subset.
  Confidence intervals are conditional/descriptive and do not represent independent
  bins, independent biological replicates or untouched prospective validation.
- Compare predicted score means/weighted quantiles on positive versus negative bases.
  Pearson/Spearman comparisons with normalized experimental signal use observed mean
  signal within each original bin; conditional correlations include bins with any
  promoter overlap. Those correlations are descriptive, without IID-bin p-values.
- Tabulate all interval overlap edges, degrees, widths, one-to-one matches, unrestricted
  recovery, and reciprocal failures. All original BP endpoints reproduce exactly.
- Audit every top-1% interval: coordinates, predicted/observed distributions, two raw
  IP coverage tracks, original replicate-peak overlaps, sequence GC/non-ACGT content,
  annotation and mask status. Sequence comes from the existing indexed FASTA using
  its FAI; no reference update or mappability mask is introduced.
- For a targeted background explanation, count records overlapping each of three
  **unchanged** BED unions (top1, cores, whole callable mask) with
  `samtools view -c -M -L BED BAM`. Normalize by each library's total mapped records
  from BAI metadata, independently checked using `samtools idxstats`. These are
  descriptive IP/input overlapping-read RPM ratios, not MACS fold enrichment or a
  new peak/statistical reference arm. Different read lengths/aligner histories/
  deduplication/repeat handling limit interpretation. The input check was motivated
  by nonzero experimental coverage in the top-1% failures; it cannot change outcomes.

## Output index

- `AUDIT_REPORT.md`: answers all six requested questions and gives the qualified
  evidence-based recommendation.
- `run/RANKING.tsv`: global/conditional AUROC, AP, prevalence and scaffold bootstrap
  intervals for model and annotation scores. Binary promoter point estimates also included.
- `run/paired_ranking_differences.tsv`: paired model-minus-TSS-distance intervals.
- `run/paired_binary_promoter_comparison.tsv`: exact binary-promoter baseline and
  paired model-minus-baseline intervals, with partial-bin boundaries handled exactly.
- `run/score_distributions.tsv`, `continuous_correlations.tsv`, `ranking_curves.tsv`:
  inside/outside signal distributions, actual experimental comparisons, full tied-score
  curves. Do not interpret curve thresholds as chosen new operating points.
- `run/TOP1_INTERVALS.tsv`, `scaffold_diagnostics.tsv`, `window_diagnostics.tsv`,
  `sequence_context.tsv`: complete failure inventory and all-window descriptive context.
- `run/GEOMETRY.tsv`, `overlap_degrees.tsv`, `overlap_edges.tsv`,
  `geometry_failure_summary.tsv`, `widths_by_reference_overlap.tsv`: geometry and
  matching diagnosis, preserving unrestricted recovery separately from one-to-one TP.
- `run/bins.npz`: audit arrays with original scores, observed means, positive/negative
  BP weights, fixed promoter BP weights, coordinates, TSS distance, raw-IP coverage
  and sequence summaries. This is an audit cache, not new model inference.
- `run/selected_loci.tsv`: deterministic locus categories and exact display windows.
- `figures/signal_geometry_diagnostics.{svg,pdf,png}`: six compact diagnostic regions;
  predicted/observed step signals, all three cutoffs, reference cores and calls.
  `figures/plotted_signal.tsv`, `plotted_intervals.tsv`, `validation.json`: exact
  artwork data and source checks. Arial is embedded in PDF; SVG retains text.
  The original render is preserved in `figures.initial_layout/`.
- `background/{signal_summary,indexed_read_support,read_support_ratios}.tsv`:
  measured high-score coverage and bounded IP/input diagnostic. Exact regional
  commands/stdout/stderr are in `commands.json`; provenance/caveats in
  `libraries.json` and `summary.json`.
- `run/input_provenance.json`, `verification.json`, `independent_verification.json`:
  actual provenance, unchanged-input checks, independent sklearn ranking calculations
  and independent samtools BAI-count verification. BAM headers are preserved here too.
- `audit.py`, `metrics.py`, `geometry_details.py`, `background_check.py`,
  `plot_diagnostics.py`, `verify.py`, `run_checks.py`, `tests/`: reproducible code/tests.
- `logs/`: actual commands' output, including initial detected failures.

## Execution and reproduction

All scientific computations, tests, indexed-read counts and rendering used the
existing verified Enformer-PyTorch SIF, CPU only, one numerical thread. The image
also contains samtools1.13 and matplotlib, so no alternate plotting environment
or package installation was needed. Pysam is absent; the audit uses standard-library
BAM-header/BAI readers and in-image samtools instead. No unavailable-dependency
scientific fallback was used.

SIF path: `/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif`.
Actual verified SHA256:
`c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`.
Python3.10.12; NumPy1.26.4; pyBigWig0.3.22; SciPy1.15.2; matplotlib3.10.0.
The existing project-wide updated-Dockerfile/release revalidation limitation remains.

From repository root, exact successful commands (stdout/stderr saved under `logs/`):

```bash
TASK=revalidation/fig3c_signal_geometry_diagnostic_20261031
SIF=/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif
sha256sum "$SIF"
sha256sum "$TASK/POLICY.json"
singularity exec --cleanenv \
  --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  "$SIF" python -m unittest discover -s "$TASK/tests" -v
singularity exec --cleanenv \
  --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  "$SIF" python -u "$TASK/audit.py"
singularity exec --cleanenv \
  --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  "$SIF" python "$TASK/background_check.py"
singularity exec --cleanenv \
  --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  "$SIF" python "$TASK/geometry_details.py"
singularity exec --cleanenv \
  --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1,MPLCONFIGDIR=/tmp/phytoformer-signal-diagnostic-mpl \
  "$SIF" python "$TASK/plot_diagnostics.py"
singularity exec --cleanenv \
  --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  "$SIF" python "$TASK/verify.py"
singularity exec --cleanenv \
  --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  "$SIF" python "$TASK/run_checks.py"
pdffonts "$TASK/figures/signal_geometry_diagnostics.pdf"
git diff --check
```

Protect completed outputs: reproduce in a fresh copy of this diagnostic directory
containing scripts/tests/policy but no `run/`, `background/` or `figures/`. Keep it
under the same repository/revalidation layout to resolve prior fixed inputs. The
primary audit also accepts `--out NEW_DIRECTORY`; plotting accepts `--run`.
Do not overwrite the completed original or first failed attempt. All referenced
large HPC inputs and the original assessment directory remain necessary for a full
provenance-backed rerun. No data were downloaded or inference recomputed.

## Actual validation and preserved attempts

Initial four tests passed; a realistic zero-weight conditional/bootstrap score-group
case exposed an AP implementation defect in the new diagnostic utility. A fifth
test reproduced the NaN failure; a minimal arithmetic repair passed all five tests.
The initial diagnostic output is retained in `run.initial_zero_weight_AP/` and its
log; its AP estimates/intervals are not authoritative. It changed no old scientific
results or biological specification. Corrected results are only in `run/`.

Final relevant suite: **31 PASS** (five new plus26 existing assessment/caller/
coordinate/merge tests). Independent sklearn AUROC/AP checks: **six PASS**, with
exact positive/negative BP weights and ties. Fixed-threshold BP checks: **three
PASS**. Original package SHA256 seal: **unchanged**. Independent samtools index
totals: **three libraries PASS**. Figure validation: **six categories,366 signal
bins,39 interval segments PASS**; PDF embeds Arial regular/bold, no Type3 fonts.
Preview visually inspected; first overlapping-legend render preserved, final spacing
corrected without changing data or loci. No full raw-read processing, new peak calling,
inference/GPU tests, new biological replication or public sequence-identity/mappability
validation was attempted or claimed.

# Independent audit of Fig3c_A — 10 November 2026

**QUALIFIED GO; all displayed values independently confirmed.** Start with [REPORT.md](REPORT.md) and [ISSUES_AND_DECISIONS.md](ISSUES_AND_DECISIONS.md). No historical figure, prediction, manuscript or analysis output was edited. This package is an audit, not a promoted figure or new optimized evaluation.

## Outputs

- `REPORT.md`: numerical/biological/statistical findings, explicit questions and classifications, publication recommendation and stopping point.
- `PROVENANCE.md`: actual data→checkpoint/prediction/peak→metric→artwork chain, exact source paths and verification boundaries.
- `METRIC_VERIFICATION.tsv`:21checks, including12actual score/bar/reference values, visible region/group counts, eligible Mb and four legend counts; explicit tolerances and upstream methods.
- `GROUP_LEVEL_RESULTS.tsv`: combined independently calculated AP and interval group rows. AP rows contain `AP,n,positive,prevalence,channels`; interval rows contain each existing fraction, original-identity counts/denominators and any/reciprocal/base-pair metrics. Empty columns are inapplicable, not zero. Interval counts can be channel-average nonintegers; ratios of mean counts do not replace mean metrics.
- `results/GROUP_AP_RESULTS.tsv`, `GROUP_INTERVAL_RESULTS.tsv`, `AP_SUMMARY.tsv`, `INTERVAL_SUMMARY.tsv`: separate task tables for straightforward reuse.
- `results/CHANNEL_AP.tsv`, `CHANNEL_INTERVALS.tsv`: all49outputs; six primary AP scores/controls and all six original interval fractions. No group is dropped.
- `results/REGIONS.tsv`, `<mark>_INDEPENDENT_SCORES.npz`: freshly reconstructed units, labels and model/position scores. Score matrices are output×gene with channels/groups and ordered genomic coordinates. Regions are sorted by genomic start/strand-derived unit order; gene IDs are in REGIONS.tsv. Coordinates in NPZ use `scaffold_number*10^9+BED_position`; decode before export.
- `results/POSITION_*`, `H3K4me3_ANNOTATION_GEOMETRY.tsv`, `H3K27me3_POSITION_*_TIES.tsv`: actual control mechanisms/ties and label distributions.
- `results/STRATA_*`, `SCAFFOLD_*`, `TECHNICAL_*`, `OVERLAP_COMPONENTS.tsv`, `SCORE_DEPENDENCE.tsv`, `EFFECTS.tsv`: bounded descriptive checks; inherited proxy construction is distinguished from newly computed summaries.
- `TRACK_INVENTORY.tsv`:49eligible outputs; `SOURCE_POLICY_INVENTORY.tsv`: full original176-output policy; `SOURCE_COMPONENT_INVENTORY.tsv`:111original component-library metadata rows with accessions.
- `RECIPIENT_LIBRARY_INVENTORY.tsv` and `RECIPIENT_METADATA_HASH.tsv`: five original recipient library/BioSample records, all within one study; distinct BioSamples are not evidence of independent recipient-study replication.
- `ALL_TRAINING_CHANNEL_COMPONENTS.tsv`: every176training output mapped to409unique donor libraries, all A.thaliana; includes unplotted heads sharing model weights.
- `INPUT_HASHES.tsv`, `PROVENANCE_HASHES.tsv`, `SOURCE_RECORD_HASHES.tsv`: exact source identities; no large raw inputs copied into the audit.
- `METHODS_RECONSTRUCTION.md`: equations and exact computational definitions.
- `MANUSCRIPT_TEXT.md`: conservative Results, Methods, Discussion and full candidate legend, plus verified citation scope. No current manuscript changed. Extended Data references need final panel numbers.
- `FIGURE_LEGEND.md`: standalone copy of the full candidate legend.
- `verification/`: numerical, header, checkpoint, TFRecord, geometry/font, actual-PDF text/raster, runtime and preservation evidence. The print raster is a rendering of the original PDF, not new figure artwork.
- `code/`, `logs/`, `COMMANDS.md`: independent implementation and execution records. `attempts/` preserves initial verifier failures; none is silently presented as successful evidence.
- `RELATED_FILES.txt`: repository search inventory, not a claim that every historical file was numerically revalidated.

## Reproduction

Run from the repository root in the documented Enformer SIF; exact commands are in COMMANDS.md. The input paths in `code/reconstruct.py` and `provenance.py` bind the retained local data. Main order:

```
check_fixtures.py
reconstruct.py
check_interval_thresholds.py
summarize.py
provenance.py
check_all_donor_channels.py
check_serialized_source.py
recipient_metadata.py
diagnostics.py
final_checks.py
```

All scientific Python runs inside the SIF. Native tools only read files, calculate hashes, inspect/render the existing PDF and edit documentation. No GPU, scheduler, model-forward inference, read mapping, peak calling, fitting, package installation or external resource changes occurred. Lightweight verification used existing scores, calls and565serialized donor records. Re-running these scripts writes only this new audit directory; to preserve it exactly, copy the code to a separate audit directory before recomputation. Source input hashes remain authoritative.

Runtime: Python3.10.12, NumPy1.26.4, SciPy1.15.2, pandas2.2.3, scikit-learn1.7.2, pyBigWig0.3.22; PyTorch2.7.0+cu126 and enformer-pytorch0.8.10 for checkpoint/provenance inspection. Current SIF SAMtools1.13 read BAM headers only; original peak-calling pipeline used SAMtools1.18 and MACS3.0.1. No claim is made that these are identical processing environments. The SIF's full release/OCI build reconciliation remains pending repository work.

## Independence and limitations of this verification

Primary metrics were computed from actual FASTA/GFF3/BigWigs/four replicate MACS calls, not old prediction arrays, gene-score tables or the immediate figure TSV. Original source metadata defines the frozen cohort, independently rejoined to component records. Old results enter only after computation to compare values. A previous reference-coordinate array is an equality target, not a consensus input. Existing technical proxies are inherited and explicitly labeled; their underlying40mer scan/read-start enumeration was not rerun.

The checkpoint/base weights and source serialized records are freshly hashed; all565donor sequence contexts and array shapes were independently verified. The actual model was not trained/run forward, donor target values were not rebuilt from reads, and recipient reads were not remapped/recalled. Live individual GEO pages were inaccessible, though the public SuperSeries and primary publication were verified. The exact bound training-launch CLI and full environment freeze are incomplete. These limit full end-to-end/retraining claims, not reproduction of any displayed number from its retained original numerical inputs.

## Preserved implementation attempts

The first independent verifier used a convex combination to interpolate a repeated rank at non-headline percentile cutoffs; a floating-point ulp could expel a tied score block. Comparison detected20non-5% channel/threshold count differences, while all displayed metrics already matched. Equivalent raw order statistics corrected this **new verifier**; deterministic fixtures now protect ties, and all294interval rows match exactly. `attempts/initial_threshold_interpolation/` retains the initial code/log/results.

Provenance scripting first stopped on a duplicate dictionary keyword, then on non-UTF8 bytes in the SAMtools version build footer; both logs are retained. The final version decodes the ASCII first version line and passes. The donor-record check initially assumed all full contexts fit inside chromosomes; it was corrected to reproduce N padding at reference edges, then all565records matched exactly. A final table join needed the explicit pandas suffix for old precision/recall columns; its initial failure log is also retained. These are audit implementation corrections, not discoveries of historical scientific errors. Final successful logs are listed in COMMANDS.md.

The scientifically defensible stopping point is accurate reporting of the existing result, not another optimization campaign. See ISSUES_AND_DECISIONS.md for required wording and optional future work.

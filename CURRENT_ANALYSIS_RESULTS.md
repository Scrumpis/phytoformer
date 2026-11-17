# Current reviewed analyses — 22 October 2026

**Start here for today's additional analyses.** This index identifies the current reviewed results, not automatic inclusion in the manuscript. The approved main figures and canonical seed42 model remain governed by `CANONICAL_SCIENTIFIC_MANIFEST.json`. Earlier runs, failed attempts and superseded plot versions remain preserved at their original paths.

The small tables and provenance in [analysis_records/20261022](analysis_records/20261022/) are committed documentation snapshots. They can be read without the HPC datasets. [RECORD_MANIFEST.json](analysis_records/20261022/RECORD_MANIFEST.json) maps every snapshot to its exact original path and SHA-256. Checkpoints, raw data, prediction arrays, execution logs and large outputs remain on HPC and are excluded from Git. This commit does not constitute an off-cluster backup of those large files.

| Analysis | Current report and portable tables | Authoritative full HPC outputs | Conclusion / limit |
| --- | --- | --- | --- |
| Three separate single-track H2A.Z adaptations | [Completion report](research/experiments/h2az_only/COMPLETION_REVIEW_20261023.md); [training](analysis_records/20261022/h2az/training_and_heldout.tsv), [transfer](analysis_records/20261022/h2az/cross_species_metrics.tsv), [matched enrichment](analysis_records/20261022/h2az/chromatin_context_enrichment.tsv) | `experiments/h2az_only/runs/three_single_track_summary_v1/`; individual sources in `replicate_runs.json` | All3 distinct dataset replicates associate with both only-mark contexts after TSS-distance/GC matching. No direct two-mark prediction, context-discrimination or pretraining-benefit claim; scratch/frozen controls absent. |
| Full176 seed repeats41/42/43 | [Protocol](research/experiments/full176_seed_repeats/README.md); [seed summary](analysis_records/20261022/full176/seed_metrics.tsv), [per-track metrics](analysis_records/20261022/full176/per_track_seed_metrics.tsv) | `experiments/full176_seed_repeats/runs/seed41_42_43_summary_v1/` | Include weaker seed43. Seed42 remains the paper reference. These are training-seed repeats, unlike the H2A.Z dataset replicates. |
| Fig1 human donor-class structure | [Final report and proposed wording](revalidation/fig1_donor_structure_20261022/REPORT_final_v2.md); [matrix](analysis_records/20261022/fig1/transfer_matrices.tsv), [balanced comparison](analysis_records/20261022/fig1/balanced_transfer.tsv), [correspondence](analysis_records/20261022/fig1/balanced_correspondence.tsv) | `revalidation/fig1_donor_structure_20261022/results_v2/`, `robustness_v1/`, final `figures_v4/` | Recipient/donor differences persist descriptively; cross-class associations, not a clean equivalence map. Only one genomic shuffle: no new empirical enrichment P/FDR. |
| Runtime supplement | [All logged attempts](analysis_records/20261022/runtime/all_logged_runs.tsv), [summary](analysis_records/20261022/runtime/fine_tuning_summary.tsv), [scope/caveats](analysis_records/20261022/runtime/Supplementary_runtime_table.md) | Full176 aggregate `runtime_inventory/` and `runtime_table_artwork/` above | Latest complete inventory includes all3 H2A.Z and all3 full176 seeds. H2A.Z16–24min; genome-wide one-output inference~1.76min onH200. Older subset rows are timing lower bounds, not controlled scaling. |

The paper's **0.749 is seed42's median** across176 held-out track correlations:0.748722106218338. Its **mean is0.7372829224914312**. These are different summaries of the same checkpoint, not different runs. Seeds41/42/43 have medians0.740672/0.748722/0.703306; means0.732359/0.737283/0.690028. Python/NumPy/PyTorch/CUDA RNG seeds were explicitly set; GPU operations were not guaranteed fully deterministic.

Current final figures (HPC paths relative to repository):

- H2A.Z: `experiments/h2az_only/runs/three_single_track_summary_v1/Supplement_H2AZ_three_single_track.{svg,pdf,png}`.
- Fig1 donor supplement: `revalidation/fig1_donor_structure_20261022/figures_v4/Figure_S{1_transfer_matrices,2_balanced_candidates,3_winners_specificity}.{svg,pdf,png}`.
- Runtime: `experiments/full176_seed_repeats/runs/seed41_42_43_summary_v1/runtime_table_artwork/Supplementary_runtime_table.{svg,pdf,png}`.

These figure locations are current reviewed supplementary candidates. Main Fig1 is unchanged; no manuscript sentences were automatically applied. Prior donor `figures_v1`–`v3` and earlier reports are superseded, not alternative current choices. Earlier runtime snapshots are historical; use the full176 finalizer's completed inventory. Older full176 seeds43/44 used different preprocessing/protocol and are not matched repeats. The failed initial H2A.Z FP16 attempt remains a failure; the three completed adaptations use BF16 from original mammalian weights. The proposed3×3 H2A.Z design remains deferred.

Verification:

```bash
/mnt/home/john7932/anaconda3/envs/enformer/bin/python analysis_records/20261022/verify_record.py
# On the original HPC filesystem, also check every source:
/mnt/home/john7932/anaconda3/envs/enformer/bin/python analysis_records/20261022/verify_record.py --check-originals
```

Code/configuration/tests for all four analyses are committed alongside these records. Use the dated manifest rather than filename similarity or successful-only summaries. `PUBLICATION_STATUS.md` remains the chronological execution log; this index supplies the current decision and access point.

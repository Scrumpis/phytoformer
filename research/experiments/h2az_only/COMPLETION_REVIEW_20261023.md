# Completed H2A.Z adaptations and full-model seed repeats

All seven recent Slurm jobs completed with exit0: H2A.Z19650537/19650750/19650751, report19650829, full17619654342/19654351, report19654648. `squeue -u john7932` was empty. The earlier FP16 H2A.Z failure remains preserved and included in the runtime inventory; it is not a successful replicate.

The two aggregate summaries report complete, and all27 recorded source-file hashes were independently recomputed and matched. Full-model evaluation verified identical target arrays and track order across seeds. Aggregate H2A.Z figure visually reviewed; outputs and original manuscript figures were not modified.

| Single-track dataset replicate | TAIR10 held-out Pearson r | A. lyrata H3K4me3 cross-feature r | A. lyrata H3K27me3 cross-feature r | H3K4me3-only matched enrichment | H3K27me3-only matched enrichment | Fine-tuning minutes |
| --- | --- | --- | --- | --- | --- | --- |
| 1: SRR11680167_avg2 | 0.779 | 0.155 | 0.140 | 1.69× (1.55–1.85) | 3.19× (2.90–3.48) | 23.83 |
| 2: SRR31537811_avg2 | 0.532 | 0.247 | 0.218 | 2.05× (1.90–2.18) | 2.85× (2.45–3.25) | 15.96 |
| 3: SRR22306265_avg2 | 0.827 | 0.364 | 0.322 | 2.30× (2.04–2.52) | 3.16× (2.71–3.61) | 23.00 |

These are three disjoint one-track datasets, all training seed42, rather than three random-seed repeats. Initialization is original mammalian Enformer; supervision is one A. thaliana H2A.Z track per model. No plant multi-assay weights initialize these models. BF16 adaptations selected checkpoints at epochs25/13/23 and stopped at33/21/31 using H2A.Z validation only.

Transfer correlations use76,958 common valid128bp bins from95 canonical test intervals. Primary categories are upper10% observed-signal bins, ties retained and zero excluded; they are not called peaks. Enrichments compare high predicted H2A.Z prevalence with neither-mark backgrounds matched by chromosome, TSS distance and GC. Parentheses give200 approximately1Mb chromosome-stratified block-bootstrap95% intervals. Shared support covers98.3% of H3K4me3-only and95.5% of H3K27me3-only bins. Unannotated scaffolds are retained for correlations but unsupported for promoter matching;3,176 valid bins lack TSS annotations. Mappability was unavailable. Five/twenty-percent category sensitivities retain enrichment in both only-mark contexts in every replicate, but those sensitivity estimates have no bootstrap intervals. Both-mark bins do not consistently show enrichment, so the conclusion must refer specifically to both **only-mark categories**, not every combination of marks.

This supports transferable H2A.Z predictions associated with both H3K4me3-only and H3K27me3-only contexts after promoter/GC matching (Hypothesis A). It does not establish independent prediction of the two observed marks, chromatin-context discrimination (Hypothesis B), or contribution of mammalian pretraining relative to scratch. No observed A. lyrata H2A.Z track was available, so direct target-species H2A.Z accuracy remains unmeasured. TSS/spatial plots are descriptive. Matched scratch/frozen-trunk controls have not run; no extra experiments were launched in this completion check.

| Full176 seed | Held-out mean Pearson across176 tracks | Selected / stopping epoch | Fine-tuning minutes | Nonfinite training skips |
| --- | --- | --- | --- | --- |
| 41 | 0.7324 | 40 / 48 | 32.90 | 0 |
| 42, existing canonical | 0.7373 | 66 / 74 | 51.27 | 2 |
| 43 | 0.6900 | 30 / 38 | 26.92 | 1 |

New seeds41/43 had no skipped validation batches and no OOM; existing canonical FP16 behavior was retained. Seed43 is weaker, and is retained rather than excluded or replaced. Validation NLL values from archived logs:8.7299/8.9991 for41/43 (rounded4dp). No test-based checkpoint selection or replacement of the canonical seed42 model. Full176 results are held-out A. thaliana evaluations; no new full176 A. lyrata predictions were requested or generated.

Single-output **genome-wide** A. lyrata prediction processes took1.7565/1.7743/1.7572min on one H200, separate from evaluation/analysis. These are the canonical genome-wide FASTA prediction commands, not just95 test windows and not an estimate for the5,313-human-output model. Three H2A.Z training processes totaled62.80min; complete GPU job durations were30:26,22:45,29:41. New full-model jobs were33:32 and27:35 including evaluation. Older subset timing rows are lower bounds with different numerical/diagnostic settings, not a controlled runtime scaling experiment.

Preserved deliverables:

- `runs/three_single_track_summary_v1/Supplement_H2AZ_three_single_track.{svg,pdf,png}` and complete metric/enrichment/training CSV/TSV plus source hashes.
- Individual run `analysis/` directories contain category distributions, descriptive TSS profiles, locus, primary/sensitivity thresholds, matching coverage and block uncertainty; `learning_curves.{svg,pdf,png}` and checkpoints/logs are retained.
- `../full176_seed_repeats/runs/seed41_42_43_summary_v1/{seed_metrics,per_track_seed_metrics,all_seed_status}.tsv` and identity/provenance summary.
- Latest completed runtime inventory/artwork: `../full176_seed_repeats/runs/seed41_42_43_summary_v1/{runtime_inventory,runtime_table_artwork}/`, including unsuccessful/historical attempts. H2A.Z aggregate directory has its earlier automatic runtime snapshot.

Suggested Results wording: “Fine-tuning mammalian-pretrained Enformer separately on three single A. thaliana H2A.Z datasets generated zero-shot A. lyrata H2A.Z predictions associated with both H3K4me3 and H3K27me3 measurements. Enrichment in regions associated exclusively with either mark persisted against promoter-distance- and GC-matched backgrounds.” This is a supplementary association result; pretraining attribution awaits matched controls.

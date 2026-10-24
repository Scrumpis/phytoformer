# Figure 3 provenance and numerical audit — 2026-10-05

Audit only. No production code, configuration, model, input dataset, canonical result, or figure was modified or regenerated. New audit evidence and the required PUBLICATION_STATUS.md entry are the only task writes. No inference, Slurm job, installation, commit, push, or freeze occurred.

Branch: publication-audit-hpc. Commit: a69088b7f81d1bbd3f5e78b30092ac2d95b20f46. Pre-existing dirty files were preserved.

## Finding and authority conflict

All three panels of the heatmap version inherit a different analysis from the user-specified reference violin figure. The numerical fingerprints supplied for a/b/c identify the August 31 sum/scale1/softclip192 lineage, independently of directory names or dates. The heatmap builder explicitly chooses the September 4 checkpoint lineage. PUBLICATION_STATUS.md (September 4 final-checkpoint entry) and the pre-touch snapshot explicitly designated that later analysis as canonical. This audit follows the user's requested older violin as the reference but does not silently reverse the scientific authority decision or promote either dataset.

The mistake in the heatmap comparison was treating “canonical” as a sufficient identity check. Its validators preserve September 4 sources and lower artwork, not the August 31 scientific content the user expected. The difference originated before heatmap drawing; it was inherited through a hard-coded source root, not produced by heatmap correlation recalculation.

Scientific conclusions examined: genome-wide cross-species chromatin signal correlation, agreement at the displayed locus, and recovery of extreme observed-signal bins by high predictions. Changing checkpoint affects a/b; changing checkpoint, prediction channels and evaluation population affects c. These alter quantitative conclusions and require a scientific source decision before freezing.

## Exact source aliases (absolute paths)


- `REFERENCE_FIGURE` = `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/revalidation/figure3_publication/canonical_figure3_sum1_softclip192_20260831`

- `REFERENCE_RESULTS` = `/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_canonical_targets_20260831`

- `REFERENCE_PREDICTIONS` = `/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_canonical_20260826/prediction_stage/predictions`

- `HEATMAP_ANALYSIS` = `/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2`

- `OBSERVED` = `/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_target_preprocessing_20260831/canonical_observed_bigwigs_exact_extremeclip`

- `HEATMAP` = `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20261005_fig3a_finishing_v15`


`file_inventory.tsv` enumerates individual files with absolute paths, current UTC mtimes, sizes and SHA-256. `pre_touch_comparison.tsv` adds original pre-touch dates/hashes. These tables are the per-file provenance record; current mtimes are not run dates. `matrix_entry_comparison.tsv` and `browser_comparison.tsv` enumerate IDs, values and precise source paths.

## Provenance table

| Figure version | Panel | Plotting script | Source file(s) | Calculation | Output values |
|---|---|---|---|---|---|
| Reference violin | a | plots/fig3a_alyrata_transfer_violin.R via plots/assemble_fig3_vector.R; wrapper revalidation/figure3_target_preprocessing/run_corrected_figure3.sh | REFERENCE_RESULTS/evaluation/per_target/idx1__SRR1162929_avg2/rankings.tsv and idx0__SRR1162931_avg2/rankings.tsv; preprocess/athaliana_tair10_targets.txt | pearson_raw; join pred_idx to metadata index; assay grouping; drop NA; min group n=3 | matrix_entry_comparison.tsv reference; matrix_group_statistics.tsv reference |
| Heatmap | a | publication_figures_20261004_fig3a_metadata_heatmap_v1/code/build.py; subsequent candidate code/build.py chain ending v15 | HEATMAP_ANALYSIS/evaluation_whole_genome/per_target/same two target subdirectories/rankings.tsv; copied HEATMAP/inputs/*_rankings.tsv, metadata.tsv, inherited rows.tsv | exact pearson_raw strings; ID/index join; fixed assay blocks and within-block sort; display color transform only | matrix_entry_comparison.tsv heatmap; HEATMAP/rows.tsv |
| Reference violin | b | plots/fig3b_genomic_tracks.R via assembly/corrected wrapper | six REFERENCE_PREDICTIONS/*.pred.bin128.bw; two OBSERVED/*.sum1.softclip192.bin128.bw; observed manifest; metrics CSV; FASTA .fai | 2001 overlap-weighted 25-bp display bins; local Pearson before y clipping | browser_comparison.tsv reference_r |
| Heatmap | b | September 4 assembly from revalidation/run_fig3_final_canonical_checkpoint.sh, then SVG embedding by heatmap builder | six HEATMAP_ANALYSIS/prediction_stage/predictions/*.bw; same observed inputs; HEATMAP_ANALYSIS/figure/Fig3.svg copied as inputs/current_Fig3.svg | same browser calculation; heatmap builder loads frozen SVG rather than BWs | browser_comparison.tsv current_r; lower SVG identical |
| Reference violin | c | plots/fig3c_threshold_recovery.R via corrected wrapper | all 24 explicitly inventoried REFERENCE_RESULTS/retrieval/H3K*_genome_top*_retrieval.summary.tsv | fold_enrichment_over_random; threshold from peak_top_percent; plot sorted curve | enrichment_candidates.tsv, reference directory rows |
| Heatmap | c | September 4 assembly, then SVG embedding | all 24 HEATMAP_ANALYSIS/retrieval_test/H3K*_test_top*_retrieval.summary.tsv; channel_selection_validation.tsv; test_windows.bed | new checkpoint; validation-selected same-mark channels; held-out test retrieval | enrichment_candidates.tsv, retrieval_test rows |

## Panel A — independent numerical comparison

Both complete matrices have 176 output tracks × 2 observed targets (352 entries). Rows are output indices 0–175 with unique prediction identifiers, joined by index AND identifier, not row position. Columns: target index 1/SRR1162929_avg2/H3K4me3 and index 0/SRR1162931_avg2/H3K27me3. `matrix_entry_comparison.tsv` supplies every identifier and value. Both rankings report 14 scaffolds and 1,546,078 genome-wide 128-bp bins. Both use the same derived observed tracks and reference genome; neither panel-a matrix is restricted to the later panel-c test windows.

The reference matrix and heatmap matrix are not identical, and are not merely different orderings or rounding representations. All 352 entries differ. Maximum absolute difference = 0.3088363466976425. Per column:


| target | max_abs_difference | unequal | bitwise_identical | heatmap_vs_new_bitwise_identical | reference_above_0_5 | current_above_0_5 |
|---|---|---|---|---|---|---|
| H3K4me3 | 0.25488123354365677 | 176 | False | True | 21 | 23 |
| H3K27me3 | 0.3088363466976425 | 176 | False | True | 0 | 0 |


“Bitwise” here means identical parsed float64 array bytes after alignment by output index; TSV serialization is compared separately by SHA-256. The heatmap values are bitwise identical to September 4 parsed values, with maximum difference zero. This proves faithful copying of the wrong reference lineage, not equivalence to August 31.

Assay counts: ATAC64, CAGE3, H3K36me3 11, H3K9ac5, H3K27ac5, H3K4me3 27, H2A.Z11, H3K27me3 41, H3K4me1 8, total H3 1. The violin's min-n=3 rule omits H3 from visible distributions; the heatmap retains all176. No Pearson recomputation, pooling across tracks, metadata-dependent rescaling or tissue-specific evaluation occurs in the heatmap. Original metadata clip/scale fields are unused in rendering.

Recovered biological summaries computed from the matrices, without hard-coding target values:


| target | assay | version | n | median | max |
|---|---|---|---|---|---|
| H3K4me3 | H3K4me3 | reference | 27 | 0.5185897464280143 | 0.5718508047858286 |
| H3K4me3 | H3K4me3 | current | 27 | 0.5387196864352652 | 0.629785234172928 |
| H3K4me3 | H3K27ac | reference | 5 | 0.5373165222359939 | 0.5469913612763949 |
| H3K4me3 | H3K27ac | current | 5 | 0.6124872991968398 | 0.6226215959610959 |
| H3K4me3 | H3K9ac | reference | 5 | 0.4597887160075426 | 0.5384126837761073 |
| H3K4me3 | H3K9ac | current | 5 | 0.4894557484096914 | 0.5911700958128147 |
| H3K4me3 | H3K36me3 | reference | 11 | 0.3518095323447102 | 0.4288926405507503 |
| H3K4me3 | H3K36me3 | current | 11 | 0.4135495901160022 | 0.5009202383209284 |
| H3K27me3 | H3K27me3 | reference | 41 | 0.3450090861759748 | 0.43232194264021107 |
| H3K27me3 | H3K27me3 | current | 41 | 0.39596747874036753 | 0.46642560967372715 |
| H3K27me3 | H2AZ | reference | 11 | 0.13394600554179834 | 0.25595462303633076 |
| H3K27me3 | H2AZ | current | 11 | 0.2455030016170968 | 0.31535393899368575 |


Reference H3K4me3: 21/176 outputs exceed0.5 (current:23). Against reference H3K27me3, active-mark medians are negative: H3K36me3−0.121710, H3K9ac−0.100570, H3K27ac−0.104938, H3K4me3−0.113721. Matched H3K27me3 median0.345009 and maximum0.432322 reproduce the supplied targets.

**Unresolved supplied target:** H2A.Z against H3K27me3 is median0.133946, maximum0.255955 in the identified reference matrix. No H2A.Z value in that matrix lies in0.31–0.33. The September4 selected H2A.Z track has genome-wide r0.315354 (group median0.245503). Thus the supplied H2A.Z approximation mixes another statistic/lineage with the otherwise coherent August31 fingerprint; it must not be asserted or hard-coded into a freeze.

Heatmap v15 sorting: fixed assay order; H3K4me3 by that target descending; H3K27me3 by its target descending; others by maximum of the two descending; tie by channel index. Metadata context assignments affect annotation only. Final color limits are symmetric ±max(abs(global values))=±0.629785234172928; this is a color mapping, not a numerical correlation transformation. Violin jitter/statistical display values and schematic decorative parameters do not replace source Pearson values.

## Panel B — exact locus, arrays and correlations

Both versions use MN47 `scaffold_4:21900000–21950000` as a **1-based inclusive R/rtracklayer interval**. BigWig counterpart:0-based half-open [21899999,21950000). Display starts21900000,21900025,…,21950000, including a final1-bp bin:2001 bins. Underlying source BWs are128-bp prediction/observed bins. Means are weighted by the overlap of imported intervals with each25-bp display interval, using covered lengths; bins without hits default0. Paired finite values are retained; all2001 are valid here. Pearson is over displayed bins, not windows, tracks or genome-wide summaries.

The following correlations were independently recomputed directly from both sets of BigWigs using overlap arithmetic, without calling the production binning/correlation functions:


| assay | identifier | reference_r | current_r | prediction_max_abs_difference | prediction_unequal | observed_unequal |
|---|---|---|---|---|---|---|
| H3K36me3 | SRR17488650_avg2 | 0.6965530094411185 | 0.7507392164697192 | 286.8768582344055 | 2001 | 0 |
| H3K9ac | SRR15853578_avg2 | 0.7569129312158602 | 0.8270669967740631 | 262.3486998081207 | 2001 | 0 |
| H3K27ac | SRR15853579_avg2 | 0.8007825169048381 | 0.8760448084911606 | 248.52175569534302 | 2001 | 0 |
| H3K4me3 | SRR27927418_avg2 | 0.8185022667676116 | 0.8778806851628133 | 784.1870951652527 | 2001 | 0 |
| H2A.Z -> H3K4me3 | SRR11680167_avg2 | 0.4060392488630529 | 0.38049064626697354 | 115.90581834316254 | 2001 | 0 |
| H2A.Z -> H3K27me3 | SRR11680167_avg2 | 0.5978559698447715 | 0.6375528491477553 | 115.90581834316254 | 2001 | 0 |
| H3K27me3 | SRR25249657_avg2 | 0.8122654216224173 | 0.7771146704602104 | 212.03628599643707 | 2001 | 0 |


Saved R values agree with independent recomputation within5.56e−16. All2001 prediction bins differ for each of the six distinct prediction channels. All observed arrays match exactly (max difference0, unequal0), and both versions use the identical observed file paths. The browser changes are caused by replacement prediction BWs from a different checkpoint, not merely substituted annotation numbers or different observed preprocessing.

Exact six filenames: SRR17488650_avg2, SRR15853578_avg2, SRR15853579_avg2, SRR27927418_avg2, SRR11680167_avg2, SRR25249657_avg2, each suffixed `.pred.bin128.bw`. The same H2A.Z prediction is compared with both observed marks. Output indices/IDs can be joined through matrix_entry_comparison.tsv. The two observed filenames are SRR1162929_avg2.sum1.softclip192.bin128.bw and SRR1162931_avg2.sum1.softclip192.bin128.bw.

Rendering clips each display track at its own0.995 signal quantile (`get_track_ymax`), then plots the clipped step profile with the same track ordering. Correlation is calculated before this graphical clipping. No per-track zscore/rank/minmax transform is used for browser correlation. Prediction amplitudes changed substantially, so per-track graphical y clipping also differs. FASTA/FAI is used to check scaffold validity, not to infer predictions during plotting.

Checkpoint lineage: reference predictions were generated from `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/full_176_subset_protocol_bf16_lr1e-4_20260727/full_176_finetuned.pth`, recorded SHA256243084606d092a8b53426bc5a8a9457f85b420392f2f2dc33f7509a3e4468c1a. September4 predictions use `/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100/seed42/model.pth`, recorded SHA25652a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4. Both use A.thaliana output channels and the same pinned base-model revision. These hashes are read from archived inference records; model weights were not loaded/rehashed in this audit. All12 browser prediction file hashes directly match the respective archived prediction inventories.

Observed preprocessing: Basenji float16 base reads → float32 128-bp sum → scale1 → softclip192 →0.9999999 extreme cap →float16 serialized values (ceilings209.375 for H3K4me3,202.75 for H3K27me3), converted into exact-coordinate observed BWs. The same frozen observed manifest is used in both lineages. No observed preprocessing rerun was performed.

`browser_display_arrays.tsv` records all14007 comparison-bin rows, including the repeated H2A.Z pair; `browser_comparison.tsv` specifies every source path. The source arrays remain untouched.

## Panel C — candidates, implementations, definitions and values

The search covered the full repository and the accessible external A.lyrata tree. It found98 overlap-enrichment summary rows in five directories (24+2+24+24+24), plus an unrelated peak-vs-random-background mean-signal summary. The summary inventory includes original exploratory zero_shot results, old_fig3c_Data, August26 results, August31 corrected results and September4 held-out results. `other_enrichment_tables.tsv` records the legacy parsed plotting cache and numerical comparison table; repository figure copies contain fig3c_all_values.tsv with previous/new rows. These are derivatives, not distinct source analyses.

Every individual candidate's path, dates, size/hash and actual stored columns are retained in file_inventory.tsv and enrichment_candidates.tsv. All thresholds actually present (including0.25,2.5,5,7.5,10,15,20,30) remain in that table. Thresholds4,8,16,32 do **not** exist in these recovered grids. They are reported absent below, not interpolated or fabricated.

Canonical-reference and inherited-current calculation: rank each prediction and observation separately with pandas rank(pct=True), average ranks for ties; at each q use each vector's independent quantile(1−q), call bins >= cutoff. Thus both **high predictions and high observed signal** define the sets. The curve is cumulative top-q membership, not disjoint percentile bands and not a fixed observed cutoff evaluated over changing prediction cutoffs. Enrichment = observed overlap / (n_predicted×n_observed/N), equivalently precision/(n_observed/N). The denominator is analytical independent uniform-bin overlap within the evaluated population; no sampled random array is used. Ties can make selected counts exceed nominalqN.

Bins are128bp; whole-genome intervals start at0 on each common scaffold and omit partial terminal bins (1,546,064 rather than panel-a's1,546,078). Test intervals are BED windows, each896 bins,95 windows=85,120 bins. `load_bins` keeps finite prediction/observation pairs; fully NaN BW bins return0, partially missing bins use nanmean, extraction errors/nonfinite pairs are omitted. No clipping beyond existing observed preprocessing and rank scaling occurs here.

Reference channels are fixed IDs SRR29564189_avg2/index164 (H3K4me3) and SRR18908798_avg2/index33 (H3K27me3). They were inherited from historical choices; the audit does not establish those choices as validation-only. Current channels are SRR31283454_avg2/index42 and SRR25249657_avg2/index81, maximum same-mark validation Pearson over27/41 candidates on92 validation windows, then retrieval on95 test windows. Same targets as panel a/b. Changes therefore combine checkpoint, channel selection and population; their separate contributions are not identifiable without controlled recalculation, which was not run.

Recovered values at requested percentages:


### `/mnt/gs21/scratch/john7932/enformer/alyrata/zero_shot/eval_zero_shot/per_target`


| mark | N | prediction | 0.1 | 0.5 | 1 | 2 | 4 | 8 | 16 | 32 |
|---|---|---|---|---|---|---|---|---|---|---|
| H3K4me3 | 1546064 | SRR29564189_avg2.pred.bin128.bw | 164.73543263459229 | 35.71206726020295 | 24.40465481451085 | 17.65690892721257 | ABSENT | ABSENT | ABSENT | ABSENT |
| H3K27me3 | 1546064 | SRR18908798_avg2.pred.bin128.bw | 0.0 | 7.214260662969222 | 10.474102674605867 | 9.355079784696844 | ABSENT | ABSENT | ABSENT | ABSENT |


### `/mnt/gs21/scratch/john7932/enformer/alyrata/zero_shot/eval_zero_shot/per_target/old_fig3c_Data`


| mark | N | prediction | 0.1 | 0.5 | 1 | 2 | 4 | 8 | 16 | 32 |
|---|---|---|---|---|---|---|---|---|---|---|
| H3K4me3 | 1546064 | SRR29564189_avg2.pred.bin128.bw | ABSENT | ABSENT | ABSENT | ABSENT | ABSENT | ABSENT | ABSENT | ABSENT |
| H3K27me3 | 1546064 | SRR18908798_avg2.pred.bin128.bw | ABSENT | ABSENT | ABSENT | ABSENT | ABSENT | ABSENT | ABSENT | ABSENT |


### `/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_canonical_20260826/retrieval`


| mark | N | prediction | 0.1 | 0.5 | 1 | 2 | 4 | 8 | 16 | 32 |
|---|---|---|---|---|---|---|---|---|---|---|
| H3K4me3 | 1546064 | SRR29564189_avg2.pred.bin128.bw | 84.0852533691704 | 29.99611247544248 | 22.404800186992734 | 16.29441328455308 | ABSENT | ABSENT | ABSENT | ABSENT |
| H3K27me3 | 1546064 | SRR18908798_avg2.pred.bin128.bw | 0.0 | 8.22582689951145 | 11.803892082570023 | 10.056505252703412 | ABSENT | ABSENT | ABSENT | ABSENT |


### `/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2/retrieval_test`


| mark | N | prediction | 0.1 | 0.5 | 1 | 2 | 4 | 8 | 16 | 32 |
|---|---|---|---|---|---|---|---|---|---|---|
| H3K4me3 | 85120 | SRR31283454_avg2.pred.bin128.bw | 0.0 | 6.09755559963852 | 12.868467636419611 | 13.46356471181759 | ABSENT | ABSENT | ABSENT | ABSENT |
| H3K27me3 | 85120 | SRR25249657_avg2.pred.bin128.bw | 0.0 | 6.970193252538487 | 13.359537067365434 | 10.904721515408538 | ABSENT | ABSENT | ABSENT | ABSENT |


### `/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_canonical_targets_20260831/retrieval`


| mark | N | prediction | 0.1 | 0.5 | 1 | 2 | 4 | 8 | 16 | 32 |
|---|---|---|---|---|---|---|---|---|---|---|
| H3K4me3 | 1546064 | SRR29564189_avg2.pred.bin128.bw | 84.0852533691704 | 29.99611247544248 | 22.41261290803038 | 16.29441328455308 | ABSENT | ABSENT | ABSENT | ABSENT |
| H3K27me3 | 1546064 | SRR18908798_avg2.pred.bin128.bw | 0.0 | 8.22582689951145 | 11.803892082570023 | 10.056180041525561 | ABSENT | ABSENT | ABSENT | ABSENT |


The corrected August31 H3K4me3 1% value is22.4126129080; immediately preceding August26 is22.4048001870. Both round to22.4, so that target alone cannot distinguish the two. Panel-a/b fingerprints and observed provenance identify August31 as the reference. H3K27me3 peak is11.803892 at1% across its recovered12-threshold grid. H3K4me3 reference values0.1/0.5/2% are84.085253/29.996112/16.294413. September4 values are0/6.097556/12.868468/13.463565 at0.1/0.5/1/2%.

Independent verification: all98 stored overlap fold values reproduce from N/n_true/n_pred/overlap counts to floating-point rounding; additionally all48 plotted reference/current summaries agree with counts of archived true/predicted/overlap BED sets, and each overlap set equals the independently computed intersection. BED verification is independent of the summary arithmetic. This does not independently validate that source BigWigs were correctly ranked over the whole genome; no full retrieval rerun occurred.

Implementation families (all18 local/copy calculators, wrappers, audits and R readers are individually listed in enrichment_implementations.tsv):

- annotation/regulatory_retrieval_metrics.py and copied external regulatory_retrieval_metrics.py: top-q overlap metrics and analytical background; copies have different hashes and are not assumed interchangeable.
- revalidation/run_retrieval_threshold_grid.py: loads/rank-scales once then calls production metrics for each threshold; wrapper accepts BED/region label. It can reuse complete existing threshold outputs based on presence/schema/quantile, without checking BW content hashes. Collision-safe outer wrappers normally require absent output directories. This is a real latent cache-provenance risk, not evidence of this divergence.
- annotation/ranked_bin_analysis.py, external ranked_bin_analysis.py and ranked_bin_analysis_v2.py: related top-pred/top-true overlap calculation; newer variant's keep-mode selects bins for conditional Pearson/Spearman metrics, not the analytical overlap enrichment denominator. No recovered plotted summary points require those alternative metric calculations.
- external annotation/annotation_v2/bw_eval_peaks.py: separate mean-prediction-in-supplied-peaks / mean-prediction-in-random-regions enrichment. Background regions match peak lengths, sampled on same chromosome when possible, RNG seed default1; this is not the Fig3c overlap metric. peak_eval.summary.tsv reports7846 peaks/7846 background, mean enrichment7.234977, SRR27927418 prediction against SRR1162929 observation. Its filename true_atac.q99.peaks.bed does not establish assay identity; no recoverable0.1–32% grid, full BW locations/threshold-generating provenance unverified.
- plots/fig3c_threshold_recovery.R and external foldenrich/foldenrich_v2/foldenrich_v3/threshold readers plus assemble copies: plot existing summary fields, not enrichment engines. Audits compare previous/new summaries without generating a new enrichment definition.

Panel-c decorative schematic is generated from seeded Gaussian/background signals (seed3), with hard-coded1/5/10% bands. It is illustrative, not genomic numerical input; scientific curves load summaries. Neither plotted enrichment values nor browser r annotations are literal substitutes for old numbers.

## Selection logic, dates, caches and duplicate directories

The active heatmap's first builder has an explicit CAN path to September4; v15 has explicit CAN and PARENT=v14 paths and reads copied inputs/current_Fig3.svg. It does not run prediction, browser-array generation or retrieval. Its recursive rglob is used for preservation hashes/copies, not selecting a latest numerical result. Subsequent variant directories inherit the same matrix and lower-artwork lineage. Lower SVG child elements are structurally identical to archived current_Fig3.svg, and that archive SHA256 equals September4 figure/Fig3.svg.

No mtime-based selection, glob('*latest*'), or sorted(...)[-1] was found on the traced Figure3 paths. The assembly does have first-existing-path fallbacks: supplied path, input-dir/path, working-directory/path; scripts first from script-dir then cwd with alternate names for b/c. Browser uses legacy raw observed BW paths if no observed manifest is supplied. These can select unintended sources if launched with different arguments/cwd, but both recovered wrapper commands explicitly bind the relevant sources.

Panel c uses nonrecursive list.files regex matching ALL genome OR test summary files in one directory, filters NA/nonpositive thresholds, and sorts by mark/threshold. It does not choose a newest file. It does not reject duplicate threshold rows or mixed genome/test populations if both are present. The recovered two plotting directories each contain only their respective population; no mixed-directory cause was found.

Evaluator cache: .npz vector key includes absolute BW path, size, mtime_ns, region signature, bin width and mean/sum statistic (MD5 identity). Touching a BW changes the cache key and can force recomputation, but cannot select a different numerical result directory. Cache contents lack content-hash authentication; outer run wrappers refuse colliding evaluation/cache roots. No cache was loaded by the heatmap; it directly reads TSV/SVG copies. Full cache contents were not numerically revalidated.

Chronology test:397 inventory files matched pre-touch metadata and SHA256 exactly in content/size; zero hash mismatches. Current times mostly reflect September28 touching. The reference ranking files' original timestamps are September1 (~01:44 UTC); September4 rankings are September4 (~21:59 UTC). The **reference currently has a slightly later mtime than the September4 rankings**, further contradicting newest-mtime selection as the observed cause. The pre-touch project's snapshot already called September4 canonical before touching. The change of scientific authority/source therefore predates the date update.

Duplicate/preserved roots: August26 canonical prediction/evaluation run; August31 corrected result run; older submission figure and numerous pre_* layout backups; September4 context_dependent copy; failed September4 unsuffixed preflight (no predictions); completed September4_v2; exploratory zero_shot/per_target and old_fig3c_Data; heatmap v1–v15 copied inputs/artwork. Matching filenames/“canonical” names are insufficient authority. File inventory explicitly retains candidates rather than selecting one by date.

## Panel decisions — reproduction recommendations only

PANEL A:
- Canonical-reference source: REFERENCE_RESULTS/evaluation/per_target/idx1__SRR1162929_avg2/rankings.tsv and idx0__SRR1162931_avg2/rankings.tsv.
- Current heatmap source: September4 evaluation_whole_genome corresponding rankings, faithfully copied into heatmap inputs/rows.tsv.
- Identical? NO:352/352 unequal; max difference0.3088363467.
- Discrepancy: checkpoint/prediction lineage changed; same observed identities, track set and reported bin scope. H2A.Z supplied expected0.31–0.33 does not belong to identified reference matrix.
- Recommended files to reproduce requested reference: the two August31 rankings plus exact metadata. Final canonical promotion unresolved.

PANEL B:
- Canonical-reference source: six August26 prediction BWs plus the two August31 exact-extremeclip observed BWs, at the exact displayed locus.
- Current source: six September4 prediction BWs plus identical observations/locus.
- Identical? NO:all2001 bins differ per prediction; observed bins identical.
- Discrepancy: different checkpoint changes prediction profiles and local Pearson; no locus/binning/observation switch.
- Recommended files to reproduce requested reference: exact paths in browser_comparison.tsv reference_prediction/reference_observed, with displayed geometry and reference correlation table. Final canonical promotion unresolved.

PANEL C:
- Canonical-reference source:24 August31 whole-genome retrieval summaries, fixed channels164/33; source BWs/definition recorded in summaries.
- Current source:24 September4 retrieval_test summaries, validation-selected channels42/81,95 test windows.
- Identical? NO:checkpoint, channels and population differ. Reference H3K4me3 0.1%=84.085253; current=0.
- Discrepancy: different scientific analysis, not an alternate label or plotting transformation.
- Recommended files to reproduce requested reference: exact24 REFERENCE_RESULTS/retrieval summary paths in inventory, track contract and source BW identities; do not mix August26/31 tables. Final canonical promotion unresolved.

## Findings ranked by materiality and next validation

1. Scientific/quantitative: wrong reference lineage inherited in all three heatmap panels. Source numerical identity assertion must compare the user-approved original violin inputs, not whichever input path status calls canonical.
2. Scientific: c comparisons conflate checkpoint, validation-selected channel and test-only population. Decide which analysis belongs in manuscript Methods before promotion; a controlled decomposition would need fixed-checkpoint/channel/population recalculations in a new output directory, separately authorized.
3. Scientific/quantitative: supplied H2A.Z target conflicts with recovered reference. Resolve its intended track/statistic/analysis; an assertion0.31–0.33 would reject the otherwise confirmed August31 reference.
4. Provenance: old source checkpoint explicitly superseded in repository records; recovering the old figure is not evidence its checkpoint/training is scientifically preferable. Review those records before freeze.
5. Provenance: date touching destroyed usable live chronology but preserved snapshot restores it. Add input content hashes; never rely on current dates or directory suffixes.
6. Latent correctness: panel-c loader accepts mixed-population/duplicate threshold summaries; assembly/cwd/raw-BW fallbacks and grid's partial cache provenance can silently select inconsistent inputs. Small meaningful tests: mixed genome/test directory must error; duplicate(mark,q) must error; missing declared source must error; wrong input hash must error. These are recommendations only, not implemented.

Smallest next action: user review of the recovered August31 reference and the documented September4 authority change, plus identification of the intended H2A.Z summary. Once resolved, enumerate/freeze the chosen files and add source/metric assertions. No freeze, production fix or figure regeneration has been performed. No HPC job is required to review this report.

## Executed commands and validation boundaries

Executed successful analysis commands:

```bash
/mnt/home/john7932/anaconda3/envs/enformer/bin/python -B audit/figure3_provenance_20261005/audit.py
/mnt/home/john7932/anaconda3/envs/enformer/bin/python -B audit/figure3_provenance_20261005/supplement.py
/mnt/home/john7932/anaconda3/envs/enformer/bin/python -B audit/figure3_provenance_20261005/chronology.py
/mnt/home/john7932/anaconda3/envs/enformer/bin/python -B audit/figure3_provenance_20261005/report.py
```

Read-only inspection also used pwd/git status/branch/rev-parse, rg/rg --files, cat/head/sed/ls, and inline Python CSV/JSON summaries. One cat of a nonexistent candidate render.sh and nonexistent guessed canonical JSON failed; builders/recorded wrappers were then identified directly. No production render script or builder was executed. Historical analysis code checksum comparison is in historical_code_comparison.tsv; current dirty code is not assumed identical to archived code. The saved source/result identity and independent numerical checks anchor the findings even where source revisions differ. No pytest claim is made; these are direct audit computations.

Final audit verification also executed successfully:

```bash
/mnt/home/john7932/anaconda3/envs/enformer/bin/python -B audit/figure3_provenance_20261005/verify.py
```

PASS:352 matrix entries,7 browser comparisons,98 enrichment arithmetic rows,48 BED checks,412 source file identities stable.

Validated: complete matrix membership/ID alignment and numerical difference; reference group summaries; seven browser correlations and arrays directly from BWs;12 prediction hashes against archived manifests;48 BED-set checks;98 fold arithmetic checks; lower SVG identity;397 pre-touch content checks.

Not revalidated: loading/training of either checkpoint, all176 whole-genome Pearson values directly from source BWs, full rank/quantile generation from1.55million-bin BWs, cache NPZ contents, genome assembly file content or original preprocessing targets/TFRecords, original historical channel-selection reasoning. Archived metadata/code/commands support those chains; this audit does not upgrade those claims into independent validation. Original dates outside the snapshot and missing4/8/16/32% results remain unverified/absent. No inaccessible dependency blocked the performed CPU audit; model/GPU work was intentionally out of scope.


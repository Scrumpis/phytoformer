# Original data to Fig3c_A

All paths below identify retained inputs, not proposed replacements. SHA256/byte counts are machine-readable in `INPUT_HASHES.tsv` (fresh metric inputs), `PROVENANCE_HASHES.tsv` (fresh execution/figure/source metadata identities), `SOURCE_RECORD_HASHES.tsv` (fresh donor serialized records) and `RECIPIENT_METADATA_HASH.tsv` (full original recipient metadata). `verification/HISTORICAL_INPUT_HASH_CHECK.tsv` independently compares62 current files with the earlier input record; `verification/MERGE_HASH_CHECK.tsv` binds all49 current prediction tracks to the corrected merge report. File identity is not analytical correctness; independent calculations are documented separately.

## 1. Model and donor data

Root: `/mnt/gs21/scratch/john7932/enformer/athaliana/`.

| Stage | Actual input/producer | Verified evidence and boundary |
|---|---|---|
| Mammalian backbone | `/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c/{config.json,pytorch_model.bin}` |Fresh base SHA matches `99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c`; config retained. No mammalian pretraining rerun.|
| Donor sequence |`data/GCF_000001735.4_TAIR10.1_genomic_clean.fa`|Fresh SHA `6d1af248f5361fadac8d177fc33bb907314596defccad4e317b75704f312ea60`. All565 serialized input sequences match its BED-derived full contexts, including boundary N padding.|
| Donor targets/splits |`preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap/{targets.txt,sequences.bed,statistics.json,tfrecords/*.tfr}`|473/46/46 full-context-separated units; target order176; target-manifest SHA `90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d`. All four gzip TFRecord hashes match original record; 565 arrays finite896×176 float16. Donor signal values were not rebuilt from individual donor experiments.|
| Executed trainer snapshot |`finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100/historical_code/{finetune_enformer.py,training_utils.py}`|Fresh producing snapshot identities; recorded trainer commit `d79f90330b7f2d068ed7c90c2244b85543630f2a`, trainer SHA `b5e726248b593571cd983ecf11d2c041966a509ae5a4bc515e1c6d8318babfde`. Single adapter Softplus, source data arguments, RC/target reversal inspected.|
| Training execution |Same run root, `seed42.provenance.20260828T082502-0400.txt`, `seed42.training.20260828T082502-0400.log`|Source-only file paths/hashes; H200; output shape2×896×176; selected epoch66, best valid loss8.3791, stopped74. Producing job16487749. No A.lyrata path/training step in retained run. A full shell-quoted launch command/environment freeze is absent from this bound text record; some CLI hyperparameters (notably warmup625) are recorded in the canonical protocol JSON rather than independently recoverable from this log alone. This is a retraining provenance limitation, not an unknown checkpoint identity.|
| Final weights |Same run root, `seed42/model.pth`|Fresh SHA `52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`,1,007,316,143bytes. CPU `weights_only` state read:572keys; adapter176×3072/bias176. No forward pass/retraining.|
| Metadata of donor outputs |`data/arabidopsis_epigenomics_with_geo.tsv`, `data/replicate_groups_to_curate.tsv`|All eligible111 component libraries independently joined by actual group IDs; source species, ChIP mark, accessions/BioProject and expected averaged-track count checked. `SOURCE_COMPONENT_INVENTORY.tsv` supplies full rows. An additional all-output check confirms all176training heads/409unique component libraries are A.thaliana, including unplotted heads; `ALL_TRAINING_CHANNEL_COMPONENTS.tsv` and ALL_DONOR_CHANNELS_CHECK.json provide the inventory/result.|

The present reusable trainer/launcher is not substituted for the historical producing snapshot. In particular, `revalidation/slurm/finetune_full_176_no_overlap.sb` describes a different older dataset/checkpoint/max60 run and cannot establish the exact command for these max100 sum-scale1 weights.

## 2. Recipient prediction tracks

Recipient root: `/mnt/gs21/scratch/john7932/enformer/alyrata/`.

| Stage | Actual input/producer | Evidence |
|---|---|---|
| Sequence |`preprocess/Alyrata_384_v1_scaffolds1_15.fa` plus `.fai`|Fresh FASTA SHA `b5875028bc45727df0fd9755c1d9c8228a30b5caf10d5515eed563f39ee551a5`;14retained scaffolds;197,897,279bp. All native BigWig/BAM header dictionaries agree. This is a retained reference subset, not the full public assembly.|
| Annotation |`preprocess/Alyrata_384_v2.1.gene.gff3`|Freshly parsed full gene annotations, no substituted TSS export. All metric coordinates derive here. Public distributor co-lists this annotation with v1 sequence, as documented below.|
| Original run |`revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2/provenance/{run_identity.tsv,prediction_command.txt,prediction_bigwigs.sha256}`; producer `revalidation/run_fig3_final_canonical_checkpoint.sh` → `zero_shot/run_zero_shot.py`|Binds same checkpoint/target order/FASTA, bf16/176outputs. Original inference log and corrected terminal log record strict single-head load. Historical downstream winner selector42/81 is not the present cohort.|
| Boundary correction |`/mnt/gs21/scratch/john7932/phytoformer_fig3_boundary_corrected_20261025/provenance/{inputs.sha256,job_identity.txt,terminal_inference.log}`; `revalidation/merge_terminal_predictions.py`|Recorded corrected-code SHA `1bc337a46ab4bb9af856b1e5ca5bb0da61f453945654974ac32454a2c199b20e8`; correction job19829222; same checkpoint/FASTA/target identity;5,840 terminal bins/track across14scaffolds. Current reusable code may have subsequent edits; executed code hashes remain the authority.|
| Actual metric predictions |Same correction root, `corrected_full/predictions/<identifier>.pred.bin128.bw`; `corrected_full/merge_report.json`|49actual BWs freshly read/hashed. Each current SHA matches its `merged_sha256`. Exact128bp native records, no duplicates, valid bounds. Full track identifiers/channel numbers are in `TRACK_INVENTORY.tsv`.|
| Recipient support tracks |`revalidation/figure3_target_preprocessing_20260831/canonical_observed_bigwigs_exact_extremeclip/{SRR1162929_avg2,SRR1162931_avg2}.sum1.softclip192.bin128.bw`|Fresh support read; finite coverage enters common mask. Amplitude transforms do **not** create gene labels or the current experimental intervals. Earlier calibration/selection history remains retrospective.|

The audit did not re-execute genome-wide inference. Therefore the assertion that every stored score is the exact arithmetic result of the historical forward passes is supported by execution/merge provenance and prior bounded tests, not independently demonstrated by a new forward pass in this audit. The entire score-to-metric chain is independently recomputed here.

## 3. Recipient experiment and peak source

| Mark/library | Run | GEO sample | Retained biological metadata |
|---|---|---|---|
|H3K4me3 rep1/rep2|SRR1162929 /SRR1162930|GSM1322879 /GSM1322880|MN47 young leaves; Millipore CS200580, lot NG1588301|
|H3K27me3 rep1/rep2|SRR1162931 /SRR1162932|GSM1322881 /GSM1322882|MN47 young leaves; Millipore07-449, lot DAM1514011|
|Shared ChIP input|SRR1162935|GSM1322885|Same recipient study; one shared input rather than a separate input per mark/replicate|

Study: GSE54727/PRJNA237509, part of SuperSeries GSE54728. The [public SuperSeries record](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE54728) establishes sample identities, species subdivision and the associated [Willing et al. (2015) paper](https://www.nature.com/articles/nplants201423), DOI10.1038/nplants.2014.23. Local `preprocess/filtered_metadata.tsv`, `replicate_groups_to_curate.tsv` and full `arabidopsis_lyrata_epigenomics_with_geo.tsv` provide growth/antibody and SRA/sample details; these were read and hashed. The five actual rows are saved in RECIPIENT_LIBRARY_INVENTORY.tsv: five unique BioSamples/SRX/GSM records, one PRJNA237509/SRP036730 study, 40-bp single-end libraries. This is not proof of independent biological replication across marks or studies. Live individual sample pages could not be fetched by the browsing tool, so fresh verification of their complete online contents is not claimed. No sample was inferred to be A.lyrata merely from the title of the paper about Arabis alpina.

Original IPs: `preprocess/<SRR>/<SRR>.dedup.bam`, fastp-trimmed BWA-MEM2 2.2.1 alignment, SAMtools1.13 deduplication. Fresh headers are saved under `verification/`. Their sequence dictionaries match actual FASTA lengths. Input: repository `revalidation/phytoformer_cre_model_20261027/experimental_reference/alignments/SRR1162935.input.q30.dedup.bam`, retrieved/reprocessed with BWA0.7.17 and SAMtools1.18 by `scripts/readback_experimental_peaks.slurm`. The temporary `r.fa` in its header was a symlink to the retained reference. IP/input aligner/trim histories differ and are not treated as interchangeable merely because dictionaries agree.

The selected symmetric IP arm was produced by `revalidation/matched_assay_20261028/scripts/symmetric_q30.slurm`. It reads original dedup IP BAMs, applies MAPQ≥30 and flags3844 exclusion, then calls MACS3 against the shared input. The primary files are the four `symmetric_mapq30/controlled/*_peaks.narrowPeak/broadPeak` files, whose names, SHA/bytes and executed `.xls` commands are freshly recorded in `INPUT_HASHES.tsv`. They are not processed coverage-percentile peaks or target-trained model calls.

Producing consensus: `revalidation/phytoformer_cre_model_20261027/scripts/make_replicate_consensus.py`; later full-width, mask-touching export: `audit/fig3c_peak_precision_recall_20261108/code/prepare.py`. Independent consensus uses the full original four peak files and SciPy matching. Its edges are unique, and its coordinates exactly reproduce `inputs/references/<mark>.mapq30_controlled_cores.npy`. Hence the experimental data-to-label chain is verified upstream of the saved consensus arrays. Raw FASTQ validation, full BAM hashing/read scans and repeated MACS calls are not claimed.

## 4. Cohort and scientific calculations

Frozen metadata producer: `audit/fig3c_genomewide_metadata_matched_20261108/code/freeze_metadata.py`, original176-row `TRACK_INVENTORY.tsv` and `METADATA_FREEZE.json`. The criteria and explicit exclusions were inspected; original component metadata were independently rejoined. Selected channels:

- H3K4me3:10,11,12,13,19,20,30,42,45,50,107,112,118,144,151,164,174.
- H3K27me3:5,14,15,17,18,23,25,26,31,32,33,35,43,51,58,59,81,82,84,106,110,114,124,125,132,133,143,148,156,163,166,169.

Groups are `histone_mark:BioProject` (multiple project IDs would be joined deterministically). Same-mark multi-output groups are H3K4me3 PRJNA681623(19/20), PRJNA1030746(45/174); H3K27me3 PRJNA831224(31/32/33), PRJNA1035518(58/59), PRJNA679555(132/133). Other groups contain one output. There are36unique BioProjects across marks; seven cross-mark shared projects. No identical eligible SRR/GSM/SRX/BioSample identifiers occur between output tracks; experimental/control dependence can still exist within a study.

Historical producers:

| Quantity | Producer and retained evidence | Independent implementation/output |
|---|---|---|
| Genome mask |genomewide audit `code/prepare.py`, `inputs/eligible.npy`, `inputs/ELIGIBLE_BINS.bed`|Fresh FASTA plus exact records in51BWs; `results/ELIGIBLE_RUNS.tsv`, RECONSTRUCTION.json.|
| Gene regions/profiles |annotation-aware audit `code/prepare.py`, `POLICY.json`, GFF3|Fresh GFF coordinates/union/TSSs; independent sparse overlap weights; `results/REGIONS.tsv`.|
| Gene labels |same audit `code/analyze.py` and reference-core union|Fresh full-peak consensus, eligible-core coverage and128bp criterion; independent labels in NPZ/REGIONS.tsv.|
| Model/positional AP |annotation audit `common.py::gene_summaries/pr_curve`, `analyze.py`; final scientific audit `code/check.py` previously rechecked saved scores|Fresh BW means/maxima, independent tied AP and sklearn comparison; `results/CHANNEL_AP.tsv`, GROUP_AP_RESULTS.tsv, AP_SUMMARY.tsv. No old GENE_SCORES rows used as metric input.|
| Native interval calls |peak audit `code/analyze.py` → PREDICTION_THRESHOLDS/BEDs|Fresh BW order statistics at all six original fractions; `code/check_interval_thresholds.py`, CHANNEL_INTERVALS.tsv.|
| Interval metrics |peak audit `common.py::metrics`, original-reference identities; per-output→within-group→equal-group means|Fresh core matching and independent two-pointer sweep; CHANNEL_INTERVALS/GROUP_INTERVAL_RESULTS/INTERVAL_SUMMARY.tsv.|
| Technical diagnostics |TSS/repeat audit `covariates/{multiplicity,<mark>.read_start_counts}.npy` and producing scripts|Coordinate binding freshly checked; aggregation/strata freshly computed. Underlying40mer enumeration and IP read scan inherited, not independently rerun.|

## 5. Final source tables and actual artwork

Final figure package: `audit/fig3c_lollipop_redesign_20261110/`.

```
annotation-aware results/GENE_SCORES.tsv.gz (historical aggregation)
  -> final_scientific_audit/results/PRIMARY_{BY_CHANNEL,BY_GROUP,SUMMARY}.tsv
  -> lollipop_redesign/source_data/AP_PRIMARY_{SUMMARY,BY_GROUP}.tsv
  -> lollipop_redesign/source_data/PLOT_DATA.tsv
peak_precision_recall/results/{PRIMARY_THRESHOLD_SUMMARY,PEAK_METRICS_BY_STUDY_GROUP}.tsv
  -> lollipop_redesign/source_data/INTERVAL_*.tsv -> PLOT_DATA.tsv
lollipop_redesign/code/plot.py
  -> source_data/FIGURE_SOURCE_VALUES.tsv
  -> figures/Fig3c_A.svg / .pdf / .png
```

AP selectors: `mark=<mark>, scoring=model_mean/position_mean/position_max/prevalence`, primary region `tss_pm2kb` or `gene_body`. Interval selectors: `mark=<mark>, reference=mapq30_controlled_cores, threshold_pct=5, overlap_rule=any, metric=precision/recall`. Aggregation is metric per channel, mean within source group, equal-group mean. B is a sensitivity presentation; this audit's artwork verification targets A.

`METRIC_VERIFICATION.tsv` compares the actual12numeric score/bar/reference values against the new upstream reconstruction; it does not certify them by copied TSV equality. Extra rows check visible counts, eligible Mb and legend counts. `verification/SVG_CHECK.json` checks actual text, `FIGURE_GEOMETRY.tsv` checks endpoints/reference lines/bar heights, and Poppler/visual evidence checks the PDF/PNG. Original source/artwork bytes remain protected by historical seals checked at completion.

## 6. Public reference/literature checks and missing evidence

- The [PlantGARDEN directory](https://plantgarden.jp/ja/download/t59689/t59689.G001/) co-distributes `Alyrata_384_v1.fa.gz` and `Alyrata_384_v2.1.gene.gff3.gz`. This verifies the public version pairing, not byte equality of our retained subset with a freshly downloaded entire assembly. No large genome was downloaded.
- [Karollus et al., 2023](https://link.springer.com/article/10.1186/s13059-023-02899-9) is the verified peer-reviewed distal-expression limitation reference. [Lin et al., 2026](https://www.nature.com/articles/s41467-026-70535-8) supplies additional architecture context. [Murphy and Koo, 2026](https://genomicsxai.github.io/blogs/2026-007/) is a verified author-hosted technical benchmark, not established here as a journal article. None tests these plant histone predictions.
- No new independently acquired recipient study, validated formal mappability map, distal perturbation benchmark, full model-forward reproduction, donor signal rebuild or fresh read mapping is supplied. Their absence limits those broader claims; it does not leave any displayed metric without its original numerical inputs.
- Exact historical training launch CLI/environment is less complete than the checkpoint/input identity record. Public input distribution and immutable container OCI/build linkage need release work before claiming full portable end-to-end reproduction. These do not justify replacing metrics or silently running a new training/inference campaign.

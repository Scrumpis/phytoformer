# Phytoformer Figures 1–3 TFR cross-figure provenance audit

Audit date: 2026-09-03  
Frozen repository state: branch `publication-audit-hpc`, commit `00ea925273ae1e73b6330e69519c705425fc5248`  
Audit implementation: `publication_audit/tfr_cross_figure_audit/run_audit.py`

## FINAL VERDICT

The answer to the corrected primary cross-figure question is **YES**. Figures 1 and 2 use the same intended *A. thaliana* generation (`sum`, scale 1, procedural soft clipping ATAC 256 / CAGE 64 / ChIP 608). Figure 3 uses the regenerated *A. lyrata* generation with `sum`, scale 1, and the same programmatic soft-clipping framework; its dataset-specific ChIP threshold is 192. Numerical threshold equality across species is not part of the scientific contract. No publication figure was regenerated.

### Figure 1

* Canonical preprocessing: **PASS**
* Correct current TFRs: **PASS**
* Correlations independently reproduced: **PASS**
* New values trustworthy: **YES**

### Figure 2

* Canonical preprocessing: **PASS**
* Correct current TFRs: **PASS**
* Correlations independently reproduced: **PASS** for the audited whole-test tracks and browser window

### Figure 3

* Canonical preprocessing: **PASS**
* Correct current *A. lyrata* regeneration: **PASS** (the presented figure really uses the validated regenerated softclip-192 artifacts)
* Correlations independently reproduced: **PASS** for the audited genome-wide pairs and browser window

### Within-species identity

**Figures 1 and 2:** exact same canonical *A. thaliana* processed archive **PASS**; sum **PASS**; scale 1 **PASS**; ATAC soft clip 256 **PASS**; CAGE soft clip 64 **PASS**; ChIP soft clip 608 **PASS**.

**Figure 3:** current regenerated canonical *A. lyrata* TFRs **PASS**; sum **PASS**; scale 1 **PASS**; programmatic soft clipping **PASS**; *A. lyrata*-specific ChIP threshold 192 **PASS**.

### Cross-species methodological consistency

* sum aggregation across species: **PASS**
* scale = 1 across plant datasets: **PASS**
* procedural soft-clipping framework applied consistently: **PASS**
* thresholds derived according to the intended dataset/species-specific procedure rather than universally imposed: **PASS**
* no legacy hard-clipped or differently scaled plant TFRs influence Figures 1–3: **PASS**
* same canonical *A. thaliana* observed TFR generation used by Figs. 1/2: **PASS**
* no stale legacy intermediates influencing publication results: **PASS for observed targets and audited correlations**; Figure 3 intentionally reuses previously generated prediction BigWigs, whose checkpoint and hashes are recorded below

## Why Figure 1 values changed

The change is explained and is not a cache or index bug.

Panels 1a–c changed because the previous Figure 1 package read the superseded target tensor generated from the historical manifest (`c7c8e41…`): ATAC `sum/scale1/hard64`, CAGE `sum/scale1/hard384`, and ChIP `mean/scale2/hard32`. The current Figure 1 reads the same canonical observed archive as Figure 2 (`780e1f…`), generated with `sum/scale1` and procedural soft clips 256/64/608. The human predictions, 46 held-out windows, 41,216 pooled bins, and ordered target identifiers did not change. Consequently, this is classification **B: correct canonical-data update**. Target-description curation also moved one panel-1c target from “repressive” to “other”; identifiers and array order remained stable.

Panel 1d changed for two independent reasons: the target tensor was corrected as above (**B**), and the illustrative method intentionally changed (**A**) from three 10.24-kb examples paired to one human EP300 track to three independently selected, displayed-window-specific 25-kb examples. The new annotations are Pearson correlations over exactly the 196 plotted 128-bp values, not the old full-test or 10.24-kb values.

| Statistic/example | Previous | Current | Old source/calculation | Current source/calculation | Classification and cause |
|---|---:|---:|---|---|---|
| Panel 1a median of all pairwise correlations | 0.020846 | 0.024855 | superseded targets; pooled 41,216 bins | canonical targets; same predictions/bins | B — target preprocessing changed |
| Panel 1b median best-match correlation | 0.179095 | 0.196155 | best match recomputed against old targets | best match recomputed against canonical targets | B — target preprocessing changed |
| Panel 1c counts | 64/67/42/3/0 | 64/67/41/3/1 | old descriptions | curated canonical descriptions | B — metadata category changed; order did not |
| Old high example | 0.641565 local; 0.618922 full-test | replaced by 0.840092 | Chr3:21196544-21206784; H2A.Z/EP300; 80 bins | Chr1:16803840-16828840; H2A.Z/DNase; 196 bins | A+B — new display method/selection and corrected target data |
| Old intermediate example | 0.298520 local; 0.311859 full-test | replaced by 0.498663 | same old Chr3 locus; ATAC/EP300 | Chr5:18794368-18819368; H3K27me3/TRIM28 | A+B |
| Old near-zero example | 0.002760 local; 0.000808 full-test | replaced by 0.029203 | same old Chr3 locus; ChIP/EP300 | Chr1:19147520-19172520; ATAC/H3K27me3 | A+B |

Representative old-versus-current observed comparisons over all 41,216 held-out bins had mean absolute differences of 4.35 (ATAC), 67.55 (active ChIP), 50.36 (repressive ChIP), and 13.72 (H2A.Z). The selected CAGE track was bit-identical; this does not rescue the old dataset because its manifest and other tracks are demonstrably different.

## Actual runtime lineage

| Figure/panel | Plot/source path actually read | Intermediate | Observed source | Prediction source | Manifest and transformation |
|---|---|---|---|---|---|
| 1a–c | `plots/fig1a_overall_distribution_histogram.R`, `fig1b_best_match_histogram.R`, `fig1c_best_match_categories.R`; prepared by `revalidation/prepare_fig1_canonical_panels.py` | current Figure-1 `source_data/*.tsv`; recalculated, not copied from old correlations | canonical Fig2 archive `predictions_and_targets.npz::targets` | `human_test_predictions.float32.npy` | A. thaliana `90b6a1…`; sum/scale1/softclip 256/64/608 |
| 1d | `plots/fig1d_genomic_tracks.R` | `fig1d_examples.tsv`, `fig1d_track_values.tsv` | same archive | same human prediction array, selected channels | same manifest; exact 25-kb windows |
| 2a | `plots/assemble_fig2_vector.R`; source prepared by `revalidation/figure2_publication/prepare_figure2.py` | `fig2a_per_track_metrics.tsv` | same canonical archive | `predictions_and_targets.npz::predictions` | same A. thaliana manifest and dataset ID |
| 2b | same assembler | subset aggregate/cell TSVs | subset evaluations tied to `dataset_403c3e65774b1253` | subset fine-tuned predictions | same frozen canonical A. thaliana dataset contract |
| 2c | same assembler | `fig2c_track_values.tsv`, displayed-region correlation TSV | canonical archive target | archive zero-shot/fine-tuned values | same manifest; browser-window values independently checked |
| 3a | `revalidation/figure3_publication/run_figure3.sh` / `plots/assemble_fig3_vector.R` | `figure3_canonical_targets_20260831/evaluation/pairwise_metrics.csv` | exact-extremeclip A. lyrata BigWigs | 2026-08-26 prediction BigWigs | A. lyrata `587e7f…`; sum/scale1/procedural softclip192 |
| 3b | same | `Fig3b_window_correlations.tsv` | same exact A. lyrata BigWigs | same prediction BigWigs | same A. lyrata manifest; local window independently checked |
| 3c | same | corrected retrieval result grid | same exact A. lyrata BigWigs | same prediction BigWigs | corrected retrieval uses the exact regenerated observed BigWigs |

Figure 3 predictions are intentionally reused because changing observed-target preprocessing does not change sequence-only inference. Their provenance records strict loading (`missing=0`, `unexpected=0`) of `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/full_176_subset_protocol_bf16_lr1e-4_20260727/full_176_finetuned.pth` (SHA-256 `243084606d092a8b53426bc5a8a9457f85b420392f2f2dc33f7509a3e4468c1a`) with the 176-track head. The prediction manifest is `preds_list.tsv` (SHA-256 `7c1d5133…`), backed by a per-BigWig checksum file (SHA-256 `d23f1d28…`).

## Canonical manifest and target-order integrity

The intended repository manifest and the runtime dataset manifest are byte-identical:

* `revalidation/preprocessing_ab_20260828/targets_sum_scale1_softclip_atac256_cage64_chip608.txt`
* `/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap/targets.txt`
* SHA-256: `90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d`

It contains 176 unique targets with contiguous indices 0–175. The ordered identifier-list SHA-256 is `88cf31c90e8313e936ca3ef59888eee48e1a2eefe075d63ba195f3e3c2ceedd6`. Explicit assertions confirmed identity among TFR channels, the current Fig1/Fig2 archive, correlation tables, and plotting selections. The old and current manifests retain the same ordered identifiers, preventing an index shift, although all 176 descriptions were curated.

## Transformation verified from executable implementation

For current A. thaliana targets the audited path is upstream averaged BigWig values → non-finite replacement → multiply by scale 1 → exact 128-bp sum → procedural soft clip `T - 1 + sqrt(x - T + 1)` for `x > T` → the dataset builder's 0.9999999 extreme safety cap / float16 storage → HDF5/TFR. No mean×2 path or additional library normalization occurs in this generation. The upstream averaged BigWigs use GC-corrected fractional alignment-end weights; BigWig conversion adds no scale.

Five 896-bin spot checks (ATAC, active ChIP, repressive ChIP, H2A.Z, CAGE) rebuilt directly from upstream BigWigs were bit-identical to canonical HDF5 and to the Figure1/Figure2 archive after storage precision. Separate windows deliberately containing above-threshold bins also matched bit-for-bit. Example raw→softclip values include ATAC 10,821.57→357.79 at T=256, ChIP 81,090.5→890.70 at T=608, and CAGE 172.30→73.45 at T=64; stored float16 values reflect the documented extreme cap/serialization.

For A. lyrata, `derive_alyrata_softclip.py` computes training-only per-track positive-log1p Q3+3IQR thresholds, takes the assay median, and rounds to the nearest multiple of 32. A fresh reread of the two upstream ChIP BigWigs over all 761 training windows reproduced per-track candidates 312.67705572743 and 81.35966853960616, their median 197.01836213351808, and rounded threshold 192. The regenerated per-track, summary, and final-manifest TSVs were byte-identical to the preserved threshold-selection outputs. Validation/test windows, model predictions, metrics, and previous thresholds are not inputs. `build_canonical_observed_bigwigs.py` then reconstructs exact values with the same operation order and precision semantics; two 896-bin upstream reconstructions were bit-identical to the regenerated HDF5. The Figure 3 package's copied provenance, canonical TFR manifest hash, exact observed-BigWig hashes, and runtime manifest form an unbroken chain to those arrays.

Figure 3 is therefore scientifically consistent with the canonical preprocessing framework. Its ChIP soft-clipping threshold is 192 rather than the *A. thaliana* value 608 because thresholds were derived from each dataset's empirical signal structure rather than imposed universally. Both datasets have scale 1: this is a difference in soft-clipping threshold and dynamic-range compression, not scaling.

## Independent correlation reproduction

The clean-room audit uses NumPy directly and does not import figure/evaluation correlation helpers. It retains zeros, uses only finite paired values, rejects arrays with fewer than two values or zero variance, and computes `sum((x-xbar)(y-ybar))/sqrt(sum((x-xbar)^2)sum((y-ybar)^2))` in float64.

Eighteen assertions passed:

* Figure 1: representative pooled best-pair correlations across ATAC, active/repressive ChIP, H2A.Z and CAGE, plus all three 1d windows.
* Figure 2: representative full-test fine-tuned correlations across ATAC, active/repressive ChIP and CAGE, plus zero-shot and fine-tuned values for one browser window.
* Figure 3: three 1,546,078-bin whole-genome pairs spanning human ATAC, CAGE and ChIP predictions against A. lyrata H3K4me3, plus one browser row.

All matched stored/displayed source values to numerical precision (rounded table values within their serialization tolerance). Figure 3's browser implementation includes 2,001 sampled values for `scaffold_4:21900000-21950000`: 2,000 full 25-bp intervals plus the one-base endpoint because R's `seq(start,end,25)` includes `end`. The independent audit replicated that exact, unusual but internally consistent convention and obtained `r=0.696553009441119`.

## Cache and stale-result audit

* Current Figure 1 preparation loads the canonical observed archive and raw human prediction array and recalculates the matrix. It reads the older zero-shot `summary.json` only as a completion/count contract, not for correlations. Output collision checks prevent silent reuse.
* Figure 2 plotting consumes frozen source tables. Their dataset ID, archive path/hash, target order and selected values match the canonical archive; audited entries reproduce independently.
* Figure 3 plotting consumes a named regenerated result root, not a “latest” glob. The wrapper hard-codes the exact-extremeclip observed manifest and refuses output collisions. Sibling BigWig directories are documented failed attempts and are not read. The current pairwise table (SHA-256 `3237d73d…`) independently reproduces against the actual paths it records.
* Historical and pre-layout directories remain on disk. They are inventoried, not deleted, and no runtime path from the current figures resolved to their superseded observed targets.

## Remaining notes

1. Figure 3 browser sampling includes a one-base endpoint bin. It reproduces exactly and is unrelated to preprocessing provenance, but a future browser-methods revision should explicitly document or standardize half-open intervals. No change was made during this audit amendment.
2. The previous Figure 1 remains a genuine superseded-data result. This amended interpretation of species-specific clipping does not alter that finding or any independently reproduced Figure 1 value.

## Audit artifacts

* `publication_audit/tfr_cross_figure_audit/FREEZE.json` — frozen output identities, timestamps, sizes and hashes
* `publication_audit/tfr_cross_figure_audit/GIT_STATUS.txt` — initial worktree state
* `publication_audit/tfr_cross_figure_audit/FIGURE_PANEL_PROVENANCE.tsv` — required machine-readable panel provenance and independent correlations
* `publication_audit/tfr_cross_figure_audit/IMPORTANT_INPUT_SHA256.tsv` — important artifact hashes; sorted-manifest fingerprint `229c1d5f4ea16979d3d93dd382c3d680f9e254d7e66980009564fbc51101fc19`
* `publication_audit/tfr_cross_figure_audit/DUPLICATE_DATASETS.tsv` — competing dataset inventory
* `publication_audit/tfr_cross_figure_audit/ATHALIANA_NUMERIC_SPOT_CHECKS.tsv`
* `publication_audit/tfr_cross_figure_audit/ATHALIANA_EXTREME_PREPROCESSING_CHECKS.tsv`
* `publication_audit/tfr_cross_figure_audit/ALYRATA_NUMERIC_SPOT_CHECKS.tsv`
* `publication_audit/tfr_cross_figure_audit/FIG1_OLD_VS_CURRENT_TARGETS.tsv`
* `publication_audit/tfr_cross_figure_audit/AUDIT_SUMMARY.json`
* `publication_audit/tfr_cross_figure_audit/ALYRATA_THRESHOLD_REAUDIT.json` — fresh upstream threshold reproduction and hashes

## Commands actually run

```text
git rev-parse HEAD
git branch --show-current
git status --short
/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_audit/tfr_cross_figure_audit/run_audit.py
PYTHONPATH=. /mnt/home/john7932/anaconda3/envs/enformer/bin/python revalidation/figure3_target_preprocessing/derive_alyrata_softclip.py --metadata revalidation/figure3_target_preprocessing/alyrata_targets_sum1_preclip.tsv --sequences /mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_target_preprocessing_20260831/canonical_dataset/sequences.bed --output-dir /tmp/phytoformer_alyrata_threshold_reaudit_20260903
cmp [fresh threshold TSVs] [preserved 20260831 threshold TSVs]
sha256sum [named manifests, checkpoint, prediction manifests, pairwise table]
rg/find/sed read-only lineage and cache inspections documented in the shell history
```

The original audit script completed successfully, and the amended contract now yields overall status `PASS`. The A. lyrata selector was independently rerun from upstream BigWigs and produced byte-identical threshold tables. No figure-generation command was run.

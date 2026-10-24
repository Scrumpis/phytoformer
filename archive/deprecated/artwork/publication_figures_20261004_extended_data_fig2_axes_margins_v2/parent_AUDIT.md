# Figure 2 scratch comparison: plotting audit

Status: PASS. New versioned artwork; no training or model inference performed.

## Canonical identity and matching

Frozen parent: `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3`.
Authoritative contract: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/revalidation/figure2_publication/CANONICAL_NATURE_PLANTS_FIG2.json`.
The pre-edit assembler SHA-256 was 22b2011f0759229e74e4dee81e47f8ff30647f0b6e2e313c8bd6fbf09fe3b7a4.
All frozen parent artifact hashes passed before plotting and remain unchanged. The parent contract is preserved; FIGURE2_REVISION.json records this requested artwork revision.
Scratch provenance identifies candidate B, LR 1e-4, seed 42; initialization proof explicitly records random initialization and no learned pretrained state dict loaded. This is a single seed-42 comparison, not independent training replicates.
All 176 rows match by index, identifier, description and assay against both evaluation TSVs and the canonical targets.txt. Fine-tuned Pearson values also match the frozen Figure 2a vector exactly. No filtering, reordering or model prediction recalculation was performed.

## Exact independently calculated statistics

```json
{
  "n": 176,
  "fine_tuning_mean": 0.7372829224914312,
  "fine_tuning_median": 0.748722106218338,
  "scratch_mean": 0.6225478738885034,
  "scratch_median": 0.6453152596950531,
  "mean_delta": 0.11473504860292781,
  "median_delta": 0.08832001686096191,
  "minimum_delta": 0.02609199285507202,
  "maximum_delta": 0.37644249200820923,
  "improved": 176,
  "percent_improved": 100.0,
  "scratch_min": 0.2763523757457733,
  "scratch_max": 0.8021999597549438,
  "assays": {
    "ATAC": {
      "n": 64,
      "mean_delta": 0.10167290922254324
    },
    "CHIP": {
      "n": 109,
      "mean_delta": 0.12420287865017532
    },
    "CAGE": {
      "n": 3,
      "mean_delta": 0.04939619700113932
    }
  }
}
```

## Plotting changes and styling

Updated assembler: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/assemble_fig2_vector.R`; optional `--scratch-paired` enables the overlay, and omission retains frozen behavior.
Extended Data script: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/extended_data_scratch_comparison.R`.
Figure 2a retains pink #E18AAA fill, white bin edges, original bin width and origin, and panel/figure dimensions. Its bin lattice extends left to accommodate scratch values; both distributions use exactly the same edges (histogram_bins.tsv). The x range extends from [0.4,0.9] to [0.25,0.9] because scratch minimum is 0.276352; y headroom accommodates the compact key and median labels. Scratch is an unfilled charcoal step path. Median lines and text are pink vs charcoal with distinct dash patterns.
Panels b/c SVGs and panel-c correlation TSV are byte-identical to the parent. Panel b remains the separately documented frozen subset/probe experiment; it is not relabelled as the full 176-track control.
Extended Data uses equal x/y limits [0.25,0.9], equal physical scaling, one point per track, identity line, and a 0.02-wide delta histogram with zero and mean reference lines. Assay colors reuse revalidation/fig2c_revalidation_20260828/run_revalidation.py: ATAC blue #3B6C8E, ChIP pink #D989A6, CAGE orange #f28e1c.
Arial embedded in PDFs; editable SVG text; no raster panels or gridlines. Existing main-figure 8-pt panel keys retained; Extended Data keys 7 pt. Axis titles 6 pt, other annotation/legend/tick text 5 pt. Both PNGs visually inspected.

## Commands and environment

```bash
python3 revalidation/figure2_scratch_comparison/prepare.py
bash revalidation/figure2_scratch_comparison/render.sh
python3 revalidation/figure2_scratch_comparison/validate.py
```
Rendering used the existing phytoformer-plots.sif with the repository fontconfig and existing R library, exactly as the frozen Figure 2 wrapper. See plotting_session.txt. Initial sandbox mount failed; rendering then succeeded outside the sandbox. The initial R delta equality assertion exposed decimal-parser roundoff; changed to 1e-14 tolerance only (Python source checks are exact). No source value changed.

## Inputs and SHA-256

- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/revalidation/figure2_publication/CANONICAL_NATURE_PLANTS_FIG2.json` — `72c331b2a45eb3dfbb99c28392f38547464023f4099db0080d58a56f673557ca`
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3/Fig2.svg` — `b29e937c156d7452ed8c7f1dc46a08770626d258b18f9ecebdcd58ae3a068a8a`
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3/Fig2.pdf` — `9f5ff85001e579e5f65e807e6ae356ecabc966f53dfbebe9628230b1dacfeca2`
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3/Fig2.png` — `6b7b9ba494e9ae38c69a59be69bbcfef5e12e16d015f51d1afc9e50585713237`
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3/source_data/fig2a_per_track_metrics.tsv` — `d47975ebc7cfb50c7a4d1197296f24339467dae570f7a5b755130f073e8e23ea`
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3/source_data/fig2b_subset_aggregate_metrics.tsv` — `03861a43c41249f7f7186952f4174b7519cc9266e4c2b8a1efe21a6a97e4d34a`
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3/source_data/fig2b_subset_cell_metrics.tsv` — `40d324344a6d10451b4a69b4395e26721dc4e3b6c3d6df354ef3e221dc026148`
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3/source_data/fig2c_track_values.tsv` — `a275595b73ce4548ff95759435b97cf7c957b25cdc57bbc43631d6f574bd9c97`
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3/FIG2_RESULTS_DATA_SUMMARY.tsv` — `7ed04343af55e7a66b5af110e8262761257e3ae90026f41756fa39f87454a4ab`
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3/FIG2_RESULTS_DATA_SUMMARY.md` — `5fc1037da3694ca40379689095b00a6cc96f547024b0cd428f10d43402c3861f`
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3/figure2_source_manifest.json` — `4a4f2bb7af929b1480d1d528fd5b1b701e1f08343647922be0c9526e00011460`
- `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3/artwork_validation.json` — `38763a849a943aba6eb8b4a2bd57438ae56223569b0aad263d75caf5fb6ad30c`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_controls/canonical_scratch_20260909/comparison_selected/paired_176_tracks.tsv` — `0d09e4fa9d79417b0381da01c59ecb86ed4b7137d81d5aa74ce243c01d67f7e2`
- `/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100/test_evaluation_rc_tta.20260828T093011-0400/per_track_metrics.tsv` — `d47975ebc7cfb50c7a4d1197296f24339467dae570f7a5b755130f073e8e23ea`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_controls/canonical_scratch_20260909/evaluation_selected/per_track_metrics.tsv` — `bd505062282d2d51d56eec8cad8b81f111d2cfc037300eed374b59a935f7f72d`
- `/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap/targets.txt` — `90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_controls/canonical_scratch_20260909/evaluation_selected/provenance.json` — `ad399dae5510117a2ae80ff59ac2334b4b7fdfa81fecc218ad8cfa36f5fb0971`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_controls/canonical_scratch_20260909/runs/candidate_B_random_seed42_lr1e-04_fp16_epochs150/initialization_proof.json` — `14bb773e4943531543099653dbab3a5037709a5913fb1b72673f028dbc436be7`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_controls/canonical_scratch_20260909/comparison_selected/provenance.json` — `059cce4d413c2747d63e3cbe867c2b5ef63c69b329f563b002a88d1dc6169a73`

## Outputs

- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260910_scratch_comparison/.uuid`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260910_scratch_comparison/Extended_Data_scratch_vs_fine_tuning.pdf`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260910_scratch_comparison/Extended_Data_scratch_vs_fine_tuning.png`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260910_scratch_comparison/Extended_Data_scratch_vs_fine_tuning.svg`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260910_scratch_comparison/Extended_Data_scratch_vs_fine_tuning_fonts.txt`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260910_scratch_comparison/Extended_Data_scratch_vs_fine_tuning_pdfinfo.txt`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260910_scratch_comparison/FIGURE2_REVISION.json`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260910_scratch_comparison/Fig2.pdf`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260910_scratch_comparison/Fig2.png`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260910_scratch_comparison/Fig2.svg`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260910_scratch_comparison/Fig2_fonts.txt`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260910_scratch_comparison/Fig2_pdfinfo.txt`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260910_scratch_comparison/commands.txt`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260910_scratch_comparison/fig2c_displayed_region_correlations.tsv`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260910_scratch_comparison/histogram_bins.tsv`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260910_scratch_comparison/input_hashes.json`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260910_scratch_comparison/plotting_session.txt`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260910_scratch_comparison/statistics.json`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260910_scratch_comparison/validation.json`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260910_scratch_comparison/AUDIT.md`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260910_scratch_comparison/SHA256SUMS`

Validation: validate.py independently reconstructs histogram counts, verifies 176 tracks per model, verifies all input hashes unchanged, verifies untouched panel SVGs/correlations, and checks embedded Arial and absence of raster components.

## Requested label refinement

Aligned both median labels at the same y position and changed Figure 2a's x-axis to Pearson's r, with italic r. Regenerated Figure 2 only using the existing plotting container; validation passed, including exact SVG label y equality. Previous artwork/code/checksums preserved in previous_histogram_labels/. Extended Data and all numerical data remain unchanged.

## Panel-b possessive label refinement

Updated panel 2b y-axis to Median Pearson's r (mean ± SE), retaining italic r. Regenerated with the same Singularity plotting command and ran validate.py: PASS. Panel b artwork now differs from the frozen parent only in the requested title and resulting text layout; its source metrics remain byte-identical. Panel c remains byte-identical. Prior artwork is preserved in previous_panel_b_label/.

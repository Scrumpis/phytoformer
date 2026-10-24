# Figure 1c larger-dot / wider-axis candidate — 2026-10-01

Candidate only; no canonical or previous candidate overwritten. Parent: `publication_figures_20260923_fig1c_fixed_strips_v1`. Repository: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer`; branch `publication-audit-hpc`, starting commit `11bb642ebe9b1d897c22149f474cad4e9004e0fc` with existing working-tree changes.

## Presentation changes

- Equal circle size (ggplot size parameter, mm) 0.75 → 1.30 for every layer: +73.33% linear size, approximately 3.00× area. Shape 16, stroke 0; gray/blue/best alpha remains 0.35/0.45/0.90. Colors unchanged.
- Category labels become centered two-line labels, category then `n = ...`; Arial 5 pt, lineheight 0.95. Counts and order unchanged.
- Actual full-figure SVG panel-c data bounds, points in the SVG coordinate system (top-origin): old x=76.95–269.16, y=192.82–421.43; new x=58.17–269.16, y=192.82–421.43. Width from axis endpoints 192.21 → 210.99 pt (+18.78 pt, +9.77%). SVG clip rectangles round width to 192.20 and 210.98 respectively. Right edge and vertical geometry are unchanged. Panel a begins at x=41.49; c retains the space needed for legible category labels instead of forcing exact left alignment.
- Numerical x limits remain [-0.31132372061993535, 0.4464371406719249]. One shared axis; exactly three fixed y levels per category, no jitter. All 1,175 x coordinates unchanged. Zero reference, grid-off styling, annotation, figure dimensions and other panels retained.
- Full Figure 1: SVG/PDF/PNG in this directory; isolated c: `panels/Fig1c.svg`, `.pdf`, `.png`.

## Exact source and plotting path

Canonical source directory:
`/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/source_data/`

1. Gray: `fig1_shuffled_pairwise_metrics.tsv`, columns `targ_idx`, `pred_idx`, `pearson`.
2. Blue: `fig1_pairwise_metrics.tsv`, same columns.
3. Category assignment and colored raw values: `fig1_best_matches_by_plant_category.tsv`, columns `plant_target_index`, `plant_category`, `best_pearson`, `human_pred_index`.

The three files in this candidate's `source_data/` are byte-identical to the canonical files. No correlations or nulls were regenerated. The rendering input is this candidate's `plotted_quantile_and_raw_dots.tsv`, copied byte-identically from the preferred parent. Its preparation is documented by `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_figures_20260923_fig1c_quantile_dots_v1/code/prepare_quantiles.py`. The active new renderer is `code/fig1c_best_match_categories.R`; its actual x/y/color/size/alpha data frame is saved as `rendered_dot_coordinates.tsv`. Stored historical y coordinates are overridden with the fixed strip coordinates; x values are unchanged.

For each category, the best-match metadata supplies plant target indices; the pairwise tables are filtered by membership of `targ_idx` in those indices. All 5,313 human output channels are retained for each selected target. Internal categories `Active-associated histone marks` and `H3K27me3` retain their existing display labels Active histone and Repressive histone. The five classes contain 175 targets; the established excluded total-H3 target is not newly dropped. Panels a/b still use 176 targets.

Gray and blue each render exactly 100 deterministic empirical quantile dots per category: probabilities `(arange(100)+0.5)/100`, i.e. 0.5%, 1.5%, …, 99.5%, using NumPy linear quantile interpolation. Each dot represents a quantile position, not necessarily an actual single observed pair. This is deterministic quantile compression, NOT random sampling and NOT shuffled-best selection. All underlying values contribute to quantile calculation; individual outermost 0.5% tails are not displayed separately. The five gray arrays are distinct category-specific nulls, not a repeated global null. Both gray and blue use the complete selected category's all-pairs distribution before compression.

The canonical genomic shuffle is traced in `publication_audit/fig1a_zero_spike/run_audit.py`, lines 107 onward: seed 20260903, a permutation of 46 whole target windows rejecting fixed points; each window retains its 896-bin internal structure. This is one stored shuffled comparison, not an ensemble of independently generated null datasets. Its correlations were reused, not recalculated here.

Colored dots are the exact raw maximum observed correlation across 5,313 human outputs for each plant dataset. Their counts equal 56/11/64/41/3. Transcription raw values are 0.1058455733811804, 0.1023498562184637, 0.10053795773172321. All three are rendered, but overlap at publication scale because their x positions are close; no jitter, deletion or artificial separation was introduced.

## Statistical audit and interpretation

`GRAY_BLUE_BEST_AUDIT.tsv` provides underlying/plotted counts, full-distribution medians and IQRs. `distribution_statistics.tsv` and `SUMMARY_STATISTICS.md` retain all 15 canonical summaries (n, mean, median, population SD, Q25/Q75/IQR, P05/P95), unchanged. Medians are from underlying arrays, not from the 100 plotted quantile dots.

Gray versus blue asks whether all human-output/plant-target correlations in a class shift or broaden when genomic alignment is intact compared with shuffled target windows. It concerns the full pairwise background, not only selected winners. A large best-match median can coexist with a near-null pairwise median (notably Active histone), so selection strength and broad pairwise shift should not be conflated. Pairwise values share outputs and targets; the plot supplies descriptive comparisons, not independent-replicate significance tests or proof of biological equivalence. No new P values or changes to established inference.

Current annotation correctly names the source distributions but omits their quantile representation. More precise wording would be `Top to bottom: Shuffled quantiles / All-comparison quantiles / Best matches`. This distinction was reported before editing; the requested existing annotation remains unchanged. A caption should explain the 100 quantile dots versus raw best matches. Alpha overlap reflects spacing between quantiles and does not encode original sample counts. Larger dots intentionally increase overlap; no raw best-match point was removed.

## Validation actually executed

- `bash publication_figures_20261001_fig1c_larger_wider_v1/code/render.sh` — sandbox attempt failed on container extraction; rerun with approved escalation succeeded using the existing plotting container. No training, cluster jobs or correlation calculations.
- `/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20261001_fig1c_larger_wider_v1/validate.py` — PASS: preserved hashes, unchanged sources/statistics/previous candidates; all 15 summaries; independent sorted-array quantile reconstruction; raw best values; 15 fixed-y strips; equal size; x limits; embedded Arial and vector PDF.
- `/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20261001_fig1c_larger_wider_v1/code/audit_layers.py` — PASS: canonical byte equality, no duplicated/missing pairs, exactly 5,313 outputs × 176 targets, target category membership, observed maxima, distinct category-specific null arrays, rendered coordinates, preserved a/b/d axes and c right edge.
- a/b/d standalone SVGs byte-identical to the prior collaborator figure and preferred parent. Full PNG pixels outside c unchanged against the prior collaborator figure; full dimensions unchanged (3242×2799). PDF page remains 518×447 pt. Full Figure 1 and standalone c PNG visually inspected for label collisions and strip separation.

## Files changed

Only new candidate files plus the repository's required `PUBLICATION_STATUS.md` progress entry were written. Within the new candidate, modified copies relative to parent: `code/fig1c_best_match_categories.R` (size/labels), `code/render.sh` (new output root), `validate.py` (expected size). Added `code/audit_layers.py`, this audit, `GRAY_BLUE_BEST_AUDIT.tsv`, `axis_geometry.json`, `code_changes.json`, and output hash manifest. Figure exports and rendering/QC/validation outputs were regenerated inside the new candidate only. Other code, source data, statistical tables and dot-input table are unchanged copies. `code_changes.json` gives exact code paths and copy status.

No unresolved scientific discrepancy identified in this focused audit. Remaining presentation limitation: overlapping transcription dots; caption should explicitly distinguish quantile representations from raw observations. Smallest next action: review this candidate at manuscript placement size. No HPC work required.

# Figure 1c stacked-subrow candidate

Only panel c changed. Five canonical category blocks contain, top to bottom:
Shuffled (gray density), All comparisons (observed-blue density), Best matches
(category-colored points with a short black vertical median tick). All objects
share one Pearson-r x-axis. No densities overlap; no best-match KDE, split violin,
separate columns, shuffled-best marker, gridlines or explanatory footer is used.
The category order/labels and compact legend are unchanged from the request.

Presentation-only changes from the horizontal candidate: null density baseline
is category row + 0.52, observed baseline + 0.25, and best-match strip + 0.04.
Each density has independently normalized maximum height 0.18. Within-category
subrows have tighter spacing than the gap between category blocks. The existing
0.008 bandwidth, 1,024 density coordinates, trimming to actual extrema, Pearson-r
range and 5% horizontal expansion remain unchanged. Points have only small,
deterministic vertical offsets, never correlation offsets. All three transcription
points and the median are shown directly. Canonical colors and Arial typography
are preserved. Dimensions remain 183 × 158 mm for Figure 1 and 89 × 86 mm for c.

Outputs: Fig1.svg / Fig1.pdf / Fig1.png; panels/Fig1c.svg / .pdf / .png.
The previous device-aware panel replacement assembler preserves all a/b/d layout.

## Scientific identity and validation

Source data and previously calculated statistics are byte-identical copies of
publication_figures_20260923_fig1c_horizontal_v1, whose inputs originate from
canonical figure1_publication_20260904_v7. Exact canonical paths/hashes are in
input_hashes.json. preserved_hashes.json includes all previous candidate files.
All preserved/canonical hashes passed. No scientific recomputation was performed.

validate.py passed: 175 unique plotted target IDs and exact category assignments;
best-point correlations and medians agree within 1e-15 TSV/R roundtrip precision;
original source/statistics/effect-size/bootstrap files are byte-identical; pairwise
counts equal n × 5,313; all densities have equal maximum height; category order
and disjoint top/middle/bottom bands are asserted; Pearson-r limits are unchanged.
Standalone a/b/d SVGs are byte-identical to the original collaborator candidate
(and canonical panels). Full-figure PNG changes are confined to panel c.
PDF checks confirm embedded Arial, original page size, and zero raster images.
Standalone panel PNG was visually inspected and passed.

Commands run successfully:
- bash publication_figures_20260923_fig1c_stacked_v1/code/render.sh
  (existing plotting SIF; initial sandbox extraction failed, approved retry passed).
- /mnt/home/john7932/anaconda3/envs/enformer/bin/python
  publication_figures_20260923_fig1c_stacked_v1/validate.py
  (includes pdfinfo, pdffonts, pdfimages and full-figure pixel checks).
- git diff --check -- PUBLICATION_STATUS.md

Branch publication-audit-hpc; commit 11bb642ebe9b1d897c22149f474cad4e9004e0fc.
No prior candidate or canonical figure was overwritten. No other figure, model,
data or statistical analysis was changed. Next action: user visual review.

Caption note, outside the artwork: densities contain n × 5,313 correlations per
condition and are normalized independently to equal peak height. Best matches
contain one observed maximum per target; black ticks indicate their medians.

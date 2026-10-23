# Fig1 donor-class structure supplement

Read [REPORT_final_v2.md](REPORT_final_v2.md) for the scientific interpretation, full matrices, limitations, and exact proposed manuscript text. Main Fig1 and manuscript text are unchanged.

- `results_v2/`: validated saved-matrix analysis; targetwise effects, annotations, raw/shuffled matrices, matched candidate-count summaries and contrasts, top-k composition, influential tracks, and provenance.
- `robustness_v1/`: five-output exclusion, exact recipient marks, and fixed-pair whole-window sensitivity.
- `figures_v4/`: final three Arial SVG/PDF figures and PNG previews, with fully vector heatmaps/colorbars. Earlier attempts preserved.
- `test_window_inventory.tsv`: exact 46 test intervals and input geometry.
- `validation.json`, `PACKAGE_MANIFEST.json`, `code_snapshot/`: verification and reproducibility.
- `COMMANDS.md`: executed commands, successful checks, and preserved failed attempts.

One genomic shuffle exists. All new specificity/correspondence results are descriptive; candidate-subsampling ranges are not genomic confidence intervals or P values. No new model training, inference, or expensive cluster computation was launched.

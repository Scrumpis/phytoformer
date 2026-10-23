# Commands actually executed

Repository working directory; existing `/mnt/home/john7932/anaconda3/envs/enformer/bin/python`. No environment changes, downloads, inference, training, or Slurm submission.

1. Read `PUBLICATION_STATUS.md`, `PUBLICATION_AUDIT.md`, `PUBLICATION_PATHS.local.yaml`, canonical manifest, frozen Fig1 claims audit, original inference/canonical preparation, genomic null and historical classification/permutation code.
2. `python -m unittest discover -s revalidation/fig1_donor_structure_20261022 -p test_analysis.py -v`: 5 PASS.
3. `OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 python -u revalidation/fig1_donor_structure_20261022/analysis.py --out revalidation/fig1_donor_structure_20261022/results_v1 --draws 1000`: STOPPED by source identity assertion. Original inference matrix differs from canonical recomputed matrix; empty attempt preserved. Switched comparison to exact canonical v7 matrix, without changing any input.
4. Same analysis command with `results_v2`, stdout/stderr in `execution_v2.log`: exit 0. All historical statistics reproduced, 1,000 balanced draws per K, 48 independent correlation pairs checked. Only 2 CPU BLAS threads used. This reuses matrices, with no full matrix recomputation.
5. `MPLCONFIGDIR=/tmp/fig1_donor_structure_mpl XDG_CACHE_HOME=/tmp/fig1_donor_structure_cache python .../figures.py --source .../results_v2 --out .../figures_v1`: STOPPED while drawing central percentile ranges as asymmetric errors around means. A mean can lie outside a central percentile interval (including floating-point boundary effects). Partial S1 preserved. Corrected to draw actual interval endpoints separately; `figures_v2` succeeded. Raw negative-color-limit correction produced final `figures_v3`, exit 0. All attempt logs preserved.
6. `OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 python -u .../robustness.py --source .../results_v2 --out .../robustness_v1 > .../robustness_v1.log 2>&1`: exit 0, saved prediction arrays only; leave-one-window calculations verified against pooled matrix.
7. `python -m unittest discover -s revalidation/fig1_donor_structure_20261022 -p 'test_*.py' -v`: 7 PASS (including 2 independent window-moment tests).
8. `python .../report.py`: first report `REPORT.md`, then readable final `REPORT_final.md`; original report retained. Exact test window inventory extracted/hash checked from canonical BED.
9. `python -B manuscript/figure1_canonical_20261004/verify_freeze.py`: PASS, original artwork/package hashes, observed/shuffled maxima and 176 assay records.
10. `pdffonts` on all three final PDFs: embedded subset ArialMT, CID TrueType, Unicode. Final PNGs visually inspected; vector SVG/PDF generated directly by Matplotlib, no raster panels.

11. Final `validate.py` initially rejected raster images embedded by Matplotlib imshow/colorbar in v3. Replaced with vector pcolormesh and vector colorbar cells; rendered `figures_v4`. Tables and scientific values unchanged. Updated final report is `REPORT_final_v2.md`; earlier reports are preserved. Final validation checks no raster SVG objects and all numeric/source contracts.

Final validation commands and outcomes are recorded in `validation.json` and `PUBLICATION_STATUS.md`. All executable source files and final output hashes are preserved in `PACKAGE_MANIFEST.json`/`code_snapshot/`. Analysis seed and versions are in `results_v2/provenance.json`; plotting source hashes and font identity are in `figures_v4/figure_provenance.json`.

For a new rerun, use **fresh** output directories; scripts refuse existing destinations. Edit source output defaults in the report/validation scripts for a separately named rerun. Do not rerun original audit-script main functions, which write historical directories.

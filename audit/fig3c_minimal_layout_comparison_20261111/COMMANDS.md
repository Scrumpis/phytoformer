# Executed rendering/verification commands

Repository `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer`.
Branch/base `main` / `95bc08f3c57e5b446d7565416c06c3cc6633a52c`.

Native preflight:

```
python -B analysis_records/20261022/verify_record.py
python -B tools/validate_repository_structure.py
sha256sum /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif
```

PASS72reviewed files; PASS2083relocated hashes/958local not requested/33caches excluded.
Fresh SIF SHA256c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c.
Inspected actual score/label code and independent audit before drawing; no evaluator rerun.

Exact SIF prefix:

```
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u
```

Suffixes/redirections, all exit0:

```
audit/fig3c_minimal_layout_comparison_20261111/code/build.py > audit/fig3c_minimal_layout_comparison_20261111/logs/build.log 2>&1
audit/fig3c_minimal_layout_comparison_20261111/code/build.py > audit/fig3c_minimal_layout_comparison_20261111/logs/build_final.log 2>&1
audit/fig3c_minimal_layout_comparison_20261111/code/build.py > audit/fig3c_minimal_layout_comparison_20261111/logs/build_minimal.log 2>&1
audit/fig3c_minimal_layout_comparison_20261111/code/verify.py > audit/fig3c_minimal_layout_comparison_20261111/logs/verify.log 2>&1
audit/fig3c_minimal_layout_comparison_20261111/code/rebuild_check.py > audit/fig3c_minimal_layout_comparison_20261111/logs/rebuild_check.log 2>&1
audit/fig3c_minimal_layout_comparison_20261111/code/finalize.py > audit/fig3c_minimal_layout_comparison_20261111/logs/finalize.log 2>&1
```

Initial A/B designs were rendered and inspected at print size. Initial outputs/code/logs are
preserved under attempts/initial_labels/. Redundant labels were then removed; that intermediate
code/SVG-only pass is preserved under attempts/intermediate_labels/. The final pass replaces
remaining exon cartoons with simple gene spans. All changes are presentation only; AP and
fictional illustrative signals/score order unchanged. No failed runs or scientific optimization.

Same SIF prefix with `python -c` recorded logs/environment.log:

```
python -c 'import sys,numpy,matplotlib,fontTools; print(sys.version); print("numpy",numpy.__version__); print("matplotlib",matplotlib.__version__); print("fontTools",fontTools.__version__)'
```

Python3.10.12,NumPy1.26.4,Matplotlib3.10.0,fontTools4.63.0. CPU only, no new environment,
installation, scientific-host fallback, model or data evaluation.

Documented secondary native export/Poppler inspection (all exit0):

```
FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf PYTHONDONTWRITEBYTECODE=1 python -B audit/fig3c_minimal_layout_comparison_20261111/code/render.py > audit/fig3c_minimal_layout_comparison_20261111/logs/render.log 2>&1
python -B audit/fig3c_minimal_layout_comparison_20261111/code/inspect_pdf.py --rasters > audit/fig3c_minimal_layout_comparison_20261111/logs/pdf_inspection.log 2>&1
FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf PYTHONDONTWRITEBYTECODE=1 python -B audit/fig3c_minimal_layout_comparison_20261111/code/render.py > audit/fig3c_minimal_layout_comparison_20261111/logs/render_final.log 2>&1
python -B audit/fig3c_minimal_layout_comparison_20261111/code/inspect_pdf.py --rasters > audit/fig3c_minimal_layout_comparison_20261111/logs/pdf_inspection_final.log 2>&1
python -B audit/fig3c_minimal_layout_comparison_20261111/code/select.py B > audit/fig3c_minimal_layout_comparison_20261111/logs/selection.log 2>&1
```

Initial and final actual-PDF72dpi cropped A/B previews and full450dpi figures were viewed.
Final selection occurred after visual A/B comparison; selected files are byte-identical B copies.
Native document inspection retains raw metadata bytes and escaped invalid Cairo subset aliases.
Actual glyph contours, not aliases, establish Arial identity. Finalize ran after vector and actual
PDF checks, verifying all4PDF fonts and outside-c150dpi pixels plus nine prior package seals.

Checks:8AP/reference values per layout, exact latest a/b objects/173subtrees, zero outside-c
450dpiPNG/150dpiPDF pixel changes, no text collisions/clipping, all new fonts≥5.2pt, no peak
row/annotation bands/exon cartoons/extra method labels, actual positive/negative criterion in
fictional geometry, negative mean above positive, no predicted-positive decision rule. All4final
SVGs reproduce byte-for-byte. No AP or scientific metric was recomputed from underlying data.

The new SHA256SUMS uses content, not timestamps. Local progress commit follows existing user
authorization, scoped to this package,docs/FIG3_WORKING_STATE.md and PUBLICATION_STATUS.md.
Check staged paths/size and `git diff --cached --check`, then commit message
`Simplify Fig3c and select stacked assay layout`. No push or manuscript-artwork promotion.

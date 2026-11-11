# Executed commands and verification boundaries

Repository `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer`.
Branch/base `main` / `a7dbee5` (full base identity in verification/BASE_GIT.txt).

Required native preflight:

```
python -B analysis_records/20261022/verify_record.py
python -B tools/validate_repository_structure.py
sha256sum /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif
```

PASS72reviewed files; PASS2083relocated hashes/958local not requested/33caches excluded.
Fresh SIF SHA256c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c.
Read current project instructions, independent audit REPORT/METHODS and actual score/label code.

Scientific/drawing prefix:

```
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u
```

Suffixes/redirections, all exit0:

```
audit/fig3c_PR_AP_candidates_20261111/code/recompute.py > audit/fig3c_PR_AP_candidates_20261111/logs/recompute.log 2>&1
audit/fig3c_PR_AP_candidates_20261111/code/plot.py > audit/fig3c_PR_AP_candidates_20261111/logs/plot.log 2>&1
audit/fig3c_PR_AP_candidates_20261111/code/plot.py > audit/fig3c_PR_AP_candidates_20261111/logs/plot_final.log 2>&1
audit/fig3c_PR_AP_candidates_20261111/code/verify_figures.py > audit/fig3c_PR_AP_candidates_20261111/logs/verify_figures.log 2>&1
audit/fig3c_PR_AP_candidates_20261111/code/verify_figures.py > audit/fig3c_PR_AP_candidates_20261111/logs/verify_figures_final.log 2>&1
audit/fig3c_PR_AP_candidates_20261111/code/rebuild_check.py > audit/fig3c_PR_AP_candidates_20261111/logs/rebuild_check.log 2>&1
audit/fig3c_PR_AP_candidates_20261111/code/finalize.py > audit/fig3c_PR_AP_candidates_20261111/logs/finalize.log 2>&1
```

Input-shape inspection used the same SIF with python -c and np.load headers/shapes only;
logs/input_shapes.log. Exact raw matrices were copied before computation. SourceAP tables enter
only to compare freshly computed statistics, never as the value-generation source. No old
metric functions imported. Checks cover every channel/control, score ties, positive orientation,
full raw sklearn PR equivalence, independent rank-based AUROC, all units/labels/exclusions and
equal source-group weighting. AP means/step integrals match to2e-12. No new inference, labels,
score calibration, window search, control fitting, threshold optimization, GPU or job.

Version probe used the same SIF prefix with python -c, redirected to logs/environment.log:

```
python -c 'import sys,numpy,scipy,sklearn,matplotlib,fontTools; print(sys.version); print("numpy",numpy.__version__); print("scipy",scipy.__version__); print("sklearn",sklearn.__version__); print("matplotlib",matplotlib.__version__); print("fontTools",fontTools.__version__)'
```

Python3.10.12,NumPy1.26.4,SciPy1.15.2,sklearn1.7.2,Matplotlib3.10.0,fontTools4.63.0.
The native report generator only formats already computed JSON/TSV values:

```
python -B audit/fig3c_PR_AP_candidates_20261111/code/write_report.py > audit/fig3c_PR_AP_candidates_20261111/logs/write_report.log 2>&1
```

Documented native secondary rendering/inspection:

```
FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf PYTHONDONTWRITEBYTECODE=1 python -B audit/fig3c_PR_AP_candidates_20261111/code/render.py > audit/fig3c_PR_AP_candidates_20261111/logs/render.log 2>&1
FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf PYTHONDONTWRITEBYTECODE=1 python -B audit/fig3c_PR_AP_candidates_20261111/code/render.py > audit/fig3c_PR_AP_candidates_20261111/logs/render_final.log 2>&1
python -B audit/fig3c_PR_AP_candidates_20261111/code/inspect_pdf.py --rasters > audit/fig3c_PR_AP_candidates_20261111/logs/pdf_inspection.log 2>&1
python -B audit/fig3c_PR_AP_candidates_20261111/code/inspect_pdf.py > audit/fig3c_PR_AP_candidates_20261111/logs/pdf_inspection_data_driven.log 2>&1
```

All exit0. First render/code/logs/metadata were preserved under attempts/initial_layout before
redrawing. Only the AP guide length changed to avoid crossing the H3K27me3 control number.
The figure verifier's per-variant record lists were then isolated; previous record/code retained
under attempts/verification_record. PDF expected-label checks now read recomputed SUMMARY,
with earlier inspector retained under attempts/inspection_expected_values. No metrics/artwork
changed in those diagnostic record corrections. There were no failed runs.

Poppler inspector retains raw metadata bytes and escaped invalid native Cairo subset aliases;
pdfinfo,pdffonts,pdfimages -list,pdftotext and pdftoppm provide document/72dpi print/150dpi
comparison checks. Font proof uses actual embedded contours versus repository Arial, not
subset aliases. All6PDFs match; images are vectors with extractable numbers. Rendering and
inspection perform no scientific computation and use the original Fontconfig.

Visual review inspected standalone89mm PR/AP, actual-PDF72dpi standalone and both full
composites, plus450dpi detail. Source/data/layout verification PASS: all8original metrics to
machine rounding, true per-output raw curves, exact rendered AP-staircase functions/areas,
no new exclusion/group loss, no text collision/clipping,≥5pt, no schematics/extra controls.
Both full composites preserve every a/b object and have zero outside-c differences at
450dpiPNG/150dpiPDF. AP c is compact/recentered only; whole canvas unchanged. Standalones
89mm, composites remain180×166mm to preserve existing a/b. All6SVG bytes reproduce in/tmp.

Ten protected seals PASS: v26(28files),lollipop(74),independent audit(110),v22(21),AP/enrichment(68),
workflow(94),smooth mini-schematics(52),track refinement(65),paired tracks(68),minimal comparison(172).
No original output or manuscript is overwritten. New SHA256SUMS is timestamp independent.
Local progress commit follows standing user authorization, scoped only this package, mutable
resume/status records; staged scope/whitespace checked before message
`Add independently verified minimal PR and AP Fig3c candidates`. User retains push. No main
figure is replaced/promoted. The recommendation is AP; both candidates remain for review.

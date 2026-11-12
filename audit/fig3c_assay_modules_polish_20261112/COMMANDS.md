# Executed figure-layout commands

Repository `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer`; branch/base `main` / `6155d39` (full identity in verification/BASE_GIT.txt).

Native documented preflight:

```bash
python -B analysis_records/20261022/verify_record.py
python -B tools/validate_repository_structure.py
sha256sum /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif
```

PASS72reviewedrecords/2083relocatedhashes(958localartifactsnotrequested,33cachesexcluded). Image SHA256 `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c` matches the documented workflow image. These structural checks are not biological reproduction.

All commands below exit0:

```bash
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_assay_modules_polish_20261112/code/build.py > audit/fig3c_assay_modules_polish_20261112/logs/build_initial.log 2>&1

FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf PYTHONDONTWRITEBYTECODE=1 python -B audit/fig3c_assay_modules_polish_20261112/code/render.py > audit/fig3c_assay_modules_polish_20261112/logs/render_initial.log 2>&1

python -B audit/fig3c_assay_modules_polish_20261112/code/inspect_pdf.py --rasters > audit/fig3c_assay_modules_polish_20261112/logs/pdf_inspection.log 2>&1

singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_assay_modules_polish_20261112/code/verify.py > audit/fig3c_assay_modules_polish_20261112/logs/verification_initial.log 2>&1

singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_assay_modules_polish_20261112/code/typography_report.py > audit/fig3c_assay_modules_polish_20261112/logs/typography_report.log 2>&1
```

PASS twoSVG/twoPDF/two450dpiPNG exports, actual-PDF72/150dpi rasters/document checks, unchanged font sizes/theme roles, enlarged identical illustrative traces/gene coordinates, module geometry, all full-precision/displayed values, SVG rebuilds, embedded Arial identity and a/b preservation. Native Fontconfig+librsvg/Cairo and Poppler are the established secondary presentation route, not a native scientific fallback. No scientific evaluation, new model/example selection, inference, raw mapping/peak calling, fitting, GPU/job, install, manuscript edit or main-artwork promotion.

Existing renderer refactor recorded in source_data/RENDERER_UPDATE.diff. Actual full450dpiPNG, cropped450dpiPNG and full72dpiPDF print raster visually inspected. No spacing/overlap/clipping issue requiring another render; initial exports retained as final candidate. Same scientific inputs and caption as preceding candidate.

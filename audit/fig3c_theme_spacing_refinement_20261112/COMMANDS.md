# Execution record

Repository root `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer`; branch/base `main` / `64c7699` (full in `verification/BASE_GIT.txt`).

Native documented preflight:

```bash
python -B analysis_records/20261022/verify_record.py
python -B tools/validate_repository_structure.py
sha256sum /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif
```

PASS72reviewedfiles/2083relocatedhashes(958localartifactsnotrequested,33cachesexcluded). Image matches SHA256 `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`. Structural checks do not reproduce biological measurements.

All commands below completed with exit0:

```bash
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_theme_spacing_refinement_20261112/code/build.py > audit/fig3c_theme_spacing_refinement_20261112/logs/build_initial.log 2>&1

FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf PYTHONDONTWRITEBYTECODE=1 python -B audit/fig3c_theme_spacing_refinement_20261112/code/render.py > audit/fig3c_theme_spacing_refinement_20261112/logs/render_initial.log 2>&1

python -B audit/fig3c_theme_spacing_refinement_20261112/code/inspect_pdf.py --rasters > audit/fig3c_theme_spacing_refinement_20261112/logs/pdf_inspection.log 2>&1

singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_theme_spacing_refinement_20261112/code/verify.py > audit/fig3c_theme_spacing_refinement_20261112/logs/verification_initial.log 2>&1

singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_theme_spacing_refinement_20261112/code/typography_report.py > audit/fig3c_theme_spacing_refinement_20261112/logs/typography_report.log 2>&1
```

PASS twoSVG/twoPDF/two450dpiPNG exports, shared-theme role extraction/comparison, layout/value/font/geometry preservation and exact SVG rebuilds. Actual-PDF72/150dpi rasters and document checks PASS. Native Fontconfig+librsvg/Cairo and Poppler are the documented secondary presentation route; no native scientific fallback or new environment. No scientific recomputation, baseline construction, inference, fitting, mapping/peak calling, GPU/Slurm or dependency installation.

Native text/file reads inspected the actual shared `plots/fig1_theme.R` and retained assembled SVG. Visual review covered full450dpiPNG, cropped450dpiPNG and full actual-PDF72dpi publication-size raster. Initial render retained as final candidate; no failed run or discarded styling attempt.

# Executed commands

Repository `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer`; branch/base `main` / `24cc5f5` (full identity in verification/BASE_GIT.txt).

Native documented structural/image preflight:

```bash
python -B analysis_records/20261022/verify_record.py
python -B tools/validate_repository_structure.py
sha256sum /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif
```

PASS72reviewedrecords/2083relocatedhashes(958localartifactsnotrequested,33cachesexcluded). SIF SHA256 `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c` matches the documented image. These checks do not regenerate scientific measurements.

All following commands exit0:

```bash
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_direct_rows_final_20261112/code/build.py > audit/fig3c_direct_rows_final_20261112/logs/build_initial.log 2>&1

FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf PYTHONDONTWRITEBYTECODE=1 python -B audit/fig3c_direct_rows_final_20261112/code/render.py > audit/fig3c_direct_rows_final_20261112/logs/render_initial.log 2>&1

python -B audit/fig3c_direct_rows_final_20261112/code/inspect_pdf.py --rasters > audit/fig3c_direct_rows_final_20261112/logs/pdf_inspection.log 2>&1

singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_direct_rows_final_20261112/code/uncertainty_review.py > audit/fig3c_direct_rows_final_20261112/logs/uncertainty_review.log 2>&1

singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_direct_rows_final_20261112/code/verify.py > audit/fig3c_direct_rows_final_20261112/logs/verification_initial.log 2>&1
```

PASS twoSVG/twoPDF/two450dpiPNG exports; actual-PDF72/150dpi rasters and metadata; metadata-only review of group/recipient units; full graphical preservation/value/scale/theme/absence-of-errorbars checks. The uncertainty and figure-verification commands were executed sequentially with `&&`. Native Fontconfig+librsvg/Cairo and Poppler are the established secondary presentation route, not scientific-host substitutions. No metric recalculation, new statistical interval/resampling, inference, raw processing, fitting, GPU/Slurm, installation or manuscript edit.

Full450dpiPNG, cropped450dpiPNG and full actual-PDF72dpi print raster visually inspected. No overlap/clipping or necessary spacing correction; initial exports are final candidate exports. Source renderer update is recorded in a zero-context unified diff, preserving previous source/artwork.

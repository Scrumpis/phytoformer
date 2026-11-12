# Executed commands

Repository root `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer`; branch/base `main` / `b326b59` (full base in verification/BASE_GIT.txt).

Native preflight:

```bash
python -B analysis_records/20261022/verify_record.py
python -B tools/validate_repository_structure.py
sha256sum /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif
```

PASS72reviewedrecords;2083relocatedhashes(958localartifactsnotrequested,33cachesexcluded). SIF identity matches `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`. These are structural/image checks, not fresh end-to-end biological verification.

```bash
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_final_alignment_baseline_check_20261112/code/baseline_check.py > audit/fig3c_final_alignment_baseline_check_20261112/logs/baseline_check.log 2>&1

singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_final_alignment_baseline_check_20261112/code/build.py > audit/fig3c_final_alignment_baseline_check_20261112/logs/build.log 2>&1

FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf PYTHONDONTWRITEBYTECODE=1 python -B audit/fig3c_final_alignment_baseline_check_20261112/code/render.py > audit/fig3c_final_alignment_baseline_check_20261112/logs/render.log 2>&1

python -B audit/fig3c_final_alignment_baseline_check_20261112/code/inspect_pdf.py --rasters > audit/fig3c_final_alignment_baseline_check_20261112/logs/pdf_inspection.log 2>&1

singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_final_alignment_baseline_check_20261112/code/verify.py > audit/fig3c_final_alignment_baseline_check_20261112/logs/verification.log 2>&1
```

All exit0. Targeted control-AP calculation agrees with previous values to machine precision and independently with scikit-learn within2e-12. No statistical output is changed. Build/native Fontconfig+librsvg/Cairo export produce twoSVGs/twoPDFs/two450dpiPNGs. Native Poppler inspection and actual-PDF72/150dpi rasters PASS; layout checks validate only requested edits and unchanged a/b. All native export/inspection stages are the documented secondary presentation route, not a scientific-host fallback. No dependency installation, GPU/Slurm or raw preprocessing.

Full450dpiPNG, cropped450dpiPNG and full actual-PDF72dpi publication-size raster visually inspected for alignment and readability. The legend is closer to its quantitative result without overlapping the heading; b/c axis titles align; no further correction is needed. Runtime versions are recorded by the verifier. Previous artifacts/records and the manuscript remain unchanged.

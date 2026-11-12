# Execution record

Working directory: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer`.
Branch/base: `main` / `5f43df5`; full identity is in `verification/BASE_GIT.txt`.

Native documented preflight, observed in tool transcript:

```bash
python -B analysis_records/20261022/verify_record.py
python -B tools/validate_repository_structure.py
sha256sum /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif
```

PASS72reviewedfiles/2083relocatedhashes(958localnotrequested,33cachesexcluded). SIF SHA256 `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c` matches the documented image. Structural checks are not biological validation.

All following commands completed with exit0:

```bash
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_AP_hierarchy_refinement_20261112/code/build.py > audit/fig3c_AP_hierarchy_refinement_20261112/logs/build_initial.log 2>&1

FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf PYTHONDONTWRITEBYTECODE=1 python -B audit/fig3c_AP_hierarchy_refinement_20261112/code/render.py > audit/fig3c_AP_hierarchy_refinement_20261112/logs/render_initial.log 2>&1

python -B audit/fig3c_AP_hierarchy_refinement_20261112/code/inspect_pdf.py --rasters > audit/fig3c_AP_hierarchy_refinement_20261112/logs/pdf_inspection.log 2>&1

singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_AP_hierarchy_refinement_20261112/code/verify.py > audit/fig3c_AP_hierarchy_refinement_20261112/logs/verification.log 2>&1
```

PASS build/export of two SVGs, two PDFs and two450dpiPNGs; actual-PDF document/raster checks and all layout/value/preservation checks. Python3.10.12/NumPy1.26.4/Matplotlib3.10.0 recorded by verifier. Fontconfig+librsvg/Cairo export and Poppler are the existing documented native secondary presentation route, not a native scientific fallback. No installations, inference, GPU/Slurm, scientific recomputation or underlying-result changes.

Full450dpiPNG, cropped450dpiPNG and full actual-PDF72dpi print raster visually inspected. No clipping, unreadable overlapping text or necessary spacing correction found. Initial exports are final candidate exports; no failed attempt or numerical discrepancy.

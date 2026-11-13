# Execution record

Repository `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer`; branch/base `main` / `462d1af` (full in verification/BASE_GIT.txt).

Native documented preflight:

```bash
python -B analysis_records/20261022/verify_record.py
python -B tools/validate_repository_structure.py
sha256sum /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif
```

PASS72reviewedrecords/2083relocatedhashes(958localartifactsnotrequested,33cachesexcluded). Image SHA256 `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c` matches the documented workflow SIF. Structural checks are not scientific re-evaluation.

Initial build used the same container prefix below, writing logs/build_initial.log; it exited1 at a guard before artwork because the first word-based axis selector also found inline supporting annotations. Preserved attempts/initial_axis_selector/ contains that helper revision and log. A subsequent initial native render call found zeroSVGs and wrote no figure; logs/render_initial.log is not treated as successful figure export. The selector was narrowed to rotated group titles plus named axis titles.

Final successful commands, all exit0:

```bash
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_anchor_spacing_final_20261112/code/build.py > audit/fig3c_anchor_spacing_final_20261112/logs/build_final.log 2>&1

FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf PYTHONDONTWRITEBYTECODE=1 python -B audit/fig3c_anchor_spacing_final_20261112/code/render.py > audit/fig3c_anchor_spacing_final_20261112/logs/render_final.log 2>&1

python -B audit/fig3c_anchor_spacing_final_20261112/code/inspect_pdf.py --rasters > audit/fig3c_anchor_spacing_final_20261112/logs/pdf_inspection.log 2>&1

singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_anchor_spacing_final_20261112/code/verify.py > audit/fig3c_anchor_spacing_final_20261112/logs/verification.log 2>&1
```

PASS twoSVG/twoPDF/two450dpiPNG exports, actual-PDF72/150dpi rasters/document checks, fixed anchors, hierarchy/spacing, scoped a/b font normalization, preserved scientific values/shapes and exact SVG rebuilds. Native Fontconfig+librsvg/Cairo and Poppler are the documented secondary presentation route, not a scientific-host fallback. No metrics recomputed, new intervals, inference, raw processing, fitting, GPU/Slurm, install or manuscript edit.

Full450dpiPNG, cropped450dpiPNG and actual-PDF72dpi print composite visually inspected. No further render adjustment needed after the selector fix. Initial failed guard and empty export are preserved; final outputs alone are the delivered candidate.

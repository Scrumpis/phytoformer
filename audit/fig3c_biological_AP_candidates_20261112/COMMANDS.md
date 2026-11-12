# Executed commands and runtime boundaries

Working directory: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer`.
Branch/base: `main` / `7a9ac2c` (full identity in `verification/BASE_GIT.txt`).
All commands below completed with exit 0. No scientific computation was moved to the host.

Preflight (native documented structural checks, not biological tests):

```bash
python -B analysis_records/20261022/verify_record.py
python -B tools/validate_repository_structure.py
sha256sum /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif
```

PASS: 72 reviewed files; 2,083 relocated hashes (958 local artifacts not requested; 33 regenerable caches excluded). SIF SHA256 `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c` matches the documented Enformer image. These preflight outputs were observed directly in the tool transcript.

```bash
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_biological_AP_candidates_20261112/code/build.py > audit/fig3c_biological_AP_candidates_20261112/logs/build_initial.log 2>&1

FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf PYTHONDONTWRITEBYTECODE=1 python -B audit/fig3c_biological_AP_candidates_20261112/code/render.py > audit/fig3c_biological_AP_candidates_20261112/logs/render_initial.log 2>&1

python -B audit/fig3c_biological_AP_candidates_20261112/code/inspect_pdf.py --rasters > audit/fig3c_biological_AP_candidates_20261112/logs/pdf_inspection.log 2>&1

singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_biological_AP_candidates_20261112/code/verify.py > audit/fig3c_biological_AP_candidates_20261112/logs/verification.log 2>&1
```

PASS build/render of four SVGs, four PDFs, four 450-dpi PNGs. Native Poppler inspection/rasterization PASS; container layout/data/font/rebuild/preservation checks PASS. Final check records Python 3.10.12, NumPy 1.26.4, Matplotlib 3.10.0. Current image executes this bounded CPU presentation task; repository-wide container release reconciliation remains outside this task. No GPU, Slurm job, dependency installation or new scientific analysis.

Visually inspected both standalone 450-dpi PNGs, both complete actual-PDF 72-dpi publication-size rasters, and full C1 450-dpi output. Both designs use identical statistics; recommendation is based on annotation readability, not effect size. No extra layout iterations or discarded numerical outputs.

# Executed commands and outcomes

Repository root is the working directory for all commands. Native standard-library
file/hash/XML documentation work and documented native librsvg/Cairo export are
allowed secondary routes; layout construction/font verification use the exact SIF.

SIF: `/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif`

SHA256: `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`

Preflight: `python -B analysis_records/20261022/verify_record.py` PASS72reviewed;
`python -B tools/validate_repository_structure.py` PASS2083hashes,
958local artifacts not requested,33caches excluded. Fresh SIF hash verified.

Final SVG generation (exit0):

```sh
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_micro_polish_20261112/code/build.py > audit/fig3c_micro_polish_20261112/logs/build_final.log 2>&1
```

Final native export (exit0), no scientific computation:

```sh
FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf PYTHONDONTWRITEBYTECODE=1 python -B audit/fig3c_micro_polish_20261112/code/render.py > audit/fig3c_micro_polish_20261112/logs/render_final.log 2>&1
python -B audit/fig3c_micro_polish_20261112/code/inspect_pdf.py --rasters > audit/fig3c_micro_polish_20261112/logs/pdf_inspection.log 2>&1
```

Both exit0, including actual PDF text/font/page inspection and72/150dpi rasters.
Final targeted checks (both exit0):

```sh
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_micro_polish_20261112/code/verify.py > audit/fig3c_micro_polish_20261112/logs/verification.log 2>&1
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_micro_polish_20261112/code/rebuild_check.py > audit/fig3c_micro_polish_20261112/logs/rebuild_check.log 2>&1
```

The latter executes the final exact code into a temporary output tree and compares
both SVGs byte-for-byte, including the corrected final status-string wording.
It leaves retained figures untouched. Superseded optical b-label attempt preserved
under attempts/, never delivered as final. No statistical/model/data computation.

After documentation, seal (native standard-library hashes):

```sh
python -B audit/fig3c_micro_polish_20261112/code/seal.py
python -B audit/fig3c_micro_polish_20261112/code/seal.py --verify
```

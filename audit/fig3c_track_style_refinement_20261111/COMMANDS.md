# Execution record

Repository root: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer`.
Branch/base: `main` / `5fddf59ebc576b5680da8a4490782af83dfeee67`.

Native preflight commands:

```
python -B analysis_records/20261022/verify_record.py
python -B tools/validate_repository_structure.py
sha256sum /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif
```

PASS72reviewed records; PASS2083relocated hashes/958local artifacts not requested/33caches
excluded. Fresh SIF SHA256c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c.
These are structural/identity checks, not new biological verification.

Exact container prefix:

```
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u
```

Executed suffixes (all exit0):

```
audit/fig3c_track_style_refinement_20261111/code/build.py > audit/fig3c_track_style_refinement_20261111/logs/build.log 2>&1
audit/fig3c_track_style_refinement_20261111/code/build.py > audit/fig3c_track_style_refinement_20261111/logs/build_final.log 2>&1
audit/fig3c_track_style_refinement_20261111/code/verify.py > audit/fig3c_track_style_refinement_20261111/logs/verify.log 2>&1
audit/fig3c_track_style_refinement_20261111/code/rebuild_check.py > audit/fig3c_track_style_refinement_20261111/logs/rebuild_check.log 2>&1
audit/fig3c_track_style_refinement_20261111/code/finalize.py > audit/fig3c_track_style_refinement_20261111/logs/finalize.log 2>&1
```

Before the second build, the first new render/code/logs were preserved under
attempts/initial_texture/. Only the illustrative texture gained short-range correlation;
values, scientific definitions and AP layout were unchanged. No failed run or old-directory output.
Rebuild uses disposable/tmpdirectories and compares both final SVG bytes exactly.

The same SIF prefix with `python -c` recorded logs/environment.log using:

```
python -c 'import sys,numpy,matplotlib,fontTools; print(sys.version); print("numpy",numpy.__version__); print("matplotlib",matplotlib.__version__); print("fontTools",fontTools.__version__)'
```

Python3.10.12,NumPy1.26.4,Matplotlib3.10.0,fontTools4.63.0. CPU only, no installation or
scientific host fallback. No model evaluation, label change, metric calculation or optimization.

Documented secondary native export and Poppler inspection:

```
FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf PYTHONDONTWRITEBYTECODE=1 python -B audit/fig3c_track_style_refinement_20261111/code/render.py > audit/fig3c_track_style_refinement_20261111/logs/render.log 2>&1
FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf PYTHONDONTWRITEBYTECODE=1 python -B audit/fig3c_track_style_refinement_20261111/code/render.py > audit/fig3c_track_style_refinement_20261111/logs/render_final.log 2>&1
python -B audit/fig3c_track_style_refinement_20261111/code/inspect_pdf.py --rasters > audit/fig3c_track_style_refinement_20261111/logs/pdf_inspection.log 2>&1
```

All exit0. The first render is retained under attempts/. The inspector invokes pdfinfo,pdffonts,
pdfimages -list,pdftotext -layout and pdftoppm for actual72dpi final-width and150dpi comparison
rasters; no scientific computation. Finalize ran after both numerical-layout verification and
actual-PDF inspection completed. It matches embedded glyph contours with repository Arial,
checks outside-c PDF pixels and seven prior source-package seals. The native subset-font-alias
quirk is inherited, not font substitution. PDF values remain extractable; SVG text editable.

Visual review used actual verification/Fig3_print72.png and final full/standalone450dpiPNG.
Figure remains180×166mm, with exact original frame/c slot/tag/a-b geometry. Content is compacted
inside c: internal AP axis/title now226/248.16pt; extra lower space remains white. No canvas
crop/expansion or a/b movement is used to mask that design tradeoff.

Final PASS:8AP/ref values/geometry, narrow interval bands and exact boundary coordinates,
32pt AP row spacing, no text collision/clipping, minimum5.2pt type, unchanged158characters,
173unchanged a/b subtrees, zero outside-c450dpiPNG/150dpiPDF pixel changes, exact fonts,
both SVGs byte-reproducible. Seven protected seals: v26(28),lollipop(74),independent audit(110),
v22(21),AP/enrichment(68),workflow(94),preceding smooth mini-schematics(52).

Local progress checkpoint follows the user's earlier authorization for the agent to handle commits
and the user to push. Scope only this new package, docs/FIG3_WORKING_STATE.md and
PUBLICATION_STATUS.md. Check staged paths/sizes and `git diff --cached --check` before
`git commit -m "Refine Fig3c track styling and compact AP spacing"`. No push, selected-figure
promotion or manuscript edit. Git records the new commit identity without a circular sealed self-hash.

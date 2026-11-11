# Executed commands and boundaries

Repository root `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer`.
Branch/base `main` / `0d72d92ec4fffe97da344f5967dd8f4473d70b4d`.
New-only candidate package plus mutable resume/publication logs. No historical artifact,
scientific input/output, manuscript or selected-figure designation is overwritten.

## Preflight (native structural checks)

```
python -B analysis_records/20261022/verify_record.py
python -B tools/validate_repository_structure.py
sha256sum /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif
```

PASS72reviewed files; PASS2,083relocated hashes/958local artifacts not requested/33caches
excluded. Fresh SIF SHA256`c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`.
Hashes prove identity, not correctness. Actual score and label construction was read before
plotting; no biological evaluation was rerun.

## Container layout computation and verification

Exact prefix:

```
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u
```

Executed suffixes/redirections (all exit0):

```
audit/fig3c_genomic_minischematics_AP_20261111/code/build.py > audit/fig3c_genomic_minischematics_AP_20261111/logs/build.log 2>&1
audit/fig3c_genomic_minischematics_AP_20261111/code/verify.py > audit/fig3c_genomic_minischematics_AP_20261111/logs/verify.log 2>&1
audit/fig3c_genomic_minischematics_AP_20261111/code/rebuild_check.py > audit/fig3c_genomic_minischematics_AP_20261111/logs/rebuild_check.log 2>&1
audit/fig3c_genomic_minischematics_AP_20261111/code/finalize.py > audit/fig3c_genomic_minischematics_AP_20261111/logs/finalize.log 2>&1
```

Verification and PDF raster inspection are independent and ran after export. Finalize ran after
both were complete. Rebuild uses a disposable/tmpdirectory and compares both delivered SVG
byte hashes. No existing figure is regenerated in place. There were no failed runs or scientific
parameter changes. Draft code was corrected before its first execution; the first rendered layout
is the delivered layout, visually inspected before finalization.

The same container prefix, replacing `python -u` with the following, recorded logs/environment.log:

```
python -c 'import sys,numpy,matplotlib,fontTools; print(sys.version); print("numpy",numpy.__version__); print("matplotlib",matplotlib.__version__); print("fontTools",fontTools.__version__)'
```

Python3.10.12,NumPy1.26.4,Matplotlib3.10.0,fontTools4.63.0. CPU only, approved direct
container execution; no host scientific fallback, training, inference, peak calling or new metrics.

## Native export and actual-document inspection

The documented secondary Figure3 export route, using the original Fontconfig file:

```
FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf PYTHONDONTWRITEBYTECODE=1 python -B audit/fig3c_genomic_minischematics_AP_20261111/code/render.py > audit/fig3c_genomic_minischematics_AP_20261111/logs/render.log 2>&1
python -B audit/fig3c_genomic_minischematics_AP_20261111/code/inspect_pdf.py --rasters > audit/fig3c_genomic_minischematics_AP_20261111/logs/pdf_inspection.log 2>&1
```

Both exit0. Native librsvg/Cairo renders existing vector content without scientific computation.
PDF inspection invokes pdfinfo,pdffonts,pdfimages -list,pdftotext -layout and pdftoppm via the
recorded code. It generates actual72dpi final-width previews and150dpi comparison rasters.
Both PDFs expose all AP values as extractable text and contain no raster images. Cairo1.17.8
font aliases inherit the original naming quirk; finalization verifies actual embedded glyph
contours against repository Arial/Bold, independently of aliases.

Visual review inspected `figures/Fig3c.png`, full450dpiPNG and
`verification/Fig3_print72.png` (actual PDF at exact180×166mm canvas). The original
v22 signal-threshold schematic was inspected for filled-signal style only. The new drawings
are illustrative, not selected experimental examples, and contain no threshold or workflow.

## Final preservation and local progress checkpoint

All8AP/reference values and geometry pass;173a/b subtrees and exact c slot/tag unchanged;
zero outside-c pixel differences at450dpiPNG/150dpiPDF. Minimum new type5.7pt and no
text collision/clipping. Six seals pass: v26(28files),prior lollipop(74),independent audit(110),
frozen v22(21),AP/enrichment candidate(68),preceding regional workflow candidate(94).
The new SHA256SUMS inventory excludes itself and uses no filesystem timestamps.

The user's earlier authorization assigns local progress commits to the agent and pushing to
the user. Stage only this candidate package, docs/FIG3_WORKING_STATE.md and
PUBLICATION_STATUS.md; check staged scope and `git diff --cached --check` before committing.
Commit message: `Simplify Fig3c to genomic mini-schematics and AP comparisons`.
No push, selected-figure promotion or manuscript edit. The commit identity is recorded in Git
and the delivery response, avoiding a circular self-hash in sealed package files.

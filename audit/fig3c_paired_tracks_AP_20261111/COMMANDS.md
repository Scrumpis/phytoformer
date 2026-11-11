# Execution and boundaries

Repository root `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer`.
Branch/base `main` / `6717d4fb16cd47bfefa508994909c74be337ff4f`.

Native preflight:

```
python -B analysis_records/20261022/verify_record.py
python -B tools/validate_repository_structure.py
sha256sum /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif
```

PASS72reviewed records; PASS2083relocated hashes/958local not requested/33caches excluded.
Fresh SIF SHA256c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c.
Read original common.py gene_summaries/regional analyze.py branch and independent audit
REPORT/METHODS_RECONSTRUCTION before drawing. No scientific evaluator was executed.

Exact container prefix:

```
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u
```

Suffixes/redirections, all exit0:

```
audit/fig3c_paired_tracks_AP_20261111/code/build.py > audit/fig3c_paired_tracks_AP_20261111/logs/build.log 2>&1
audit/fig3c_paired_tracks_AP_20261111/code/verify.py > audit/fig3c_paired_tracks_AP_20261111/logs/verify.log 2>&1
audit/fig3c_paired_tracks_AP_20261111/code/rebuild_check.py > audit/fig3c_paired_tracks_AP_20261111/logs/rebuild_check.log 2>&1
audit/fig3c_paired_tracks_AP_20261111/code/finalize.py > audit/fig3c_paired_tracks_AP_20261111/logs/finalize.log 2>&1
```

Rebuild is disposable/tmp only, comparing both final SVG bytes without overwriting delivered
artwork. Verify checks fictional drawing geometry and rendered frozen values, not new model/
experimental metrics. Finalize runs after vector and actual-PDF checks complete.

The same SIF prefix with `python -c` records logs/environment.log:

```
python -c 'import sys,numpy,matplotlib,fontTools; print(sys.version); print("numpy",numpy.__version__); print("matplotlib",matplotlib.__version__); print("fontTools",fontTools.__version__)'
```

Python3.10.12,NumPy1.26.4,Matplotlib3.10.0,fontTools4.63.0. Existing CPU runtime, no
installation, GPU, inference or scientific-host fallback.

Documented secondary native export and Poppler inspection:

```
FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf PYTHONDONTWRITEBYTECODE=1 python -B audit/fig3c_paired_tracks_AP_20261111/code/render.py > audit/fig3c_paired_tracks_AP_20261111/logs/render.log 2>&1
python -B audit/fig3c_paired_tracks_AP_20261111/code/inspect_pdf.py --rasters > audit/fig3c_paired_tracks_AP_20261111/logs/pdf_inspection.log 2>&1
python -B audit/fig3c_paired_tracks_AP_20261111/code/inspect_pdf.py --rasters > audit/fig3c_paired_tracks_AP_20261111/logs/pdf_inspection_final.log 2>&1
```

Render exit0. First inspector exit1 because pdffonts returned invalid UTF-8 subset-font alias
bytes, an inherited Cairo naming quirk. Failed log/initial inspector/partial metadata retained
under attempts/pdf_metadata_decoding/. Corrected inspector captures raw bytes as.bin and
backslash-escapes invalid UTF-8 only for display; actual PDF text/numbers/geometry untouched.
Final inspector exit0; all AP numbers extractable. It invokes pdfinfo,pdffonts,pdfimages -list,
pdftotext -layout and pdftoppm. Finalize matches actual embedded glyph contours against
repository Arial/Bold rather than trusting subset alias names.

Actual72dpi full-PDF preview and450dpi full/cropped panel previews inspected visually.
Same180×166mm canvas, exact c frame/tag, no a/b shift/rescale. Minimum5pt text, no collisions,
all8AP/ref labels/coordinates pass, two paired conceptual regions per mark aligned across all
tracks, correct experimental core overlap rule, AP rows40pt apart. Zero outside-c pixels at
450dpiPNG/150dpiPDF; every root object outside c/173retained a-b subtrees unchanged. Final
SVGs reproduce byte-for-byte. Eight prior seals pass: v26(28),lollipop(74),independent audit(110),
v22(21),AP/enrichment(68),workflow(94),smooth mini-schematics(52),track refinement(65).

New SHA256SUMS is timestamp-independent and excludes itself. Local progress commit follows
existing user authorization, scoped only this package,docs/FIG3_WORKING_STATE.md and
PUBLICATION_STATUS.md after staged scope/whitespace checks. Commit message:
`Add paired conceptual tracks to annotation-aware Fig3c`. User retains push. No figure promotion,
external modification, manuscript edit or new scientific analysis.

# Execution and verification

Worktree: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer`.
Branch/base: `main` / `9d9acac0b6e3567b832563717587e1cf04d72a07`.
Only this new candidate package and mutable working-state/publication logs are changed.
No inference, peak calling, metric fitting, threshold/region selection, manuscript edit, job,
installation, prior-output overwrite, selected-figure promotion or push.

## Required preflight (native structural checks)

```
python -B analysis_records/20261022/verify_record.py
python -B tools/validate_repository_structure.py
sha256sum /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif
```

Results: PASS72reviewed records; PASS2,083relocated hashes/958local artifacts not requested/
33caches excluded. Fresh SIF identity:
`c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`.
These structural checks and the image hash do not establish biological correctness.

## Layout and verification (recorded project SIF)

All commands use this exact prefix, with the following suffixes/redirections:

```
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u
```

```
audit/fig3c_regional_schematic_AP_20261111/code/build.py > audit/fig3c_regional_schematic_AP_20261111/logs/build.log 2>&1
audit/fig3c_regional_schematic_AP_20261111/code/verify.py > audit/fig3c_regional_schematic_AP_20261111/logs/verify.log 2>&1
audit/fig3c_regional_schematic_AP_20261111/code/finalize.py > audit/fig3c_regional_schematic_AP_20261111/logs/finalize.log 2>&1
audit/fig3c_regional_schematic_AP_20261111/code/rebuild_check.py > audit/fig3c_regional_schematic_AP_20261111/logs/rebuild_check.log 2>&1
audit/fig3c_regional_schematic_AP_20261111/code/build.py > audit/fig3c_regional_schematic_AP_20261111/logs/build_portable.log 2>&1
audit/fig3c_regional_schematic_AP_20261111/code/rebuild_check.py > audit/fig3c_regional_schematic_AP_20261111/logs/rebuild_final.log 2>&1
audit/fig3c_regional_schematic_AP_20261111/code/verify.py > audit/fig3c_regional_schematic_AP_20261111/logs/verify_final.log 2>&1
```

All exit0. The first styling build/render/logs are retained under attempts/initial_layout/.
The initial B method headers overlapped; “Scores”/“Labels” replace them in the delivered version.
Final A uses “Rank per mark” to avoid any implication of pooling scores between marks.
The build_portable pass only retains methodological source/count snapshots as local dependencies:
all4SVGs are byte-identical to the already rendered PDFs/PNGs; pre-portability SVGs are retained
under attempts/before_portability_check/. No figure content or scientific result changed.
The final disposable/tmp rebuild reproduces all4delivered SVGs byte-for-byte from final code.

The environment was recorded with the same SIF prefix, replacing `python -u` with:

```
python -c 'import sys,numpy,matplotlib,fontTools; print(sys.version); print("numpy",numpy.__version__); print("matplotlib",matplotlib.__version__); print("fontTools",fontTools.__version__)'
```

Redirected to logs/environment.log: Python3.10.12,NumPy1.26.4,Matplotlib3.10.0,fontTools4.63.0.
Approved direct CPU container execution; no host scientific fallback or GPU.

## Export and document inspection (documented native secondary route)

```
FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf PYTHONDONTWRITEBYTECODE=1 python -B audit/fig3c_regional_schematic_AP_20261111/code/render.py > audit/fig3c_regional_schematic_AP_20261111/logs/render.log 2>&1
python -B audit/fig3c_regional_schematic_AP_20261111/code/inspect_pdf.py > audit/fig3c_regional_schematic_AP_20261111/logs/pdf_inspection.log 2>&1
```

Exit0. Native librsvg/Cairo only exports vector geometry; it does not calculate scientific metrics.
The original Fontconfig file preserves the unchanged a/b rendering. PDF fonts were checked by
actual embedded-glyph outline identity, not by subset alias names. Every nonempty glyph in
all4PDFs matches repository Arial regular/bold. The inherited alias naming quirk is documented.

Actual-PDF rasterization used native Poppler through standard-library subprocess calls:

```
pdftoppm -singlefile -r 150 -png SOURCE_PDF VERIFICATION_PREFIX
pdftoppm -singlefile -r 72 -png SOURCE_PDF VERIFICATION_PREFIX
```

SOURCE_PDF/PREFIX pairs were source_data/BASE_ASSEMBLY.pdf→verification/source_pdf150 or
source_print72; figures/Fig3_A.pdf→verification/Fig3_A_pdf150 or Fig3_A_print72; and
figures/Fig3_B.pdf→verification/Fig3_B_pdf150 or Fig3_B_print72, under this package. All exit0.
For a fresh package the identical raster-generation loop is available in code/inspect_pdf.py
with `--rasters`; it refuses to overwrite existing rasters. Without that flag it records
pdfinfo,pdffonts,pdfimages -list,pdftotext -layout and checks the displayed AP labels.

Visual inspection: both actual-PDF72dpi print-size previews and450dpi standalone panels.
The actual canvas is180×166mm, preserved exactly; no183mm scaling was applied. Both c
candidates have no text collisions, all new text≥5pt, no raster images, one AP axis title and
no enrichment/interval-recovery content. Pixel checks: zero changes outside c in450dpiPNGs
and150dpiPDFs;173retained a/b subtrees are identical. All8AP/ref dots/labels/guides per layout
match the frozen data and drawn coordinates to1e-10pt. Five protected original seals pass:
v26(28files),prior lollipop(74),independent audit(110),v22(21),AP/enrichment candidate(68).

## Local versioning and preservation

Previous user authorization assigns local progress commits to the agent, with pushing reserved
for the user. Commit scope is the new candidate package, docs/FIG3_WORKING_STATE.md and
PUBLICATION_STATUS.md. Before the commit, check the staged file set and `git diff --cached --check`.
Commit message: `Add regional schematic and AP-only Fig3c candidates`. No push is performed.
Commit identity is recorded by Git, avoiding a circular self-referential hash in sealed files.
The new relative SHA256SUMS identifies files independently of timestamps and excludes itself.

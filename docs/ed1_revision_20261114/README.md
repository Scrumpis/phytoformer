# Staged Extended Data Fig. 1 revision — 2026-11-14

Author-requested revision of the existing scripted reproduction. **Not promoted or inserted into Word.**
The previous script and `docs/manuscript_v1_audit_20261114/ed1_staging/final_v2/` remain intact;
`BASE_SOURCE.json` records their identity.

Selected outputs: [`exports/Extended_data_fig1.png`](exports/Extended_data_fig1.png),
[`SVG`](exports/Extended_data_fig1.svg), [`PDF`](exports/Extended_data_fig1.pdf).
[`comparison.png`](comparison.png) compares the previous and revised rendering at equal scale,
top aligned; white padding below the revised panel is only for the comparison.

## Changes

- Default canvas ends at native y=770, below the fine-tune table at y=749. No phylogenetic
  arrows, species icons or footer labels are drawn. Width remains 89 mm; height decreases
  from 158.22 to 126.91 mm. All retained panels keep their coordinates, font sizes and scale.
  The only crop-related appearance change is the shorter bottom margin and overall page height.
- Footer code and plant helpers are retained in `build_ed1.py`, with a named
  `draw_phylogenetic_extension()` helper gated by `--include-phylogenetic-extension`.
  `with_extension/` is a successfully rendered reuse check, **not** the selected manuscript output.
- Both Pearson labels now use roman “Pearson’s ” followed by a lowercase italic **r** on
  a common baseline. The italic r is an editable vector outline, consistent with the base script's
  12-degree oblique treatment; other text remains live SVG text. “Prediction bin” uses lowercase b.
- Pink fine-tune box extends 14 native units farther down (height 104 → 118); actual rendered
  bounding-box checks confirm both Trunk and Head fit fully inside it.
- QC/Align illustrative peak height increases from 11 to 20 native units. Fine-tuned predicted
  profiles now closely follow the observed schematic, with small positional/amplitude differences
  and one weak extra peak; zero-shot profiles remain less concordant. These are illustrations,
  not measurements. Numeric example cells and all scientific results remain unchanged.

## Regeneration

From the repository root, use the documented existing Enformer SIF (SHA256
`c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`).
Actual runtime: Python 3.10.12, Matplotlib 3.10.0; project Arial/Arial Bold fonts and
`plots/fig1_theme.R` supply styling. No model, data analysis or GPU is invoked.

```bash
singularity exec --cleanenv \
  --env PYTHONDONTWRITEBYTECODE=1,MPLCONFIGDIR=/tmp/phytoformer-ed1-mpl,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  ../enformer-pytorch.sif python -B docs/ed1_revision_20261114/build_ed1.py \
  --out docs/ed1_revision_20261114/exports
```

The builder deliberately refuses an existing output directory. For another run, choose a new
`--out` path. Add `--include-phylogenetic-extension` and use another new directory to restore
the full-height footer. Both commands were executed successfully; stdout manifests are in
`render.log` and `render_with_extension.log`. `BUILD_MANIFEST.json` in each output directory
records exact source/font/theme/export hashes, dimensions, runtime and label checks.

## Validation and previews

Native tools below only inspect/render existing formats; figure generation used the SIF.

```bash
python -B docs/ed1_revision_20261114/validate_outputs.py
FONTCONFIG_FILE="$PWD/plots/fontconfig-phytoformer.conf" python -B \
  docs/ed1_revision_20261114/validate_svg.py \
  docs/ed1_revision_20261114/exports/Extended_data_fig1.svg \
  docs/ed1_revision_20261114/svg_preview.png
pdftoppm -f 1 -l 1 -singlefile -scale-to 960 -png \
  docs/ed1_revision_20261114/exports/Extended_data_fig1.pdf \
  docs/ed1_revision_20261114/pdf_preview
pdffonts docs/ed1_revision_20261114/exports/Extended_data_fig1.pdf
pdfimages -list docs/ed1_revision_20261114/exports/Extended_data_fig1.pdf
bash docs/ed1_revision_20261114/make_comparison.sh
```

SVG preview requires existing system librsvg 2.52.5/Cairo and the project Fontconfig file;
the helper refuses an existing preview path. Poppler and ImageMagick provide PDF inspection
and comparison assembly. `make_comparison.sh` is only for derived inspection PNGs.

Checks passed for both footer settings: no out-of-canvas text, correct wording/styling,
shaded-label containment, footer inclusion/exclusion, export hashes and zero SVG bitmap elements.
PDF embeds Arial regular/bold and contains no raster images. PNG, librsvg-rendered SVG and
Poppler-rendered PDF were visually inspected: labels, arrows, crop and larger QC peaks agree;
only ordinary rasterization/antialiasing differences occur between renderers.
PNG is 1576 × 2248 pixels at 450 dpi. `validation.json` records structural results.

Preflight: `python -B analysis_records/20261022/verify_record.py` passed 72 reviewed files;
`python -B tools/validate_repository_structure.py` passed 2083 hashes (958 local artifacts
not requested, 33 caches excluded). The previous audit's 79-file seal remains valid.

The base reconstruction's limitations still apply: no editable PowerPoint original was recovered;
some decorative geometry was manually reconstructed. This pass preserves that base rather than
claiming exact recovery of the original PowerPoint. No manuscript, canonical figure, result,
checkpoint or scientific workflow was changed.

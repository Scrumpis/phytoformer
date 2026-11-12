# Biological schematic + AP: unpromoted C1/C2 candidates

Recommended **C1**; see [REPORT.md](REPORT.md) and [LEGEND.md](LEGEND.md). Presentation only: no scientific reanalysis, manuscript edit, main-artwork replacement or push.

| Design | Standalone SVG / PDF / PNG | Full Figure 3 SVG / PDF / PNG |
|---|---|---|
| C1: stacked examples | `figures/Fig3c_C1.*` | `figures/Fig3_C1.*` |
| C2: one shared gene | `figures/Fig3c_C2.*` | `figures/Fig3_C2.*` |

All standalone exports are at the actual c footprint (55.118 × 116.611 mm); full figures preserve the existing approximately 180 × 166-mm canvas and a/b exactly. PNGs are 450 dpi. SVG text is editable. Do not enlarge or shrink these insets and infer that the text remains at native point sizes.

## Reproduction and evidence

- `code/build.py`: deterministic conceptual traces, tested annotation geometry, data-driven AP, full assembly. No metric calculation or thresholding.
- `code/render.py`: documented native librsvg/Cairo renderer with original Fontconfig.
- `code/inspect_pdf.py`: native Poppler metadata, extractable labels, actual-PDF print/detail rasters.
- `code/verify.py`: verified-data identities, rendered values/geometry, text limits, exact rebuilds, a/b object and PNG/PDF pixel preservation, actual Arial glyph identity and prior-package seals.
- `code/font_identity.py`: preserved helper from the previous candidate, checks actual contours rather than native Cairo subset aliases.
- `source_data/INPUTS.json`: original paths, byte-preserved snapshot roles and SHA256 values. `SUMMARY.json` and `VERIFIED_PRIMARY_METRICS.tsv` retain full-precision numbers and both original baselines. The preceding region-score metric reproduction is copied for traceability, not falsely claimed freshly repeated here.
- `source_data/SCHEMATIC_C1.json`, `SCHEMATIC_C2.json`: conceptual coordinates, domains, native layout.
- `source_data/PLOTTED_VALUES_C1.json`, `PLOTTED_VALUES_C2.json`: displayed rounding/full-precision positions.
- `verification/FINAL_CHECK.json`, `PDF_DOCUMENT_CHECK.json`: executed checks. `*_print72.png` and `*_pdf150.png` are rasters of the actual PDFs.
- `SHA256SUMS`: timestamp-independent package identity, excludes itself. Verify from this directory with `sha256sum -c SHA256SUMS`.

Exact commands and runtime boundaries are in [COMMANDS.md](COMMANDS.md). The scientific authority is the preceding independent publication audit, not the illustrative traces. The verified SIF is required for build and layout verification; native export/Poppler are the existing documented secondary presentation route. No inference, training, raw mapping, peak calling or label reconstruction was performed.

To reproduce without overwriting retained outputs, copy this package to a new directory directly beneath the repository's `audit/`, remove only that **new copy's** generated `figures/` and `verification/` outputs, recreate empty output directories, and run the listed commands. Builders/exporters refuse existing figure files. The report distinguishes inherited scientific verification from newly executed artwork checks.

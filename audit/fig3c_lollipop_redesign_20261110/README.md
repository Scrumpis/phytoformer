# Fig.3c lollipop redesign — 2026-11-10

**Recommended: layout A.** Region-mean model AP and both positional controls sit beside visible assay-specific prevalence references; genome-wide interval precision/recall has its own percentage axis below. Layout B adds the existing model-maximum sensitivity on unchanged regions. No browser locus or new scientific evaluation is included.

- `figures/Fig3c_A.{svg,pdf,png}` — recommended183×132mm candidate.
- `figures/Fig3c_B.{svg,pdf,png}` — expanded mean/maximum scoring sensitivity.
- `LEGEND.md` — candidate Nature Genetics legend.
- `AUDIT.md` — exact metrics, baseline construction/variation, history reconciliation, null assessment and limitations.
- `source_data/PLOT_DATA.tsv` — full-precision plot inputs with original paths and selectors.
- `source_data/FIGURE_SOURCE_VALUES.tsv` — every displayed value per layout.
- `source_data/SOURCE_PROVENANCE.tsv` — SHA256/bytes of scientific and style sources.
- `source_data/POSITIONAL_CONTROL_EXAMPLES.tsv`, `verification/POSITIONAL_CONTROL_AUDIT.json` — annotation-only baseline reconstruction and feature examples.
- `code/prepare.py`, `plot.py`, `verify.py` — reproducible source audit, rendering and final-size artifact checks.
- `verification/`, `logs/`, `COMMANDS.md`, `SHA256SUMS` — execution, geometry/font/print checks, actual-PDF rasters and checksum inventory.

Only the new directory and the required PUBLICATION_STATUS.md entry are written. Existing scientific evaluation, prior figures, manuscript and manually edited material remain unchanged. No commit or promotion. Copy the code into a fresh directory directly under `audit/`, create its source_data/verification/figures/logs directories and use the exact documented SIF commands to replay. Scripts refuse existing result/render files; initial label-layout renders are preserved under `attempts/initial_layouts/`.

Both layouts use editable Arial text, vector elements and embedded-font PDFs, with450dpiPNG previews. Text≥5pt,8pt panel letter,7pt section headings,6pt axis titles,0.25pt lollipop/reference hairlines, muted green/purple, neutral positional controls and dashed gray references. Scientific values are frozen, uncertainty is descriptive only, and no error bars or significance tests appear.

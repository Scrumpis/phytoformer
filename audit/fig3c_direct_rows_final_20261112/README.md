# Final Fig. 3c: self-contained assay blocks with directly labeled AP rows

Full Figure3: [PNG](figures/Fig3.png), [SVG](figures/Fig3.svg), [PDF](figures/Fig3.pdf).
Panelc: [PNG](figures/Fig3c.png), [SVG](figures/Fig3c.svg), [PDF](figures/Fig3c.pdf).

Versioned update of the existing renderer in `audit/fig3c_assay_modules_polish_20261112/code/build.py`, preserving its signal/gene/theme/assembly/export implementation. Previous source and a zero-context unified `RENDERER_UPDATE.diff` are retained. Earlier sealed outputs are not overwritten. No scientific result, evaluation population, scoring function, control, label definition or interpretation is changed.

## Layout changes

Each assay has a name, a compact predicted/measured/gene-annotation key, the same overlaid signals/gene model, the evaluation-window label centered under its highlighted interval, two independently labeled AP rows and its own numerical x-axis. The lower block repeats the identical internal geometry173pt below the upper block. The lower result rows are now immediately above their own axis. The window labels are tied to the shaded interval, not to the assay-title margins.

There is no AP legend, y-axis line/spine/ticks, gridline or connecting line between points. Each row identifies Phytoformer or Position-only control, with a single point and adjacent numeric value. Both axes span exactly0–1, width82pt, at the same x60/101/142pt tick coordinates for0/0.5/1. This width reserves space for the required left-hand direct row labels and right-hand point values. One shared Average precision title below the lower axis stays centered under the plotting field at globaly466.11pt, aligned with panel b's coordinate title.

Each light dashed reference runs from the comparison area to its own x-axis and is labeled **Random AP =0.616** or **Random AP =0.212** (with spaces around the equals sign in the actual figure). Points render after the reference. The H3K27me3 control and reference are separated by only~0.00053pt at full precision, visually centered; no scientific coordinate is snapped or rounded before plotting. Their displayed equality remains rounding of the previously audited nearly constant baseline.

Exact theme constants from `plots/fig1_theme.R` supply5pt labels/legends/annotations/ticks,6pt title,0.5pt x-axis/ticks,2.5pt tick length and0.25pt reference/annotation hairlines. Existing green/purple/orange/gene-gray colors, profile shapes, transparency, gene features and evaluation-window coordinates are preserved. Existing7pt panel-key sizing and~180×166mm canvas are retained to match the unchanged a/b assembly; applying the general theme8pt/183mm defaults to c alone would alter this existing composition. Panelc remains156.24×330.55pt at(354,140)pt; panel-letter coordinates are unchanged.

## Scientific and uncertainty safeguards

Full-precision APs, controls and positive-prevalence references are read unchanged from the validated summary; displayed values remain0.876/0.685/0.616 and0.625/0.212/0.212. Actual AP ranks eligible-base-weighted **regional mean predictions** against independently peak-derived regional binary labels. The overlaid signals remain conceptual illustrations, not continuous-reconstruction performance or uncertainty estimates. See [LEGEND.md](LEGEND.md).

[UNCERTAINTY_AUDIT.md](UNCERTAINTY_AUDIT.md) separately reviews actual group aggregation, donor/recipient metadata and genomic dependence. Decision: retain descriptive point estimates without95%CIs; no intervals or error bars are computed or plotted. A future spatial resampling interval would require an explicit conditional estimand and validated cluster protocol and would not supply independent study/species replication.

## Validation and execution

Actual full/cropped450dpiPNGs and full actual-PDF72dpi publication-size raster visually inspected. All text, points, axes, legends and references fit without collisions/clipping. Both AP areas have identical physical scale/tick locations. Centered context labels and independent row points are unambiguous; each lower control row sits14pt above its axis. No remaining layout issue was identified and no further render iteration was necessary.

`verification/FINAL_CHECK.json` PASS: all six unrounded values and displayed strings, separate row labeling, two identical axes, exact tick/reference/point geometry and z order, no y-axis/connector/grid/errorbar elements, exact profile shape preservation by translation only, unchanged gene features/windows, theme roles/strokes, centered context labels, byte-identical SVG rebuilds, actual PDF Arial glyph contours and zero changed pixels outside c in450dpiPNG/150dpiPDF comparisons. Original a/b SVG objects are identical. Prior module-polish, theme-spacing, independent-scientific-audit and frozen v22 seals pass. Metadata-only dependence checks are in `UNCERTAINTY_UNITS.json`.

See [COMMANDS.md](COMMANDS.md). Build, metadata review and graphical verification run in the verified project SIF; export/Poppler use the established native presentation route. Input snapshots and SHA256 identities are in `source_data/INPUTS.json`; source inventories retain original bytes/EOLs through local Git attributes. `SHA256SUMS` is independent of timestamps; verify using `python -B code/seal.py --verify`.

For a new rebuild, copy the package directly under `audit/`, clear only that new copy's generated figures/verification files, recreate empty output directories, and run the listed commands. Builders/exporters refuse existing figure outputs. The result is a new review candidate, not a manuscript-artwork promotion.

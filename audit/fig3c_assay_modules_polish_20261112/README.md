# Fig. 3c: final layout polish with two assay modules

Full Figure3: [PNG](figures/Fig3.png), [SVG](figures/Fig3.svg), [PDF](figures/Fig3.pdf).
Panelc: [PNG](figures/Fig3c.png), [SVG](figures/Fig3c.svg), [PDF](figures/Fig3c.pdf).

**Layout only.** This is a versioned update of the current figure renderer in `audit/fig3c_theme_spacing_refinement_20261112/code/build.py`, retaining its drawing functions, inherited validated values, exact theme definitions, assembly and export workflow. `source_data/PREVIOUS_build.py` and `RENDERER_UPDATE.diff` show the actual update. It is not a disconnected plotting implementation. Historical sealed code/artwork is preserved rather than overwritten.

## Composition

Two vertically stacked modules each read **assay/context → overlaid signal and gene → AP comparison**. H3K4me3 is above H3K27me3. Both have identical140pt horizontal plotting spans and identical internal offsets, separated vertically by138pt. One shared predicted/measured legend and one shared model/control legend sit near the top, distinguished by their line versus dot keys. Neither repeats in the modules. There are no new text labels, panels, background boxes, borders or dividers; the existing annotation-domain shading is retained and enlarged.

| Graphical element | Previous | Updated |
|---|---:|---:|
| Signal/profile span | 88pt | 140pt |
| Predicted/measured peak-height scale | 10 /9.2pt | 20 /18.4pt |
| Gene/annotation horizontal scaling | 1 | ×140/88 (1.59) |
| Exon height | 2pt | 3.2pt |
| Annotation-domain display height | 22pt | 39pt |
| AP0–1 plotting span | 129pt | 140pt |
| Model/control point radius | 2.5 /2pt | 2.8 /2.2pt |

The actual stylized profile samples, peaks, offsets, transparency, colors, gene coordinates, exon structure and biological windows are unchanged. The signals are uniformly scaled in display coordinates only, not replaced with new examples or reinterpreted as measured data. Each gene sits12pt below its signal baseline; its AP row is27pt below the gene. The numerical model value appears above the AP point, followed by the control value and random reference. Generous whitespace separates the modules without isolating each result from its schematic.

## Typography and scientific invariants

Every text string, font size, family, weight and color matches the preceding candidate. Exact `plots/fig1_theme.R` constants are read by the existing `code/theme.py` from its hash-bound snapshot. Labels/legends/annotations/ticks remain5pt, axis title6pt and inherited a/b/c panel keys7pt. The general theme's8pt tag/183mm new-figure target are not applied to c alone; the user's existing composition remains unchanged. No font is enlarged to occupy space.

All six full-precision AP/control/prevalence values and three-decimal displays are unchanged. Scientific definitions, controls and interpretations are inherited; no analysis or baseline calculation is run. [LEGEND.md](LEGEND.md) is byte-identical to the preceding candidate and still explains that the traces are conceptual, while actual AP ranks eligible annotation-defined regional scores against independent peak-derived binary labels. The original [baseline audit](../fig3c_final_alignment_baseline_check_20261112/BASELINE_AUDIT.md) remains unchanged.

One shared AP axis is retained at the bottom, spanning0–1. Its title is centered under the widened plotting span at localx78pt and remains at globaly466.11pt, exactly aligned with panel b's scaffold-coordinate title. Full canvas510.24×470.55pt (~180×166mm), c footprint156.24×330.55pt at(354,140) and panel-letter coordinates remain unchanged. Panels a/b are not edited.

## Validation and remaining issues

Rendered and inspected the full450dpiPNG, enlarged panelcPNG and actual-PDF72dpi print-size composite. The two schematic–result pairs read as cohesive modules; graphical content has stronger visual weight with unchanged typography. Headers, legends, AP values and random references are legible without collisions or clipping. No remaining layout issue was identified. No further styling iteration was necessary.

Executed `verification/FINAL_CHECK.json` PASS: same text/role/object counts, one of each shared legend, one common axis, unchanged typography/colors/values, exact domain/gene coordinates, uniform scaling of the original signal samples, identical module geometry, text bounds/collisions, exact axis-title alignment, byte-identical SVG rebuilds, actual embedded Arial contours, identical a/b SVG objects and zero outside-c450dpiPNG/150dpiPDF pixel differences. `TYPOGRAPHY_COMPARISON.tsv` records every old/new text size, asserting no size increase. Previous theme-spacing, alignment/baseline, PR/AP, independent audit and frozen v22 seals pass.

## Reproduction

See [COMMANDS.md](COMMANDS.md). The versioned `code/build.py` refactors the existing layout method into reusable module placement, single-assay AP placement and shared-key/axis methods. Signal generation, model drawing, source metrics, theme parsing, full-figure assembly and native export remain the same implementation. The previous source and updated source diff are retained for review.

Build and graphical verification run in the verified Enformer SIF; Fontconfig+librsvg/Cairo and Poppler use the documented native presentation route. Source snapshots and original file hashes are in `source_data/INPUTS.json`. `SHA256SUMS` records contents independently of filesystem timestamps; verify with `python -B code/seal.py --verify`.

For a fresh rebuild, copy the package to a new directory directly under `audit/`, clear only that copy's generated figures/verification outputs, recreate empty output directories and run the documented commands. Builders/exporters reject existing figure files. The new package is a review candidate, not an overwrite/promotion of manuscript artwork.

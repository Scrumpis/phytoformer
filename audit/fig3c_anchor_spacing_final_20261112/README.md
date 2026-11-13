# Fig. 3c: fixed-anchor typography and vertical balance

Full Figure3: [PNG](figures/Fig3.png), [SVG](figures/Fig3.svg), [PDF](figures/Fig3.pdf).
Panelc: [PNG](figures/Fig3c.png), [SVG](figures/Fig3c.svg), [PDF](figures/Fig3c.pdf).

Focused update of the current renderer from `audit/fig3c_direct_rows_final_20261112/`. No scientific analysis, data, values, colors, signal shapes, gene features, evaluation windows, controls, caption meanings or figure dimensions change. The previous caption is retained byte-for-byte as `LEGEND.md`. The earlier uncertainty audit remains unchanged and no intervals are calculated or added.

## Typography

- **Assay headings7pt**, using the actual `LARGE_TEXT_SIZE` role in the hash-bound `fig1_theme.R` snapshot. These are now distinct from5pt row/category labels.
- **All x/y axis titles6pt**, using `AXIS_TITLE_SIZE`. Panel a's visible axis titles were already6pt. The retained6.02pt serialized axis-title elements are normalized to exactly6pt, including b's three vertical group titles and scaffold-coordinate title, plus two inherited rotated Pearson-title components. Inline Active/Repressive correlation annotations remain untouched at their existing supporting size. TextLength is scaled proportionally with the font to preserve proper glyph proportions; anchors/positions/rotations do not change.
- **Supporting labels, legends, ticks and numeric annotations5pt**, unchanged. Same Arial family, weights, colors and theme stroke conventions. Panel letters retain their existing7pt size/coordinates matching the current a/b/c composition.

`verification/AXIS_TITLE_CHANGES.json` records exactly which old/new font attributes changed. Panels a/b retain all other objects, geometry and data; this pass intentionally does not claim pixel identity for their explicitly requested axis-title typography correction.

## Principal vertical changes

Coordinates below are local to panelc, in points; its global origin remains(354,140).

| Element | Previous | Final | Change |
|---|---:|---:|---:|
| H3K4me3 heading baseline |22|22|**Fixed upper anchor**|
| H3K27me3 heading baseline |195|181|Up14pt|
| Upper signal baseline |62|67|Down5pt|
| Lower signal baseline |235|226|Up9pt|
| Upper AP model/control rows |108/124|117/135|Down9/11pt|
| Lower AP model/control rows |281/297|276/294|Up5/3pt|
| Upper numerical x-axis |138|152|Down14pt|
| Lower numerical x-axis |311|311|Unchanged|
| Upper ticks-to-lower-heading baseline gap |48|20|Reduced28pt (58%)|
| Average precision title baseline |326.11|326.11|**Fixed lower anchor**|

Both assay groups use the same revised internal geometry. The recovered inter-group space is distributed in modest increments around heading/key, signal/context and AP elements rather than moving all spare space beneath the lower group. Overlay-to-gene and window-to-highlight relationships remain intact; no graphical shape or dimension is stretched. The AP title remains at globaly466.11pt, exactly aligned with panel b's coordinate title, and stays centered below the unchanged x60..142pt AP plotting span. Both numerical axes keep identical0–1scales and ticks. Panel boundaries, horizontal placement and overall180×166mm composition remain unchanged.

**Deviations from the requested fixed-position constraints: none.** Heading7pt was visually balanced, so the optional6pt/bolder fallback was unnecessary. No supporting text was enlarged.

## Verification and reproduction

Reviewed the assembled full450dpiPNG, enlarged cPNG and actual-PDF72dpi publication-size composite. The primary assay labels stand out; the groups read as a cohesive panel with a reduced, still-clear separation. AP rows remain legible and close to their axes. No collisions, clipping or awkward new gaps were identified.

Executed `verification/FINAL_CHECK.json` PASS: both fixed anchors,7/6/5pt hierarchy,20pt gap, six exact metric/reference values and labels, same profiles by translation only, unchanged genes/windows/colors/x coordinates, same independent axes and minimal style, correct reference z-order, text bounds, actual embedded Arial contours and byte-identical SVG rebuilds. Structural comparison proves a/b changes are limited to the requested title font/width normalization;450dpiPNG/150dpiPDF pixel comparisons find no other changes outside c. Previous direct-row, module, theme, independent-audit and frozen v22 seals remain intact.

The first selector guard encountered inline5.02pt Active/Repressive annotations sharing axis-title words and stopped before generating artwork. The selector was narrowed to rotated axis-title roles, leaving those annotations untouched. Initial selector/code/logs and the zero-file export startup are preserved under `attempts/initial_axis_selector/`; neither is claimed as successful figure generation or a scientific error. Final build/export/checks pass.

See [COMMANDS.md](COMMANDS.md) for exact execution. The existing build/refine functions and export workflow are retained; the code adds a narrow axis-title typography helper and revises layout offsets/heading role. Source snapshots/hashes and a zero-context renderer diff bind the lineage. `SHA256SUMS` identifies content independently of timestamps; verify with `python -B code/seal.py --verify`.

To reproduce, copy the package to a new directory directly under `audit/`, clear only that new copy's generated figures/verification outputs, recreate empty directories and run the documented commands. Builders/exporters reject existing figure outputs. New review candidate only; no manuscript or canonical-artwork promotion.

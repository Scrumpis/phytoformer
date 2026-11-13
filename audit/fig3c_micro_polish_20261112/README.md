# Figure 3 final micro polish — 2026-11-12

Review candidate only; no main-manuscript artwork was replaced. Starting commit:
`9f8e5625d64de0cd97b36b3bfb534cb044cc2124`, branch `main`.

## Outputs

- `figures/Fig3.{svg,pdf,png}`: complete composition, editable SVG/PDF and450dpiPNG.
- `figures/Fig3c.{svg,pdf,png}`: exact standalone c footprint.
- `LEGEND.md`: scientifically unchanged caption from previous package.
- `verification/FINAL_CHECK.json`: content, geometry, typography, PDF fonts and protected seals.
- `verification/PANEL_LABEL_ALIGNMENT.json`: exact final b-label correction.

## Narrow changes

The retained Drawing implementation from `fig3c_anchor_spacing_final_20261112` is updated
in `code/build.py`, with exact source snapshot/diff. Each assay's heading-to-axis span
is compressed130→126pt with identical internal offsets. The upper numerical-axis
baseline152→148pt; lower remains311pt. Lower heading181→185pt; upper stays22pt.
The upper tick-label-to-lower-heading gap20→28pt provides modestly more separation.
Profile/gene shapes, physical sizes, colors and opacities are preserved by translation.
No data, control, region, statistical calculation or evaluation has changed.

Actual `fig1_theme.R` snapshot constants drive role sizes in `code/theme.py`:
assay headings6.5pt (midpoint of7pt large-text and6pt axis-title roles), row labels6pt
matching AP title6pt, ticks/legends/values/annotations5pt. Ticks were already at the
5pt publication minimum and are retained, rather than reduced below that minimum.
The AP field shifts4pt right to accommodate longer6pt row labels, with identical82pt
width and0–1scales on both axes (ticks64/105/146pt). AP title remains centered and its
y326.11/global466.11pt baseline remains aligned with b. Full canvas510.24×470.55pt
(~180×166mm), c156.24×330.55pt at354/140pt, margins and panel keys' styles unchanged.
Inherited7pt panel keys match a/b/c rather than changing this assembled figure to8pt.

Following the user's correction, b/c vertical alignment is unchanged. Only b's x
anchor moves0.92→2.30pt to align with a; b stays at y148.58pt. All panel-b contents,
a/c labels and other a/b objects are identical. A superseded optical vertical-label
attempt (SVGs, code and log) is retained in `attempts/superseded_b_alignment`; it was
replaced before final PDF/PNG exports. It is not the delivered candidate. The early
`build_final.log` still has the old status-string wording; actual metadata and final
code/rebuild log explicitly show the final horizontal-only change.

## Validation and interpretation

Build, render, PDF inspection, final-code byte-identical SVG rebuild and targeted
verification all passed. Text bounds show no clipping or pairwise text collisions;
PDF text is extractable and embedded Arial glyphs are verified. Outside c, raster
changes at450dpiPNG and150dpiPDF are confined to b's label; all other pixels are
identical. All six unrounded statistics and three-decimal labels match unchanged
source snapshots. Both AP axes align exactly, references render behind points,
no y axes/connectors/grids/error bars are introduced. Protected previous audit and
frozen-v22 seals pass. Full450/150/72dpi composition and enlarged c were visually
inspected: coherent compact blocks, legible hierarchy, no spacing/clipping blocker.

This is layout verification only, not a new scientific audit or metric evaluation.
Existing H3K27me3 near-constant positional-control and shared-study qualifications
remain unchanged; see prior independent scientific/uncertainty audits.

## Reproduction and content identity

See `COMMANDS.md`. `source_data/INPUTS.json` identifies actual input files and SHA256
snapshots. `SHA256SUMS` identifies this entire package independently of filesystem
timestamps (including retained failed/superseded attempts). Do not choose versions
by mtime/ctime after recursive touch. Existing files are never silently overwritten;
rerender in a new directory or run `rebuild_check.py` for a temporary-output check.
No GPU inference, raw processing, metric recomputation, manuscript edit, or push.
Next action: author reviews this candidate before any main-artwork promotion.

# Nature Portfolio main-figure production standard

Status: authoritative project standard for Phytoformer main Figures 1--3.

Sources checked on 2026-08-30:

- https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/
- https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/
- https://www.nature.com/nature/for-authors/final-submission

The first two Nature Research Figure Guide pages were directly accessible and
were checked against the implementation. The Nature final-submission URL is
recorded as requested; during this check it redirected to an identity-provider
page and its contents were not independently retrieved.

## Project-wide rules

- Use a sans-serif typeface; Phytoformer standardizes on Arial.
- Text remains editable and is not converted to outlines or polygons.
- Embed fonts where the format supports embedding. Do not use Type 3 fonts.
- Ordinary text is 5--7 pt at final physical dimensions: tick labels, legends,
  and compact annotations are 5 pt; axis titles are 6 pt; the largest ordinary
  labels are 7 pt.
- Panel labels are 8 pt, bold, upright, lowercase, and have no period.
- Single-column width is 89 mm; double-column width is 183 mm; a main figure is
  no taller than 170 mm.
- Graph-based figures remain editable vector artwork. Canonical project
  outputs are SVG plus PDF; SVG is the preferred editable artifact.
- Use RGB colour. Retain established Phytoformer mappings when accessible; do
  not rely exclusively on red versus green or replace legends with coloured
  text.
- Include visible axes, tick marks, and axis labels. Put units in parentheses
  only when a real unit exists; correlation is dimensionless.
- Do not use background gridlines, decorative effects, drop shadows,
  gradients, unnecessary borders, or 3D effects.
- Final-size strokes are intentional and approximately 0.25--1 pt.
- Embed every figure component rather than externally linking it. Do not
  assemble graph panels from screenshots or raster exports.

## Implementation

`plots/fig1_theme.R` is the shared source of truth despite its historical
name. It defines final-size typography, physical dimensions, point-to-ggplot
stroke conversions, tick/legend behavior, the grid-free theme, lowercase
panel-tag styling, and vector-safe SVG/PDF export. Main-figure scripts must use
those definitions rather than introducing independent typography constants.
The standard panel-key position is defined there by `PANEL_TAG_X`,
`PANEL_TAG_Y`, `PANEL_TAG_HJUST`, and `PANEL_TAG_VJUST` and applied through
`nature_panel_tag_theme()`. All main figures must use that helper so their
8-pt bold upright lowercase keys share the same offset and alignment.

SVG is written with `svglite`. PDF is written with Cairo. The repository's
Arial regular/bold font files are exposed to both devices through
`plots/fontconfig-phytoformer.conf`; `showtext` is prohibited for final vector
artwork because glyph polygon conversion would make text non-editable.

Every final main figure must be validated programmatically for physical page
dimensions, embedded non-Type-3 fonts, extractable text, vector geometry, and
absence (or explicit scientific justification) of raster image objects.

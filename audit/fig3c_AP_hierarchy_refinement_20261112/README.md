# Fig. 3c: final-stage hierarchy refinement

New, unpromoted presentation of the existing validated regional AP. No scientific computation, manuscript edit or change to panels a/b.

- Full Figure 3: [PDF](figures/Fig3.pdf), [SVG](figures/Fig3.svg), [450-dpi PNG](figures/Fig3.png).
- Panel c: [PDF](figures/Fig3c.pdf), [SVG](figures/Fig3c.svg), [450-dpi PNG](figures/Fig3c.png).
- [Change and verification report](REPORT.md), [updated caption](LEGEND.md), [execution record](COMMANDS.md).

## What changed

Two miniature overlaid predicted/measured profiles and three-exon gene annotations replace the four separate signal tracks. Both examples share their predicted/measured baseline; equally transparent fills and fine outlines keep the profiles distinguishable. Pale annotation-domain shading remains, without boundary lines. The upper 82 of 330.55 pt (24.8%) are reserved for the miniature guide; the remaining 75.2% for AP. Result-axis width increases from 89 to 129 pt and between-result spacing from 47 to 96 pt. AP values and mark labels are now 7 pt; control values 6.5 pt, axis title 6 pt, and supporting text at least 5 pt. Existing panel-letter styling/coordinates are unchanged.

## Reproduction and evidence

`code/build.py` modifies rendering only and loads full-precision values from `source_data/SUMMARY.json`. Gene-window geometry and fictional signal amplitudes are deterministic. `code/render.py` uses the documented native Fontconfig/librsvg/Cairo export route. `code/inspect_pdf.py` uses native Poppler for actual-PDF metadata, text and print/detail rasters. `code/verify.py` runs in the verified Enformer SIF to check values, coordinates, transparency, common baselines, fonts, text bounds, rebuilds and a/b object/pixel preservation. `code/font_identity.py` checks embedded glyph contours against repository Arial, rather than trusting inherited native Cairo subset aliases. No raw prediction or experimental computation is repeated.

See `COMMANDS.md` for exact execution. Builders/exporters refuse existing outputs. For an independent rebuild, copy this package to a new directory directly under `audit/`, clear only that new copy's generated `figures/` and `verification/` files, recreate empty output directories and run the documented commands. Do not run over the retained package. Source-data snapshot paths and SHA256 values are in `source_data/INPUTS.json`; the package `SHA256SUMS` inventory is independent of file timestamps. Verify with `python -B code/seal.py --verify` from this directory.

Full canvas remains 510.24 × 470.55 pt (approximately 180 × 166 mm); native panel c remains 156.24 × 330.55 pt (55.118 × 116.611 mm), placed at (354,140) pt. This is a candidate for author review, not a manuscript-artwork promotion.

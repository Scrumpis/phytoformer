# Fig. 3c: spacing and shared-theme typography refinement

Full Figure3: [PDF](figures/Fig3.pdf), [SVG](figures/Fig3.svg), [450-dpi PNG](figures/Fig3.png).
Panelc: [PDF](figures/Fig3c.pdf), [SVG](figures/Fig3c.svg), [450-dpi PNG](figures/Fig3c.png).

Rendering-only refinement of `audit/fig3c_final_alignment_baseline_check_20261112/`. No scientific evaluation, methodological change, a/b edit, manuscript edit or main-artwork promotion.

## Vertical layout

| Element | Previous | Revised |
|---|---:|---:|
| Clear gap between schematic annotation bands | 9pt | 14pt |
| AP legend dot baseline | 112pt | 128pt |
| H3K4me3 AP dot baseline | 157pt | 182pt |
| H3K27me3 AP dot baseline | 253pt | 258pt |
| AP result-row separation | 96pt | 76pt |
| Control-value offset below dot | 16pt | 11pt |
| Random-expectation offset below dot | 34pt | 22pt |
| Global baseline of both b/c axis titles | 466.11pt | **466.11pt, unchanged** |

The entire first miniature moves upward5pt; the second stays fixed. Each signal overlay, region band, gene and label stays together. Signal/gene sizes, all x coordinates and the schematic's existing lower boundary at80pt remain unchanged; no elements are added. The guide stays within its original compact allocation. The AP legend and first comparison move down; the second comparison moves down only5pt, condensing the two-result block. Bottom axis/ticks/title remain fixed.

## Typography: actual fig1_theme constants, not guessed defaults

`code/theme.py` reads literal constants from the byte-preserved `source_data/fig1_theme.R`, copied from the current `plots/fig1_theme.R`; both identities are in `source_data/INPUTS.json`. This uses the shared R theme's constants in the existing SVG renderer; it does not execute or replace an R analysis workflow.

| Text role in c | Shared parameter | Applied size | Equivalent actual a/b text |
|---|---|---:|---|
| Assay/category labels | `TRACK_LABEL_SIZE` | 5pt | Assay labels5.00–5.02pt |
| TSS/gene-body labels | `REGION_LABEL_SIZE` | 5pt | Shared region-label convention5pt |
| Signal/AP legends | `LEGEND_TEXT_SIZE` | 5pt | Panel-a legend5pt |
| AP numbers and random annotations | `ANNOTATION_SIZE` | 5pt | Panel-b correlation numbers5.02pt |
| Tick labels | `AXIS_TEXT_SIZE` | 5pt | Panel-a ticks5pt |
| Axis title | `AXIS_TITLE_SIZE` | 6pt | Panel-b title6.02pt |

This removes c's ad hoc5.2–7pt body-text overrides. Assay names are category/track labels, not the large-text role solely because they appear above results. Existing a/b SVG5.02/6.02pt differences are retained serialization, not a reason to introduce unrelated overrides in c. `verification/TYPOGRAPHY_COMPARISON.tsv` records every old/new c text element and an actual a/b example; `THEME_ROLES.json` records the source constants and applied roles.

Two inherited composition properties are deliberately preserved: the existing a/b/c panel keys are7pt, although the general theme's panel-label constant is8pt; the existing canvas is approximately180×166mm, although the theme's new-main-figure target is183mm. The user requested c-only refinement without resizing the figure or changing a/b. C's tag size is derived from the actual retained a/b keys, not an arbitrary new override. Axis-title baselines and all panel-label coordinates remain unchanged.

## Validation and preservation

Full450dpiPNG, cropped450dpiPNG and actual-PDF72dpi publication-size raster visually inspected in the assembled composition. Miniatures are more distinct; AP is lower and more cohesive; text roles now match the neighboring panels. No collision, clipping or unexpected spacing issue was found, and no further render iteration was needed.

Executed `code/verify.py` checks all full-precision values/three-decimal strings, unchanged text/content/colors/x coordinates/shapes, only uniform vertical translation of conceptual profiles, exact theme roles, larger miniature gap, unchanged guide lower boundary, lower/tighter AP rows, exact bottom-title alignment, text≥5pt/bounds/collisions, byte-identical rebuilds, embedded Arial contours, unchanged a/b SVG objects and zero outside-c pixels at450dpiPNG/150dpiPDF. Prior alignment/baseline, hierarchy, PR/AP, independent scientific audit and frozen v22 seals all pass. `verification/FINAL_CHECK.json` records executed evidence. The caption is byte-identical to the prior candidate; scientific labels, controls and results are unchanged.

## Reproduction

Exact commands are in [COMMANDS.md](COMMANDS.md). `code/build.py` and `theme.py` implement layout/typography only. Full-precision metrics are inherited from the validated summary; no evaluator or baseline audit is rerun. `render.py` uses the existing documented Fontconfig/librsvg/Cairo route, `inspect_pdf.py` uses native Poppler, and the builder/verifiers run in the verified project SIF. Source snapshots and original hashes are in `source_data/INPUTS.json`.

To reproduce without overwriting retained outputs, copy this package to a new directory directly under the repository's `audit/`, clear only that new copy's generated `figures/` and `verification/` outputs, recreate empty output directories and run the documented commands. Builders/exporters refuse existing figure outputs. Verify the timestamp-independent package seal with `python -B code/seal.py --verify`.

The preceding separate [baseline explanation](../fig3c_final_alignment_baseline_check_20261112/BASELINE_AUDIT.md) remains authoritative; this refinement introduces no new statistical interpretation. New candidate only, awaiting author review.

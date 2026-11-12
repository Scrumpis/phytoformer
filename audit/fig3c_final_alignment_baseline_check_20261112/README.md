# Fig. 3c final alignment and separate baseline check

Only three presentation edits were made to the preceding hierarchy-refinement candidate:

1. Removed the upper-right word “Schematic”; the unchanged caption still identifies conceptual profiles.
2. Moved the quantitative legend down9pt, leaving >5pt clear glyph separation from the H3K4me3 heading.
3. Moved the AP axis title up2.89pt to the **exact466.11pt global baseline** of panel b's Scaffold4 title. Its horizontal center and the data area are unchanged.

Full Figure3: [PDF](figures/Fig3.pdf), [SVG](figures/Fig3.svg), [450dpiPNG](figures/Fig3.png).
Panelc: [PDF](figures/Fig3c.pdf), [SVG](figures/Fig3c.svg), [450dpiPNG](figures/Fig3c.png).

See [BASELINE_AUDIT.md](BASELINE_AUDIT.md) for the separately requested calculation audit. All AP values, selected controls, populations and methods remain unchanged. In particular, H3K27me3's two0.212labels reflect rounding; maximum membership is almost constant. The [caption](LEGEND.md) is byte-identical to the preceding candidate. No new clarification was added to the artwork or caption pending review.

## Reproducibility and checks

`code/build.py` is the preceding rendering implementation with only the specified text/coordinate edits. Source snapshots and hashes are in `source_data/INPUTS.json`. `code/baseline_check.py` performs the targeted independent tie/AP calculation using retained regional arrays in `audit/fig3c_independent_publication_audit_20261110/results/`; exact paths/hashes are in `verification/BASELINE_CHECK.json`. These small retained scientific input arrays are reused in place, not silently regenerated or copied into new scientific outputs.

`code/verify.py` normalizes exactly six changed attributes (three legend dots, two legend labels, one axis-title label), removes the one requested old text node and checks **every other panelc SVG object is identical**. It also checks values, glyph bounds/fonts, schematic geometry, a/b SVG/pixels, exact title-baseline alignment and byte-identical SVG rebuilds. `FINAL_CHECK.json` is the executed record; actual PDF print/detail rasters and font metadata are under `verification/`. `code/font_identity.py` matches embedded Arial contours despite inherited Cairo subset aliases.

See [COMMANDS.md](COMMANDS.md) for execution. Build, baseline check and layout verification use the verified project SIF; export/Poppler use the documented native presentation route. No inference, fitting, raw mapping/peak calling, scientific parameter change, GPU or job. New review candidate only; no main manuscript-artwork promotion or manuscript edit.

`SHA256SUMS` inventories content independently of timestamps. Run `python -B code/seal.py --verify` to check it. To reproduce, copy the package to another directory directly under `audit/`, clear only that new copy's generated figures/verification outputs, recreate empty directories, and run the documented commands. Existing figure outputs are protected against overwrite.

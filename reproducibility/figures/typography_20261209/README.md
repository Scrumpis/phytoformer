# Pearson-label presentation correction — December 9, 2026

Use these corrected SVG/PDF/PNG derivatives for current manuscript assembly. The historical
`reference/` files, all 383 sealed scientific source/reference files and their SHA256SUMS remain
unchanged. This is a typography overlay, not a replacement scientific analysis or new model/data version.

- [Figure 1 PNG](fig1/Fig1.png), [PDF](fig1/Fig1.pdf), [SVG](fig1/Fig1.svg)
- [Figure 2 PNG](fig2/Fig2.png), [PDF](fig2/Fig2.pdf), [SVG](fig2/Fig2.svg)
- [Figure 2c PNG](fig2/Fig2c.png), [PDF](fig2/Fig2c.pdf), [SVG](fig2/Fig2c.svg)
- [Figure 3 PNG](fig3/Fig3.png), [PDF](fig3/Fig3.pdf), [SVG](fig3/Fig3.svg)
- [Extended Data Figure 5 PNG](ed5/Extended_Data_scratch_vs_fine_tuning.png),
  [PDF](ed5/Extended_Data_scratch_vs_fine_tuning.pdf), [SVG](ed5/Extended_Data_scratch_vs_fine_tuning.svg)

Individual Fig1a/b/c/d and Fig2a/b/c panel exports are also included. The [manifest](manifest.json)
lists all 36 affected SVG/PDF/PNG files, hashes, symbol counts and equal before/after non-text geometry
hashes. ED1/2/3/4/6 already use outlined/explicitly oblique symbols and are unchanged. Fig3c has no
Pearson label; its independent exports are unchanged.

## Regeneration

First run the existing sealed `reproducibility/render.py` producer into a **new external** directory
using its recorded SIF, fonts and, for R figures, R library. No inference/evaluation is required.
Then finalize every affected SVG, its PNG/PDF and all individual panels with the native documented
Cairo/librsvg route:

```bash
python3 -B reproducibility/pearson_typography.py \
  --source /outputs/new-fig1-raw --out /outputs/new-fig1-final --font-dir /licensed/fonts
# For Fig2 and ED5 add --pixel-fit-white; omit it for Fig1 and Fig3.
```

The finalizer preserves all non-text SVG geometry. A regular Arial r glyph is explicitly slanted
12 degrees, matching the existing Extended Data convention, then shared across SVG, PDF and PNG.
It cannot fall back to an upright raster glyph when Arial Italic is unavailable. Existing destinations
are refused. Source fonts remain external; no font program is included. Original render receipts are
preserved in the raw output; the final output gets updated hashes and `pearson_typography.json`.

This change affects rendering scripts/templates as well as generated images. Four unsealed legacy
R plotting labels now use `italic(r)`; computations and readers are unchanged. For sealed Python
diagnostic/experiment producers, use the presentation-only wrapper with the original arguments:

```bash
python -B plots/run_python_plot.py finetune/eval_enformer.py ORIGINAL_ARGUMENTS
python -B plots/run_python_plot.py zero_shot/eval_zero_shot.py ORIGINAL_ARGUMENTS
```

The wrapper also applies to the sealed subset-comparison and H2A.Z plotting producers. It changes
only text during SVG/PDF/PNG export, restores the original text artists afterward, and preserves the
original script, CLI, numerical values and computations. Direct historical producer invocation remains
available for byte/provenance comparisons. Old private research outputs were not silently overwritten.

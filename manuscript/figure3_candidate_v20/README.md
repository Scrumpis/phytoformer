# Figure 3 v20 — A. lyrata mark labels

Continuation of the tissue color revision in v19. Panel 3a labels now show `H3K4me3` with
`(active)` directly below and `H3K27me3` with `(repressive)` directly below. Existing Arial style,
right alignment, row positions and matrix geometry are retained; the two labels are stacked inside
their existing row bands.

The v19 tissue color assignments and legend are unchanged. All352 Pearson values, both correlation
heatmap rows, panel3b, panel3c and source data are unchanged. Panel b/c SVG/PDF/PNG files are exact
copies of v19. The integrated figure and panel a have fresh PDF/SVG/450dpi PNG exports.

```bash
FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf \
  python -B manuscript/figure3_candidate_v20/code/build.py
python -B \
  manuscript/figure3_candidate_v20/code/validate.py
```

Validation checks the two text elements, unchanged correlation/tissue data, exact panel b/c copies,
and confines integrated pixel changes to the two mark-label regions. Outputs are versioned and the build
refuses to overwrite them. No scientific calculation, inference, Slurm job, manuscript edit or registry
promotion occurred.

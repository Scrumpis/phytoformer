# Figure 3 v21 — Leaf annotation contrast

Versioned continuation from v20. The Leaf tissue-strip cells and their legend swatch changed from
`#B55F6C` to `#873F50`, a deeper burgundy that separates the tissue annotation from the heatmap's
negative-correlation red (`#D98C86`). The heatmap palette and values, all other tissue colors, labels,
layout, and all content in panels 3b/3c remain unchanged.

Rebuild and validate with:

```bash
FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf \
  python -B manuscript/figure3_candidate_v21/code/build.py
python -B manuscript/figure3_candidate_v21/code/validate.py
```

Outputs use versioned names; the build refuses to overwrite an existing v21 integrated SVG.

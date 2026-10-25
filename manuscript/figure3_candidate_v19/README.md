# Figure 3 v19 — tissue annotation colors

Style-only update from v18. Starting branch `main`, commit
`bbbef0752a7d28114ec752482dff8edab7931ada`. Existing v17/v18 outputs and all scientific data are preserved.

| Tissue | Original | v19 |
|---|---|---|
| Seedling | `#A6D98C` | unchanged |
| Leaf | `#73BFB2` | muted dark red `#B55F6C` |
| Root | `#D98C99` | dark tan `#9B7A56` |
| Shoot | `#799ABE` | unchanged |
| Pollen | `#A9A96F` | former seed color `#E6D999` |
| Seed | `#E6D999` | former pollen color `#A9A96F` |
| Guard cell | `#9095A0` | muted purple `#81718F` |
| Mesophyll | `#98C9C5` | unchanged |
| Rosette | `#639087` | unchanged |
| Unknown | `#C6C6C6` | unchanged |

The original seed/pollen colors were read from the accepted v16 provenance and copied into
`provenance.json` before applying the swap. The same tissue mapping colors all176 annotation-strip
cells and11 legend keys.65 cells and5 legend swatches change color; the other positions are re-emitted
with their exact original fills because their mapped tissue colors stay unchanged.

Correlation values, row order, Pearson diverging scale and colorbar, labels, geometry, signal tracks,
enrichment curves, panels b/c and source tables are unchanged. PDF/SVG/450dpi PNG exports are supplied
for the integrated figure and panels a–c. B and c files are byte-identical copies of v18.

`code/build.py` uses the established system librsvg/Cairo export helper and repository Arial font
configuration. Its SVG edits target only tissue strips and corresponding legend swatches. The seed/pollen
source values, complete before/after mapping, source hashes and changed fill coordinates are recorded in
`provenance.json`. Exact copied tables and validation output are retained in `source_data/` and `validation.json`.
`qc/` has a visual before/after palette comparison and protanopia/deuteranopia previews generated using
the existing colorspace2.1.0 library; `changed_tissue_separation.tsv` records nearest-neighbor DeltaE76
for the changed categories. These previews are qualitative checks.

Rebuild from repository root:

```bash
FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf \
  python -B manuscript/figure3_candidate_v19/code/build.py
PYTHONDONTWRITEBYTECODE=1 /mnt/home/john7932/anaconda3/envs/enformer/bin/python -B \
  manuscript/figure3_candidate_v19/code/validate.py
Rscript manuscript/figure3_candidate_v19/code/color_vision_check.R
python tools/validate_repository_structure.py
```

The build fails if integrated output already exists. It performs no inference, numerical calculations,
Slurm work, package installations or manuscript/manifest updates. Use the v19 files for review; no freeze
or promotion is implied.

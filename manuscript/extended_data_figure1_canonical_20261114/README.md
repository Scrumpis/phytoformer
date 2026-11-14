# Canonical Extended Data Figure 1 — approved 14 November 2026

The author's approval (“Commit that and make it the canonical ED1.”) freezes the
cropped scripted workflow illustration from `docs/ed1_revision_20261114/exports/`.
`Extended_data_fig1.png`, `.svg` and `.pdf` are byte-for-byte copies of the approved
exports. No rendering or scientific computation was performed during promotion.

This package is the canonical ED1 source/output location. The Word manuscript has
not been modified. Earlier audits and staged packages remain historical evidence;
their prior “staged” or missing-source statements describe their own earlier state.

- `code/build_ed1.py`: exact approved builder, including the reusable phylogenetic
  extension behind `--include-phylogenetic-extension`. The default cropped output
  is canonical; the optional full-height rendering is not manuscript artwork.
- `code/BASE_SOURCE.json`: retained reconstruction lineage; historical absolute
  paths are provenance metadata, not required inputs to regeneration.
- `source_data/`: unchanged approved build manifest, label inventory and validation,
  plus the registry snapshot immediately before promotion.
- `FREEZE.json`: author approval, copy identities, scope and runtime record.
- `SHA256SUMS`: immutable package identities.
- `code/verify_freeze.py`: standard-library integrity, exact-copy and registry checks.

The figure is an illustrative workflow, not a new numerical analysis. The peak
profiles and example table values are schematic. It uses project Arial and
`plots/fig1_theme.R`; italic glyphs are editable vector outlines, while other SVG
labels remain text. No original editable PowerPoint source was recovered. The
approved reconstruction and styling limitations remain documented in the staged
README and build manifest.

## Regeneration into a new directory

From the repository root, using the documented existing Enformer SIF:

```bash
singularity exec --cleanenv \
  --env PYTHONDONTWRITEBYTECODE=1,MPLCONFIGDIR=/tmp/phytoformer-ed1-mpl,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  ../enformer-pytorch.sif python -B \
  manuscript/extended_data_figure1_canonical_20261114/code/build_ed1.py \
  --out /tmp/phytoformer-ed1-reproduction
```

Choose a fresh output directory: the builder refuses an existing directory. Do not
render into this frozen package. For follow-up work, add
`--include-phylogenetic-extension` with a different new output directory. The
builder is identical to the staged source whose two modes were successfully
executed. Moving the script changes path metadata in the build manifest, without
changing its drawing instructions.

Runtime recorded for the approved render: Python 3.10.12, Matplotlib 3.10.0;
SIF SHA256 `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`.
Width 89 mm, height 126.9074 mm; PNG 1576 × 2248 at 450 dpi. SVG/PDF contain
vector artwork, with no embedded raster images. Font, theme and source identities
are recorded in `source_data/approved_BUILD_MANIFEST.json`.

## Validate the freeze

```bash
python -B manuscript/extended_data_figure1_canonical_20261114/code/verify_freeze.py
```

The verifier checks every sealed file, the exact approved copies, builder and
font/theme identities, registry pointers, cropped content and shaded-label checks.
It also confirms that all pre-existing scientific registry entries remain intact.
Validation here establishes identity and recorded rendering checks, not a new
end-to-end biological reproduction. The approval package, comparison and optional
footer render remain in `docs/ed1_revision_20261114/`.

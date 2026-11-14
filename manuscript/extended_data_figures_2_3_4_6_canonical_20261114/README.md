# Canonical Extended Data Figures 2, 3, 4 and 6

Frozen 14 November 2026 following the author's approval: “Perfect! Great work.
Freeze those as canoncical figs for the manuscript and commit.”

The twelve `Extended_data_fig{2,3,4,6}.{png,svg,pdf}` files are exact copies of
the approved formatting revisions in `audit/extended_data_formatting_20261114/`.
No figure was regenerated during promotion. The source scripts, formatting
records and validation evidence were copied unchanged. The Word manuscript,
captions, results, scales and analyses remain unchanged.

| Manuscript figure | Scientific identity | Historical artwork alias |
|---|---|---|
| ED2 | Class-resolved zero-shot transfer matrices | `Figure_S1_transfer_matrices` |
| ED3 | Donor-class-balanced zero-shot correlations | `Figure_S2_balanced_candidates` |
| ED4 | Winning-output composition and class correspondence | `Figure_S3_winners_specificity` |
| ED6 | Three single-track H2A.Z adaptations and cross-feature associations | `Supplement_H2AZ_three_single_track` |

The older `manuscript/extended_data_figure2_canonical_20261004/` package is the
scratch-versus-fine-tuning comparison, **ED5 in the current manuscript**. It is
untouched. Its former `supplementary.extended_data_figure2` registry record is
retained exactly under `supplementary.extended_data_figure5`; the current ED2
entry now identifies the approved transfer matrices. The pre-promotion registry
snapshot preserves the historical keys and all statistics.

## Contents and integrity

- `FREEZE.json`: approval, exact source/destination hashes, runtime provenance,
  numbering decision and promotion scope.
- `SHA256SUMS`: immutable package inventory.
- `code/figures.py`, `code/render_ed6.py`, `code/formatting.py`: exact approved
  generation source. The shared formatter edits source artists before export;
  no final SVG/PDF is manually edited.
- `source_data/`: original build manifest, input identities, formatting records,
  validation result and pre-promotion registry snapshot.
- `code/verify_freeze.py`: read-only standard-library checks for all package
  hashes, approved copies, current registry pointers, old frozen packages and
  (optionally) the exact scope of the promotion.

```bash
python -B manuscript/extended_data_figures_2_3_4_6_canonical_20261114/code/verify_freeze.py
# Also validate that the registry differs from the saved pre-promotion version
# only by this freeze and the documented ED5 numbering correction:
python -B manuscript/extended_data_figures_2_3_4_6_canonical_20261114/code/verify_freeze.py --check-promotion-scope
```

The default check permits unrelated future registry additions. The optional
promotion-scope check is specific to this promotion's registry state. Older
frozen ED1's verifier also compares the entire registry to its earlier snapshot;
its snapshot comparison predates these additions. This verifier checks ED1's
unchanged seal and pointers directly without modifying its frozen source.

## Regeneration into fresh directories

From the repository root, use the documented existing Enformer SIF, recorded
SHA256 `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`.
The approved execution used Python 3.10.12 and Matplotlib 3.10.0 with project
Arial/Arial Bold. Promotion is a file-copy operation and does not claim a new
container run or new scientific validation.

```bash
singularity exec --cleanenv \
  --env PYTHONDONTWRITEBYTECODE=1,MPLCONFIGDIR=/tmp/phytoformer-ed-format-mpl,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  ../enformer-pytorch.sif python -B \
  manuscript/extended_data_figures_2_3_4_6_canonical_20261114/code/figures.py \
  --source revalidation/fig1_donor_structure_20261022/results_v2 \
  --out /tmp/phytoformer-ed-donor-reproduction

singularity exec --cleanenv \
  --env PYTHONDONTWRITEBYTECODE=1,MPLCONFIGDIR=/tmp/phytoformer-ed-format-mpl,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  ../enformer-pytorch.sif python -B \
  manuscript/extended_data_figures_2_3_4_6_canonical_20261114/code/render_ed6.py \
  --source research/experiments/h2az_only/runs/three_single_track_summary_v1 \
  --out /tmp/phytoformer-ed6-reproduction
```

Both output directories must be new; never render into this frozen package.
These are the approved builders at their frozen locations, with unchanged drawing
instructions. They require the existing result tables, three ED6 locus files,
replicate configuration, shared project fonts and donor-analysis constants module;
they are not an image-only standalone distribution. Input identities are in
`source_data/INPUT_IDENTITIES.json`. ED6 reads saved statistics and locus values;
it does not load genome-wide bins or rerun statistical analysis.

The approved validation reproduced every original SVG's geometry exactly before
formatting. Revised values, statistics, scales, colours and dimensions were
unchanged. ED3/4/6 non-text geometry remained exact; ED2's colorbar differed only
by at most 0.000001 pt export rounding. Correlation labels are editable Arial
outlines with only r obliqued by 12 degrees; other existing labels remain text.
Original font sizes and export bounds are retained. Independent SVG/PDF previews
and before/after comparisons were visually inspected, with no unresolved
formatting issues. See the retained approved audit package for those comparisons,
logs, original scripts and verification details.

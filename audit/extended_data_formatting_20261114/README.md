# Extended Data formatting revision — 14 November 2026

Formatting-only source revision for current manuscript ED2, ED3, ED4 and ED6.
No manuscript/caption, data, statistical result, original output or frozen package
was modified. All changes occur in source figure artists before export, never by
editing an exported SVG/PDF. Earlier outputs and their recorded hashes remain intact.

## Sources and revised outputs

| Manuscript figure | Recorded original builder / output alias | Revised outputs |
|---|---|---|
| ED2 | `revalidation/fig1_donor_structure_20261022/figures.py`; `figures_v4/Figure_S1_transfer_matrices` | [SVG](donor_figures/Extended_data_fig2.svg), [PDF](donor_figures/Extended_data_fig2.pdf), [PNG](donor_figures/Extended_data_fig2.png) |
| ED3 | Same builder; `figures_v4/Figure_S2_balanced_candidates` | [SVG](donor_figures/Extended_data_fig3.svg), [PDF](donor_figures/Extended_data_fig3.pdf), [PNG](donor_figures/Extended_data_fig3.png) |
| ED4 | Same builder; `figures_v4/Figure_S3_winners_specificity` | [SVG](donor_figures/Extended_data_fig4.svg), [PDF](donor_figures/Extended_data_fig4.pdf), [PNG](donor_figures/Extended_data_fig4.png) |
| ED6 | `research/experiments/h2az_only/runs/three_single_track_summary_v1/summarize_replicates.source.py`; `Supplement_H2AZ_three_single_track` | [SVG](ed6/Extended_data_fig6.svg), [PDF](ed6/Extended_data_fig6.pdf), [PNG](ed6/Extended_data_fig6.png) |

Revised source files:

- `code/figures.py`: copy of the verified executed donor-figure builder, routed to
  the formatting helper and standardized manuscript filenames. Reads the unchanged
  `revalidation/fig1_donor_structure_20261022/results_v2/` tables.
- `code/render_ed6.py`: plotting block copied from the actual recorded ED6 source,
  with a small input loader for saved `cross_species_metrics.tsv`,
  `chromatin_context_enrichment.tsv`, `replicate_runs.json`, primary-fraction config
  and the three recorded `analysis/illustrative_locus.tsv` files. Does not run the
  original summary's upstream checks/aggregation, read genome-wide bins, or
  recalculate enrichment, correlations, bootstrap intervals or model predictions.
- `code/formatting.py`: shared requested text edits and fixed-layout export.
  Original sources are preserved in `originals/`.

The current shared ED6 summarizer differs from the recorded source only in its
repository-root resolver; the recorded plotting block was used. Donor source
SHA256 matches the executed `figures_v4/figure_provenance.json` exactly.

## Requested corrections

- ED2/4: replace each descriptive left title with its original panel letter in
  Arial Bold, retaining the exact SVG letter x/y/transform and 8 pt size. Axis
  labels, legends, numerical cell annotations, footnotes and other text remain.
- ED6: keep a/b unchanged and bold; move c downward **4.2768 pt** to the same
  baseline as a/b, retaining its x position. All letters remain Arial Bold 8 pt.
- ED2/3/6: use roman `Pearson's` and italic lowercase r. The r in ED2's Δr label
  is also italic. Project Arial outlines with a 12-degree oblique transform for r
  avoid silently substituting a different italic font. These correlation labels
  are editable vector paths; all other existing labels remain SVG text.
- Preserve original axes, bounds, sizes, scales and colours: the builder first
  renders the original SVG, captures its exact layout/bounds, disables automatic
  reflow, then applies formatting and saves SVG/PDF/PNG using those bounds.

## Reproduction

From the repository root, use the existing documented Enformer SIF, freshly
verified SHA256 `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`.
Executed runtime: Python 3.10.12, Matplotlib 3.10.0; project Arial/Arial Bold fonts.
Original figure typography and raster dpi (180 donor figures, 300 ED6) are retained.

```bash
singularity exec --cleanenv \
  --env PYTHONDONTWRITEBYTECODE=1,MPLCONFIGDIR=/tmp/phytoformer-ed-format-mpl,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  ../enformer-pytorch.sif python -B audit/extended_data_formatting_20261114/code/figures.py \
  --source revalidation/fig1_donor_structure_20261022/results_v2 \
  --out audit/extended_data_formatting_20261114/donor_figures

singularity exec --cleanenv \
  --env PYTHONDONTWRITEBYTECODE=1,MPLCONFIGDIR=/tmp/phytoformer-ed-format-mpl,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  ../enformer-pytorch.sif python -B audit/extended_data_formatting_20261114/code/render_ed6.py \
  --source research/experiments/h2az_only/runs/three_single_track_summary_v1 \
  --out audit/extended_data_formatting_20261114/ed6
```

Both commands completed successfully with clean logs (`donor_render.log`,
`ed6_render.log`). Output directories must be new; choose fresh paths on repeat
runs. Baseline SVGs are validation artifacts, not revised figure exports.

## Verification

```bash
python -B audit/extended_data_formatting_20261114/code/verify_outputs.py
bash audit/extended_data_formatting_20261114/code/make_previews.sh /tmp/phytoformer-ed-previews
```

Choose a fresh preview directory; the SVG inspection helper refuses an existing PNG.

`verification.json`: all four figures pass. Fifty source/input/output identities
remain unchanged. Every rebuilt original reproduces the existing original SVG
geometry exactly, independently establishing that the correct figure lineage
and inputs were used. Revised data artists retain identical values/colours/scales
and axes; only permitted text changes occur. All unrequested SVG text is identical.

Non-text geometry is exact for ED3/4/6. ED2 differs only by ≤0.000001 pt rounding
in exported colorbar coordinates after freezing layout; underlying values, scales
and colours are identical. SVG point dimensions and PNG pixel dimensions match
the existing outputs exactly for all four figures. New outlined labels lie inside
the preserved canvas. No SVG/PDF raster images were introduced; PDF fonts are
embedded Arial regular/bold.

Poppler-rendered PDF, independent librsvg 2.52.5 previews and before/after comparisons
were visually inspected for wording, italic r, panel alignment, clipping and label
collisions. No unresolved formatting issues found. Native tools only inspect or
assemble previews; figure generation uses the SIF. Comparisons are **original left,
revised right**:

- [ED2 comparison](previews/ED2_comparison.png)
- [ED3 comparison](previews/ED3_comparison.png)
- [ED4 comparison](previews/ED4_comparison.png)
- [ED6 comparison](previews/ED6_comparison.png)

Preflight passed `python -B analysis_records/20261022/verify_record.py` (72 records)
and `python -B tools/validate_repository_structure.py` (2083 hashes; 958 local
artifacts not requested, 33 caches excluded). No model/analysis rerun, job, commit,
push, manuscript edit or canonical promotion was performed. This package is the
revised figure-generation source and output set; historical frozen packages are
preserved rather than rewritten.

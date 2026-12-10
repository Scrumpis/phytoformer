# Plotting

Pearson correlation symbols use italic *r*. Current manuscript PNG/PDF/SVG outputs and the
presentation-only finalizer are documented in the [typography correction](../reproducibility/figures/typography_20261209/README.md).
Run sealed Python evaluation/experiment producers through `plots/run_python_plot.py` when generating
new plots; it styles text at export without changing the sealed source or numerical calculations.

[Project](../README.md) · [Installation](../docs/INSTALLATION.md) · [Manuscript reproduction](../reproducibility/README.md)

Use the public wrapper for new correlation histograms or subset-size comparisons. It reuses existing
plot calculations with an explicit font configuration and protects existing outputs.

## Inputs and environment

Provide a readable input table in the selected panel's format and a new output directory outside the
repository. The histogram uses `fig2a_track_correlation_histogram.R`; subset comparisons use
`fig2b_subset_track_count_performance.R`. Inspect those readers for column requirements.
Use the recorded R/plotting environment and [font requirements](../docs/MANUSCRIPT_REPRODUCTION.md#font-requirements).
Public plots default to Liberation Sans; appropriately licensed external Arial remains optional.

## Entry points

```bash
# Configuration-only probe; does not render or load scientific data:
Rscript plots/run_public_plot.R --check-font
```

In the appropriate plotting environment, the supported rendering interfaces are:

```bash
Rscript plots/run_public_plot.R histogram /path/to/per_track_metrics.csv /path/to/new_histogram
Rscript plots/run_public_plot.R subset-comparison /path/to/subset_metrics.csv /path/to/new_comparison
```

These are parameterized interfaces, not a bundled-data demo or a claim that a new container build
has been validated. Outputs are written under the new directory. Missing fonts, unreadable input,
existing outputs and output paths inside the repository fail explicitly.

## Manuscript figures

The files here include historical plotting components. They do not alone identify final manuscript
artwork: current figures and their exact sources are under `reproducibility/figures/`, selected by the
[reproduction guide](../reproducibility/README.md). Do not render into those frozen packages.
Original Fig.3a/b and corrected Fig.3c retain distinct prediction histories; older violin/enrichment
examples are not current panel authorities. Mixed R/Python preparation and parent dependencies are
documented in [detailed reproduction](../docs/MANUSCRIPT_REPRODUCTION.md).

[Container status](../docs/CONTAINER_EXECUTION.md) distinguishes retained SIF evidence from candidate
recipes. A verified public image download is not yet available; no historical image tag is advertised
as a supported installation command.

Python research previews use `plots/public_font.py`: Liberation Sans by default,
`PHYTOFORMER_PLOT_FONT` for an explicit installed font, or `PHYTOFORMER_ARIAL_DIR`
for licensed external Arial. Missing fonts fail explicitly. These previews do not replace
the separate, font-locked manuscript builders. No font is copied into run snapshots.

# Shared plotting utilities

Current manuscript builders, numerical inputs and canonical SVG/PDF/PNG outputs are under
[reproducibility/figures](../reproducibility/README.md). `fig1_theme.R` provides the shared R theme;
`public_font.py` configures fonts for evaluation and experiment plots.

The common [SVG exporter](../reproducibility/figures/export_svg.py) outlines correlation symbols before
exporting PDF and PNG, so italic *r* survives font lookup and rasterization. Python manuscript builders
use [matplotlib_style.py](../reproducibility/figures/matplotlib_style.py) for the same purpose.
Run the maintained builders directly; no correction wrapper or historical revision sequence is needed.

Use [phytoformer-plots](../containers/README.md) for R figures and the model image for Python figures.
The published plotting image includes the pinned R additions. Exact manuscript typography requires
the external licensed fonts described in the
[reproduction guide](../reproducibility/README.md#fonts-and-rendering-dependencies). General evaluation
plots use Matplotlib’s bundled DejaVu Sans by default, or an explicit installed `PHYTOFORMER_PLOT_FONT`.

[install_library.R](install_library.R) builds the exact R plotting additions from the public sources
and SHA-256 identities in [requirements.tsv](requirements.tsv). [Dockerfile](Dockerfile) uses that
same installer and a pinned `phytoformer-plots` base. It does not fetch latest scientific packages.

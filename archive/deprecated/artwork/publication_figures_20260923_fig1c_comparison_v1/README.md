# Figure 1c presentation candidates, 2026-09-23

Only panel c changed. Both candidates retain one x-position per category,
canonical category labels/colors, a gray shuffled left half, observed-blue right
half, black best-match median, zero line, and the preceding y limits. Density
bandwidth remains 0.008 with 1,024 grid values, trimmed to observed extrema.
Each half independently normalizes to maximum width 0.34 (not sample size).
Nested central violins normalize to half-width 0.135. No pairwise points are drawn.

A: nested_violins — narrower central category-colored best-match violins;
three transcription points with tiny horizontal offsets, no transcription KDE.
B: best_match_points — category-colored best-match points with deterministic
horizontal offsets (no y jitter), plus subtle gray shuffled-best median ticks.
Both use exact requested compact legend terms and no explanatory footer.

Open compare.html for side-by-side panels. Each candidate provides Fig1.svg,
Fig1.pdf, Fig1.png, and standalone panels/Fig1c.svg/.pdf/.png.
Panel sizes remain 89 × 86 mm; full figures retain 183 × 158 mm layout.

## Proposed caption addition

Within each category, left gray and right blue half-violins show genomic-window-
shuffled and observed pairwise correlations, respectively (n × 5,313 values per
condition); widths are normalized independently and do not encode sample size.
Category colors show one observed best match per Arabidopsis track, with black
bars denoting medians. For candidate A these are central violins, except for
transcription (three points). For candidate B these are individual points;
gray ticks denote the median shuffled maximum after identical selection across
5,313 human outputs. Horizontal point offsets are for visibility only.

## Validation and provenance

Parent: publication_figures_20260914_fig1_collaborator_v1. Canonical source remains
figure1_publication_20260904_v7, as documented by the parent's input_hashes.json.
Branch publication-audit-hpc, commit 11bb642ebe9b1d897c22149f474cad4e9004e0fc.
Parent hashes and canonical input/artwork hashes remain unchanged. Source files,
statistics, effects, bootstrap draws, and target QC are byte-identical copies.
Panels a/b/d SVGs are byte-identical to the parent (and canonical v7).
No statistical analysis or shuffle was rerun. Category medians/reference ticks
were checked against the existing tables; y limits match the preceding candidate.
PDFs have embedded Arial and no raster images. Both panel PNGs were visually
inspected; nested rendering was stable, so a 5 × 3 fallback was unnecessary.

Executed: each candidate's `bash code/render.sh` using the existing plotting SIF;
`/mnt/home/john7932/anaconda3/envs/enformer/bin/python
publication_figures_20260923_fig1c_comparison_v1/validate.py`; pdfinfo, pdffonts,
and pdfimages (inside validate.py). All final checks passed. Initial sandbox
container extraction attempts failed; approved retries succeeded. The copied
prepare.py/report.py are historical parent snapshots, not entry points for this
presentation-only revision. Use render.sh and the top-level validate.py.

Next action: user compares A/B. Neither candidate has been promoted to canonical.
No HPC job or scientific validation remains necessary for this presentation change.

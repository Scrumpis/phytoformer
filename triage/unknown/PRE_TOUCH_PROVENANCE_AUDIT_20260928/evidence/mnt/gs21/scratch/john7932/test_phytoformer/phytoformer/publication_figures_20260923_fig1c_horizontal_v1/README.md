# Horizontal Figure 1c candidate

New candidate only. Previous split/nested designs are abandoned as design options
but preserved on disk; no canonical or previous candidate file was overwritten.

Five horizontal rows in canonical order show light-gray genomic-window-shuffled
all-pairs density overlaid with canonical-blue observed all-pairs density. Every
curve uses the preceding bandwidth 0.008, 1,024 evaluation points, actual extrema,
and independent peak height 0.43. Width/height do not encode sample size.
Best matches are individual canonical-category-colored points in a narrow strip
above each density; only their vertical position is offset for visibility, never
Pearson r. Short black vertical ticks show observed best-match medians. No best-
match KDE, split violin, or shuffled-best reference is used. One shared horizontal
Pearson-r scale retains the preceding data range with 5% expansion. Gridlines and
explanatory prose are absent; the compact legend uses the requested labels.

Full figure: Fig1.svg / Fig1.pdf / Fig1.png.
Standalone panel: panels/Fig1c.svg / panels/Fig1c.pdf / panels/Fig1c.png.
Dimensions: 183 × 158 mm full figure; 89 × 86 mm standalone panel.

The assembler retains the previous figure's gtable geometry and replaces only
panel c's contents on each output device. This prevents longer category labels
from resizing or moving panels a/b/d. The initial ordinary assembly exposed that
alignment issue; subsequent layout debugging was resolved before final delivery.
The final render is warning-free. Full-figure PNG differences are confined to
panel c; standalone a/b/d SVGs are byte-identical to the parent/canonical panels.

Source: publication_figures_20260914_fig1_collaborator_v1, whose source_data files
are exact copies of canonical figure1_publication_20260904_v7. input_hashes.json
records exact canonical paths/hashes. All source tables, summary statistics,
effect sizes, bootstrap draws and target QC are unchanged copies. No correlation,
shuffle, statistical test, bootstrap, model inference, or category definition was
recomputed. Original and all prior candidate hashes were verified unchanged.

Checks: 175 exact-category best-match points and medians agree with prior values
(to TSV/R roundtrip precision 1e-15); density counts equal n × 5,313; independent
peak heights agree; shared correlation range is preserved. PDFs contain embedded
Arial and no raster images. Full-figure PNG visually inspected.

Commands executed:
- bash publication_figures_20260923_fig1c_horizontal_v1/code/render.sh
  (existing plotting SIF; sandbox extraction failed, approved retries succeeded;
  two intermediate layout-addressing attempts failed, final render passed).
- /mnt/home/john7932/anaconda3/envs/enformer/bin/python
  publication_figures_20260923_fig1c_horizontal_v1/validate.py
  (includes pdfinfo/pdffonts/pdfimages and pixel preservation checks; PASS).
- git diff --check -- PUBLICATION_STATUS.md (PASS).

Caption clarification: Each density represents n × 5,313 pairwise correlations;
each point represents one Arabidopsis target's observed maximum across 5,313 human
outputs. Densities are normalized independently to equal maximum height. Black
ticks mark the median of the observed best matches; vertical point offsets only
aid visibility.

Branch publication-audit-hpc; commit 11bb642ebe9b1d897c22149f474cad4e9004e0fc.
Next action: user visual review of the horizontal candidate. No canonical promotion,
HPC action or unresolved numerical discrepancy.

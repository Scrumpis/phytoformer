# Figure 1 legend and measured-label polish v5

Parent: publication_figures_20261004_fig1_legend_key_v4. New candidate only.

b: added the identical a legend, including Observed above Shuffled, colors, typography, 4-pt key spacing and normalized inside position (.80,.77). Histogram bins/rectangles and annotations unchanged.
c: schematic key centers moved from (4.19,4.75) to (4.23,4.71), reducing separation .56→.48; shapes, bars and labels translated together. Data violins/points unchanged.
d: three displayed track labels now say Measured instead of Observed; track geometry and correlations unchanged.
a unchanged.

Full outputs Fig1.svg/pdf/png; standard individual panel SVG/PDF and c PNG exports. Modified script copies: code/fig1b_best_match_histogram.R, code/fig1c_best_match_categories.R, code/fig1d_genomic_tracks.R, code/render.sh. Sources and statistics unchanged.

Executed existing-container code/render.sh (sandbox extraction failed; approved external retry succeeded) and python3 validate.py (PASS). Checks: parent hashes/source equality, plotted values/statistics identical, a SVG identical, b histogram rectangles unchanged, a/b legend styles and y positions identical, c data geometry and d tracks unchanged, exactly three Measured labels. Full PNG visually inspected. AUDIT.md, validation.json, parent_hashes.json and validation script retained. Canonical and previous candidates preserved. Only new candidate and required PUBLICATION_STATUS.md progress entry written.

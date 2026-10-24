# Panel c legend gap alignment — v7

Only the two legend text anchors changed: Shuffled is right-aligned at x=4.452 and Observed left-aligned at x=4.488. Their central text gap is centered at x=4.47, matching the icon gap. This compensates for unequal word widths without moving the icons or main distributions.

New Fig1.svg/pdf/png and standard panel exports. Modified copies: code/fig1c_best_match_categories.R and code/render.sh. Parent publication_figures_20261004_fig1_compact_key_v6 and canonical outputs preserved.

Existing-container render passed after sandbox extraction failure and approved retry. python3 validate.py PASS: parent hashes unchanged; plotted values/statistics byte-identical; a/b/d SVGs byte-identical; all c polygons/points/lines unchanged; only two text attributes changed. Standalone SVG text-gap midpoint 201.050 pt, icon-gap midpoint 201.055 pt (difference from SVG coordinate rounding). Main layout and data unchanged. Audit, validation script/JSON and parent hashes retained.

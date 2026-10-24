# Compact panel-c key and removal of panel-b legend — v6

Parent: publication_figures_20261004_fig1_legends_measured_v5. New candidate only.

Panel c: schematic icon separation reduced .48→.22 category units; icon centers now 4.36/4.58, shifted down from r=.414 to .375. Same small shapes and black median bars. Labels moved above to r=.402 with wider centers 4.23/4.71, maintaining Shuffled left/Observed right. Main distributions and all main geometry unchanged.
Panel b: restored the exact pre-legend rendering script from v4; redundant legend removed. Panels a/d unchanged.

Written full exports: Fig1.svg/pdf/png; standard panel exports including panels/Fig1c.svg/pdf/png. Modified code copies: fig1b_best_match_histogram.R, fig1c_best_match_categories.R, render.sh. Other scripts and source_data copied unchanged. Parent hashes, validate.py and validation.json retained.

Executed existing-container render.sh (sandbox extraction failure, then approved external success) and python3 validate.py (PASS). Checks include source/parent hashes, byte-identical statistics/plotted values, a/d SVG identity, b byte identity to no-legend v4, unchanged c data polygons/points/lines/text. Full PNG visually inspected. Only new candidate and required PUBLICATION_STATUS.md progress entry written. No scientific changes or canonical overwrites.

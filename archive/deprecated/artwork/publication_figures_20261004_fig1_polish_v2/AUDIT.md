# Figure 1 presentation polish, 2026-10-04

Parent: `publication_figures_20261004_fig1c_best_match_null_v1/`; canonical and parent files preserved.

- c: explicitly use shared Arial typography constants: y-axis title 6 pt, assay labels 5 pt (same as other axis tick labels). These were already the nominal sizes; explicit settings ensure consistency. Zero reference is now black, dotted, 0.4 pt.
- a: legend moved from normalized (.80,.86) to (.80,.77), vertically stacked with Observed above Shuffled.
- b: shuffled-median annotation vjust 2.9→1.5 to match observed-median annotation. The user referred to c, but the named annotations occur in b; this interpretation was stated before implementation. Both SVG labels now have y=19.34.
- d unchanged. Sources, best-match values, medians, density geometry, category assignment and colors unchanged.

New exports: Fig1.svg/pdf/png; panels/Fig1c.svg/pdf/png plus a/b/d panel SVG/PDF exports. Modified copies: code/fig1a_overall_distribution_histogram.R, code/fig1b_best_match_histogram.R, code/fig1c_best_match_categories.R, code/render.sh. Other assembly/theme code is copied unchanged.

Executed render.sh (sandbox extraction failed; approved external existing-container execution succeeded), then `python3 publication_figures_20261004_fig1_polish_v2/validate.py` (PASS). Validation checks parent hashes, source equality, byte-identical plotted values and summaries, unchanged d SVG, aligned b annotations, stacked a legend, and 5-pt rendered assay labels. Full PNG visually inspected. Parent hashes and validation.json retained. Only this new candidate and required PUBLICATION_STATUS.md entry were written. Next: review candidate.

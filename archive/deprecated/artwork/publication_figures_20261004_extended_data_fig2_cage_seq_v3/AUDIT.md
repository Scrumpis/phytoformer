# Extended Data Fig. 2 axis and outer-margin revision

Requested changes only: removed panel b vertical reference line at delta=0; added panel b bottom x-axis using the existing 0.38-pt axis styling. Dashed mean line, histogram, labels, numerical values, point coordinates, panel dimensions and all other SVG content are unchanged. Source table, statistics and input hashes are byte-identical to v1. This is a graphical revision of the same 176-track scratch versus fine-tuning comparison; no scientific calculation changed.

Trimmed only the left/right canvas edges without scaling either panel. Existing top/bottom visible margins measure 86/70 pixels at 450 dpi; both side margins now equal their average, 78 pixels (12.48 pt, 4.403 mm). Raster validation confirms final margins left/top/right/bottom = 78/86/78/70 pixels. Physical canvas now 468.82 × 235.28 pt (165.389 × 83.002 mm), PNG 2930 × 1470 at 450 dpi. SVG/PDF remain vector; PDF embeds Arial and has no raster images.

Commands successfully executed from repository root:
- bash publication_figures_20261004_extended_data_fig2_axes_margins_v2/code/render.sh
- pdffonts publication_figures_20261004_extended_data_fig2_axes_margins_v2/Extended_Data_scratch_vs_fine_tuning.pdf
- pdfimages -list publication_figures_20261004_extended_data_fig2_axes_margins_v2/Extended_Data_scratch_vs_fine_tuning.pdf
- env -u LD_LIBRARY_PATH /usr/bin/python3 inline Cairo raster-margin measurement and assertions
- git diff --check

Validation: reversing the two line changes and canvas crop recovers the v1 SVG byte-for-byte. Input copies match byte-for-byte. Final PNG visually reviewed. An initial default-Python Pillow measurement was unavailable (ModuleNotFoundError); existing system Cairo successfully measured margins instead. Prior v1 exports remain preserved. parent_AUDIT.md and input_hashes.json retain scientific provenance; v1 AUDIT.md documents the preceding approved palette/label revision. No HPC job or external write.

## Final CAGE-seq legend correction

Requested legend text changed from CAGE to CAGE-seq. Only that text element and its natural textLength (23.90 pt at existing 5-pt Arial) changed; its position, font and marker remain unchanged. code/update_legend.py reversibility assertion passed. Executed v3 code/render.sh successfully; final PNG visually reviewed. PDF/SVG and 450-dpi PNG regenerated with existing librsvg/Cairo; no data/statistic or geometry changes. Previous v2 remains preserved.

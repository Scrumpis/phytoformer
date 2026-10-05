# Figure 2c Observed → Measured label-only update

Source: canonical Figure 2 recorded in revalidation/figure2_publication/CANONICAL_NATURE_PLANTS_FIG2.json, root `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3`.

Direct SVG text edit avoids regenerating the figure with the currently modified plotting code. Replaced the visible panel-c y-label and its pre-existing invisible duplicate. Every other SVG byte, including all geometry, colors, positions, font sizes and text lengths, is unchanged. Source figure hash verified against the canonical manifest; original files preserved.

Outputs: Fig2.svg (full updated figure), Fig2c.svg (standalone panel). No PDF/PNG conversion performed, to avoid unrelated rendering changes. Executed python3 update_labels.py; exact inverse-replacement and source-preservation assertions PASS. Hashes retained in validation.json. No data or production script modifications.

## PDF and PNG exports requested subsequently

Added full Fig2.pdf/Fig2.png and standalone Fig2c.pdf/Fig2c.png from the unchanged updated SVGs using system librsvg/Cairo, existing Arial font configuration and 450-dpi PNG dimensions. Command: `env -u LD_LIBRARY_PATH /usr/bin/python3 publication_figures_20261004_fig2c_measured_v1/export_formats.py`. Initial execution encountered a Cairo library-path conflict; clearing LD_LIBRARY_PATH only for this child process resolved it without modifying any environment. PDF verified at 518.74 × 423.02 pt with embedded Arial/Arial Bold; full PNG 3242 × 2644. SVG hashes remain unchanged. Full PNG visually inspected. Export metadata/hashes: export_validation.json. This supersedes the earlier note that only SVG outputs were supplied; no figure data or SVG layout was changed during conversion.

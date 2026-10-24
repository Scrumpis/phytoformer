# Fig. 3a pastel tissue candidate v13

New candidate derived from v12; all previous/canonical outputs preserved. Only tissue display colors changed: each existing RGB channel is blended 25% toward white using round(0.75 × channel + 0.25 × 255). This preserves hue families while softening the strip and keys; unknown remains visibly gray. Exact resulting colors are in provenance.json.

All geometry, typography, legend order/alignment and Pearson colors/scale are unchanged. Rows TSV and column geometry remain byte-identical to v12. All 176 tracks including H3 n=1, all352 original Pearson values, assay boundaries/order and tissue assignments are retained. No correlations or statistics were recomputed. Tissue remains qualitative context.

Executed existing-fontconfig Python code/build.py and existing Enformer-environment Python code/validate.py: PASS. The validator independently checks the requested blend against the parent palette, exact source correlations/order, track-wise strip mapping, unchanged geometry/heatmap fills, and fixed legend/bar positions. Panel PNG visually inspected. Original b/c SVG intact/unscaled;79inherited raster differences disclosed rather than claiming pixel identity. Panel/full SVG/PDF/450-dpi PNG, inputs, rows, provenance, geometry, validation and checksums accompany this audit.

Commands: FONTCONFIG_FILE="$PWD/plots/fontconfig-phytoformer.conf" python3 publication_figures_20261005_fig3a_pastel_tissues_v13/code/build.py; /mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20261005_fig3a_pastel_tissues_v13/code/validate.py; git diff --check.

Next action: visual review; no HPC work required.

# Fig. 3 finishing candidate v15

New-only candidate based on v14; canonical/prior figures preserved. All176tracks including H3n1, all352Pearson values, assay/track order, tissue assignments, pastel palette and Pearson colormap/limits unchanged. Rows TSV byte-identical to parent. No statistical recomputation.

## Layout changes

Matrix origin stays(50,30)pt. Tile width2.4368→2.4668pt (+1.23%), row height23→25pt (+8.7%). Total matrix width454.0768→459.3568pt; nine assay gaps remain2.8pt. Tissue strip moves79→83pt and grows10→11pt. Row separator and strip-to-matrix gap remain1pt. Thus the block expands downward/rightward with unchanged upper-left corner.

Top tissue heading/keys and Pearson block are centered together over the colored matrix, at279.6784pt. The20pt legend/bar gap, one-row keys, heading centered over keys, scale width/style and all font sizes are retained. Assay labels retain identical text/n, right-aligned two-line structure, −58° rotation and5pt Arial, with group positions updated to enlarged blocks and baseline100pt (six below strip). H3 label inset4pt prevents its rotated n=1 clipping at right edge. Y-title centered at56pt with row labels recentered on enlarged rows; horizontal spacing unchanged. Bottom italic species title moves133→130pt to reduce label/title whitespace.

Panel remains510.24×140pt; full figure510.24×470.55pt. Panels b/c original SVG content/positions intact and unscaled;79inherited lower raster differences disclosed rather than claiming pixel identity. Arial/font hierarchy/panel key unchanged.

## Commands and checks

- FONTCONFIG_FILE="$PWD/plots/fontconfig-phytoformer.conf" python3 publication_figures_20261005_fig3a_finishing_v15/code/build.py — successful exports, final build includes H3 inset.
- /mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20261005_fig3a_finishing_v15/code/validate.py — PASS; exact canonical correlation strings, assignments/colors/order, independently derived widened column positions, centered composition and original lower vector content checked. Initial validator adaptation mistakenly expected11assay labels; corrected to10before final successful run.
- Panel PNG visual inspection; git diff --check.

Code/input snapshots, provenance, rows, geometry/validation/checksums and panel/full SVG/PDF/450dpiPNG retained. No jobs/installs/canonical promotion. Next: final draft visual review; no HPC work required.

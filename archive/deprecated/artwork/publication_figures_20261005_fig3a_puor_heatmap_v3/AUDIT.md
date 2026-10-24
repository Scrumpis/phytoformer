# Fig. 3a PuOr polish candidate v3 — 2026-10-05

New candidate only, derived from `publication_figures_20261004_fig3a_tissue_heatmap_v2/`. All current/prior figures and source files remain hash-unchanged. Scientific lineage, input tables, original descriptions, classification assumptions, and row-order rule are inherited without alteration; copied parent audit/provenance and canonical input snapshots are in `inputs/`. `rows.tsv` is byte-identical to v2 (176 tracks, 352 Pearson values).

## Exact correlation range and normalization

Across both columns, true minimum **−0.12029871926759503**, maximum **+0.629785234172928**. These are read from the exact existing `pearson_raw` strings, not recomputed correlations. Plotting limits are **−0.629785234172928 to +0.629785234172928**, calculated as ±max(abs(global min), abs(global max)), with no rounding of normalization limits, no clipping, and no separate negative/positive stretch. Zero maps exactly to #F7F7F7. Color fraction is abs(r)/0.629785234172928 on both sides.

Linear RGB interpolation uses **#542788 → #F7F7F7 → #E66101**, the requested more saturated PuOr-style purple/near-white/burnt-orange palette. This avoids red–green discrimination; no new formal accessibility study is claimed. Equal magnitudes use the same interpolation fraction on either side. The colorbar endpoints label those same limits, rounded only for display to 10 decimal places (−0.6297852342 / +0.6297852342); center is 0. A 4 pt note states `Observed range: −0.120 to 0.630` (three-decimal display rounding, exact values above and in provenance). The positive displayed maximum rounds to 0.630; actual plotting maximum remains 0.629785234172928.

## Presentation changes

- H3K4me3 header is exactly #2E8B57; H3K27me3 header exactly #7B3294, identical to their row-group labels.
- Arial hierarchy: a is 7 pt bold; super-header, target headers, Pearson’s r, and Tissue headings 6 pt; group labels, legend entries and ticks 5 pt; unobtrusive observed-range note 4 pt. A. lyrata and the r in Pearson’s r use italic SVG tspans. Other typography and b/c artwork are preserved.
- Tissue strip width 5 → 4 pt; gap from matrix 6.5 → 3 pt. Right legend labels/swatches are aligned at a shared left edge, with the range note between the colorbar and Tissue key.
- Panel/full geometry remains exactly v2: 180 × 52.21 mm panel, 180 × 168.82 mm full figure. Matrix widths, assay gaps, group labels/counts, 176 individual output rows, and within-group order unchanged. No new biological annotation, clustering, significance testing, or metadata-effect inference. Tissue remains supporting qualitative context only.

## Provenance and validation

`provenance.json` records hashes of every parent file and earlier/canonical sources, exact observed range, limits, palette, normalization, and dimensions. Canonical source remains final A. thaliana-only checkpoint Figure 3 at `/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2/figure/Fig3.svg`; upstream lineage is documented in copied parent audits. No model inference, metric evaluation, or scientific preprocessing was rerun. Source correctness is inherited from the prior canonical work rather than newly independently established.

Commands actually executed successfully:

```bash
FONTCONFIG_FILE="$PWD/plots/fontconfig-phytoformer.conf" python3 publication_figures_20261005_fig3a_puor_heatmap_v3/code/build.py
/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20261005_fig3a_puor_heatmap_v3/code/validate.py
```

Validator confirms exact row-table identity, every correlation string against canonical rankings, all prior hashes, unchanged 176-row coverage/order, independently calculated colors for every cell, symmetric true-extrema limits, header/group color equality, Arial hierarchy/italic tspans, intact lower SVG artwork, and zero lower-panel pixel differences under same-renderer 450-dpi comparison. Original b/c remain unchanged in scale/content, translated 8 pt as in v2. `pdfinfo` confirms unchanged page geometry; `pdffonts` confirms embedded fonts. Panel/full PNGs visually inspected. SHA256SUMS and `git diff --check` pass. Initial new-code render stopped at an f-string quoting syntax error before output; corrected and final commands passed.

Existing system librsvg/Cairo and Enformer validation environment used; no installations, shared-environment changes, HPC jobs, commits, remote writes, canonical promotion, or source edits. Branch/commit: `publication-audit-hpc` / `a69088b7f81d1bbd3f5e78b30092ac2d95b20f46`. Smallest next action: review v3 beside the violin at final publication width; no additional computation required.

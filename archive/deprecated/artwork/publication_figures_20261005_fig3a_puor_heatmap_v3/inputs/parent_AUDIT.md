# Figure 3a tissue heatmap — compact candidate v2

New candidate only; current Fig. 3 and all v1 files are preserved. Branch/commit: `publication-audit-hpc` / `a69088b7f81d1bbd3f5e78b30092ac2d95b20f46` (existing worktree changes retained).

## Changes from v1

- Panel height reduced from 320 to 148 pt (112.89 → 52.21 mm), at the same 180 mm figure width. Heatmap matrix width increased from 274 to 291 pt; columns now have a 1 pt gap. Rows remain distinct vector rectangles, 0.55 pt high, with 2.8 pt gaps between assay blocks. This trades individual-row magnification for a compact main-figure overview.
- Removed the large internal title, growth-condition sentence, experimental-context strip, and bottom legends. A subtle `Observed A. lyrata targets · MN47 young leaf` super-header sits above simple H3K4me3/H3K27me3 headers. Caption should retain 16 h light / 8 h dark and 22.5 °C.
- One subordinate 5 pt-wide Tissue strip; compact Pearson’s r colorbar and tissue key at the right. Arial 5–7 pt; original assay colors, panel-a tag, no gridlines or individual row labels. H3 n=1 remains in its own final block.
- Full copy is 180 × 168.82 mm (510.24 × 478.55 pt), within the repository's 170 mm height convention. It is 8 pt taller than current Fig. 3; b/c are translated down 8 pt with unchanged scale and original SVG artwork. Neither panel is rebuilt.

## Data, ordering, and scale

`rows.tsv` is byte-identical to v1: all 176 IDs, descriptions, tissue categories, reasons/ambiguity notes, 352 Pearson values, and final row order are preserved. Experimental assignments remain in the provenance table but are not plotted. No category changes, row-order adjustments, clustering, correlation recomputation, or significance testing.

Inherited order: H3K36me3, H3K9ac, H3K27ac, H3K4me3, H2A.Z, H3K27me3, H3K4me1, CAGE, ATAC, H3. Within H3K4me3 and H3K27me3, descending correlation against their corresponding target; all others descending maximum across the two targets; channel-index tie-breaker. Metadata is never used for sorting. Gradients within blocks partly reflect this predetermined ordering, not discovered clusters.

**Shared color limits: −0.65 to +0.65, zero-centered.** Observed range across all 352 cells is −0.12029871926759503 to +0.629785234172928. The limit is `ceil(max(abs(r))/0.05) × 0.05`, giving 0.65. No clipping; identical mapping across both columns. Purple negative / off-white zero / orange positive uses the same PuOr-inspired diverging endpoints as v1, with increased sensitivity from range scaling. This avoids a red–green comparison and is intended as a colorblind-friendly diverging palette; no formal accessibility study was performed. Range selection is a transparent visual rescaling, not a change to Pearson values.

Each row is a real A. thaliana model output, evaluated independently against the same two observed MN47 young-leaf datasets. Tissue is **qualitative source context only**, not an inferred tissue effect, matched-training label, or evidence of tissue restriction. Leaf/rosette leaf remain merged; guard cell/mesophyll and whole rosette remain other; germination alone unknown, exactly as v1. The copied `inputs/parent_AUDIT.md` records every assignment rule; per-row reasons remain in `rows.tsv`.

## Provenance and validation

`provenance.json` hashes every prior v1 file and original canonical input, records range, dimensions, counts, and row-order rule. `inputs/` snapshots original canonical SVG/PDF/PNG, rankings, metadata, evaluation summary, and parent audit/provenance. Canonical authority remains `/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2/figure/Fig3.svg`. The inherited scientific lineage is the final A. thaliana-only checkpoint SHA-256 `52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`, 176 zero-shot MN47 predictions, canonical sum/scale1/softclip192 observations, and genome-wide 128-bp evaluation. Values are exactly `pearson_raw` from the two canonical rankings, also used by the violin script. Model inference and metric correctness were not independently revalidated in this presentation-only task.

Successful commands:

```bash
FONTCONFIG_FILE="$PWD/plots/fontconfig-phytoformer.conf" python3 publication_figures_20261004_fig3a_tissue_heatmap_v2/code/build.py
/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20261004_fig3a_tissue_heatmap_v2/code/validate.py
```

Validator confirms byte-identical row table, exact 352 source strings, 176 unique channels, unchanged prior/canonical hashes, 352 heatmap cells plus 176 tissue cells, requested header removals, shared limits, intact embedded lower SVG content, and **zero differing lower-panel pixels** under the same librsvg/Cairo renderer at 450 dpi after alignment. Only the embedded root viewport units are normalized; b/c text, shapes, styles, and geometry are preserved. This compares like-for-like rerenders, not PNG bytes from different renderers. An initial check mistakenly inherited v1's expected 878 antialiasing differences; actual v2 comparison is exactly identical and the check was corrected to require zero.

Also ran `pdfinfo`, `pdffonts`, Arial `fc-match`, `git diff --check`, source/code/status inspection, and SHA256SUMS verification. Arial resolves to repository `plots/arial.ttf`; PDF fonts are embedded. Standalone and full PNGs visually inspected. Uses existing system librsvg/Cairo and existing Enformer environment for validation; no installations, HPC jobs, production-code changes, commits, or canonical promotion.

## Reading the candidate

The two-column view makes the opposing H3K4me3/H3K27me3 assay structure easy to compare directly, while retaining heterogeneous source contexts. The narrow tissue strip supplies row identity without suggesting tissue is a major quantitative result. It remains unbalanced and does not establish a tissue restriction. Compared with the violin, this representation exposes individual outputs and joint target behavior; the violin more directly summarizes distributions. At final width the individual thin rows are an overview, so detailed inspection should use SVG zoom or `rows.tsv`. Smallest next action: visual/caption review beside the current violin; no additional HPC analysis needed.

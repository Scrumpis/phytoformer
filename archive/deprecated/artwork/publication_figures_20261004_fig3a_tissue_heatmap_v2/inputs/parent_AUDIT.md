# Exploratory Fig. 3a metadata heatmap v1

This candidate asks whether assay identity and reported source context clarify A. thaliana → A. lyrata transfer. It is not a replacement canonical figure, clustering analysis, matched-training analysis, or metadata-effect test. No correlations, predictions, or significance tests were recomputed.

## Inputs and scientific lineage

Canonical authority: `/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2/figure/Fig3.svg`, identified by PUBLICATION_STATUS.md and `revalidation/run_fig3_final_canonical_checkpoint.sh`. The wrapper loads the final A. thaliana-only checkpoint (SHA-256 `52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`), predicts all 176 separate output channels on MN47, and evaluates whole-genome predictions against canonical observed sum/scale1/softclip192 128-bp tracks. This task reuses the resulting tables; it does not independently revalidate inference or genome-wide Pearson computation.

`inputs/` contains exact copies of current artwork, target metadata, both complete rankings, and evaluation summary. `provenance.json` records original absolute locations and SHA-256 checksums. Panel a's canonical `read_rankings()` uses `pearson_raw`; every heatmap cell retains that exact source string. Joins check both channel index and track ID, and descriptions agree exactly. Target column 1 is SRR1162929_avg2 (H3K4me3); column 2 is SRR1162931_avg2 (H3K27me3). Both descriptions report young leaves, 16 h light / 8 h dark, 22.5 °C. The archived rankings report 14 scaffolds and 1,546,078 genome-wide bins, rather than a tissue-specific evaluation subset. Metadata file clip/scale columns are historical and are not used to transform values here.

## Fixed ordering and display assumptions

Assay blocks follow the requested order. H3K4me3 rows sort by H3K4me3 correlation descending; H3K27me3 by H3K27me3 descending. Other assays use maximum across the two columns descending, avoiding an assumed one-to-one biological correspondence for other marks. Ties use original integer channel index. Metadata never participates in sorting. No hierarchical clustering or post hoc ordering optimization. Every row remains a distinct output, including duplicate descriptions.

The nine requested categories total 175 outputs. Channel 27 (SRR9119433_avg2; H3) is retained as a final neutral H3 block (n=1); the current violin omits it under its minimum-n filter. This preserves all 176 requested channels without misclassification. Counts: H3K36me3 11, H3K9ac 5, H3K27ac 5, H3K4me3 27, H2A.Z 11, H3K27me3 41, H3K4me1 8, CAGE 3, ATAC 64, H3 1.

Shared limits are −1 to +1, centered on zero. A purple–off-white–orange diverging scale, independent of assay colors, preserves low-amplitude values without stretching each column. It interpolates a ColorBrewer PuOr-inspired palette; it is not a formally audited accessibility guarantee. Assay labels use the existing colors. Arial is resolved from repository `plots/arial.ttf`; labels use existing 5–7 pt conventions. No row labels or gridlines. Gaps delineate assay blocks.

Standalone panel is 180 × 112.89 mm. Composite is 180 × 229.50 mm, taller than the usual main-figure maximum: a deliberate exploratory readability tradeoff. The original lower artwork is embedded without rebuilding/scaling b or c, translated downward by 180 pt. The crop starts at SVG y=140 pt, after original panel-a labels and before panel-b/c content; allocation bounds alone did not include all original panel-a labels. This is not a submission-size recommendation.

## Conservative metadata assignment

`rows.tsv` contains all requested fields plus channel index, the exact assignment reason for each strip, and ambiguity notes. Rules operate only on description strings; no external study lookup, age-based inference, or inference from correlation.

Tissue precedence: explicit root (including root hair/tip) overrides a seedling qualifier; explicit leaf, shoot, then seedling; explicit seed/germinating seed/endosperm/flower/pollen/sperm/microspore gives reproductive / seed. Guard cell and mesophyll remain other because the description does not state leaf source. Whole_rossette remains other because it does not state isolated leaf. Germination alone remains unknown. Ages, light, and temperature do not determine tissue. No tissue is imputed from absent fields.

Experimental precedence: explicit `mutant`, `ddm1`, `hta6712`, `EYFP-ZF`, or `35S_SUC2` gives genetic perturbation (the named shorthand is interpreted as an explicit genetic construct/line, without inferring mechanism). Explicit alcohol, coldtreatment, vernalization, infected, ABA, flg22, timed CO2 exposure, or the explicit repeated temperature-transition string gives environmental/biological treatment. `K27`, `pollinated_styles_PGM`, timed light-only descriptions, constant light/24_0h, and isolated 27C remain unclear: these do not reliably distinguish cultivation from perturbation. This flags rather than resolves those ambiguities. All other nonempty contexts are standard / no explicit perturbation; this means only that no perturbation is explicit in the description, not a verified wild-type untreated control. Missing context would remain unclear.

Stratification alone is treated as cultivation preparation; humidity, ordinary temperatures, photoperiod, ZT sampling, aChIP, pooling, and crude preparation alone do not establish a biological perturbation. Their presence is not evidence that a study lacked other perturbations. Stratification/humidity ambiguities are flagged per row. Unknown tissue remains distinct from other named contexts. All individual flagged rows are recorded verbatim in `ambiguities.tsv`.

## Validation and qualitative assessment

`code/build.py` asserted 176 unique channel rows, complete 2 × 176 grids, exact ID/description joins, and unchanged original hashes. `code/validate.py` independently verifies exact source strings, row order coverage, source preservation, and original lower SVG artwork embedded intact except root viewport units. b/c vector coordinates, text, and styles are unchanged. At 450 dpi, same-renderer pixel comparison gives 878 differing pixels confined to existing italic-r annotation glyphs after translation (raster antialiasing); all other lower-panel pixels match. Thus the raster exports are not claimed byte-identical. PDFs contain embedded fonts. FONTCONFIG_FILE resolves Arial to repository arial.ttf. Full candidate and panel were visually inspected.

Qualitatively the chromatin-state contrast is visible, especially between H3K4me3 and H3K27me3 blocks. Metadata strips are heterogeneous and strongly unbalanced (91 seedling rows; 129 with no explicit perturbation). No obvious independent tissue/experimental pattern is established by this view. The fixed within-block correlation sort itself creates gradients and cannot be interpreted as discovered clustering. The strips add context but may add visual noise; the violin better compresses distributions into the original manuscript footprint. No tissue, age, light, temperature, or treatment significance testing was performed. Review both at intended publication size before choosing; no claim that this representation is superior.

## Commands and reproducibility

Successful build: `FONTCONFIG_FILE="$PWD/plots/fontconfig-phytoformer.conf" python3 publication_figures_20261004_fig3a_metadata_heatmap_v1/code/build.py`.

Successful validation: `/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20261004_fig3a_metadata_heatmap_v1/code/validate.py`.

Also executed: source/code/status inspection, `fc-match`, `ldconfig -p`, `pdffonts`, `pdfinfo`, image inspection, and pixel comparisons. Rendering uses existing system librsvg/Cairo via ctypes, no installations or environment changes. Preliminary dependency probes found no rsvg R package, cairosvg, or fitz; no claim those probes passed. Source rendering attempts were corrected for SVG viewport units before final validation. No cluster jobs, inference, checkpoint downloads, production edits, commits, or remote changes.

Smallest next action: review the candidate beside current Fig. 3a. No HPC work required. Rendering validation is distinct from independent scientific validation of the inherited correlations.

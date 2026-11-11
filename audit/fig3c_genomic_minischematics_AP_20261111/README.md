# Fig3c: compact genomic mini-schematics and annotation-aware AP

This is the new, unpromoted candidate requested after review of `fig3c_regional_schematic_AP_20261111`. The current workflow drawing is completely removed. Two smooth, filled signal silhouettes sit above realistic exon–intron gene annotations. Annotation-selected shading marks a symmetric TSS window for H3K4me3 and the entire gene body for H3K27me3; flanks stay unshaded. The original Figure3c filled-signal schematic (`manuscript/figure3_candidate_v22/Fig3c_v22.png`, `plots/fig3c_threshold_recovery.R`) was inspected as a visual reference, but none of its threshold lines or threshold calculations was reused.

The illustrations are conceptual, not extracted from panel b. No claim of coordinate correspondence with b is made, and no new locus selection/evaluation was performed. The schematics are explicitly described as illustrative/not to scale in the caption. They make only the region definitions visible; regional prediction means and independently constructed experimental labels are explained in the caption, not drawn as a computational workflow.

## Deliverables

- `figures/Fig3.{svg,pdf,png}`: rebuilt assembled Figure3.
- `figures/Fig3c.{svg,pdf,png}`: standalone c.
- `LEGEND.md`: updated candidate c caption, including counts, score/label construction, positional controls and aggregation.
- `code/build.py`: editable SVG generation and unchanged a/b assembly.
- `code/render.py`: documented native secondary SVG→vector PDF/450dpiPNG export.
- `code/verify.py`, `finalize.py`, `inspect_pdf.py`, `rebuild_check.py`: exact numerical/vector/geometry, actual-PDF font/pixel, document and fresh-rebuild checks.
- `source_data/AP_PRIMARY_SUMMARY.tsv`: byte-identical independently verified AP summary, not a new metric calculation.
- `source_data/PLOTTED_VALUES.tsv`: all eight plotted AP/reference values and coordinates.
- `source_data/ILLUSTRATIVE_GEOMETRY.json`: actual drawing extents/TSS/exons/highlights, explicitly in points and not measured genomic coordinates.
- `source_data/SOURCE_PROVENANCE.tsv`, `INPUT_LINEAGE.tsv`: input hashes and original-to-retained snapshot paths.
- `source_data/BASE_ASSEMBLY.*`, `ANALYSIS_COMMON.py`, `ANALYSIS_ANALYZE.py`, `RECONSTRUCTION.json`: retained base assembly and nonexecuted methodological/count snapshots. Old c content in the base assembly is removed during the new build.
- `verification/`: numerical, text-bound, actual-PDF and preservation evidence; actual-PDF72dpi print-width previews and150dpi comparison rasters.
- `COMMANDS.md`: exact environment and commands. `SHA256SUMS` identifies contents independently of filesystem timestamps.

## Fixed values and implemented analysis

|Mark|Region|Model mean AP|Position mean AP|Position max AP|Prevalence|Regions|Groups|
|---|---|---:|---:|---:|---:|---:|---:|
|H3K4me3|TSS±2kb|0.8756|0.6853|0.6382|0.6163|29,994|15|
|H3K27me3|Gene bodies|0.6246|0.1781|0.2122|0.2122|29,987|28|

The actual implementations were inspected in `audit/fig3c_annotation_aware_evaluation_20261109/code/common.py:gene_summaries` and `code/analyze.py`. `gene_summaries` uses exact overlap lengths between eligible native128-bp bins and each annotation region to weight the predicted mean. For the regional AP branch, keep regions with≥128eligible bp; experimental label is `covered(region, eligible_reference_core_union)>=128`; rank using `mean[keep]` against `y[keep]`. This is distinct from the bin-label and interval branches in the same historical script, neither of which is plotted here. The original code and independent reconstruction are copied byte-identically as reference evidence and are not executed in this layout revision.

All scientific values/labels/units/thresholds/aggregation remain frozen. H3K27me3 positional maxima are effectively a prevalence null, and its mean is a boundary/geometry control. Source-study groups share the model, recipient study and evaluation regions. No independent-replication or comprehensive position-control claim is introduced. No manuscript, original figure, prior candidate, prediction or evaluation output is changed, and no new model/experimental analysis is run.

## Geometry and visual changes

- Exact original assembly canvas510.24×470.55pt (~180×166mm), not scaled to183mm.
- c slot156.24×330.55pt at(354,140)pt; c tag at(355.97,148.58)pt,7pt, all preserved.
- The two schematic signal extents and their corresponding AP axes are exactly aligned at[43,91] and[101,149]pt within c. Highlight geometry is checked independently.
- Schematic finishes at94pt; no workflow arrows, mean/rank labels, ranking bars, observed-label symbols, AP arrow, thresholds, enrichment, interval recovery or plot title.
- Counts and methodological metadata moved to caption; each mark appears once. Shared AP row labels and one AP axis title. Text158characters versus301in the preceding recommended candidate, a47.5%reduction.
- AP labels/values6–6.2pt, mark names6.7pt, tick labels5.7pt; all new text≥5.7pt. Green/purple match the existing manuscript; positional controls are gray, reference guides0.25pt. SVG text remains editable; PDF has no raster images; PNG450dpi.
- Zero changed pixels outside c in actual450dpiPNG and150dpiPDF comparisons;173retained a/b SVG subtrees are byte-identical. No a/b shifts, scaling, panel-label movement or canvas expansion.

## Verification and reproducibility

All eight values/labels and dot/reference coordinates match the frozen AP table to1e-10pt in the drawn geometry. `verification/VALIDATION.json` records no text collisions/clipping, minimum type size, absent workflow/threshold/metadata content, and exact schematic/AP alignment. `FINAL_CHECK.json` confirms actual PDF font glyphs and outside-c pixels, and six protected prior package seals. `REBUILD_CHECK.json` confirms byte-identical reproduction of both SVGs from final code and retained snapshots in disposable/tmpdirectories. Actual final-size PDF previews and450dpi standalone/full figures were visually inspected for gene/highlight fidelity, text, spacing and alignment.

Generation/checks used the exact existing Enformer SIF SHA256`c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`: Python3.10.12,NumPy1.26.4,Matplotlib3.10.0,fontTools4.63.0. Export used the documented secondary native librsvg/Cairo1.17.8 route and original Fontconfig. No installation or GPU. Source/structure checks are distinguished from scientific evaluation in COMMANDS.md. The inherited Cairo subset alias naming quirk remains documented; every nonempty embedded glyph contour matches repository Arial regular/bold exactly. No font substitution is inferred from aliases.

For a fresh output directory, run the build, export, PDF inspection/raster, verification, PDF finalize and rebuild commands in COMMANDS.md. Builders/exporters refuse to overwrite existing artwork. Use `code/rebuild_check.py` for a nonmutating reconstruction check against delivered SVGs. Run `python -B code/seal.py --verify` inside this package or `sha256sum -c SHA256SUMS` to check timestamp-independent content integrity. Existing scientific caveats remain; no new correctness issue or submission blocker was identified in this presentation-only revision. Next action: author review and separately selected promotion; no push or manuscript modification.

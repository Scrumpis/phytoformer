# Fig3c regional schematic and annotation-aware AP candidates

**Recommend Option A.** This package is a new, unpromoted layout-only candidate. It replaces the previous AP/enrichment layout with a compact schematic above AP results. B offers the requested side-by-side arrangement. No manuscript, original selected/frozen figure, prediction, label, evaluation definition or metric was changed. No exploratory analysis was run.

## Deliverables

- `figures/Fig3_A.{svg,pdf,png}`: recommended assembled Fig3.
- `figures/Fig3c_A.{svg,pdf,png}`: standalone panel c.
- `figures/Fig3_B.*`, `figures/Fig3c_B.*`: alternative schematic-left/AP-right arrangement.
- `LEGEND.md`: candidate c legend with exact regional labels, score/control definitions and shared-study qualifications.
- `CHANGELOG.md`, `COMMANDS.md`: design changes, preserved geometry, execution and verification.
- `source_data/AP_PRIMARY_SUMMARY.tsv`: byte-identical frozen independent-audit AP summary; no metric recomputation.
- `source_data/PLOTTED_VALUES_A.tsv`, `_B.tsv`: every dot/reference value and drawn coordinate.
- `source_data/BASE_ASSEMBLY.*`: byte-identical prior v26 SVG/PDF/PNG; retained to reproduce a/b and verify preservation. Their historical c content is removed during assembly, not displayed in these candidates.
- `source_data/SOURCE_PROVENANCE.tsv`, `INPUT_LINEAGE.tsv`: exact input identities and original-to-retained snapshot paths. Original scoring/label code and independently reconstructed counts are retained as nonexecuted methodological snapshots.
- `verification/BUILD.json`, `VALIDATION.json`, `FINAL_CHECK.json`, `REBUILD_CHECK.json`: layout, numerical label/geometry, PDF fonts/pixels/protected originals and final-code rebuild checks.
- `verification/*print72.png`: actual PDFs rasterized at72dpi for publication-size review;450dpi standalone previews are in figures/.
- `SHA256SUMS`: package identity independent of filesystem timestamps. Does not hash itself. The relative content inventory, semantic paths and Git commit provide the resume route after recursive touch.

## Fidelity to the implemented evaluation

The original scientific computation is in `audit/fig3c_annotation_aware_evaluation_20261109/code/common.py` (`gene_summaries`) and `code/analyze.py`. Independent reconstruction and checks reside in `audit/fig3c_independent_publication_audit_20261110/`. The schematic depicts annotation-defined gene-associated regions, exact-overlap-weighted prediction means, independently defined experimental labels and region-level ranking AP. It does not depict individual-bin classification. The shared schematic in A applies separately to each mark; scores and labels are not pooled between marks. Gene bodies include introns and UTRs. Overlapping regions remain separate annotation-associated units, so the figure does not establish unique promoter assignment.

| Mark | Model mean AP | Position mean AP | Position max AP | Prevalence | Regions | Donor groups |
|---|---:|---:|---:|---:|---:|---:|
|H3K4me3|0.8756|0.6853|0.6382|0.6163|29,994|15|
|H3K27me3|0.6246|0.1781|0.2122|0.2122|29,987|28|

The group means share one model, genomic regions and recipient study. No inferential error bars or claim of independent replication. “Random” is the prevalence reference, not a new randomized experiment. The H3K27me3 maximum-position control is effectively a constant/prevalence null; its mean largely reflects annotation boundary/length geometry. Neither is a comprehensive annotation-state predictor. See LEGEND.md for precise qualification. No new distal-regulation literature claim or rationale was inserted into the manuscript.

## Runtime and rebuild

Layout generation and checks used the existing Enformer SIF SHA256`c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`, without GPU. Python3.10.12, NumPy1.26.4, Matplotlib3.10.0 and fontTools4.63.0; fonts are repository Arial regular/bold. SVG export uses the documented secondary native librsvg/Cairo route with the original Fontconfig configuration; Poppler provides PDF inspection. This is figure-layout validation, not a new model or biological reproduction.

Run commands in COMMANDS.md from the repository root. Builders refuse to overwrite SVGs and renderers refuse existing PDF/PNG files: preserve previous outputs in a separate directory before intentionally rebuilding. `code/rebuild_check.py` instead rebuilds only in disposable /tmp directories and compares final SVG bytes. Reproduction requires the repository fonts and the named retained audit inputs, not the historical untracked v26 directory. SHA256SUMS can be checked using `sha256sum -c SHA256SUMS` inside this package.

The original Cairo PDF subset-font aliases have a naming quirk inherited by the export path. Every nonempty embedded glyph outline in all four PDFs was independently matched exactly to repository Arial regular/bold; text is not substituted or rasterized. This quirk is documented rather than silently claimed absent. Final SVG text remains editable.

## Acceptance checks

All eight displayed AP/reference values per layout match the frozen source and dot/guide coordinates to1e-10pt. Both c candidates contain no enrichment curves, interval P/R, bin-retrieval metrics or decorative plot title. One AP axis title, minimum5pt text and no detected text collisions/clipping. All173retained a/b SVG subtrees and the exact canvas/c slot/tag match the base. Actual450dpiPNG and150dpiPDF raster comparisons show zero changed pixels outside c. Final code reproduces all four SVGs byte-for-byte. Actual final-size PDFs and high-resolution c previews were visually inspected. Protected previous packages remain sealed and unchanged.

There is no new submission-blocking issue identified by this presentation revision. The independent audit's scientific qualifications remain in force. Author review/selection is the next action; neither candidate has been promoted to the selected manuscript artwork.

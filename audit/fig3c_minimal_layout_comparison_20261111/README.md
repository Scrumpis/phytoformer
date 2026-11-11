# Figure3c minimal-layout comparison

**Selected B: stacked, full-width assay sections.** This is a rendering-only simplification of the latest paired-track candidate. No underlying results, regions, thresholds, labels, AP calculations, group aggregation, scientific conclusions, a/b or manuscript were changed. All previous packages remain intact.

## Deliverables

- `figures/Fig3.{svg,pdf,png}`: selected full Figure3, byte-identical to B's exports.
- `figures/Fig3c.{svg,pdf,png}`: selected isolated panel c.
- `figures/Fig3c_A.{svg,pdf,png}`, `Fig3c_B.*`: both final cropped design previews; corresponding Fig3_A/B full exports retained.
- `LAYOUT_COMPARISON.md`: print-size comparison and reason for choosing B.
- `LEGEND.md`: exact scoring/label definitions and qualifications; no peak-core row is drawn.
- `code/`, `source_data/`, `verification/`, `logs/`, `COMMANDS.md`: reproducible source and actual checks. SHA256SUMS identifies package contents independently of timestamps.

The peak-core row is completely gone. Detailed gene cartoons, domain bands, boundary ticks, workflow/mean-score labels and other explanatory rows are removed. Only simple gray gene spans remain. Predicted and measured traces are gray outside the predefined evaluation domains and colored inside. Two regions share a single genomic axis within each assay; one is marked, while the unmarked region has a higher mean predicted score. There is no predicted-positive threshold, false-positive call, correlation metric or peak-recovery diagram. The single “Measured” label and orange convention apply to both sections, matching b's visual language. One “Random AP” label identifies both prevalence guides. All text remains≥5.2pt Arial; c tag7pt.

## Scientific fidelity

Before drawing, re-read original common.py:gene_summaries, the regional-AP branch of analyze.py, and the independent audit's METHODS_RECONSTRUCTION. Primary scores are exact eligible-base-weighted region means. Eligibility requires≥128eligible bp; labels require≥128eligible bp overlapping the union of independent input-controlled replicate-concordant experimental peak cores. H3K4me3 units are TSS±2kb; H3K27me3 units are complete gene bodies. No peak-amplitude or binwise overlap rule substitutes for these labels.

The illustrations use fictional20-kb coordinates and fixed-seed drawing samples. They are not real measured/predicted tracks, native evaluation bins or new empirical examples. Peak evidence is predefined independently and retained only as non-rendered metadata. Fictional domains are exactly±2000bp from their TSSs or exactly gene spans. The drawing verifier checks the label rule and the intended ordering of the two fictional regional mean scores: negative>positive. These checks validate the illustration; they do not recompute AP or any scientific result. No toy AP or toy prevalence is plotted.

|Mark|Model mean AP|Position mean AP|Position max AP|Prevalence reference|
|---|---:|---:|---:|---:|
|H3K4me3|0.8756|0.6853|0.6382|0.6163|
|H3K27me3|0.6246|0.1781|0.2122|0.2122|

Same29,994/29,987regions,17/32outputs and15/28donor groups. The same single recipient study/shared model, retrospective evaluation, overlapping-neighborhood and weak positional-control qualifications remain. H3K27me3 positional maxima remain effectively a prevalence null. AP assesses region ranking, not peak boundaries or distal regulatory function.

## Geometry and comparison

Canvas510.24×470.55pt (~180×166mm), c156.24×330.55pt at(354,140)pt, c tag(355.97,148.58)pt unchanged. A/B root objects outside c and all173a-b subtrees are identical to the actual latest figure. No canvas expansion, a/b shift or rescale. Both layouts retain the lower shared AP title at326.16pt.

A has45pt-wide separated columns and shared row labels. B has110pt-wide coherent genomic illustrations and87pt-wide AP axes within two assay sections. B repeats the necessary AP categories, but gives more room to the data and avoids cramped side-by-side examples. Direct numerical labels keep AP prominent. Actual72dpiPDF print previews and450dpi full/cropped images were compared before selection. The alternative remains available.

## Reproduction and checks

Verified exact frozen-table identity, all8value labels/coordinates per layout(1e-10pt tolerance), gene/region/label geometry, incorrect fictional ranking, absence of removed rows/cartoons, and no text collisions/clipping. Zero outside-c pixels at450dpiPNG/150dpiPDF; all4PDFs' embedded glyph contours match repository Arial/Bold. The inherited Cairo subset-alias quirk is handled by retaining raw metadata bytes and escaped text, not by trusting aliases as font proof. SVG text is editable; PDF content vector with extractable numbers.

The final builder reproduces all4SVGs byte-for-byte in disposable/tmpdirectories. Selected aliases are byte-identical to B. Nine protected previous seals pass. No scientific evaluator, inference, new parameter search, installation or GPU was used. The initial label/exon versions are preserved under attempts/initial_labels and attempts/intermediate_labels; only presentation redundancy changed.

Use exact commands in COMMANDS.md. Drawing/checks use the existing Enformer SIF SHA256c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c; vector export uses the documented secondary native librsvg/Cairo route with original Fontconfig. Builders/exporters refuse existing artwork. `code/rebuild_check.py` is nonmutating; `code/select.py B` exports selected aliases in a fresh directory. `python -B code/seal.py --verify` checks timestamp-independent integrity. Local progress commit only; no selected-manuscript promotion, manuscript edit or push.

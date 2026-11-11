# Fig3c: focused track-style and spacing refinement

New unpromoted candidate after `audit/fig3c_genomic_minischematics_AP_20261111/`. The scientific organization, two AP columns, values, controls and annotation regions remain unchanged. No biological metric was recalculated. Panels a/b, original figures, previous candidates and manuscript are untouched.

## Deliverables

- `figures/Fig3.{svg,pdf,png}`: assembled Figure3, vector SVG/PDF and450dpiPNG.
- `figures/Fig3c.{svg,pdf,png}`: standalone c with the same fixed canvas.
- `LEGEND.md`: preceding caption with only schematic-appearance wording updated.
- `code/`: reproducible builder/exporter, value/geometry/preservation/font checks, disposable-directory SVG rebuild and timestamp-independent seal.
- `source_data/AP_PRIMARY_SUMMARY.tsv`: byte-identical independently verified AP summary. `PLOTTED_VALUES.tsv` lists every dot/reference value and actual drawing position. `SOURCE_PROVENANCE.tsv`/`INPUT_LINEAGE.tsv` identify inputs by content, not modification time.
- `source_data/ILLUSTRATIVE_GEOMETRY.json`: drawing coordinates and deterministic profile seeds, explicitly illustrative/not measured/not to scale.
- `verification/`: all PASS records, actual-PDF print/comparison rasters, font/document checks and text bounds. `attempts/initial_texture/` preserves the first render/code before the small texture refinement.

## Aesthetic changes

Panel b's actual SVG track styling and final rendering were inspected. Its target labels use Arial about5pt; c now uses Arial5.2pt ticks/region labels,5.5pt row/reference labels,5.8pt AP values/axis title,6.2pt mark names and the unchanged7pt c tag. Thin gray axes,0.25–0.30pt lines and smaller endpoint dots replace the heavier appearance of the preceding candidate. Mark colors remain#2E8B57/#7B3294; controls remain gray.

Smooth outlined profiles become irregular filled step tracks without outlines. The illustrative160-sample profiles use fixed seeds1741/2727, analytical mark-shaped envelopes, gamma-distributed texture with a short three-sample correlation kernel and small background variation. These are drawing samples, not native prediction bins or a new biological analysis. They do not use measured/model tracks or experimental labels and are never described as real loci. Gray flanks and colored annotation-selected portions retain the biological region emphasis.

Large pastel backgrounds are removed. A2.3pt-high interval band below each fine exon–intron/UTR model, with0.25pt boundary marks, defines the region precisely. The TSS highlight remains symmetric about the gene start in the plus-strand illustration; the H3K27me3 interval remains the complete gene span. Actual evaluation remains strand aware.

AP rows now lie at134/166/198pt, a32pt separation versus61pt previously (47.5%less). The last schematic boundary is98pt and the model row134pt:36pt versus57pt previously. Both columns keep shared row labels and one AP axis title. There is no added text:158characters in both versions. The compact AP axis/title move upward internally to226/248.16pt; remaining space below the compact content is left white rather than stretching the rows or adding decorative material. This preserves the exact outer panel/assembly frames, top placement and horizontal margins while implementing the requested vertical compression.

## Fixed geometry and science

Assembly510.24×470.55pt (~180×166mm), c156.24×330.55pt at(354,140)pt, c tag(355.97,148.58)pt. No canvas change, a/b rescale or movement. Schematics/AP columns retain x extents[43,91] and[101,149]pt.

|Mark|Model mean AP|Position mean AP|Position max AP|Random/prevalence reference|
|---|---:|---:|---:|---:|
|H3K4me3|0.8756|0.6853|0.6382|0.6163|
|H3K27me3|0.6246|0.1781|0.2122|0.2122|

Same29,994/29,987regions,15/28donor groups and one recipient study. Region-mean model scoring, independent experimental regional labels, positional-control definitions and descriptive aggregation remain as audited and detailed in LEGEND.md. No threshold-based predicted-bin classification, enrichment, interval precision/recall, new metric, plot title, new inference or optimization. The H3K27me3 maximum positional control remains effectively prevalence; dependence and retrospective-evaluation qualifications remain unchanged.

## Checks and reproduction

All8AP/reference values, labels and dot/guide positions match the frozen table; coordinate tolerance1e-10pt. Region/boundary geometry, column alignment,32pt spacing, absent backgrounds/workflow and minimum5.2pt type pass. No detected text collision/clipping. All173retained a/b subtrees are identical; zero changed outside-c pixels in450dpiPNG/150dpiPDF comparisons. Both PDFs contain vector content/extractable numbers and actual embedded Arial regular/bold glyphs. The inherited native Cairo subset-alias naming quirk remains; glyph outlines, not aliases, establish font identity. Actual final-width72dpiPDF and450dpi full/detail previews were visually inspected.

Final builder reproduces both delivered SVGs byte-for-byte in disposable/tmpdirectories. Seven prior seals remain intact, including the preceding smooth-track candidate. SHA256SUMS identifies this package without timestamps. Full commands are in COMMANDS.md. Generation/checks use the existing verified Enformer SIF SHA256`c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`; export uses the documented secondary native librsvg/Cairo/Fontconfig route. No new runtime, installation or GPU.

Builders refuse existing artwork. For a nonmutating reproduction check, run code/rebuild_check.py in the documented SIF. For integrity, run `python -B code/seal.py --verify` within this package. No new scientific issue or submission blocker was identified by this aesthetic revision; existing audit qualifications remain. Local progress commit only; no promotion, manuscript edit or push.

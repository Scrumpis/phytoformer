# Figure3c: paired conceptual tracks and annotation-aware AP

New candidate using the latest producing code and full Figure3 from `audit/fig3c_track_style_refinement_20261111/` at base commit6717d4f. Only rendering/layout changes. Panels a/b, scientific results, annotations, region definitions, score/label criteria and conclusions are unchanged. No underlying evaluation or AP computation was rerun.

## Outputs

- `figures/Fig3.{svg,pdf,png}`: full assembled Figure3, editable vector SVG/PDF and450dpiPNG.
- `figures/Fig3c.{svg,pdf,png}`: isolated c, with450dpiPNG providing the requested cropped/enlarged preview.
- `LEGEND.md`: candidate caption with exact biological units, labels, score/control definitions and aggregation.
- `code/build.py`: latest drawing implementation adapted for paired conceptual tracks; `render.py` exports the vectors.
- `code/verify.py`, `inspect_pdf.py`, `finalize.py`, `rebuild_check.py`: rendering/geometry checks, document/font/pixel inspection and byte-identical reproduction in disposable/tmpdirectories.
- `source_data/AP_PRIMARY_SUMMARY.tsv`: byte-preserved independently verified means; `PLOTTED_VALUES.tsv` traces every dot/reference value to its drawn position.
- `source_data/ILLUSTRATIVE_GEOMETRY.json`: explicitly fictional coordinate records and the separate conceptual peak-core/observed-label assignments. No new experimental result or AP is generated from these examples.
- `source_data/BASE_ASSEMBLY.*`: actual latest full Figure3 snapshots, not an older selected presentation. `INPUT_LINEAGE.tsv`/`SOURCE_PROVENANCE.tsv` bind source identity with SHA256.
- `verification/`, `logs/`, `COMMANDS.md`: actual outcomes and exact execution. `SHA256SUMS` gives timestamp-independent package identity.

## Scientific fidelity

Before drawing, inspected the original `common.py:gene_summaries` and regional branch of `analyze.py` and the independent audit's REPORT/METHODS_RECONSTRUCTION. One GFF gene-associated unit is scored using the eligible-overlap-weighted mean of its native prediction values. Keep≥128eligible bp. Positive status is≥128eligible bp of overlap with the union of independently called, input-controlled replicate-concordant peak cores. It is not assigned from measured-coverage amplitude, prediction thresholds, per-bin matching, signal correlation or reciprocal peak agreement. Those historical branches are not displayed. Actual regions, scores and labels are fixed; the source code snapshots are retained as nonexecuted evidence.

The schematic shows two conceptual regions per mark, sharing the same fictional20-kb coordinate frame across prediction, measured signal, peak cores, genes and domain bands. H3K4me3 examples have TSS5000/15000 with exact±2000bp domains; H3K27me3 domains equal the complete drawn gene spans. One fixed conceptual core overlaps the first region by≥128bp; no core overlaps the second. The second region can still have predicted signal: no predicted-bin binary calls are implied. The verifier checks only this drawing geometry against the actual labeling rule; no scientific metric is recomputed from it.

Profiles use fixed-seed irregular drawing samples. They are not real model or experimental tracks, not native evaluation bins, and not representative biological examples. Peak bars are specified independently of either drawn signal. The fictional shapes do not produce the reported AP. The illustration adds no claim of correlation or precise peak-boundary reconstruction.

|Mark|Model mean AP|Position mean AP|Position max AP|Prevalence|
|---|---:|---:|---:|---:|
|H3K4me3|0.8756|0.6853|0.6382|0.6163|
|H3K27me3|0.6246|0.1781|0.2122|0.2122|

Same29,994/29,987regions,15/28donor groups,17/32outputs and one recipient study as previously audited. Equal donor-group descriptive aggregation and weak-control/shared-study qualifications remain in the caption. “Random AP” remains the positive-prevalence reference, not a newly estimated permutation baseline.

## Layout and style

Same full canvas510.24×470.55pt (~180×166mm), c156.24×330.55pt at(354,140)pt and c tag(355.97,148.58)pt. The latest c group alone is replaced; all other root objects and all173retained a/b subtrees remain identical. No overall size change or a/b movement.

Both signal tracks and AP axes now share wider[40,93]/[100,153]pt extents (53pt versus48previously). The previously blank left strip carries shared functional track labels, avoiding repeated headings. Two gene regions occupy more of each schematic. The upper section ends at155pt rather than98pt; orange measured signal matches b's actual#F28E1C. Shared AP rows209/249/289pt have40pt spacing rather than32pt. Axis309pt and title326.16pt use the former lower whitespace naturally. Each mark appears once. No workflow arrows, plot title, inferred predicted calls, decorative boxes, enrichment or interval precision/recall.

Arial5–6.2pt text,7pt c tag, fine lines and the existing green/purple/gray controls. SVG text stays editable. Final text has no detected collision/clipping. Actual publication-size PDF preview and full/detail450dpi exports were visually inspected for density, alignment, spacing and readability.

## Reproduction and checks

Documented Enformer SIF SHA256c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c for drawing and checks; native documented librsvg/Cairo/Fontconfig export and Poppler document inspection. Exact commands/versions in COMMANDS.md/logs. No GPU, installation, inference or scientific-host fallback.

All8AP/reference labels and vector coordinates agree with the frozen source (1e-10pt tolerance in drawing coordinates). All root objects outside c/173a-b subtrees are identical; zero outside-c pixel differences at450dpiPNG and150dpiPDF. Both PDFs contain vectors and extractable AP text. Actual embedded glyph contours match repository Arial/Bold. The inherited Cairo subset-font-name quirk caused a UTF-8 decoding failure in the first metadata inspector; that attempt is preserved. The inspector now retains raw metadata bytes and uses lossless escaped display for invalid font-name bytes. No figure/scientific output changed to resolve the diagnostic issue.

Final code reproduces both SVGs byte-for-byte from the retained latest assembly in disposable/tmpdirectories. Eight prior candidate/audit seals pass. The new integrity seal uses content hashes, never file timestamps. For nonmutating reconstruction, run code/rebuild_check.py in the documented SIF; for integrity use `python -B code/seal.py --verify`. The next action is author review; no selected-figure promotion, manuscript edit or push.

# Fig. 3c: biological schematic + approved AP comparison

**Recommendation: C1, stacked biological examples.** Both candidates are complete, unpromoted figure proposals. This is a rendering-only revision of approved Candidate B; no model, experimental labels, evaluation population, baseline, statistical aggregation or scientific conclusion changed.

## Candidates and visual assessment

| Candidate | Biological illustration | Assessment at the actual full-figure size |
|---|---|---|
| **C1** | Two stacked signal pairs, each immediately above one gene annotation | Recommended. The highlighted ±2-kb TSS window and full gene span can each be read directly against the adjacent gene. Two minimal gene models are justified by that immediate correspondence. |
| **C2** | Both signal pairs share one horizontal coordinate system and one gene annotation | Fewer repeated objects, but the shared gene is farther from the H3K4me3 pair. The reader must carry its TSS position upward. Preserved as the alternative, not silently discarded. |

Both retain the identical compact AP dumbbell below. There are no workflow arrows, classification calls, peak-core rows, equations, enrichment curves, interval-recovery bars or inferential error bars. Small chevrons on introns indicate transcription direction only. A single signal key distinguishes predictions from orange measurements; the AP key separately distinguishes model from control dots. Combining those keys would confuse signal traces with metric symbols, so they remain short and separate.

Signal profiles are deterministic, fictional illustrations, explicitly labeled **Schematic**. They are not selected measured loci and carry no amplitude units or experimental claims. C2 uses a shared gene solely to align the two annotation definitions, not to demonstrate co-occupancy of both marks at a real gene. Exact signals and gene geometry are generated in `code/build.py`; no experimental data were converted into artwork examples.

## Numerical preservation

Statistics are loaded from the byte-preserved `source_data/SUMMARY.json`, produced by the preceding independent score-level reproduction. Original full precision controls point and guide positions. Only text formatting changes to three decimals.

| Mark / region | Model AP | Strongest established control AP | Positive prevalence | Display: model / control / random reference |
|---|---:|---:|---:|---|
| H3K4me3 / TSS ±2 kb | 0.8755603027409202 | 0.6852512900863097 (position mean) | 0.6163232646529306 | 0.876 / 0.685 / 0.616 |
| H3K27me3 / gene bodies | 0.6245541878340818 | 0.21223173274991577 (position max) | 0.21222529762897255 | 0.625 / 0.212 / 0.212 |

The H3K27me3 control and prevalence legitimately coincide to three decimals; their underlying values remain distinct. Both original mean/max baselines remain unchanged in the copied primary-metrics table and all preceding audits. Higher-performing control selection was retrospective among two previously evaluated controls; no score was fitted to labels or region population changed here. In particular, the H3K27me3 body-membership maximum is nearly constant and is a weak comparator, effectively the prevalence reference. This revision does not establish superiority to arbitrary annotation-aware gene-state predictors.

“Random expectation” is the requested visible label for positive prevalence, the conventional chance AP reference and exact AP of a constant tied score. It is not a simulated null or an interval-overlap expectation. Strictly, the expected AP of a finite random permutation is slightly above prevalence; the previous independent audit derives that correction. No new null calculation or replacement baseline is introduced.

## Fidelity to actual implementation

Inspected the independent reconstruction's `weights`, `summaries`, region construction, label construction and AP/group aggregation, alongside `METHODS_RECONSTRUCTION.md` and the approved plotting implementation. Snapshots and original paths/SHA256 values are in `source_data/INPUTS.json`.

- Units are GFF3 **gene** features, not transcript isoforms or prediction bins. Distinct overlapping gene-associated units remain separate. Existing exclusions and equal unit weights are unchanged.
- H3K4me3 uses `[TSS−2000,TSS+2000)`; the TSS is gene start on the plus strand and gene end minus one on the minus strand. H3K27me3 uses the complete annotated gene span, including introns and UTRs. Scaffold-boundary clipping and eligible-coverage handling are inherited unchanged.
- Retain a region with at least 128 eligible bp. Model score is the native prediction signal averaged with **exact eligible base-pair overlap weights**, including partial bins. It is not a maximum, a bin-positive fraction or a thresholded model call.
- A region is experimentally positive if its overlap with the eligible union of independently called, input-controlled, replicate-concordant peak cores is at least 128 bp. **Displayed orange amplitude does not define this binary label.** No threshold, positive/negative icon, peak-core band or matched-bin comparison is drawn.
- AP ranks region scores against those binary labels, grouping tied scores. It is evaluated per output, averaged within donor BioProjects, then equally across groups. It is neither AP of averaged scores nor pooled region-by-channel AP.
- H3K4me3: 29,994 regions, 18,486 positive, 17 outputs, 15 groups. H3K27me3: 29,987 regions, 6,364 positive, 32 outputs, 28 groups. One shared model and one recipient experimental study (GSE54727); donor groups are descriptive output summaries, not independent recipient biological replication.
- Controls use the same regions, labels and eligible coverage: mean negative distance from native-bin midpoint to nearest **any** annotated TSS for H3K4me3; maximum native-bin gene-body-union membership fraction for H3K27me3. Exact equations remain in the copied Methods reconstruction.

Illustrated coordinates make the domain definitions testable: one plus-strand gene spans 3,500–10,500 arbitrary illustrative bp, with four exons and a TSS at 3,500. Green shading spans 1,500–5,500 (symmetric 4 kb), purple shading spans 3,500–10,500 (full gene). These are explanatory coordinates, not real loci or newly evaluated regions. In C1 each example has its own copy of the gene; C2 shares one copy. Colored signals outside the highlighted region are contextual illustration only and do not enter an implied schematic score.

## Layout and publication checks

- Exact assembled canvas preserved: 510.24 × 470.55 pt, approximately **180 × 166 mm**. It was not rescaled to 183 mm, which would change a/b.
- Original tall c slot restored at `(354,140)` pt, size `156.24 × 330.55` pt; panel letter at global `(355.97,148.58)` pt. Compared with the compact approved B block, only c is repositioned internally to use the existing slot.
- Standalone panels use the actual composition footprint, **55.118 × 116.611 mm**, without scaling text. Full-size PDFs are the definitive integration previews.
- Arial, 5–6 pt essential text, 7 pt inherited panel-letter styling to match a/b, fine 0.2–0.4 pt rules, established green `#2E8B57`, purple `#7B3294`, orange `#F28E1C`. SVG text is editable; PDF fonts are embedded; PNG exports are 450 dpi.
- Actual PDF rasters at 72 dpi (print size) and 150 dpi, plus 450-dpi PNGs, visually inspected for spacing, alignment, clipping and density. C1's direct gene/window correspondence is clearer than C2 at print size. No label collisions or clipping detected by text-bound checks.
- All a/b SVG root objects are identical to the approved full AP composite. Outside the established c slot, **zero changed pixels** in both 450-dpi PNGs and 150-dpi actual-PDF rasters. All four embedded PDF glyph sets match repository Arial/Arial Bold contours. The inherited Cairo subset-font alias issue is handled without mistaking aliases for actual font substitution.
- Full-precision metric attributes, three-decimal labels, point/guide positions, actual domain rectangle positions/widths, signal colors, gene counts, text limits and byte-identical in-memory rebuilds all PASS. Current approved PR/AP, independent audit and frozen v22 seals are unchanged. See `verification/FINAL_CHECK.json` and `PDF_DOCUMENT_CHECK.json`.

## Scientific interpretation and stopping point

The panel supports retrospective zero-shot prioritization of experimentally marked gene-associated regions against the tested simple positional controls. It does not show signal correlation, predicted-bin classification, precise peak reconstruction, individual promoter assignment, distal CRE detection or causal regulatory attribution. The illustrative traces do not supply an additional validation result. Shared recipient data, overlapping promoter neighborhoods, technical ambiguity, weak H3K27me3 control and historical design choices retain the qualifications of the independent scientific audit.

No scientific evaluation was rerun or optimized. Existing PR candidates remain separately available for Extended Data. The top-5% genome-wide interval evaluation stays in its separate audit. There is no new figure-production blocker. **Next action: author reviews C1 versus C2; neither has replaced main manuscript artwork.**

# Fig. 3c focused visual refinement

**Completed:** compact overlaid schematic, dominant AP results, same full-figure geometry and numerical evidence. Input presentation: preceding C1 from `audit/fig3c_biological_AP_candidates_20261112/`; source snapshots and hashes are retained here. No scientific result or interpretation changed.

## Visual changes

The schematic now ends at y≈80 pt in the unchanged 330.55-pt panel. Its reserved allocation is 82 pt (24.8%); results receive 75.2%. Two stacked miniatures replace separate predicted/measured tracks. Transparent green/orange and purple/orange fills have the same baseline within each example, with fine colored outlines to preserve both profiles. The H3K4me3 trace is sharply TSS-centered; the H3K27me3 trace forms a broad domain. Small shifts and shape differences are illustrative, not measured errors or an additional performance estimate.

Each miniature has one three-exon gray gene, one small TSS tick and a single intron direction chevron. Pale shading marks the exact illustrative annotation domain; separate boundary rules and repeated TSS text were removed. A single predicted/measured key serves both examples. The AP key is separate to avoid confusing signal-profile colors with metric symbols.

The AP axis spans 129 pt rather than 89 pt; result rows are 96 pt apart rather than 47 pt. Colored model dots, gray control dots, connecting lines and a common 0–1 horizontal scale are retained. Model values/mark labels increase to 7 pt, control values to 6.5 pt and axis title to 6 pt. Values remain consistently above model dots and below control dots. Assay-specific random-expectation guides remain subtle. All supporting text is ≥5 pt; the inherited 7-pt c letter matches a/b and stays at its original location. No new title, statistic, PR curve or interval-recovery panel was added.

## Scientific fidelity and values

Inspected the independent reconstruction's exact eligible-base weighting and positive-label branch and the previously verified Methods. The actual analysis scores each gene-associated unit by the eligible-base-weighted **regional mean** of the prediction. Independently called, input-controlled, replicate-concordant peak evidence defines positives by ≥128 eligible bp of overlap; regions require ≥128 eligible bp. AP ranks these units against binary labels, separately per output, averaging within donor groups and then equally across groups. It is not signal correlation, binary predicted-bin classification or precision of reconstructed peak boundaries.

The miniature curves are fictional contextual sketches. Their transparent overlap explains expected biological localization; it is not the quantity used to calculate AP and is not evidence of measured profile concordance. No signal threshold or experimental-positive call is drawn. The orange profile is not itself the label rule.

Both schematic examples use a plus-strand gene at arbitrary illustrative coordinates [3500,10500), with TSS 3500. Highlighted H3K4me3 [1500,5500) is exactly TSS±2000; highlighted H3K27me3 [3500,10500) is the complete gene span, not just exons. These coordinates are explanatory and do not alter any real evaluation population.

| Mark | Full-precision model AP | Full-precision selected control | Full-precision prevalence | Displayed model / control / random expectation |
|---|---:|---:|---:|---|
| H3K4me3 | 0.8755603027409202 | 0.6852512900863097 | 0.6163232646529306 | 0.876 / 0.685 / 0.616 |
| H3K27me3 | 0.6245541878340818 | 0.21223173274991577 | 0.21222529762897255 | 0.625 / 0.212 / 0.212 |

Values are inherited byte-identically from the validated primary table/summary; no evaluator was rerun. Selected controls remain region-mean nearest-TSS proximity for H3K4me3 and maximum gene-body membership for H3K27me3. Same units, coverage, labels and group weighting. The control is the higher-performing of two previously evaluated positional summaries, a retrospective display choice, not newly fitted here. H3K27me3 maximum membership remains almost constant and effectively a prevalence null. Both original controls remain in source data and older audits.

“Random expectation” denotes positive prevalence as the conventional chance AP reference, exactly the AP of a constant tied score. It is not a newly simulated null or the exact finite-permutation expectation. The independent audit explains the small finite-random-ranking correction. Model AP does not become a percent of peaks recovered. All previous qualifications regarding one recipient study, correlated donor outputs, overlapping promoter neighborhoods and technical ambiguity remain in force.

## Execution and final checks

- Same full canvas (510.24×470.55 pt) and c slot (156.24×330.55 pt at354/140 pt). No a/b shifts, scaling or scientific edits.
- Visually inspected full and cropped 450-dpi PNGs and actual-PDF 72-dpi publication-size raster. Narrow versus broad context remains visible; both profiles have distinct outlines. AP values dominate, and spacing/labels are balanced without collisions or clipping. No additional styling iteration was needed.
- Executed checks PASS: all six full-precision values and three-decimal displays; actual dot/reference positions; exact window/body shading; transparent identical-baseline overlays; two minimal genes; text≥5 pt, no text collisions/clipping; byte-identical SVG rebuilds; embedded Arial contours in both PDFs; original a/b SVG objects and zero outside-c pixel changes in450dpiPNG/150dpiPDF comparisons.
- Previous C1/C2, PR/AP, independent scientific audit and frozen v22 seals remain intact. Snapshots, scripts, logs and final check records are retained. Hashes identify artifacts independently of file timestamps.
- Container layout checks do not claim rerunning scientific scores, inference, training, peak calling or raw data processing. Runtime release reconciliation documented by the repository is outside this visual refinement.

**No new scientific or figure-production blocker.** Current exports are a new review candidate; previous artwork and the manuscript remain unchanged.

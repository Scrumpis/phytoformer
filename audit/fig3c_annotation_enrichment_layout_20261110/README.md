# Compact Fig3c: region AP and stacked bin enrichment

**Recommend Option B.** This is a new presentation candidate, not a promotion of the selected
Figure3 or an edit to the manuscript. Scientific values, thresholds, regions and output cohorts
are unchanged. Interval precision/recall and the threshold schematic are absent from panel c.

| Layout | Assembled figure | Panel c only | Design |
|---|---|---|---|
|A|[SVG](figures/Fig3_A.svg) · [PDF](figures/Fig3_A.pdf) · [PNG](figures/Fig3_A.png)|[SVG](figures/Fig3c_A.svg) · [PDF](figures/Fig3c_A.pdf) · [PNG](figures/Fig3c_A.png)|Conservative: two stacked, full-width AP blocks; values beside dots.|
|B|[SVG](figures/Fig3_B.svg) · [PDF](figures/Fig3_B.pdf) · [PNG](figures/Fig3_B.png)|[SVG](figures/Fig3c_B.svg) · [PDF](figures/Fig3c_B.pdf) · [PNG](figures/Fig3c_B.png)|Integrated: two AP columns share metric labels; slightly larger lower curves.|

Both show region-mean Phytoformer AP, positional-mean/max AP, and a visible assay-specific
prevalence reference. Lower curves are H3K4me3 above H3K27me3, with one shared log x axis,
one shared y title and a subtle1× reference. No error bars are shown. AP/value labels use the
full verified source values, rounded only for printing. All new essential text is≥5pt Arial;
the c tag retains its exact original7pt size and position for consistency with a/b.

## Exact original geometry preserved

The selected assembly identified by `manuscript/FIGURE3_SELECTION.md` is
`revalidation/fig3c_enrichment_frozen_style_v26_20261107/Fig3_v26.svg`.
Its actual canvas is510.24×470.55pt, approximately180.00×166.00mm. This request prioritizes
that footprint; it was **not expanded to the183mm width of the earlier standalone AP/bar panel**.

Panel c remains at `(354,140)`pt, size156.24×330.55pt (55.118×116.611mm). The c tag remains
at global `(355.97,148.58)`pt. Panels a/b were not moved or scaled. Their173retained SVG
subtrees are identical. All pixels outside c are unchanged in the original450dpi PNG comparison
and in actual-PDF150dpi comparisons. The bottom x-axis title remains at global y466.16pt,
aligned as before with panel b; enrichment x positions also retain their original mapping.

## Essential scientific distinction

The AP section is the independently audited gene-associated evaluation:29,994TSS±2kb
regions for H3K4me3;29,987gene bodies for H3K27me3;17/32outputs summarized into15/28donor
study groups. Its references/labels come from the verified annotation-aware evaluation.

The requested existing enrichment curves are **a different, historical descriptive evaluation**:
84,160bins in95held-out windows, outputs42/81 previously selected using recipient validation,
processed replicate-average observed coverage, and independently thresholded predicted/observed
top-q bins. They are not annotation-restricted, do not use the input-controlled peak labels,
and are not15/28-group means. The caption makes this explicit. Their1× analytical uniform-set
expectation is different from the AP prevalence reference. No new parameters or metrics were
selected to improve agreement, and these curves do not add evidence of precise peak boundaries.

## Code and provenance

- `code/build.py`: creates both editable SVG candidates using the existing source tables and
  substitutes only panel c in a new assembly. Never run builders in the old frozen packages.
- `code/render.py`: existing documented secondary native librsvg/Cairo export route, with the
  original Fontconfig configuration; creates vector PDFs and450dpi PNGs.
- `code/verify.py`: checks sources, AP dots/guides/labels, all34curve points, label bounds,
  missing interval content, exact slot/label geometry and original-PNG preservation.
- `code/finalize.py`: independent embedded-glyph identity and PDF-pixel/preservation checks.
- `code/rebuild_check.py`: final-code rebuilds in disposable directories using original sources
  and then the retained local assembly/table snapshots; all4SVGs reproduce byte-for-byte.
- `source_data/`: byte-preserved AP/curve source tables, all plotted full-precision values,
  source paths/roles/bytes/SHA256, and byte-identical `BASE_ASSEMBLY.{svg,pdf,png}` snapshots of
  the selected v26 assembly. These retain the complete a/b source in the new package even if
  the old presentation directory is absent from a later checkout. No raw data or prediction
  output was regenerated. Full protected-parent verification still requires the retained
  historical source packages; the plotting snapshots do not substitute for that broader check.
- `verification/`: exact build geometry, font/text bounds, validations, print-width PDF rasters
  and original-vs-new PDF comparison rasters.
- `attempts/initial_layout/`: previous local styling render/code retained before a minor OptionB
  spacing/count-label refinement. Data did not change.
- `LEGEND.md`, `CHANGELOG.md`, `COMMANDS.md`: candidate caption, changes, execution and checks.
- `SHA256SUMS`: timestamp-independent content identity for the completed candidate package.

Scientific layout/value checks run in the documented Enformer SIF. Native tools only export/inspect
SVG/PDF through the already documented secondary renderer. No package installation, inference,
peak calling, new statistical analysis, manuscript edit or original-figure overwrite occurred.
The native Cairo exporter inherits malformed subset-font aliases from the source PDF; all embedded
nonempty glyph contours were independently verified against the supplied Arial regular/bold fonts.
No font substitution occurred. Editable SVG is also supplied for publisher production.

Both full figures and standalone c panels were visually inspected. Actual72dpi PDF print-size
rasters and450dpi detail previews show no collisions/clipping. OptionB reduces panel text from
919characters in the previous AP/bar candidate to371; OptionA uses445. B is recommended for
shared labels and larger subordinate curves; A remains useful if beside-dot numbers are preferred.

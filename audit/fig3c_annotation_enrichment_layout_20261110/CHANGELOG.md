# Changes and presentation decisions

- Replaced the AP-plus-interval-bars candidate with compact AP plus the requested existing stacked
  enrichment curves. No interval precision/recall bars, fixed-top5% annotation or≥1bp metric is
  displayed. Removed the old schematic from the assembled c slot as well.
- All8AP/reference values are unchanged. All34historical enrichment values are unchanged;
  all17fractions per mark remain, including the zero-valued strongest tails. Curves retain original
  x mapping and shared log ticks. The caption distinguishes their population/selection/labels.
- A uses vertically stacked full-width AP comparisons and beside-dot values; B shares labels
  between two equal-scale AP columns, placing numbers above dots to fit the narrow slot.
  B gives each lower plot52pt of height rather than44pt in A. Both stay inside the old column.
- Kept each mark's reference visible, all source counts in compact form, green/purple mark colors,
  gray controls, light reference lines, one lower x title and one lower y title. Interpretation,
  exact baseline equations, grouping/dependence and recipient-study details move to the legend.
- Kept original510.24×470.55pt canvas, original156.24×330.55pt c slot at354/140pt, original c tag
  at355.97/148.58pt, and original bottom-axis-title y466.16pt. No rescaling/shifting of a/b.
- Preserved original7pt c tag to match a/b; all new body/tick/value text is≥5pt. Original source
  italic rendering and all a/b pixel content are preserved through the same font configuration.
- Recommended B after inspecting both complete assemblies, standalone panels and print-width
  PDF rasters. There are zero outside-c pixel changes at450dpi PNG and150dpi PDF checks,
  zero computed text collisions, and all data/geometry checks pass.
- Source/native export quirk: PDF subset aliases are malformed, as in the original assembly.
  Embedded glyph outlines exactly match supplied Arial/Arial-Bold; this is not font replacement.
  The new SVGs retain editable Arial text and vector elements.
- Saved only new candidates; no old artwork, manuscript, predictions, analysis tables or canonical
  manifests were overwritten or promoted. No new biological evaluation or optimization was run.

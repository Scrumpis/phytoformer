# Minimal frozen-figure replacement gate

Scientific authority remains `CANONICAL_SCIENTIFIC_MANIFEST.json`; read its
panel-specific script, checkpoint, configuration, metric and output hashes
before selecting artwork. `FIGURE_QC.json` references current output hashes
and flags Figure 2 recovery pending, without creating another canonical lineage.

1. Render only to a new versioned candidate directory. Keep previous frozen
   exports and exact generating code/commands/inputs recoverable.
2. Verify the existing manifest (`python3 -B audit/manuscript_freeze_20261012/verify_manifest.py`).
   Verify input metrics/checkpoint/configuration identities; never use file
   date or the newest apparent canonical name as the only selection rule.
3. Compare complete saved SVGs using `check_artwork.py REFERENCE.svg CANDIDATE.svg`.
   Default requires exact equality and therefore detects missing panels,
   curves, labels, axes, legends and graphical changes. For the specifically
   approved two-node label change, use `--measured-label`. Any other change
   requires a diff, source-data comparison and human visual review. This is
   deliberately a strict review gate, not a general visual-similarity classifier.
4. Figure 2 additionally requires `--figure2`: a/b/c keys, Fine-tuning and
   Scratch training, both medians, Fine-tuned/Linear probe, and all c assays.
   Independently check both 176-row histogram vectors against paired data
   and saved bin counts. `recover.py` documents those checks for this recovery.
5. Export both reference and candidate SVG with the same existing renderer;
   compare PNG dimensions/pixels outside approved text regions. Check PDF
   embedding/no raster panels; show candidate at high resolution.
6. **Obtain explicit user approval before replacing any frozen canonical
   figure with a scientifically or visually different version.** No tool
   here promotes candidates. After approval, update the one manifest's
   output/script/input hashes, historical references, package checksums and
   affected manuscript statements together. Record exact authorized changes.

Figure 1 and 3 baseline comparisons were run against their unchanged canonical
SVGs. Those checks confirm present authority/preservation, not independent
revalidation of scientific calculations. The existing manuscript-freeze
audit provides the numerical and provenance validation.

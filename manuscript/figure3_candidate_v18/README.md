# Figure 3 v18 — pastel heatmap and Measured labels

Style-only revision of v17. All originals and scientific tables remain unchanged.
Branch `main`; starting commit `bbbef0752a7d28114ec752482dff8edab7931ada`.

Changes:

- Panel a:352 correlation-cell fills and200 color-bar fills use pastel red **#D98C86** for
  the negative endpoint, light neutral **#F7F7F4** at zero, and pastel teal **#72B7AD** for
  the positive endpoint. The linear RGB interpolation remains symmetric about zero with unchanged
  limits **±0.629785234172928**. Source Pearson values, ordering, tissue colors and geometry are unchanged.
- Panel b:the two `Observed` words above H3K4me3/H3K27me3 become `Measured` at the same position,
  font, size and alignment. The old word's fixed-width attributes are removed to avoid distortion.
- Panel c:unchanged. Standalone SVG/PDF/PNG files are byte-identical copies of v17; the integrated
  panel is pixel-identical to v17.

Outputs: `Fig3_v18`, `Fig3a_v18`, `Fig3b_v18`, `Fig3c_v18`, each as SVG/PDF/450dpiPNG.
The integrated figure remains510.24×470.55pt; panel a510.24×140pt, panel b354×330.55pt,
panel c156.24×330.55pt. Panel b is a crop of the integrated figure at native scale.

`code/build.py` performs constrained SVG edits and uses the unchanged v17 native librsvg/Cairo export
function with repository Arial font configuration. `source_data/` copies the heatmap table and the
complete34-row enrichment table byte-for-byte. `provenance.json` records the palette, scale and147
protected parent/source-file hashes. No inference, Slurm job, scientific recalculation, installation,
manuscript edit or registry promotion was performed.

Validation passed:

- All352 correlation values and all other SVG attributes/text are unchanged, except the552 allowed
  fills and two specified text edits. All147 protected source files rehash unchanged.
- The source tables are byte-identical. Panel-b/c numerical content is preserved by exact SVG
  structural comparison. Pixel changes occur only within the heatmap, color bar and two word areas.
- All four PDFs are single-page with the expected dimensions; integrated PDF text contains exactly
  two `Measured` labels and no `Observed` labels.
- The integrated figure and palette preview were visually inspected. Existing colorspace2.1.0
  generated severity1 protanopia/deuteranopia swatch previews using linear RGB transforms in `qc/`.
  These are qualitative accessibility checks, not a universal color-discrimination guarantee.

Exact commands (from repository root):

```bash
python analysis_records/20261022/verify_record.py
python tools/validate_repository_structure.py
FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf python -B manuscript/figure3_candidate_v18/code/build.py
PYTHONDONTWRITEBYTECODE=1 /mnt/home/john7932/anaconda3/envs/enformer/bin/python manuscript/figure3_candidate_v18/code/validate.py
Rscript manuscript/figure3_candidate_v18/code/palette_check.R
git diff --check
```

Results:72 portable records PASS;2083 structural files PASS (958 local artifacts not requested,
33 regenerable caches excluded); build/structural-and-pixel validation PASS; palette preview PASS;
whitespace check PASS. Logs and JSON validation reports are retained. The preview SVG was exported
with the same `render.export(path,510,165)` function used for figure PDFs/PNGs. Per-file `pdfinfo`
output is under `logs/`, and `export_validation.json` records the PDF/text checks.

Default R libraries did not contain colorspace; the already-present extracted plotting library at
`/tmp/phytoformer-final-20261024/plot-libraries/usr/local/lib/R/site-library` was used, without installation.
No broad scientific test rerun was needed for these presentation-only edits.

Reproduction:copy the new code to a fresh versioned package under `manuscript/` and run the build
with v16/v17 accessible. The builder refuses to overwrite an existing integrated SVG. Existing outputs
are preserved; no new scientific or artwork freeze is implied. Next action:use the v18 files for review.

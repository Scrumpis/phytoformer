# Fig3c: fresh minimal PR and AP candidates

**Recommend Candidate B(AP).** Read REPORT.md for independently reproduced values, PR behavior, baseline-selection fairness, group dependence and the design decision. This is a new candidate package; current figures, audited outputs, a/b and manuscript are unchanged. No promotion or push.

## Requested figures

- `figures/Fig3c_PR.{svg,pdf,png}`: Candidate A, regional precision–recall,89mm standalone width.
- `figures/Fig3c_AP.{svg,pdf,png}`: Candidate B, two-row AP comparison,89mm standalone width.
- `figures/Fig3_PR.*`, `figures/Fig3_AP.*`: full composites preserving all a/b artwork and original180×166mm canvas.
- `figures/Fig3c_PR_inset.*`, `Fig3c_AP_inset.*`: actual55mm composite layouts with text reflowed, not scaled below minimum. PR is stacked; AP is a compact chart centered inside the available right-column space. C placement changes for AP only; a/b are fixed.
- `LEGEND_PR.md`, `LEGEND_AP.md`: self-contained candidate captions. No schematic, original interval bars or AUROC panel remains in c.

All SVG text stays editable, PDF exports are vectors with verified embedded Arial glyph contours, PNGs are450dpi. Standalone c labels8pt, composite c labels7pt matching a/b; all other text≥5pt. Nature-style green/purple model, gray control and dashed prevalence references. Numeric results come from fresh calculations, not hardcoded prompt values.

## Fresh numerical reproduction

`code/recompute.py` starts with retained region-level arrays from the independent November10audit. It imports no old metric functions. It freshly computes tied-score AP, all true per-output threshold PR points, both positional controls, exact class prevalence and diagnostic AUROC. It checks AP/raw PR/AUROC independently against scikit-learn, verifies deterministic tie/group-weight fixtures, rejoins region coordinates/coverage/labels against REGIONS.tsv, and checks channels/groups against the full audited inventory. All eight means reproduce to≤2.22×10⁻¹⁶ with a2×10⁻¹² tolerance; displayed four-decimal values unchanged.

The higher-AP existing control is selected separately by assay, giving position_mean for H3K4me3 and position_max for H3K27me3. Selection is explicitly retrospective and raises the baseline; no model advantage is obtained by changing units, labels, scores or exclusions. Both original baseline results are preserved in source and recomputed tables. Main-figure label is consistently Position-only control.

The PR display preserves the original mean AP aggregation exactly: per-output true tied-score AP staircases, then within-donor-group/equal-group mean precision on the union of all observed recall changes. No score averaging, gene×output pooling, regular-grid interpolation, envelope or smoothing. The staircase integral equals the reported mean AP. Raw threshold curves, including same-recall drops and score ties, are retained; the mean curve is descriptive and has no common operating threshold. See REPORT/LEGEND_PR for the precise convention and small extreme-low-recall H3K4me3 crossover.

## Evidence and source data

- `source_data/*_INDEPENDENT_SCORES.npz`: byte-identical copied score/label matrices; no new inference. `REGIONS.tsv`, `TRACK_INVENTORY.tsv` identify exact evaluation units and all eligible donor outputs.
- `source_data/AP_SUMMARY.tsv`, `CHANNEL_AP.tsv`, `GROUP_AP_RESULTS.tsv`, `METRIC_VERIFICATION.tsv`: unchanged historical comparison targets/provenance, not computation inputs for the metrics themselves.
- `source_data/BASE_ASSEMBLY.*`: latest actual Figure3 snapshots. `INPUT_LINEAGE.tsv`/`INPUT_HASHES.tsv` bind input paths/bytes/SHA256.
- `results/VERIFIED_PRIMARY_METRICS.tsv`, `METRIC_VERIFICATION.tsv`: primary values and absolute differences/tolerances.
- `results/CHANNEL_RESULTS.tsv`, `GROUP_RESULTS.tsv`: new per-output/group AP and AUROC, including both controls and prevalence.
- `results/*_FULL_THRESHOLD_PR.npz`: all actual threshold/recall/precision points, unsmoothed and unpruned.
- `results/*_PLOT_PR.npz`: exact recall edges and donor-weighted step precision values; `SUMMARY.json`, `CURVE_DIAGNOSTICS.json` provide means, gains, cohort counts and curve crossing diagnostics.
- `verification/NUMERICAL_CHECK.json`, `FIGURE_CHECK.json`, `FINAL_CHECK.json`, `REBUILD_CHECK.json`, `PDF_DOCUMENT_CHECK.json`: actual numeric, rendered-function/area, text bounds, source-cohort, font, pixel and reproducibility evidence.

This pass independently reproduces the metrics at the retained region-score level. It does not claim fresh remapping, peak calling, BigWig generation or GFF reconstruction; those upstream steps were independently validated in the source audit and remain frozen. Score construction remains exact eligible-base weighting, and labels remain≥128eligible-bp overlap with independent peak-core union. No genome-wide interval metrics enter either candidate. Existing technical/reference/one-study qualifications remain.

## Run and integrity

Exact commands are in COMMANDS.md. Metric computation and drawing use the existing Enformer SIF SHA256c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c: Python3.10.12,NumPy1.26.4,SciPy1.15.2,scikit-learn1.7.2,Matplotlib3.10.0,fontTools4.63.0. Native documented secondary librsvg/Cairo/Fontconfig export and Poppler inspection only render/read documents. No installation, GPU, model fitting or inference.

Copy code/source_data to a fresh sibling audit directory before recomputation; recompute/plot/export refuse existing results/artwork. Run recompute→plot→native render→figure verification/PDF inspection→finalize→rebuild. Native write_report formats existing computed results. `code/rebuild_check.py` compares all6final SVG bytes in a disposable/tmpdirectory without changing outputs. `code/seal.py --verify` checks this package without timestamps. Copied source TSVs are marked immutable binary-diff/EOL-preserved by package-local .gitattributes, retaining original CRLF bytes rather than silently normalizing scientific input snapshots.

Initial render/style attempts are preserved under attempts/initial_layout. The final visual change only stops a prevalence guide crossing a coincident numeric label. Verification-record list ownership and data-driven PDF expected-value checks were corrected in their own retained attempts; neither changed metrics or artwork. No run failure or scientific discrepancy occurred. The inherited Cairo subset-name alias quirk is handled by keeping raw metadata bytes and independently matching actual glyph contours to Arial. Ten prior package seals pass. SHA256SUMS identifies content independently of recursive file timestamp changes.

AP remains descriptive across15/28correlated donor groups sharing a single recipient study. No inferential error bars or naïve significance tests. The chosen main design communicates marked-region ranking beyond tested simple position controls, without claiming precise peak boundaries, complete chromatin annotation, independent biological replication or distal CRE prediction. No additional optimization campaign is indicated.

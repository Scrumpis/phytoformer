# Subsequent approval and freeze

User approved the recovered figure. Canonical package is now
`manuscript/figure2_canonical_20261012/`; its exact approved exports and both
distributions are sealed. Below records the pre-approval recovery audit.
Figure3 v15 heatmap is the active manuscript candidate and remains unfrozen.

# Figure 2 recovery and regression audit — 12 October 2026

## Verdict

Recovered the finalized scratch-overlay artwork in
`publication_figures_20260910_scratch_comparison/Fig2.svg` (SHA-256
`4600bbd95b499edb20595a13003cb5c53220736ba5a49e6dd058e0ae92ceb3b5`).
Its refinement histories preserve the earlier histogram labels and panel-b
title separately. `FIGURE2_REVISION.json`, `AUDIT.md`, code snapshots,
commands, source hashes and the publication status corroborate the sequence.
A repository-wide search found three scratch-overlay composite versions;
the root version contains the final refinements. We cannot establish an
unsaved editor buffer or the exact preceding conversational session; the
saved finalized revision is established independently of timestamps.

Proposed replacement: `publication_figures_20261012_fig2_recovered_measured_v1/`.
**Not promoted or frozen.** All previous/current scientific artifacts remain
unchanged. Figure 1/3 and supplementary artwork remain unchanged.

## Root cause

`publication_figures_20261004_fig2c_measured_v1/update_labels.py:3` explicitly
selects the August 31 `figure2_publication_20260831_chr4_restored_final_v3`
composite rather than the September scratch-overlay revision. Its label-only
assertion checked preservation against this wrong parent. Direct byte checks
reproduce the October SVG exactly from that August parent after the two
Observed→Measured text substitutions. Therefore the edit did **not** rerun
inference/training or drop an input during plotting: it selected older saved
artwork. The optional `--scratch-paired` plotting path and data still exist.
Commit `566d6ebc66719c41ec49f9e180c9209a77d3af8b` then froze the wrong-parent
Measured-label output and updated the authority contract. The original
candidate/edit script is untracked, so its creation has no separate Git commit.
The scratch revision was untracked and absent from the promoted contract;
the resulting authority/discovery gap explains how a locally passing
label-only check missed this regression.

## Comprehensive comparison

| Element | Finalized September revision → October 4 artifact | Recovered artifact |
|---|---|---|
| a data | Fine-tuned values unchanged; scratch distribution omitted | Both 176-track distributions retained; same bins/counts as finalized revision |
| a summaries | Scratch median 0.645 and line missing; fine median remains 0.749 | Both original median annotations retained |
| a axes | X range reverted from [0.25,0.9] to [0.4,0.9]; y headroom reverted; possessive/italic axis refinement lost | Original finalized limits, ticks, positions and wording retained |
| a styling | Scratch charcoal outline and two-entry key removed; refined annotation placement reverted | Pink fill, charcoal outline, dashes, widths and legend retained exactly in SVG |
| b data/geometry | Same fine-tuned/probe curves, points, SE bars, colors, limits and sample sizes | Unchanged |
| b title | “Median Pearson's r (mean ± SE)” reverted to “Median Pearson r (mean ± SE)” with corresponding text positions | Refined possessive title restored |
| c | Only intended Observed→Measured (visible plus invisible duplicate text) | Measured retained; standalone SVG exactly matches October 4 c |
| Arrangement | Same 518.74×423.02-pt composite, panels/positions | Preserved |
| Source tables | All four original TSVs byte-identical | Exact small copies plus existing paired TSV |
| Models/splits | No scientific analysis changed | Same final full-model evaluation, subset/probe results, locus and scratch control |

Panel-b non-text XML elements independently compare identical to the August
parent; its differences are exactly three title text elements. Standalone
panel c after the approved substitution is byte-identical to October 4.
`finalized_vs_october4.diff` exposes the full composite regression;
`Fig2_approved_label.diff` and `Fig2c_approved_label.diff` show the minimal recovery.
The complete recovered SVG becomes the original finalized SVG by reversing
only the label substitution: no other numerical, graphical, color,
typographic, line-width, annotation, arrangement or coordinate change is
possible in that source artwork.

## Scientific identity

Fine-tuned model: final epoch-66 checkpoint SHA-256
`52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`.
Scratch: random initialization, seed42, validation-selected candidate B,
LR1e-4, checkpoint SHA-256
`5f2ec399a90b52acd8eb5d1e1f7145728a19cbe1d02111d306f20514d3a7ac5e`.
No learned pretrained state dict loaded, as recorded in initialization proof.
Matched TAIR10 dataset403c3e65774b1253: 46 held-out windows, 896 bins each,
176 tracks (64 ATAC,109 ChIP,3 CAGE), corrected sum-scale1/softclip
ATAC256/CAGE64/ChIP608, full-context-overlap-filtered partitions, RC-TTA.
This is one selected seed42 model per condition, not independent replicate
training runs. Panel b retains its separate 42 subset/probe runs and three
replicates per condition/track count; it is not a scratch benchmark.

Independently matched all 176 index/identifier/description fields and both
saved metric vectors; independently reconstructed every saved histogram
bin. Median r: fine tuning 0.748722106218338, scratch 0.6453152596950531.
Means: 0.7372829224914312 and 0.6225478738885034. All 176 paired deltas
are positive in the existing records. Original verified inputs (18 files)
and six historical exports remain hash-identical. The old authority contract
hash is intentionally excluded because the October freeze changed it;
its preserved historical bytes remain in the October package.
The prior final scientific audit rehashed the epoch-66 checkpoint; recovery
does not rerun models. Exact checkpoint/evaluation paths and hashes are in
`recovery_validation.json`, the old revision and the central manifest.

## Validation and remaining action

Successful: `python3 -B audit/figure2_recovery_20261012/recover.py`;
`env -u LD_LIBRARY_PATH /usr/bin/python3 -B publication_figures_20261012_fig2_recovered_measured_v1/export_formats.py`;
`python3 -B audit/figure2_recovery_20261012/check_artwork.py publication_figures_20260910_scratch_comparison/Fig2.svg publication_figures_20261012_fig2_recovered_measured_v1/Fig2.svg --measured-label --figure2`.
Existing system librsvg/Cairo, Arial fontconfig, vector PDF and 450-dpi PNG
used; exported source SVG unchanged. `pdffonts` confirms embedded Arial;
`pdfimages -list` finds no raster panels. Recovered PNG visually inspected.
Default Python lacked gi; system Python initially had the already documented
Cairo LD_LIBRARY_PATH conflict. Clearing it for the child process succeeded;
no package install or shared environment changes.

The regression gate rejects the actual October missing-scratch SVG and a
synthetic single-stroke-width alteration. It compares complete SVG bytes,
not labels alone. PDF/PNG are exports from this SVG; rasterization should
be assessed using the same renderer for both parents, since the original
R-generated previews may have different rendering of italic text/dashes.
Same-renderer raster comparison is recorded separately in raster_validation.json.

Only remaining Figure 2 action: user visual review and explicit approval
before promotion into the frozen package/central manifest. No scientific
reanalysis or HPC computation required. The previous manuscript-source
submission dependency remains separate. No commit/push/cleanup performed.

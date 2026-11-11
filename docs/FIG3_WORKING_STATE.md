# Figure 3: resume here after SCRATCH timestamp refresh

This record identifies work by role, paths and SHA256 content hashes. Filesystem mtime/ctime/atime
must not be used to choose versions after recursive `touch`. Dates in directory names identify
analysis packages; they are not instructions to select the newest-looking filesystem entry.

## Current publishing direction: work in progress, not promoted

- **Latest minimal comparison; selected design B:** `audit/fig3c_minimal_layout_comparison_20261111/`.
  Current user direction: simplify, remove peak-core row/repeated exon cartoons/extra labels,
  compare separated columns(A) with coherent stacked assay sections(B) at print size. B was
  selected for wider tracks/AP axes and direct value labels; A remains preserved. Only sparse
  gray gene spans remain, with non-evaluated portions gray on both tracks and one conceptual
  negative ranked above a marked region per assay. No predicted-positive/false-positive call.
  Exact audited scoring/label rules,8AP/reference values and a/b pixels/vectors unchanged.
  `figures/Fig3.*` selected full; `Fig3c.*` selected isolated; `Fig3c_A.*`/`Fig3c_B.*` previews.
  Read LAYOUT_COMPARISON,README,LEGEND,COMMANDS and verification/. Same canvas/c tag and
  slot; no manuscript promotion/edit or push. Content hashes/SHA256SUMS avoid timestamp use.
- **Previous paired tracks candidate:** `audit/fig3c_paired_tracks_AP_20261111/`.
  Preserved unchanged; it supplied the latest assembled figure and source values for the
  simplification comparison above. It is a preceding presentation, not new scientific evidence.
- **Previous track-style refinement:** `audit/fig3c_track_style_refinement_20261111/`.
  Preserved unchanged; this was the producing code/full assembly used by the paired-track
  candidate above, not a superseded scientific evaluation.
- **Previous smooth mini-schematics + AP candidate:** `audit/fig3c_genomic_minischematics_AP_20261111/`.
  Preserved unchanged; superseded in current aesthetic direction by the track-style refinement.
- **Previous regional workflow candidates:** `audit/fig3c_regional_schematic_AP_20261111/`.
  These A/B candidates are preserved but superseded in current presentation direction by
  the genomic mini-schematic package above. No historical bytes or seals changed.
- **Previous AP + enrichment candidates:** `audit/fig3c_annotation_enrichment_layout_20261110/`.
  Its recommended B and alternative A are preserved but superseded in current presentation
  direction by the regional schematic package above. No historical bytes or seals changed.
- **New Fig3c_A candidate:** `audit/fig3c_lollipop_redesign_20261110/figures/Fig3c_A.{svg,pdf,png}`.
  Horizontal region-AP lollipops plus separate genome-wide interval precision/recall bars.
  User says this is probably the direction for publishing Figure 3; it is **not quite done**.
  No permission to replace the selected figure or manuscript is inferred.
- **Alternative B:** same package, `Fig3c_B.*`; adds model-maximum score sensitivity. This is
  an alternative presentation of the same evaluation, not independent validation.
- Plotting code: that package's `code/plot.py`; immutable source tables: `source_data/`.
  Its `SHA256SUMS` binds the original package. The plotting script refuses to overwrite existing
  renders: use a separate candidate directory when edits are authorized.
- **Latest independent scientific assessment:** `audit/fig3c_independent_publication_audit_20261110/REPORT.md`.
  Verdict **QUALIFIED GO**; every displayed value independently reproduced. Read its
  `ISSUES_AND_DECISIONS.md`, `PROVENANCE.md`, `METRIC_VERIFICATION.tsv` and `COMMANDS.md`.
  Draft wording is in `MANUSCRIPT_TEXT.md` and `FIGURE_LEGEND.md`; these were not inserted into
  the manuscript. Full independent code, group/channel results, input hashes and failure history
  remain in that sealed package.

## Scientific definitions and values to preserve

Region-mean model scores; positives have ≥128 eligible bp overlapping independently called,
input-controlled replicate-concordant peak cores; one equal-weight gene-associated unit.

| Mark | Primary region | Eligible / positive | Model AP | Positional mean / max AP | Prevalence | Outputs / donor groups |
|---|---|---:|---:|---:|---:|---:|
|H3K4me3|TSS±2kb|29,994 /18,486|0.8755603027409202|0.6852512900863096 /0.6382024323293348|0.6163232646529306|17 /15|
|H3K27me3|gene body|29,987 /6,364|0.6245541878340820|0.17812582923494097 /0.21223173274991583|0.21222529762897255|32 /28|

Global top5% per-output native-bin calls, inclusive ties, any overlap≥1bp, shared172,359,936bp
eligible genome: H3K4me3 interval precision/recall0.6683274617560678/0.7304366053782118;
H3K27me3 0.5170894765415722/0.3859236388529418. Compute metrics per output, average within
assay:BioProject, then groups equally. AP is not interval-recovery accuracy.

Key qualifications: H3K27me3 maximum membership is effectively constant/prevalence;
74.16% of primary promoter neighborhoods overlap another; all outputs share one model and
one recipient study. Strict interval overlap is much weaker. Dataset/evaluation is retrospective.
Do not reintroduce recipient-selected channels42/81, target-trained interval classifiers, or
incompatible older precision/recall numbers as though they were the current protocol.

No new optimization, inference or analysis campaign is pending. The next substantive action is
author review of presentation/claim qualifications, followed by separately authorized figure/text
edits. Preserve all prior work.

## Earlier records: keep distinct

- `audit/fig3c_annotation_final_scientific_audit_20261109/`: earlier AP assessment.
- `audit/fig3c_annotation_aware_evaluation_20261109/`: original annotation-aware evaluation.
- `audit/fig3c_peak_precision_recall_20261108/`: fixed input-controlled interval evaluation.
- `audit/fig3c_genomewide_metadata_matched_20261108/`: cohort, native mask and continuous tracks.
- `audit/fig3c_tss_window_repeat_assessment_20261108/`: technical proxies/window assessment.
- `manuscript/figure3c_annotation_AP_final_candidate_20261109/`: preceding AP-only artwork.
- `manuscript/FIGURE3_SELECTION.md`: records the prior user-selected v26 combined artwork;
  it is unchanged. The current A candidate is a proposed replacement direction, not a promotion.
- `manuscript/figure3_candidate_v22/`: frozen historical appearance; the canonical scientific
  manifest retains its distinct checkpoint/run lineage. Do not rewrite its seals.

## Timestamp-independent checkpoint and Git commands

See `audit/fig3c_touch_safe_checkpoint_20261110/README.md`. Its indexes bind candidate/audit files,
upstream manifest identities, external scientific inputs and the current dirty source state using
content hashes, with no dependence on filesystem dates. A binary-capable tracked-diff snapshot
and explicit untracked-path inventory preserve context for unrelated work without staging it.
`COMMIT_COMMANDS.md` and `COMMIT_PATHS.txt` provide narrowly scoped commands for recording the
new figure/audit/checkpoint. No commit or push was executed by the agent.

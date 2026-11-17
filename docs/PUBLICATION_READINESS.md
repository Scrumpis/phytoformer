> Current repository presentation update: the private GitHub transition is complete; use the
> [current release gate](release_preparation_20261114/PUBLIC_RELEASE_GATE.md),
> [repository map](REPOSITORY_MAP.md) and [legacy-path migration](LEGACY_PATHS.md).
> Scientific authority is now under `reproducibility/manifests/`; root paths in the dated evidence
> resolve through the existing crosswalk. Earlier findings below remain historical audit evidence,
> not new scientific conclusions or current manuscript instructions.

> Current release-preparation update (14 November 2026): use [reproduction](../reproducibility/README.md)
> and [release report](release_preparation_20261114/PUBLIC_RELEASE_GATE.md). Fig.3 is the November12 freeze;
> ED1/2/3/4/6 are the November14 freezes. Earlier v22/manuscript-availability findings below
> describe older snapshots and must not override the current registry or Word identity.

> October 24 integration update: see section 10 of [FINAL_INTEGRATION_AUDIT.md](FINAL_INTEGRATION_AUDIT.md).
> Figure1/2 now render in a documented mixed-runtime smoke; frozen artwork is unchanged.
> Figure3 artwork was explicitly frozen as candidate v22 on 2026-10-24; its scientific authority remains
> the accepted September 4 v2 manifest. Draft statistics and interpretation still require correction;
> artwork freeze is not manuscript-text approval.
> Current source-only validation is clone-portable;13 frozen metadata ignore exceptions were repaired.
> Both historical literal-path syntax errors were repaired without executing those workflows.
> Critically, the draft84× active enrichment at0.1% belongs to the older whole-genome lineage;
> the current held-out table and saved peak intersections give zero overlap at0.1%.

# Publication readiness — updated 24 October 2026

The structural cleanup is reviewable. It does **not** certify all biological conclusions or a fresh
end-to-end reproduction. Current manuscript PDF: `../phytoformer_manuscript.pdf`; identity is recorded
in `reorganization/manuscript_identity.json`. Earlier registry statements that it is unavailable are stale.
The draft was read through text extraction; final visual/editorial reconciliation remains necessary.

## Findings ranked by scientific consequence

1. **Quantitative Figure 3 text disagrees with current scientific lineage.** The draft Results reports
   H3K27me3 same-mark median0.345 and H2A.Z medians0.285/0.134 against active/repressive observations.
   Current v16 rows, independently summarized across the corresponding assay outputs, yield
   H3K27me3→H3K27me3 median **0.395967**, H2A.Z→H3K4me3 **0.281221**, and
   H2A.Z→H3K27me3 **0.245503**. These agree with the scientific registry. The draft calls the best output a “median”0.572; recovered historical evidence shows it was
   a maximum. Current H3K4me3 maximum is0.629785 and same-mark median is0.538720.
   The draft also separately reports same-mark median0.519. See the final discrepancy table. Current global source tables were
   rehashed successfully. Evidence: `reorganization/figure3_summary_recheck.json`, PDF Results
   around manuscript lines218–253, and manifest panel3a. This changes reported quantitative results;
   no conclusion is declared reversed. Minimum detecting validation: independently aggregate the
   artwork's176 identified channels and reconcile every printed value to the matching target/assay.
   Do not alter approved sources to make them match draft numbers.
2. **Methods misdescribe the actual training/evaluation protocol.** Draft lines429–438 say5131 human
   outputs, genome-wide mammal-to-plant correlation,120000 warmup steps and maximum60 epochs.
   Current provenance specifies **5313 outputs,46 test windows,625 optimizer-step warmup,max100**;
   final checkpoint selected at66 and training stopped74 (also confirmed in the accessible training log).
   Draft lines363–364 omit the distinction between196608-bp input and114688-bp target and describe
   an80/10/10 split rather than the frozen473/46/46 filtered manifest. A direct read-only BED check confirmed zero cross-split full-context overlaps in both current
   datasets (TAIR10473/46/46; A.lyrata761/92/95) and contiguous unique target indices176/2.
   This does not establish absence of homologous sequence leakage or validate serialized sequence bytes.
   These differences prevent faithful
   reproduction and may misstate evaluation scope. Minimum check: compare published Methods to
   dataset manifests, actual command/config and selected-run log, not generic trainer defaults.
3. **Target-informed transfer selection must be explicit.** Figure3c uses A.lyrata validation labels
   to choose channels42/81 before95-window test retrieval. Model weights are zero-shot; channel
   selection is not label-free. Target-derived softclip192 preprocessing also needs disclosure.
   Draft cross-species Methods are duplicated/incomplete and say evaluation procedures were the same.
   Minimum check: assert selector inputs contain only92 validation windows; perturb test labels and
   verify selected outputs do not change. Existing tests protect regeneration contracts, but this cleanup
   did not rerun full original predictions/retrieval or an independent leakage challenge on real data.
4. **Scientific controls remain limited.** One whole-window genomic null does not establish a broad
   empirical null distribution; selected local browser examples are illustrative. H2A.Z context association
   is not causal evidence, direct A.lyrata H2A.Z validation, or proof of pretraining benefit without matched
   scratch/frozen-trunk controls. Subset SE is across three selections, not independent genomic replicates.
   Full176 seed43 is weaker and must remain included. See current reviewed results and donor reports.
   Minimum next validation: predeclared matched controls and multiple independent null realizations;
   these need a separately authorized compute plan, not silent workflow changes.

## Reproducibility and release blockers

- Figure3 artwork is frozen as `manuscript/figure3_candidate_v22/` by explicit user approval. The seal
  freezes artwork bytes and does not resolve Results/Methods discrepancies or approve manuscript text.
  Supplementary additions still require inclusion and final panel numbering review (Extended Data1, S1–S3).
- All631 explicit manifest `path` records existed in this environment when checked. This is **existence**,
  not revalidation of all external bytes. Three Figure3 source tables were rehashed; no new full checkpoint,
  TFRecord, raw-read, container, or whole-genome BigWig scientific validation is claimed. The local ignored
  path file still has older scaffold1–8 entries: use the final wrapper's scaffolds1–15 reference for Figure3.
- Existing component READMEs contain historical commands and should not override the new reproduction
  guide. `finetune/README.md` includes old model examples and advice about restarting after nonfinite
  losses; do not use that as a publication retry policy. Exact generation snapshots remain necessary.
- Historical finding (now repaired by joining line-broken path literals): two pre-existing syntax failures: `triage/unknown/finetune/dev/finetune_enformer_pytorch.py`
  line89 and `preprocess/scripts/optional/tfr_peek.py` line5. They are not promoted workflows; repairing them
  requires first establishing intended behavior. Shell parsing passed all133 checked scripts.
- No LICENSE or CITATION metadata was found by filename search. Owners must choose licensing and
  approve citation metadata. This cleanup does not invent a license grant or release DOI content.
- 108 files are≥10MB;2 tracked files are frozen Figure1 source tables (~28MB each). Preserve those
  source tables or deliberately distribute them in a versioned archive with hashes. All106 originally untracked large files are now ignored at physical destinations, including exact-path
  historical duplicates/archives; preserve them in a versioned reproducibility archive before public release. Do not rewrite history or remove artifacts during review.
- A bounded secret-pattern scan found no private-key/AWS-access-key/GitHub-token signatures in scanned
  small text files. This is not a comprehensive credentials or Git-history certification; inspect local paths
  and historical commits before public release. Protected credential directories were excluded.
- Preferred `.agents/skills/` discovery is blocked by the session's read-only permission rule. Five validated
  skills are supplied under `skills/` with manual guidance. An authorized maintainer must install/discover them.
- Root compatibility aliases preserve historical absolute HPC references. Physical files have moved, but
  removing old root names is deferred until callers migrate. Archived builders retain historical root assumptions:
  execute them only in a restored original-layout copy, not by assuming deprecated code is portable after a move.
  Current research and active Figure3 root assumptions were repaired and tested.

## Remaining decisions after technical integration

1. **Submission:** reconcile the draft with the accepted September4v2 lineage, including zero active
   overlap at0.1%, current medians/local labels and target-informed channel selection. The full
   claim/manuscript/figure/analysis/source/status table is in the final audit. No scientific values were replaced.
2. **Submission:** complete Methods provenance and decide supplementary inclusion/numbering. Figure3c
   threshold calculations are complete in the frozen v22 package; reconcile their interpretation and
   reported values with manuscript text before submission.
3. **Release:** obtain owner-approved code/font/third-party redistribution rights, citation metadata and
   a public data/weight/container deposition inventory. Both already-tracked Arial binaries remain in Git
   archives; their license notices do not establish general redistribution permission. No release was published.
4. **Reproduction:** rerun in the actual plotting runtime when it can execute. Figure1/2 mixed-runtime
   renders succeed but are not byte-identical replacement artwork; Figure2's builder retains historical labels.
   Use a full Figure1 package copy because the builder writes beside its inputs even with a new outdir.
5. **Optional local tooling:** install skills in an authorized writable `.agents/skills` location and verify
   actual client discovery. Manual loading and copy installation from portable sources are validated.

The two historical syntax repairs are complete and the source/checksum/clone integration checks are
separate from these decisions. The working branch is now the existing `main`; commit/status evidence
is in `PUBLICATION_STATUS.md` and the final audit. No push or manuscript publication is authorized.

# Figure 3 authority and historical reproduction

Current submission authority: `CANONICAL_SCIENTIFIC_MANIFEST.json` at the
repository root. On 12 October 2026 the user accepted recommendation B:
**September 4 v2 scientific lineage for Figure 3a–c and all associated values**.

Use the existing sealed artwork and results at:

`/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2`

No regeneration is necessary. Its reproducibility entry point is
`revalidation/run_fig3_final_canonical_checkpoint.sh`, which refuses output
collisions. Do not run its inference/evaluation stages merely to obtain
already-existing manuscript figures.

`run_figure3.sh`, `revalidation/run_fig3_canonical_regeneration.sh`, and
`revalidation/figure3_target_preprocessing/run_corrected_figure3.sh` retain
older model/output defaults for **historical reproduction only**. Their
names/defaults do not confer submission authority. August31 figure directories
and their earlier revisions are preserved history, including
`canonical_figure3_sum1_softclip192_20260831` and
`canonical_figure3_20260831`. The August31 corrected observed-target dataset
itself remains authoritative and is reused by September4; downstream old-model
metrics/artwork are superseded. Do not confuse these two decisions.

See `audit/manuscript_freeze_20261012/REPORT.md` for held-out retrieval scope,
validation-guided channel selection, metric definitions, and final manuscript
wording. October5 heatmap candidates have the same September4 science but
remain unpromoted presentation candidates.

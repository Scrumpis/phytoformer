# Phytoformer submission scientific authority — 12 October 2026

Current additional analyses: see [CURRENT_ANALYSIS_RESULTS.md](CURRENT_ANALYSIS_RESULTS.md) and its [machine-readable registry](CURRENT_ANALYSIS_RESULTS.json) for the 22 October H2A.Z, full176 seed-repeat, Fig1 donor-structure and runtime results. Small numerical records and hashes are committed under `analysis_records/20261022/`. These are current reviewed supplementary candidates; they do not replace approved main-figure/checkpoint decisions or imply automatic manuscript inclusion.

**The sole cross-figure scientific-lineage index is `CANONICAL_SCIENTIFIC_MANIFEST.json`.**
Submission target: **Nature Genetics**.

**Figure 2 is frozen:** use `manuscript/figure2_canonical_20261012/`, the explicitly
approved scratch-overlay recovery with Measured in panel c. Both 176-track
distributions are mandatory. Prior packages remain historical.

**Figure 3 is not frozen:** the active manuscript candidate is the v16 aligned heatmap
in `publication_figures_20261012_fig3a_alignment_v16/`. September 4 v2 remains
the scientific source; the sealed violin composite is a historical presentation
reference. Further edits/review precede artwork freeze.

Existing Nature Plants filenames are
historical naming, not a different scientific authority. Component contracts
remain hash-bound provenance evidence and delegate cross-figure decisions to
this manifest. Do not choose artifacts by modification date or filename.

| Panels | Authoritative artwork | Scientific source |
|---|---|---|
| 1a–d | `manuscript/figure1_canonical_20261004/Fig1.{svg,pdf,png}` | Frozen v7 source tables; human Enformer revision affe5713…; TAIR10 dataset403c3e65774b1253, 46 test windows |
| 2a–c | `manuscript/figure2_canonical_20261012/Fig2.{svg,pdf,png}` | Final epoch-66 full-model evaluation; converged subset probes/fine-tunes for b; same TAIR10 split |
| 3a–c — unfrozen | `publication_figures_20261012_fig3a_alignment_v16/Fig3_heatmap_candidate.{svg,pdf,png}`; standalone `Fig3a_heatmap.{svg,pdf,png}` | September 4 v2 scientific lineage; heatmap includes all176 tracks |
| Extended Data 2 | `manuscript/extended_data_figure2_canonical_20261004/Extended_Data_scratch_vs_fine_tuning.{svg,pdf,png}` | Existing paired 176-track scratch/fine-tuning comparison |

The user explicitly accepted recommendation B from
`audit/figure3_canonical_choice_20261005/REPORT.md`. This decision rests on the
verified final checkpoint, final preprocessing, consistency with Figure 2,
and independent validation/test retrieval design. The user subsequently designated the October 5 v15 heatmap as the active
manuscript candidate. Figure 3 remains unfrozen. No artwork was regenerated.

Final Figure 2/3 full-model checkpoint:

`/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100/seed42/model.pth`

SHA-256: `52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`.
Selected epoch 66; training stopped at 74. Figure 2b has its own explicitly
listed subset checkpoints and frozen-trunk probe heads, not this one checkpoint.

The JSON records panel descriptions, splits, geometry, preprocessing, scripts,
metrics, figure hashes, training/model evidence, all Figure 3 prediction-file
identities, individual Figure 2b checkpoint identities, limitations, and
superseded Figure 3 sources. Its inventory distinguishes fresh hash checks
from archived checkpoint/weight evidence. Large artifacts remain at their
original locations; no duplicate datasets or checkpoints were created.

August 31 Figure 3 outputs, July model, prior artwork, historical tables and
logs are retained unchanged as history. They must not supply current Figure 3
values. Historical reproduction wrappers remain executable; see
`revalidation/figure3_publication/README.md` before using them.

Audit and minimal manuscript text: `audit/manuscript_freeze_20261012/REPORT.md`
and `MANUSCRIPT_CORRECTIONS.md`. The latest editable manuscript was not found.
The obsolete `phytoformer_paper_NP.pdf` is historical only. Consequently,
scientific artifact reconciliation is complete, but current manuscript-wide
text agreement is **not certified**. No new experiments or HPC jobs are needed
to resolve that writing dependency.

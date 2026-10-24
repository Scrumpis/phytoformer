# Scientific choice of manuscript Figure 3 lineage — audit only, 2026-10-05

## Recommendation

**B — use the September 4 scientific lineage for all three panels**, with the final manuscript explicitly describing its model and held-out retrieval design. Do not promote or regenerate anything in this audit.

The reason is model identity and evaluation design: its checkpoint is byte-for-byte the final Fig.2 full A.thaliana model, trained on the validated sum/scale1/procedural-softclip dataset; its panel-c channel choice is separated from test evaluation. August31 retains a different July training run trained against older target semantics. No documented scientific reason was found for using that older model as the primary transfer result of final Fig.2. Recommendation B is not based on numerical performance, dates or canonical labels.

The user subsequently clarified that the supplied PDF is obsolete. It is used here **only as historical evidence**, not as current manuscript authority. Present manuscript alignment remains unverified until an updated draft is available. The historical PDF's original panel-c objective is descriptive whole-genome retrieval for median-representative channels, whereas September4 tests retrieval after best-channel validation selection. That objective change must be stated explicitly. If retaining the original median-representative whole-genome question is a required scientific constraint, neither existing panel-c analysis fully represents that question for the final Fig.2 model; a new, separately authorized calculation would be needed. Do not quietly substitute old model outputs to retain the old enrichment curve.

## Scope and evidence

Branch `publication-audit-hpc`, commit `a69088b7f81d1bbd3f5e78b30092ac2d95b20f46`. Required project context and previous numerical audit were inspected. No canonical pointers, plotting scripts, manuscript/PDF, figures, results, checkpoints or environments changed. Only this audit directory and required PUBLICATION_STATUS.md addition were written. No training, inference, cluster submission, publication or commit.

This audit extends `audit/figure3_provenance_20261005/REPORT.md`; previously established arrays/matrix differences were not rerun unnecessarily. New direct checks include streamed SHA256 of both model files, training-log epoch reconstruction, independent validation-channel selection, frozen Fig.2 table/evaluation equality, historical median-channel reconstruction and H2A.Z table provenance.

`source_inventory.tsv` records184 identified sources with exact paths, sizes, UTC mtimes and SHA256 at collection. `authority_occurrences.tsv` retains7097 matching lines, including repeated manifest/checksum references; a reference is not automatically an independent authority decision. `authority_label_search.txt` covers broader Fig3/canonical wording. `git_evidence.txt` records commit searches/status. Prior touched mtimes are not decision dates.

## 1. Canonical authority: what was established, when, and why

| Record | Exact authority/content | Established/recorded time | Scientific rationale vs management |
|---|---|---|---|
| `PUBLICATION_STATUS.md`, section “2026-09-04 — Figure 3 regenerated with final canonical A. thaliana checkpoint” | Explicitly instructs use only `figure3_final_canonical_ath_checkpoint_20260904_v2`; excludes old243084… checkpoint and A.lyrata-fine-tuned checkpoints | Section datedSep4; launch recordsSep4; this section is currently an uncommitted addition, not present in HEAD's version | Documents use of final A.thaliana checkpoint and deliberate validation-selection/test-retrieval change; says manuscript Methods/caption remain to be updated. No performance-based rationale stated |
| `revalidation/run_fig3_final_canonical_checkpoint.sh` | Default result root `_v2`; exact52a66… checkpoint and90b6a… training manifest; strict expected hashes; `seal` excludes historical source paths; named validation selection and test retrieval | Run identity created `2026-09-04T21:44:41Z`; script itself remains untracked, no script commit history | Executable scientific identity/separation contract, not automatic newest-file discovery |
| `/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2/provenance/run_identity.tsv` | Exact checkpoint, training manifest, assembly, species observations, and Fig3c selection/evaluation roles | `created_utc=2026-09-04T21:44:41Z`; records code base72bbb146… | Direct run provenance; source identity established before computation |
| Same root `provenance/FINAL_CHAIN_AUDIT.tsv`, `input_checksums.sha256`, `FINAL_SHA256SUMS`, `final_analysis_code_checksums.sha256`, command/log files | Hash-bound run; old prediction paths excluded; no target-species optimizer step; validation/test separation asserted | ArchivedSep4 run; currently touched mtimesSep28 | Seals implementation/results; does not itself prove scientific correctness or human approval |
| `publication_tables_20260910/PROVENANCE.md:17`, `generate_tables.py`, `validate_release.py`, source inventory | Explicitly says earlier `figure3_canonical_targets_20260831` artwork is not the manuscript comparator; usesSep4_v2 | Committed in `11bb642ebe9b1d897c22149f474cad4e9004e0fc`, author/committer `2026-09-10T03:16:27-04:00` | First confirmed committed downstream endorsement found; not original promotion rationale |
| `PUBLICATION_STATUS.md`, Sep10 manuscript-tables section | Traces final Fig3_v2 to canonical sum/scale1/clip192 targets and validation selector | SectionSep10 | Subsequent acknowledgement |
| `PRE_TOUCH_PROVENANCE_AUDIT_20260928/PROJECT_VERSION_SNAPSHOT_PRE_TOUCH_20260928.md:54–57` | Says status and final-checkpoint wrapper establish authority; excludes failed unsuffixed preflight | SnapshotSep28, before touching | Historical authority preservation, not a new scientific choice |
| `publication_figures_20261004_fig3a_metadata_heatmap_v1/AUDIT.md`, `code/build.py`, `provenance.json` | Explicitly callsSep4_v2 canonical; exact hard-coded source path | Oct4 | Inherited plotting/data-management choice; no new model or scientific evaluation decision |
| Heatmap v2–v15 AUDIT/provenance/build/validation records and copied parent provenance | Preserve same model/matrix/lower SVG | Oct4–5 | Further inheritance, not independent authority |

Complete individual paths/lines including copied manifests are enumerated in `authority_occurrences.tsv`. No standalone authoritative Fig3 JSON contract analogous to final Fig2 was found. Root README does not supply an independent September4 promotion decision. `revalidation/figure3_target_preprocessing/README.md` still explicitly calls the August31 downstream results/artwork canonical: this is a genuine stale/conflicting authority record, although its observed preprocessing remains shared and valid for both lineages. `PUBLICATION_TFR_CROSS_FIGURE_AUDIT.md` also documents the earlier reused243084… prediction chain; it validates observed-data consistency, not final checkpoint equality.

Git searches: the final Fig3 script has no tracked history. Searching PUBLICATION_STATUS.md history for the exactSep4_v2 root does not establish a committedSep4 promotion. The current status section is in `git diff`; the run archives record72bbb… plus dirty-code capture. The Sep10 table commit is explicit committed endorsement. Do not assign the promotion to a commit merely because that commit appears as the launch base.

**Intent conclusion:** checkpoint replacement and validation/test redesign were intentional implementation choices, evidenced by pre-computation identities, explicit commands and exclusion gates. They were not a plotting cleanup or accidental path discovery. The repository does not preserve an explicit author approval message or a complete narrative saying why all older manuscript numbers should be replaced. Matching the final Fig2 model and avoiding target-evaluation-driven channel selection are scientific reasons supported by the contracts, but that connection is the audit's scientific reasoning, not a fabricated quote of undocumented human intent.

## 2. Checkpoint identities and training design

| Property | August31 Fig3 | September4 Fig3 |
|---|---|---|
| Exact checkpoint | `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/full_176_subset_protocol_bf16_lr1e-4_20260727/full_176_finetuned.pth` | `/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100/seed42/model.pth` |
| SHA256, recomputed in this audit | `243084606d092a8b53426bc5a8a9457f85b420392f2f2dc33f7509a3e4468c1a` | `52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4` |
| Training run | July27 full176 subset-protocol run, seed42 | Aug28 sum/scale1/softclip full176 run, seed42; completed09:16:18−04:00 |
| Selected epoch (one-based) |32; completed40 |66; completed74 |
| Checkpoint selection | Lowest finite validation Poisson NLL; metadata2.0375354756479678; min_delta only controls stopping | Validation Poisson NLL; epoch66 log8.3791 (rounded); saved only on improvement >0.001; epoch66 is also the minimum of all rounded validation entries |
| Training data | `/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap` | `/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap`, dataset403c3e65774b1253 |
| Training manifest | Above old dataset `targets.txt`, historical SHA prefixc7c8e41c…; actual path/hash retained in source_inventory | New dataset `targets.txt`, SHA256 `90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d` |
| Training target semantics | ATAC sum/scale1/hardclip64; CAGE sum/scale1/hardclip384; ChIP mean/scale2/hardclip32 | All sum/scale1; procedural softclip ATAC256/CAGE64/ChIP608, Basenji dtype/extreme cap |
| Partition and geometry |473 train/46valid/46test;196608 input;896×128 target | Same counts/geometry; new frozen target tensors and manifests |
| Optimization | Documented BF16 autocast, Adam1e-4 subset-protocol, batch2×accum8, warmup625, norm0.2, patience8, seed42 | Archived historical trainer commitd79f9033…; FP16 autocast+GradScaler, Adam2e-4 (β0.9/0.999, ε1e-8), batch2×accum8, warmup625, norm0.2, max100epochs, patience8/min_delta0.001, seed42 |
| Architecture | Mammalian pretrained Enformer trunk,176-track HeadAdapterWrapper, full fine-tuning | Same architecture family/176-head/full fine-tuning, different fitted weights |
| Base revision | `affe5713ae9017460706a44108289b13c5fee16c`; pretrained weight SHA99b09d60… | Identical pinned revision |
| Final Fig2 checkpoint? |**NO** |**YES**, exact bytes |

Source anchors: old `checkpoint_metadata.json`, `training_summary.json`, `training.log`, held_out_test_evaluation/provenance.json; new `seed42.provenance.20260828T082502-0400.txt`, training log, `historical_code/finetune_enformer.py`/training_utils.py; repository `revalidation/full_176_protocol_comparison/canonical_fp16_lr2e-4.json` and README. New training log independently reconstructs last save/minimum epoch66 and early termination74. NLL values cannot be compared as model quality across incompatible target units. Old optimization details beyond directly logged values rely on archived protocol records; this audit did not rerun training.

**Classification:** September4 is a prediction regeneration using a genuinely distinct final model from a **different training run and different target-generation protocol**. The model itself was trainedAug28, notSep4. It is not another epoch from the July run, not same-model resampling, and not an A.lyrata-trained/fine-tuned alternate. No A.lyrata optimizer step is in the final chain.

The new archived trainer constructs `HeadAdapterWrapper(num_tracks=176, post_transformer_embed=False, output_activation=nn.Softplus())`; input196608bp/output896×176. Checkpoint hash equality is stronger than identical architecture or filenames. The audit did not deserialize/re-execute models; prior strict-load records remain historical evidence rather than a newly performed model test.

## 3. Final Fig2 cross-check and manuscript model description

Authoritative frozen figure: `manuscript/figure2_canonical_20261004/`; authority `revalidation/figure2_publication/CANONICAL_NATURE_PLANTS_FIG2.json::full_model`. The Oct4 freeze changed the label Observed→Measured only, preserving August31 final Fig2 numerical data.

The contract names checkpoint52a66… and the exact Aug28 seed42 path above, with RC-TTA evaluation at `test_evaluation_rc_tta.20260828T093011-0400`. Frozen `source_data/fig2a_per_track_metrics.tsv` is byte-identical to that evaluation's per_track_metrics.tsv (176tracks); thus the checkpoint link is not solely a canonical label. Final Fig2 mean/median Pearson are0.7372829225/0.7487221062. August31 Fig3's243084… checkpoint instead underlay an older Fig2 lineage (median0.7245913744), which was superseded.

- August31 Fig3 does not transfer the exact model in final Fig2.
- September4 Fig3 does transfer that exact model.
- No documented reason was found to intentionally keep a different primary model for Fig3 while calling it the final Fig2 A.thaliana-fine-tuned model.

The supplied historical draft is `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer_paper_NP.pdf`, extracted read-only with pdftotext into manuscript_text.txt. It is not synchronized with final Fig2/3: manuscript lines311–314 state median0.69/range0.42–0.79; final Fig2 differs. Methods789–800 state Adam2e-4,5000warmup,max60epochs; actual final model uses2e-4,625warmup,max100epochs and reaches epoch66. The old July model also fails that Methods parameter identity (Adam1e-4, warmup625). Neither lineage exactly matches every literal draft Methods setting. The generic intended model—full A.thaliana176-track adaptation transferred without additional training—matchesSeptember4 and final Fig2, but the training-description numbers require correction. Do not treat stale prose as evidence that another unrecorded60-epoch model is final.

Manuscript figures/results contain additional old values (0.67/0.55 transfer and >160× retrieval) belonging to an even older lineage, not either candidate as a whole. The PDF has duplicate exploratory sections/notes. The user confirmed this PDF is way out of date. Its old numbers and protocol prose are historical provenance only; they do not establish discrepancies in the current work-in-progress manuscript. A newer manuscript was not reviewed. The source recommendation follows model/evaluation evidence independently of this obsolete text.

## 4. Panel3c: exact channels, timing, population and claim

| Channel | Dataset identity and source metadata | Role |
|---|---|---|
|164 / SRR29564189_avg2 | ChIP:H3K4me3, seedling15d,16h/8h,22°C | August31 H3K4me3 retrieval; inherited historical median-representative channel |
|33 / SRR18908798_avg2 | ChIP:H3K27me3, seedling14d,16h/8h,22°C,3d4°C stratification; metadata tokenK27 retained, not interpreted | August31 H3K27me3 retrieval; inherited historical median-representative channel |
|42 / SRR31283454_avg2 | ChIP:H3K4me3, seedling11d,16h/8h,22°C | September4 validation-selected H3K4me3 channel |
|81 / SRR25249657_avg2 | ChIP:H3K27me3, seedling7d,16h/8h,23°C,2d4°C stratification | September4 validation-selected H3K27me3 channel |

All are A.thaliana head channels, not A.lyrata training tracks. Actual A.lyrata observations remain SRR1162929_avg2/H3K4me3 and SRR1162931_avg2/H3K27me3, young leaves, MN47.

**August31 question:** for two fixed representative channels inherited from an earlier global correlation analysis, how much do cumulative top-q predicted and observed128bp signal sets overlap across all shared genome scaffolds? N=1,546,064 bins. It is legitimate descriptive whole-genome signal retrieval/in silico annotation potential, but not an independent held-out test of channel-selection generalization.

Channel selection origin is now recovered: manuscript working note lines1151–1154 explicitly says tracks with overall R closest to the same-mark median. Independently reconstructed historical metrics: H3K4me3 median0.6288892658 is exactly channel164; H3K27me3 median0.5050321250 is exactly channel33. This choice therefore **followed observing global target-species correlations** and preceded the archived retrieval commands; there is no independent selection/evaluation partition. August26/August31 wrappers fix those IDs rather than rerunning median selection. In August31, their r values are0.4614702821/0.3700683183, while actual median channels are144/23 at0.5185897464/0.3450090862. Thus August31 does not strictly implement fresh median-representative channel selection on its own matrix either.

**September4 question:** after choosing the highest-Pearson same-mark A.thaliana output using92 A.lyrata validation windows, how well does that choice retrieve extreme observed signal on95 disjoint test windows? N=85,120128bp bins. Independently reproduced choices:42 among27H3K4me3 candidates (validationr0.6589458454);81 among41H3K27me3 candidates (0.4682550652). `collect.py` implements an independent sort by validationr descending/index ascending; matches frozen selection table exactly. Script sequence is validation evaluation→selector→test retrieval. Partition overlap/readiness was validated in prior canonical preprocessing records; this audit read the BEDs and did not rerun that original leakage audit.

This selects best validation **correlation**, not best enrichment, and changes the optimization objective from median-representative to validation-optimal correlation. Correlation optimization need not maximize extreme-peak retrieval. Test retrieval then measures out-of-selection-region performance of that rule. It is defensible evidence for sequence-based annotation potential on held-out genomic windows. It must not be presented as retrieval scored over the complete genome or as performance of a typical/median output.

Predictions themselves are generated genome-wide in both workflows; evaluated/ranked population differs. Both use cumulative top-q predicted and top-q observed sets with tie-aware cutoffs and analytical random overlap denominator n_pred×n_true/N. No sampled random baseline or disjoint percentile-band statistic. September4 is a zero-shot **model-weight** transfer, but channel selection uses measured A.lyrata validation signal: a claim that absolutely no target-species information was used to select outputs would be false. This is an evaluation/calibration choice, not target-species model training, and must be disclosed.

**Fit to historical PDF (not current manuscript authority):** August31 is closer to the stated genome-wide/median-representative objective, but inherited stale channels and older checkpoint mean it is not a complete faithful implementation for the final reported model. September4 does not match the current median-selection note or unrestricted-population interpretation. Its documented design is a scientifically preferable primary independent retrieval evaluation if the manuscript explicitly adopts that revised question. Both curves support potential signal-region annotation rather than independently proven functional cis-regulatory elements; signal overlap alone does not establish biological activity. No magnitude-based selection is justified.

The intended revised question is documented by theSep4 wrapper/run identity/status. The historical prose instead documents the original question; the audit cannot prove an author approved replacing that objective. Recommendation B makes that scientific change explicit and requires manuscript review, not silent reinterpretation.

## 5. H2A.Z0.31–0.33: exact source found

`/mnt/gs21/scratch/john7932/enformer/alyrata/zero_shot/eval_zero_shot/pairwise_metrics.tsv` records prediction **index139/SRR11680167_avg2**, description H2AZ immunoprecipitation in Col-0 seedlings, against:

- target1/SRR1162929_avg2/H3K4me3: `pearson_raw=0.31209859089541575`;
- target0/SRR1162931_avg2/H3K27me3: `pearson_raw=0.3306716360641097`.

The exact repressive value also occurs at row pred_idx139 in `zero_shot/eval_zero_shot/per_target/idx0__SRR1162931_avg2/rankings.tsv`. These are **individual-track historical evaluation values**, not H2A.Z category median/max and not a new A.lyrata dataset. Observation files there are the earlier raw `preprocess/averaged_bws/*.dedup.bw`; metadata carries mean/scale2/clip32, rather than the later exact pretransformed sum/scale1/softclip192 observed representation. Metadata labels alone do not prove which transforms the original evaluator actually applied.

The external copied `zero_shot/eval_zero_shot/per_target/fig3b_genomic_tracks.R:53` literally supplies `R = 0.31 / 0.33` for that same prediction file. Git history confirms literal text in repository plotting revision `3eda127a44a02c3e427a43e417333c8da73d9ec8` (author2026-06-23T12:13:38+02:00); source later removed it. `PUBLICATION_AUDIT.md:475` already warned these labels lacked metric-scope/source linkage. Manuscript lines395–396 then call0.31/0.33 correlations “at the representative locus.”

The archived evaluation table supplies a clear numerical fingerprint; it does **not** independently establish the locus restriction claimed by the prose. Its values are reported as historical global evaluation results in existing revalidation records. The literal browser label never calculates localr. Treat the manuscript locus description as a scope error/unverified attribution; do not treat historical0.33 as current localr or category behavior. Original historical prediction checkpoint identity/region-list hash for that pre-Aug26 table remains unsealed/not recovered; this audit cannot attribute0.330672 to a specific model file hash. The numerical and textual origin is recovered even though the earliest model lineage is incomplete.

A separate coincidence must be kept distinct: September4 **current** index139 genome-wide H3K27me3r0.31535393899 falls within0.31–0.33, but it is not the source of a label present in June. August31 same individual-track repressiver0.2417790726 differs from its category median0.133946/max0.255955; its localr0.5978559698 differs again. September4 group median0.2455030016/max0.3153539390; local H2A.Z r0.3804906463(active)/0.6375528491(repressive). A manuscript statement must specify which of individual/global/category/local it means.

`h2az_origin.tsv` retains all historical/Aug31/Sep4 individual-track rows and source paths. `historical_median_channel_check.tsv` similarly preserves channel-choice reconstruction. No H2A.Z target was hard-coded into a calculation or result.

## 6. Component decision table

| Component | August31 | September4 | Which should be canonical? | Why |
|---|---|---|---|---|
| Model checkpoint | July27 run243084…, old target semantics, epoch32 | Aug28 run52a66…, validated current targets, epoch66 | **September4's model** | Exact finalFig2 checkpoint; no documented exception for older transfer model |
| Panel3a | Correct intact result for old model/current observations | Same track/observed scope with final model | **September4** | Measures transfer of the model reported in finalFig2, not a predecessor |
| Panel3b | Valid old-model local profiles/correlations | Same locus/observations with final model | **September4** | Consistent model identity; localr must be computed from these profiles |
| Panel3c | Descriptive whole-genome overlap; legacy median-selected channels164/33, no independent selection population | Validation-best channels42/81 followed by test-only retrieval | **September4 as primary held-out evaluation** | Separates channel selection from retrieval scoring and uses final model; must explicitly revise median/genome-wide wording |
| H2A.Z summary | Category/global/local summaries differ;0.33 historical label does not belong to Aug31 category | Final-model category/global/local values recoverable | **September4, with explicit statistic** | Same final model; use group median0.245503/max0.315354 for category, or index139global0.315354/local0.637553 as explicitly named; never mix scopes |

**Chosen recommendation B.** September4 should supply the primary scientific content for all panels, provided the manuscript transparently adopts the documented held-out retrieval design and describes its output-selection supervision. No production action follows automatically from this recommendation. Do not combine August31c with September4a/b merely to retain84×: it would silently mix models and evaluation objectives. A later supplementary descriptive whole-genome median-channel analysis could be meaningful, but it would need final-model predictions and an explicitly fixed selection rule, with a new output root and separate authorization.

## Findings ranked by scientific materiality

1. Model identity: Aug31 is not the finalFig2 model. Primary cross-species claims using it would implicitly describe a different trained model unless identified as a predecessor.
2. Retrieval estimand: original median-representative whole-genome question and Sep4validation-best/test-only question differ; the manuscript must explicitly choose and describe the latter before recommendationB becomes manuscript-ready.
3. H2A.Z scope: historical individual global values migrated into local-locus wording and later category expectations; that supports an erroneous summary attribution, not a numerical defect in recovered matrices.
4. Training Methods: historical5000warmup/60epoch claims describe neither audited run exactly; the current manuscript must be checked against final625/100 and epoch66 when available. Even generic in-domain/test augmentation language is broader than proven cross-species metric settings; do not imply identical evaluation populations.
5. Authority traceability: uncommitted promotion status/untracked executable plus stale August31README complicate provenance. After review, one hash-bound Fig3 authority should replace conflicting directions. This audit does not edit them.

## Commands, results and validation limits

Commands actually executed include required-context reads; rg/rg --files/cat/head/sed/ls; git status/rev-parse/log/show/diff; inline CSV/JSON calculations; and:

```bash
pdftotext -layout /mnt/gs21/scratch/john7932/test_phytoformer/phytoformer_paper_NP.pdf audit/figure3_canonical_choice_20261005/manuscript_text.txt
sha256sum /mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/full_176_subset_protocol_bf16_lr1e-4_20260727/full_176_finetuned.pth /mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100/seed42/model.pth
/mnt/home/john7932/anaconda3/envs/enformer/bin/python -B audit/figure3_canonical_choice_20261005/collect.py
```

PASS: both checkpoint hashes match archived/finalFig2 contract; new log selected66/completed74; independently selected42/81; legacy164/33 exactly equal historical same-mark median tracks; explicit0.312099/0.330672 individual rows found; canonical frozenFig2 metrics match designated evaluation. Final verification command/results are appended below.

One guessed `revalidation/run_full176_canonical.sh` read and a nonexistent figure3_publication/README.md read failed; neither is a source record. Existing manifests/run logs were used instead. No pytest, inference, model construction or rendering test is claimed. Checkpoint hashes verify identity, not learned biological validity. Existing full model/target numerical validation remains previous evidence, not newly rerun validation.

Unresolved: original human approval and complete prose rationale forSep4 promotion; earliest pre-Aug26 checkpoint/region-list identity forH2A.Z historical table; a synchronized manuscript source reflectingfinalFig2/3. None is silently fabricated. Before release, review the updated manuscript for the revised retrieval objective and actual training protocol; no conclusion about its current wording is possible from the obsolete PDF. No HPC computation is required to review this recommendation; optional final-model descriptive whole-genome analysis would be a separate authorized task.

Final verification executed successfully:

```bash
/mnt/home/john7932/anaconda3/envs/enformer/bin/python -B audit/figure3_canonical_choice_20261005/verify.py
```

PASS: both checkpoint hashes, frozen Fig2/evaluation exact176-row equality, epoch66/74, independently selected42/81, historical individual H2A.Z0.31/0.33 values, and184 unchanged source hashes. The manuscript PDF is historical only per the user's clarification; no updated manuscript was reviewed.

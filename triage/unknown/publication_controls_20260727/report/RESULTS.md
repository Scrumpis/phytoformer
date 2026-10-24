# Publication-control results

## Executive summary

The spatial control supports genuine genomic alignment in the persisted
human-to-Arabidopsis best-match signal. Across 176 plant targets, observed
best-match mean Pearson correlation was 0.2141, compared with 0.01185 under
100 within-window circular-shift permutations (95% null interval
0.00831–0.01556; empirical p=0.00990). The observed 90th percentile was
0.3191 versus null 0.08728, and the maximum was 0.4578 versus null 0.2634.

Simple sequence composition explains part, but not all, of this signal.
Cross-fitted removal of GC and ambiguous-base fractions reduced mean
best-match Pearson from 0.2141 to 0.1918. Matched-assay best pairs retained a
higher residualized mean than mismatched pairs (0.2221 versus 0.1425).

One matched mammalian-pretrained versus genuinely random full-model replicate
completed. Pretraining improved mean Pearson by 0.02894, mean Spearman by
0.03831, and test Poisson NLL by 0.08950. The random model required the full
60-epoch budget and selected epoch 56, whereas the pretrained run stopped at
epoch 28. This provides preliminary support under the shared training policy,
but one replicate is insufficient for a definitive claim.

## Existing workflow inspected

The canonical model is the pinned Enformer configuration/revision
`affe5713ae9017460706a44108289b13c5fee16c`, wrapped by
`HeadAdapterWrapper(post_transformer_embed=False, output_activation=Softplus)`.
Training uses one internal Softplus, `PoissonNLLLoss(log_input=False,
full=True, eps=1e-8)`, Adam, BF16 autocast, microbatch 2, accumulation 8,
warmup 625 optimizer steps, validation-based plateau scheduling, and early
stopping. Evaluation uses the corrected no-input-overlap dataset (46 test
examples, 896 bins) and no evaluator-side activation.

The persisted nominal two-track subsets contain four output tracks: two ATAC
and two ChIP descriptions. All three replicate selections, checkpoints,
provenance, metrics, learning logs, Figure 1 all-pairs table, best-match
BigWigs, TAIR10 FASTA/GFF, and TSS-window BED were traced and hashed.

## Experimental design and completion

| Control | Unit | Completion |
|---|---:|---|
| Full-model pretrained versus random | corrected four-track subset, replicate 1 | completed |
| Additional full-model random replicates | corrected four-track subsets, replicates 2–3 | not run |
| Frozen pretrained versus frozen random | same subset/schedule | random initialization contract implemented; not run |
| Spatial null | 176 observed best pairs, 100 permutations | completed |
| Assay-label null | 935,088 all-pairs correlations, 100 permutations | completed |
| Covariate residualization | 176 best pairs, GC/N, window-held-out ridge | completed |

Spatial permutations apply one deterministic 1,024–3,072-bp circular shift
within each 4,096-bp evaluation window, shared across prediction tracks. This
preserves distributions and local autocorrelation but breaks exact alignment.
The label null permutes human assay labels across human tracks while
preserving class counts. Empirical p values use the required plus-one formula.

## Pretrained versus random adaptation

Existing pretrained full-model mean Pearson values were 0.6018, 0.6966, and
0.7893 for replicates 1–3. Frozen-pretrained-trunk probe values were 0.4138,
0.3966, and 0.4409. All tracks had finite Pearson/Spearman values. These arms
used the corrected data and canonical evaluator.

The replicate-1 random arm constructs `Enformer(config)` directly and records
that mammalian weights were not loaded. Its initial trunk SHA-256 was
`9249e6542648101dd5ebc221d39c46c23941ec6617ac47006d5fe5c97d3c9bd9`
over 251,221,292 trunk parameters. The validation-selected epoch-56 checkpoint
SHA-256 was
`74fb05dc66921050f5fe51e3d0b89d90495feb3fb819cf3cb0177b42b5122a37`;
strict loading reported no missing or unexpected keys.

| Metric | Pretrained r1 | Random r1 | Pretrained advantage |
|---|---:|---:|---:|
| Mean Pearson | 0.60181 | 0.57287 | +0.02894 |
| Median Pearson | 0.61991 | 0.57456 | +0.04535 |
| Mean Spearman | 0.67546 | 0.63715 | +0.03831 |
| Median Spearman | 0.67791 | 0.64585 | +0.03206 |
| Test Poisson NLL | 2.46127 | 2.55077 | 0.08950 lower |

Both arms used the same architecture, selected tracks, train/validation/test
examples, loss, activation, optimizer, schedule, batch/accumulation, BF16
mode, maximum 60 epochs, patience 8, and evaluator. The training policy was
matched, but optimizer steps were not equal because validation-based stopping
ended the pretrained arm at epoch 28 while random ran to epoch 60. Thus the
evidence level is **preliminary support under matched training policy**.

## Zero-shot null results

| Statistic | Observed | Null mean | Null 95% interval | Empirical p |
|---|---:|---:|---:|---:|
| Best-match mean | 0.2141 | 0.01185 | 0.00831–0.01556 | 0.00990 |
| Best-match 90th percentile | 0.3191 | 0.08728 | 0.08132–0.09310 | 0.00990 |
| Best-match maximum | 0.4578 | 0.2634 | 0.2558–0.2713 | 0.00990 |

The full-table matched-minus-mismatched assay effect was 0.01018 versus a
label-null mean of 0.00783 (p=0.00990). The effect-size increment is only
0.00235, so this is weak evidence of label structure despite a small
permutation p value; the enormous pair count and repeated track participation
make the aggregate statistic very stable.

## Genomic-covariate control

| Summary | Value |
|---|---:|
| Raw mean best-pair Pearson | 0.2141 |
| Residualized mean | 0.1918 |
| Mean change | -0.02229 |
| Covariate-only target mean Pearson | 0.08440 |
| Residualized matched-assay mean | 0.2221 |
| Residualized mismatched-assay mean | 0.1425 |

Residualization was cross-fitted by evaluation window, so each held-out
window was not used to fit its own nuisance model. Because canonical Figure 1
windows are all TSS-centered, promoter and TSS-proximity covariates are
selected/constant and were not used. Gene-body/density covariates remain
unimplemented. This result shows persistence after limited sequence-
composition adjustment; it does not establish a causal regulatory mechanism.

## Outputs

- Principal tables: `tables/`
- Machine-readable metrics: `results/`
- Diagnostic PNG/PDF plots: `figures/`
- Commands and decisions: `report/COMMANDS.sh`, `report/DECISIONS.md`
- Tests: `logs/pytest.log` (8 passed before and after)
- Runtime log: `logs/run_controls.log`
- Input provenance: `run_manifest.json`, `report/external_files_read.tsv`
- Checksums/integrity: `report/checksums.sha256`, `report/INTEGRITY_CHECK.md`
- Random-run design: `configs/random_vs_pretrained_2track.json`

The successful CPU analysis ran from 21:34:10 to 21:43:29 UTC. Random training
ran from 22:42:49 to 23:43:17 UTC in the requested Singularity image on one
NVIDIA H200, followed by held-out evaluation completed at 23:44 UTC. The
training summary records zero recovered overflows and no non-finite checkpoint
tensors.

## Suitability and caveats

- Spatial null: suitable for supplementary material now; main-manuscript use
  should additionally test chromosome-scale shifts or contiguous regions,
  because the present windows are only eight bins.
- Assay-label null: supplementary/exploratory only; effect size is small and
  pair-level dependence should be handled with track-level resampling.
- Covariate control: preliminary supplementary evidence; confirm with
  chromosome-held-out genome-wide bins and annotation covariates.
- Pretraining advantage: preliminary supplementary evidence only; complete
  random replicates 2–3 and the frozen-random control before manuscript use.

## Recommended next experiment

Run exact four-track random replicates 2–3, then the frozen-random probes, with
the same canonical schedule and held-out evaluator. Do not change the current
pretrained reference arms. Replication is the smallest next step justified by
the modest replicate-1 effect.

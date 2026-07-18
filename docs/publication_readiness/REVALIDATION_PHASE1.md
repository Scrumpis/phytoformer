# Phytoformer publication revalidation: phase 1

Date: 2026-07-17

This phase prepares the minimum corrections needed before expensive publication recomputation. No Slurm job, training run, model evaluation, whole-genome prediction, TFRecord generation, or container build was launched. Archived data, checkpoints, logs, results, and figures were treated as read-only evidence.

## Outcomes

1. The promoted model contract is now explicit: `HeadAdapterWrapper` owns the only `Softplus`; callers consume its nonnegative output directly; `PoissonNLLLoss(log_input=False)` receives that output.
2. Caller-side Softplus was removed from full/subset evaluation, masked evaluation, linear-probe training, and the two promoted TFRecord cross-species evaluators.
3. Future jobs write only beneath `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/single_softplus` unless `REVALIDATION_ROOT` is explicitly overridden.
4. The current manifest has 64 ATAC rows and identifiers but only 61 unique descriptions. Description-level deduplication removes three legitimate, stably identified rows. The archived 128-track subsets therefore cannot be reconstructed under the current description-deduplicating policy, while row-level sampling can select 64 ATAC plus 64 ChIP rows.
5. The archived split contains 18 cross-fold full-input overlaps. Eight of 46 test examples share input context with train.
6. A five-chromosome candidate analysis recommends Chr3 test, Chr5 validation, and Chr1/Chr2/Chr4 train as the most count-balanced orientation under the stated scoring rule. Swapping Chr3 and Chr5 has the same score.

## Activation contract and code changes

The installed publication environment contains `enformer-pytorch==0.8.10`. Its `HeadAdapterWrapper` default is `output_activation=nn.Softplus()`, placed in `self.to_tracks`; `forward()` returns those activated predictions. The existing promoted trainer already passed wrapper output directly to Poisson loss, proving that the requested contract is appropriate.

The following promoted files now construct every wrapper with explicit `output_activation=nn.Softplus()` (or `torch.nn.Softplus()`) and do not apply a functional Softplus afterward:

- `finetune/scripts/finetune_enformer_v25.py`
- `finetune/scripts/eval_enformer_v6.py`
- `finetune/scripts/eval_enformer_v6_masked.py`
- `zero_shot/run_zero_shot.py`
- `zero_shot/eval_zero_shot_tfr.py`
- `zero_shot/eval_zero_shot_tfr_v2.py`

Specific corrections:

- Fine-tuned evaluation and Spearman passes now use `pred.float()` rather than `F.softplus(pred)`.
- Linear-probe training now assigns `rate = model(seq)` directly.
- Masked evaluation makes the same changes while preserving its finite-target mask.
- TFRecord cross-species evaluation selects the already activated channel directly.
- Genome prediction already used wrapper output without a second activation; its wrapper construction is now explicit to prevent dependency-default drift.

`finetune/scripts/dev/` contains historical and explicitly untested alternatives with caller-side Softplus. They were inspected but not modified because they are not promoted publication paths and deleting or silently modernizing legacy evidence is outside this phase. They must not be used for corrected jobs. Notable examples are `eval_enformer_v5.py`, `eval_enformer_cross_tracks.py`, `finetune_enformer_v28*.py`, `finetune_small.py`, and `finetune_new_species_single_track.py`.

## Automated contract tests

Test file: `tests/publication_readiness/test_activation_contract.py`.

It verifies that:

- every promoted script parses;
- every promoted `HeadAdapterWrapper` construction explicitly supplies `Softplus`;
- no promoted caller invokes lowercase functional `.softplus(...)`;
- the production trainer passes wrapper predictions directly to Poisson loss;
- when `enformer_pytorch` is installed, the dependency's wrapper default is still `Softplus` and the wrapper source still routes `output_activation` through `to_tracks`.

Commands and results:

```bash
python3 -B -m unittest discover -s tests/publication_readiness -v
```

Result: 5 tests passed except the dependency-runtime check was skipped because the default audit Python lacks `enformer_pytorch`.

```bash
/mnt/home/john7932/anaconda3/envs/enformer/bin/python -B -m unittest discover -s tests/publication_readiness -v
```

Result: exit status 0 in the publication Conda environment; the installed-wrapper contract check ran successfully. TensorFlow printed CPU feature and deprecation notices but no test failure.

```bash
bash -n revalidation/record_provenance.sh \
  revalidation/slurm/eval_full_176_corrected.sb \
  revalidation/slurm/eval_subsets_corrected_array.sb
```

Result: success.

```bash
python3 -B -c 'import ast,pathlib; ...'
```

Result: all seven changed production/audit Python files parsed successfully without importing model dependencies.

## Corrected evaluation jobs

### Provenance contract

`revalidation/record_provenance.sh` records before execution:

- timestamp;
- Git commit and dirty status;
- activation-contract text;
- exact expanded command line;
- evaluator script SHA-256;
- checkpoint SHA-256, when applicable;
- target table, `statistics.json`, and `sequences.bed` SHA-256;
- Python version and complete `pip freeze`.

After successful completion it hashes every new file in the run directory into `output_hashes.sha256` and records `completed_at.txt`. The checkpoint hash is intentionally calculated during the later job even though it is large because checkpoint identity is required provenance. No archived output is changed.

### Full 176-track checkpoint

Prepared wrapper: `revalidation/slurm/eval_full_176_corrected.sb`.

Later submission command, not executed in this phase:

```bash
cd /mnt/gs21/scratch/john7932/test_phytoformer/phytoformer
mkdir -p revalidation/logs
sbatch revalidation/slurm/eval_full_176_corrected.sb
```

The job evaluates the archived checkpoint on the archived test TFRecord and writes to:

```text
/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/single_softplus/full_176_finetuned
```

Resource class: GPU (one H200 requested); provenance and output hashing are CPU/I/O work within the same job.

### Fine-tuned subset checkpoints

Prepared wrapper: `revalidation/slurm/eval_subsets_corrected_array.sb`.

Array indices 0–20 cover seven sizes by three subset draws. Later submission command:

```bash
cd /mnt/gs21/scratch/john7932/test_phytoformer/phytoformer
mkdir -p revalidation/logs
sbatch --array=0-20 revalidation/slurm/eval_subsets_corrected_array.sb
```

Resource class: GPU. Each task loads the existing fine-tuned subset checkpoint and writes a new per-track table, summary, diagnostics, log and provenance bundle under `.../revalidation/single_softplus/subsets/<subset>/finetuned`.

### Corrected linear probes

Array indices 21–41 train a new frozen-trunk probe and evaluate it on the archived test split. Later submission command:

```bash
cd /mnt/gs21/scratch/john7932/test_phytoformer/phytoformer
mkdir -p revalidation/logs
sbatch --array=21-41 revalidation/slurm/eval_subsets_corrected_array.sb
```

Resource class: GPU. New probe checkpoints and results go under `.../<subset>/linear_probe`; archived probe checkpoints and result directories are not reused or overwritten.

The jobs are separated into two array submissions so corrected fine-tuned evaluation can finish and be reviewed independently of probe retraining.

## Target-manifest audit

Machine-readable table: `athaliana_target_manifest_audit.tsv`.

Generator:

```bash
python3 -B revalidation/audit_inputs.py \
  --targets preprocess/athaliana_tair10_targets.txt \
  --sequences /mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets/sequences.bed \
  --outdir docs/publication_readiness
```

Every one of the 176 rows records target index, identifier, assay class, full description, SRR accession, inferred genotype/treatment, four flags, exact matching text for each flag, and a rule-based review class.

Summary:

| Category | Count | Interpretation |
|---|---:|---|
| ChIP | 109 | Manifest assay prefix |
| ATAC | 64 | Manifest assay prefix |
| CAGE | 3 | Manifest assay prefix |
| Likely non-reference | 6 | Four mutant-keyword rows and two transgenic-keyword rows; requires human confirmation |
| Perturbed or ambiguous | 24 | Infection, pathogen, ABA, cold or related treatment text; a treatment is not automatically a protocol violation |
| No keyword evidence | 146 | No configured violation/treatment trigger; not proof of reference genotype |
| Control keyword only | 0 | The curated descriptions did not trigger the configured control patterns |

The likely non-reference set includes explicit `H1866K_mutant`, `ddm1`, `hta6712`, and transgene-tag wording such as `EYFP`. Exact strings and rows are in the TSV. Terms are deliberately not auto-excluded. Control terms, if present in future manifests, are classified as `control_keyword_not_a_violation`, preventing a control keyword from being treated as a genuine violation.

This is a text audit, not an independent verification of GEO/SRA biology. Human review must decide whether each likely or ambiguous row violates the intended manuscript population.

## Why current selection gives 125 but archived subsets contain 128

Machine-readable removed-row table: `subset_description_deduplication.tsv`.

| Quantity | Value |
|---|---:|
| Total ATAC rows | 64 |
| Unique ATAC identifiers | 64 |
| Unique ATAC descriptions | 61 |
| Rows removed by description deduplication | 3 |
| ChIP rows available | 109 |
| Maximum under description-deduplicated ATAC sampling | 61 ATAC + 64 ChIP = 125 |
| Maximum under stable-identifier row sampling | 64 ATAC + 64 ChIP = 128 |

The three description collisions are:

| Kept | Removed | Shared description |
|---|---|---|
| index 29 `SRR28124855_avg4` | index 101 `SRR22306262_avg2` | `ATAC:seedling (12d) 16_8h 22C` |
| index 39 `SRR32962267_avg2` | index 40 `SRR32962274_avg2` | `ATAC:flower (28-35d) 16_8h 23C 2d_strat_4C` |
| index 128 `SRR13344685_avg4` | index 129 `SRR13344631_avg4` | `ATAC:leaf 22C` |

These are distinct identifiers, so row-level sampling can recover all 64 ATAC tracks. The archived `64_rep1`, `64_rep2`, and `64_rep3` tables each contain 128 rows, but the archived selector copy is byte-identical to the current description-deduplicating selector. Consequently the historical 128-table generation state remains partly unresolved: it used a different input description state, a different unarchived policy, or post-selection replacement.

No sampling policy was changed in phase 1. Human review must choose between biological-condition deduplication and track/identifier-level sampling before retraining.

## Expanded split-overlap analysis

Machine-readable table: `cross_fold_input_overlaps.tsv`.

It contains all 18 cross-fold overlaps and records chromosome, zero-based sequence IDs (line numbers in `sequences.bed`), split assignments, central target intervals, expanded 196,608-bp input intervals, overlap base pairs and the affected fraction of both inputs.

| Pair type | Overlapping pairs |
|---|---:|
| Train–validation | 9 |
| Train–test | 8 |
| Validation–test | 1 |
| Total | 18 |

Maximum input overlap is 76,032 bp, or 38.671875% of each 196,608-bp input.

| Split | Total sequences | Sequences in any cross-fold overlap | Percentage |
|---|---:|---:|---:|
| Train | 492 | 17 | 3.46% |
| Validation | 47 | 10 | 21.28% |
| Test | 46 | 9 | 19.57% |

Eight test examples overlap train context: 17.39% of the test set. The ninth involved test example overlaps validation rather than train.

The existing evaluator accepts split-level TFRecord globs and streams every example; TFRecords have no supplied per-example index and the CLI has no sequence-ID exclusion option. Removing contaminated examples is therefore **not supported by the current evaluator**. A sensitivity analysis requires either a narrowly reviewed skip-list feature whose stream order is bound to `sequences.bed`, or new filtered/indexed evaluation inputs. The former is smaller but must first verify that TFRecord record order exactly matches BED line order.

## Candidate chromosome-held-out splits

Machine-readable table: `chromosome_holdout_candidates.tsv`. It enumerates all 20 ordered choices of one test and one validation chromosome, with the remaining three chromosomes assigned to train.

Existing central-window counts and target coverage:

| Chromosome | Sequences | Central target bp |
|---|---:|---:|
| Chr1 | 146 | 16,744,448 |
| Chr2 | 96 | 11,010,048 |
| Chr3 | 118 | 13,533,184 |
| Chr4 | 90 | 10,321,920 |
| Chr5 | 135 | 15,482,880 |

Recommended count-balanced candidate:

| Split | Chromosomes | Sequences | Central target bp | Percentage of 585 sequences |
|---|---|---:|---:|---:|
| Train | Chr1, Chr2, Chr4 | 332 | 38,076,416 | 56.75% |
| Validation | Chr5 | 135 | 15,482,880 | 23.08% |
| Test | Chr3 | 118 | 13,533,184 | 20.17% |

The balance score minimizes the sum of absolute deviations of validation and test sequence fractions from 20%. The swapped orientation—Chr5 test and Chr3 validation—has the identical score. The recommendation prefers the smaller Chr3 as test only as a deterministic tie break, not for a biological reason. Chromosome-specific assay coverage, gene content, repeat content, and homology were not part of this score and remain appropriate human-review considerations.

No BED, TFRecord, checkpoint or split artifact was generated from these proposals.

## CPU versus GPU work

| Work | Resource |
|---|---|
| Static activation tests | CPU |
| Installed-wrapper contract test | CPU; imports the publication environment |
| Target audit and overlap/candidate tables | CPU |
| Provenance hashing | CPU/I/O |
| Full corrected checkpoint evaluation | GPU |
| Corrected subset checkpoint evaluation | GPU |
| Linear-probe retraining and evaluation | GPU |
| New chromosome-held-out preprocessing/training, if approved later | CPU preprocessing plus GPU training; not prepared or launched here |

## Scientific decisions requiring human review

1. Whether the intended 64:64 sampling unit is a unique biological description or a unique stable track identifier.
2. Whether the six likely non-reference tracks and 24 treatment/perturbation tracks belong in the stated training population.
3. Whether corrected activation-only results may be reported as a re-evaluation of existing checkpoints despite split-context overlap.
4. Whether Chr3 or Chr5 should be the chromosome-held-out test chromosome after considering biological composition rather than counts alone.
5. Whether a small evaluator skip-list sensitivity analysis is worth implementing before a full chromosome-held-out retraining.
6. Whether non-promoted development and A. lyrata-informed paths should later be brought under the same activation contract; they were preserved unchanged as legacy evidence in this phase.

## Explicit execution statement

No expensive job was launched. In particular, this phase did not invoke `sbatch`, `srun`, `salloc`, training, fine-tuning, linear-probe fitting, TFRecord generation, model inference, whole-genome prediction, plotting, or container execution.

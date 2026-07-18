# Phytoformer publication revalidation: Phase 2A

Date: 2026-07-17

Phase 2A provides human-decision support, coordinate-derived leakage sensitivity preparation, frozen chromosome split definitions, and pilot-job validation. Archived artifacts and legacy/A. lyrata-informed development paths were not modified.

## Execution boundary

No Slurm job was submitted. No `sbatch`, `srun`, or `salloc` command was invoked. No model fitting, linear-probe fitting, checkpoint evaluation, TFRecord generation, whole-genome inference, plotting, or container build/run occurred. Pilot definitions were checked only with shell parsing, file-existence checks, list consistency checks, AST parsing, and unit tests.

## Target-review decision packet

Files:

- `TARGET_REVIEW_DECISIONS.tsv`: 30 review rows with blank `human_decision` and `human_notes` fields.
- `TARGET_REVIEW_SUMMARY.md`: concise counts and interpretation.

The decision table includes target index, stable identifier, assay, full curated description, inferred genotype/ecotype and treatment, triggered flags, exact triggering strings, confidence, and a preliminary classification. It is advisory and performs no exclusion.

| Triggered evidence | Count |
|---|---:|
| Mutant | 4 |
| Transgenic | 2 |
| Treatment/perturbation | 24 |
| Input/control | 0 |
| Explicit additional non-reference ecotype | 0 detected |

| Preliminary classification | Count |
|---|---:|
| `likely_non_reference_genotype` | 6 |
| `deliberate_experimental_perturbation` | 23 |
| `ambiguous_environmental_condition` | 1 |

The deliberate group contains explicit infection/pathogen, ABA, and `coldtreatment` text. The one ambiguous row contains `cold_white_light`, which may describe illumination/growth conditions rather than a deliberate perturbation. Normal tissue, developmental stage, age, photoperiod, ordinary temperature, and stratification text were not treated as perturbations without a deliberate trigger. Keyword absence is not independent proof of reference genotype.

## Description collisions and future sampling design

The current manifest contains 64 ATAC rows and 64 unique ATAC identifiers but 61 unique descriptions. The exact collisions are:

| Kept by current description deduplication | Removed | Identical description |
|---|---|---|
| index 29, `SRR28124855_avg4` | index 101, `SRR22306262_avg2` | `ATAC:seedling (12d) 16_8h 22C` |
| index 39, `SRR32962267_avg2` | index 40, `SRR32962274_avg2` | `ATAC:flower (28-35d) 16_8h 23C 2d_strat_4C` |
| index 128, `SRR13344685_avg4` | index 129, `SRR13344631_avg4` | `ATAC:leaf 22C` |

The archived selector and archived subset tables remain unchanged. A separate future-revalidation selector was added at `revalidation/subset_targets_by_identifier.py` with these contracts:

- selection unit is the stable target identifier, not description;
- identifiers must be globally unique;
- sampling is without replacement;
- seeds are deterministic (`seed + replicate - 1`);
- one shuffled ATAC order and one ChIP order are frozen per replicate;
- every smaller size is a prefix of the larger size, guaranteeing nested ladders;
- ATAC and ChIP counts are exactly balanced at each size;
- insufficient pools, duplicate identifiers, duplicate selected identifiers, non-nesting, or requested/produced count mismatches terminate with an error;
- outputs are newly renumbered, while the manifest records the parent target-table absolute path and SHA-256, seed, policy, requested/produced counts, and every selected identifier.

No future subset was generated in Phase 2A. Use of identifier-level sampling remains a human scientific decision rather than an implicit replacement of the historical policy.

## Coordinate-derived leakage sensitivity

Machine-readable files:

| File | Rows | Meaning |
|---|---:|---|
| `test_overlapping_train.tsv` | 8 | Original test examples whose full input overlaps train context |
| `test_not_overlapping_train.tsv` | 38 | Original test examples without train-context overlap |
| `validation_overlapping_train.tsv` | 9 | Validation examples whose full input overlaps train context |
| `all_cross_fold_overlap_pairs.tsv` | 18 | Complete Phase 1 pair table |

IDs are zero-based physical line identifiers from the archived global `sequences.bed`. Each list also records chromosome, central interval, and original split. Selection is coordinate-derived only; no model output or performance value contributes.

### Promoted evaluator support

`finetune/scripts/eval_enformer_v6_masked.py` now accepts:

```text
--sequences-bed PATH
--include-sequence-ids PATH
--exclude-sequence-ids PATH
```

Include and exclude are mutually exclusive. Without either option, dataset iteration and metric behavior remain unfiltered. With a list:

1. the global BED is parsed and IDs are restricted to `--eval-split`;
2. unknown or duplicate IDs fail;
3. global BED IDs are translated to split-local TFRecord stream order;
4. TFRecord record count must equal the number of BED rows for that split, or evaluation fails;
5. only coordinate-selected examples enter predictions and metrics;
6. summary JSON reports total, included, and excluded counts;
7. `sequence_selection.json` records the BED, list path/hash, split, counts, and exact included/excluded IDs.

The archived writer reads its split BED sequentially and writes TFRecord examples sequentially. The added end-of-stream count assertion protects against count drift; the lists must still be used only with the archived dataset whose hashes are recorded by the pilot.

Prepared full-checkpoint modes:

| Mode | Included | Excluded | Pilot task |
|---|---:|---:|---:|
| Original test | 46 | 0 | 0 |
| Clean-only | 38 | 8 | 7 |
| Contaminated-only | 8 | 38 | 8 |

## Frozen chromosome-held-out definitions

Explicit sequence assignment files:

- `chromosome_split_primary.tsv`
- `chromosome_split_sensitivity.tsv`
- `chromosome_split_summary.tsv`

### Primary

| Split | Chromosomes | Examples | Central target coverage | Chromosome lengths |
|---|---|---:|---:|---|
| Train | Chr1, Chr2, Chr4 | 332 | 38,076,416 bp | 30,427,671; 19,698,289; 18,585,056 bp |
| Validation | Chr5 | 135 | 15,482,880 bp | 26,975,502 bp |
| Test | Chr3 | 118 | 13,533,184 bp | 23,459,830 bp |

### Sensitivity

| Split | Chromosomes | Examples | Central target coverage | Chromosome lengths |
|---|---|---:|---:|---|
| Train | Chr1, Chr2, Chr4 | 332 | 38,076,416 bp | 30,427,671; 19,698,289; 18,585,056 bp |
| Validation | Chr3 | 118 | 13,533,184 bp | 23,459,830 bp |
| Test | Chr5 | 135 | 15,482,880 bp | 26,975,502 bp |

Target composition is constant for every central example: 176 channels comprising 109 ChIP, 64 ATAC, and 3 CAGE. It does not vary by chromosome in the current multi-target TFRecords.

The existing preprocessing had already excluded gap-overlapping or otherwise ineligible central windows. The configured gap BED contributes:

- primary/sensitivity train chromosomes: 10 gap intervals, 168,040 bp;
- Chr3: 3 intervals, 2,997 bp;
- Chr5: 3 intervals, 7,316 bp.

These counts describe the input gap manifest; they do not claim every gap base would otherwise have produced a window. Because each split owns whole, disjoint nuclear chromosomes, extending every central interval by 40,960 bp per side cannot cross a split boundary. Input padding at chromosome ends, if any, remains within the same split identity. Neither candidate was chosen using model performance.

## Phase 1 activation-change review

Review result: no discrepancy requiring rollback was found.

| Contract | Verification |
|---|---|
| Sole activation | Every promoted `HeadAdapterWrapper` is explicitly constructed with `nn.Softplus()` or `torch.nn.Softplus()`; installed `enformer-pytorch==0.8.10` routes this through `to_tracks`. |
| No caller reactivation | AST tests find no lowercase functional `.softplus(...)` in promoted files. Legacy `dev/` paths remain unchanged and are excluded from pilots. |
| Poisson convention | Promoted training, probe fitting, and evaluation use `PoissonNLLLoss(log_input=False)` on wrapper-returned nonnegative predictions. Training retains `clamp_min(1e-8)` only for numerical safety; it is not another activation. |
| Prediction/evaluation compatibility | Both construct the same wrapper geometry with `post_transformer_embed=False` and explicit Softplus. |
| Existing checkpoint compatibility | Softplus has no parameters and was already present in the historical wrapper, so explicit construction does not alter state-dict keys. Existing compatibility remapping/loading remains in place. |
| Corrected probes | Pilot tasks 4–6 use `--baseline linear_probe`, fit a new head, and save new checkpoints under `pilot_single_softplus`; they do not merely reevaluate archived probes. |

The promoted standard and masked evaluators now agree on the activation contract. The masked evaluator is used for every Phase 2A pilot because it also retains explicit finite/nonnegative target masking.

## Pilot matrix

Prepared definition: `revalidation/slurm/pilot_single_softplus_array.sb`.

All outputs are new and fail if their run directory already exists:

```text
/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/pilot_single_softplus/<pilot-label>
```

| Array task | Pilot | Model action | Sequence selection | Later resource |
|---:|---|---|---|---|
| 0 | Full 176-track corrected evaluation | Existing full checkpoint | All 46 test examples | GPU |
| 1 | Total 2 tracks, replicate 1 | Existing fine-tuned subset checkpoint | All test examples | GPU |
| 2 | Total 16 tracks, replicate 1 | Existing fine-tuned subset checkpoint | All test examples | GPU |
| 3 | Total 128 tracks, replicate 1 | Existing fine-tuned subset checkpoint | All test examples | GPU |
| 4 | Total 2 tracks, replicate 1 | Fit and evaluate new linear probe | All test examples | GPU |
| 5 | Total 16 tracks, replicate 1 | Fit and evaluate new linear probe | All test examples | GPU |
| 6 | Total 128 tracks, replicate 1 | Fit and evaluate new linear probe | All test examples | GPU |
| 7 | Full 176-track clean-only | Existing full checkpoint | Explicit 38-ID inclusion list | GPU |
| 8 | Full 176-track contaminated-only | Existing full checkpoint | Explicit 8-ID inclusion list | GPU |

Task 0 is both the requested full corrected pilot and the “all original test examples” member of the three-way sensitivity comparison; duplicating it would provide no additional evidence.

Each task records:

- Git commit and short dirty-worktree status;
- hashes of evaluator, sequence-filter module, provenance helper, and pilot wrapper;
- checkpoint hash when loading an existing checkpoint;
- target-table, `sequences.bed`, and `statistics.json` hashes;
- Python version and full package freeze;
- activation contract;
- selection-list hash, or an explicit all-examples marker;
- complete expanded command;
- Slurm job/array/name/node metadata;
- completion timestamp and hashes of every new output.

For linear probes, the input checkpoint field is empty because a new probe is fitted; its newly saved checkpoint is included in post-run output hashes.

### Safe dry-run validation

`revalidation/validate_pilots.sh` performs no model import and no scheduler call. It checks shell syntax, required archived inputs/checkpoints, the three subset definitions, list counts, list disjointness, and the 38+8=46 partition.

Result:

```text
pilot dry-run OK: 9 tasks; clean=38 contaminated=8; no command executed
```

## Tests and checks

Final standard-library test command:

```bash
python3 -B -m unittest discover -s tests/publication_readiness -v
```

Result: 12 tests run, 11 passed, one skipped because default Python lacks `enformer_pytorch`. Covered contracts include:

- promoted activation syntax and dependency drift;
- duplicate descriptions with distinct identifiers;
- exact 64+64 recovery;
- seeded determinism and ladder nesting;
- insufficient-pool failure;
- synthetic BED IDs and synthetic prediction filtering;
- default unfiltered behavior;
- unknown/conflicting list failure.

The first development run exposed and then corrected a one-column TSV-header newline bug in the new list reader. The final run passed.

The same suite was also run with the archived workflow environment:

```bash
/mnt/home/john7932/anaconda3/envs/enformer/bin/python -B \
  -m unittest discover -s tests/publication_readiness -v
```

Result: all 12 tests passed, including direct verification that the installed wrapper defaults to `Softplus`. Pilot tasks 0–8 require a GPU when later authorized; the unit tests, report generators, shell parsing, and pilot dry-run validation are CPU-only.

Additional successful checks:

```bash
bash revalidation/validate_pilots.sh
bash -n revalidation/slurm/pilot_single_softplus_array.sb \
  revalidation/record_provenance.sh revalidation/validate_pilots.sh
python3 -B -c 'import ast,pathlib; ...'
git diff --check
```

## Exact pilot submission commands — not executed

The following commands are documentation for a later authorized phase. **None was executed in Phase 2A.**

```bash
cd /mnt/gs21/scratch/john7932/test_phytoformer/phytoformer
mkdir -p revalidation/logs

# Full corrected/all-test evaluation
sbatch --array=0 revalidation/slurm/pilot_single_softplus_array.sb

# Fine-tuned subset checkpoints: total tracks 2, 16, 128; replicate 1
sbatch --array=1-3 revalidation/slurm/pilot_single_softplus_array.sb

# Newly fit corrected linear probes: total tracks 2, 16, 128; replicate 1
sbatch --array=4-6 revalidation/slurm/pilot_single_softplus_array.sb

# Full checkpoint clean-only and contaminated-only sensitivity evaluations
sbatch --array=7-8 revalidation/slurm/pilot_single_softplus_array.sb
```

Equivalent single-array submission, also not executed:

```bash
sbatch --array=0-8 revalidation/slurm/pilot_single_softplus_array.sb
```

## Remaining human decisions

1. Fill `human_decision`/`human_notes` for the 30 flagged targets; decide whether the manuscript population permits the six likely non-reference and 23 deliberate-perturbation tracks.
2. Decide whether future subset ladders sample stable tracks or unique biological descriptions. The new selector implements only the stable-identifier alternative and does not change the archived policy.
3. Decide whether the `cold_white_light` row is an experimental perturbation or a normal growth/illumination condition.
4. Decide whether corrected activation-only metrics on the original split can support any claim before chromosome-held-out retraining.
5. Choose primary versus sensitivity chromosome orientation based on biological coverage and prespecified study goals, not model performance.
6. Authorize pilot submission separately if and when GPU execution is desired.

# Phytoformer scientific software instructions

## Mission

Treat this repository as scientific software whose outputs may support published biological conclusions.

Correctness, traceability, and reproducibility take priority over speed, elegance, code compactness, or architectural improvement. A script is not validated merely because it runs, produces plausible output, or reproduces its own previous results.

The purpose of agent-assisted work in this repository is to identify and prevent errors that could materially alter scientific conclusions.

## Scope of these instructions

These instructions apply to the entire Phytoformer repository.

Use task-specific prompts to determine which script, workflow, or scientific question is currently under review. Do not place instructions for individual scripts in this file unless they are genuinely applicable across the repository.

Follow existing repository conventions unless they conflict with scientific correctness or an explicit user instruction.

## General working rules

1. Inspect and understand the relevant code paths before proposing changes.
2. Distinguish clearly between:

   * behavior verified directly from code or tests;
   * behavior inferred from surrounding context;
   * behavior that remains unverified;
   * behavior that requires real data, model weights, containers, GPUs, or the HPC environment to test.
3. Do not claim that anything was tested unless the corresponding command was actually run successfully.
4. Do not interpret plausible numerical results or plots as proof of correctness.
5. Do not silently change scientific behavior, data selection, coordinate conventions, model interpretation, statistical calculations, or output formats.
6. Do not refactor unrelated code while investigating a scientific correctness issue.
7. Preserve existing command-line interfaces and output schemas unless a change is explicitly approved.
8. Do not commit, push, open a pull request, modify remote resources, or submit cluster jobs unless explicitly requested.
9. Do not install packages globally or modify shared HPC environments.
10. Never fabricate files, test results, provenance information, checkpoints, datasets, or validation outcomes.

## Publication-readiness workflow

Before modifying code that generates, transforms, evaluates, summarizes, or plots scientific results:

1. Identify the scientific conclusion, result, table, or figure supported by the code.
2. Trace the complete path from original inputs to final outputs.
3. Identify:

   * input datasets and metadata;
   * genome assembly and chromosome naming;
   * train, validation, and test partitions;
   * preprocessing operations;
   * sequence and target geometry;
   * model architecture and output head;
   * checkpoint identity;
   * track identities and ordering;
   * statistical calculations;
   * aggregation procedures;
   * generated intermediate files;
   * final reported values and figures.
4. State the expected scientific behavior independently of the implementation.
5. Identify realistic silent-error scenarios that could produce plausible but incorrect results.
6. Rank findings according to whether they could:

   * materially reverse or weaken a scientific conclusion;
   * change reported quantitative results;
   * affect only reproducibility or provenance;
   * affect only maintainability or presentation.
7. Propose the smallest meaningful validation capable of detecting each important failure mode.
8. Do not modify production behavior until the user has reviewed the audit or explicitly requested implementation.

## High-priority scientific risks

Pay particular attention to the following whenever they are relevant:

### Dataset separation and leakage

* Train, validation, and test regions must remain separate as intended.
* Homologous, overlapping, duplicated, or derived observations must not accidentally cross evaluation boundaries.
* Model selection and hyperparameter decisions must not use test-set performance.
* Replicates, averaged tracks, and subset experiments must be assigned consistently.

### Sequence and target alignment

* Genomic sequence, target signal, predictions, and reported coordinates must refer to the same assembly and interval.
* Cropping, padding, window length, stride, bin width, target length, and coordinate offsets must be explicit and consistent.
* Off-by-one errors and differences between zero-based half-open and one-based closed coordinates must be tested.
* Reverse-complement augmentation or prediction must preserve the correct track and genomic-bin orientation.
* Chromosome and scaffold names must remain valid through preprocessing and BigWig export.

### Model and checkpoint identity

* The code must load the intended architecture, species head, output dimensions, and checkpoint.
* Partial, permissive, or non-strict checkpoint loading must not silently leave unintended parameters uninitialized.
* Zero-shot, linear-probe, and fine-tuned models must not be confused.
* Checkpoint filenames alone are not sufficient provenance; relevant configuration and model identity must be recorded.
* Evaluation must use the intended frozen or trainable components.

### Track identity and ordering

* Model output channels must remain aligned with target metadata.
* Filtering, sorting, concatenating, or subsetting tracks must not change their interpretation silently.
* Track labels, assay types, species, replicate groups, and reported statistics must map to the correct output indices.
* Predictions and observed targets must use the same channel order.

### Metrics and aggregation

* Metrics must be calculated over the intended samples, bins, tracks, and evaluation split.
* Constant tracks, missing values, NaN values, infinite values, clipping, and zero-variance cases must be handled explicitly.
* Pearson correlation and other statistics must not be unintentionally pooled across incompatible dimensions.
* Means, medians, quantiles, standard errors, replicate summaries, and confidence intervals must use the intended unit of replication.
* Failed or incomplete runs must not disappear from aggregate summaries without being reported.

### Minimal-track experiments

* Each subset must contain the intended number and type of tracks.
* Replicate subsets and random seeds must be recoverable.
* Comparisons must use consistent data partitions, training budgets, evaluation procedures, and checkpoint-selection rules.
* Results must not be biased by selecting successful runs while excluding failed runs.
* Labels such as number of tracks, number per assay, and number of replicates must be unambiguous.

### Cross-species evaluation

* The correct genome assembly, chromosome names, model, and species-specific targets must be used.
* Evaluation regions must satisfy the required sequence geometry.
* Orthology or homology assumptions must not be introduced implicitly.
* Zero-shot evaluation must not accidentally use target-species training information.
* Differences in assay processing or signal scaling must be documented when they affect interpretation.

### Figure and result provenance

* Every reported panel, value, and summary should be traceable to:

  * the generating script;
  * input files;
  * configuration and command;
  * model checkpoint;
  * software environment;
  * intermediate result table;
  * final output file.
* Plotting scripts must not silently filter, reorder, relabel, or recalculate observations in a way that changes interpretation.
* Manually entered figure values should be identified and replaced with programmatic inputs when practical.
* Existing result files must not be overwritten during an audit.

## Testing principles

Use a combination of the following where appropriate:

### Unit tests

Test isolated logic using small deterministic inputs. Examples include coordinate transformations, sequence encoding, track-index mapping, metric calculation, subset selection, and aggregation.

### Integration tests

Test that multiple components exchange data correctly. Use tiny synthetic or reduced fixtures whenever possible rather than full datasets.

### Scientific validation tests

Test whether the implementation satisfies an independently stated scientific expectation. Suitable approaches include:

* analytically predictable synthetic examples;
* deliberately shifted sequences or targets;
* deliberately permuted track metadata;
* known negative controls;
* comparison with an independent implementation;
* invariance and equivariance tests;
* controlled data-leakage tests;
* small real-data examples with manually verified coordinates.

A test is most valuable when it would fail under a realistic implementation error while passing under the intended scientific behavior.

Do not create a reference result using the same unverified implementation and then treat agreement with that result as independent validation.

## Test implementation requirements

When tests are requested:

1. Add focused tests before changing production behavior whenever practical.
2. Make each test state the failure mode it protects against.
3. Prefer deterministic fixtures and fixed random seeds.
4. Keep CPU-only tests separate from tests requiring model weights, containers, GPUs, internet access, or the HPC.
5. Mark expensive tests clearly rather than allowing them to run accidentally.
6. Confirm that a new test fails for the intended defect when feasible.
7. Run the narrowest relevant test first, followed by broader available validation.
8. Report the exact commands run and their outcomes.
9. Report skipped or unavailable validation explicitly.

## Environment and execution

Phytoformer may be used through local development, containers, and an HPC environment.

Before running commands:

1. Inspect the repository documentation and existing environment files.
2. Use the repository's existing environment or container rather than inventing a new one.
3. Do not assume the local machine has the same dependencies, model weights, data, filesystem paths, CPU architecture, or GPU capabilities as the HPC.
4. Do not download large datasets or checkpoints unless explicitly requested.
5. Do not launch Slurm jobs or other expensive computations unless explicitly requested.
6. Do not modify shared files, published results, checkpoints, or source datasets.
7. If a command cannot be run in the current environment, provide the exact command that should be run in the appropriate environment and explain what it validates.

## Code changes

When production changes are explicitly requested:

* Make the smallest change that fixes the verified problem.
* Preserve unrelated behavior.
* Add or improve tests for the affected behavior.
* Explain any change to scientific interpretation.
* Avoid broad refactoring during correctness work.
* Do not hide uncertainty behind defensive code or silent fallback behavior.
* Prefer explicit errors over silently producing scientifically ambiguous output.
* Preserve backward compatibility where doing so does not preserve an error.
* Update relevant documentation when inputs, outputs, assumptions, or behavior change.

## Required project context

At the beginning of every task, inspect the following files when present:

1. `PUBLICATION_STATUS.md`
2. `PUBLICATION_AUDIT.md`
3. `PUBLICATION_PATHS.local.yaml`
4. Any task-specific Markdown file explicitly referenced by the user

Use `PUBLICATION_STATUS.md` to determine the current state, completed work,
open blockers, and next expected action. Do not repeat completed investigations
unless the repository state or evidence has materially changed.

Before finishing substantive publication-readiness work, update
`PUBLICATION_STATUS.md` with:

- the current branch and commit;
- work completed;
- commands actually executed;
- validation results;
- unresolved issues;
- preserved output and provenance paths;
- the smallest next action;
- any action requiring the user or an HPC job.

## Audit output expectations

For publication-readiness audits, report:

1. the scientific conclusions and figures examined;
2. the code paths and data flow supporting each conclusion;
3. findings ranked by scientific materiality;
4. evidence supporting each finding;
5. uncertainties and inaccessible dependencies;
6. proposed tests and what failure mode each test detects;
7. commands actually run;
8. validation that remains to be completed;
9. recommended next actions in priority order.

Keep correctness findings separate from optional style, architecture, performance, and maintainability suggestions.

During an audit-only task, do not modify production code, configurations, environments, checkpoints, result tables, or figures unless explicitly instructed.

Treat all code under `experimental/`, `legacy/`, `archive/`, or `dev/` as non-authoritative unless explicitly promoted into the manifest.

Do not infer scientific workflows from similarly named scripts. Trace each audit from a named paper result to its canonical script, inputs, checkpoint, and outputs.

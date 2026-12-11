# Working on Phytoformer

Start with the relevant stage README and [repository map](docs/REPOSITORY_MAP.md).
The [current scientific manifest](reproducibility/manifest.json) is the sole manuscript authority;
[reproduction](reproducibility/README.md) distinguishes rendering, evaluation and model reruns.

Phytoformer is a species-agnostic regulatory-genomics framework; the manuscript demonstrates plant
applications. For a first functional run, follow the [pretrained inference example](examples/zero_shot/README.md)
and its output verifier. Choose only the published environment needed for the task from the
[container guide](containers/README.md); image digests and source bindings are in
[release-images.json](containers/release-images.json). Model/data acquisition and checksum contracts
are in [data distribution](docs/DATA_DISTRIBUTION.md). A genome and compatible checkpoint are sufficient
for prediction; training-data preprocessing is a separate entry point.

## Code ownership

- Prediction: `zero_shot/run_zero_shot.py`; evaluation: `zero_shot/eval_zero_shot.py`.
- Training/model construction: `finetune/finetune_enformer.py`; strict held-out evaluation:
  `reproducibility/protocols/evaluate_publication_checkpoint.py`.
- Preprocessing: `preprocess/scripts/` and licensed `preprocess/docker/basenji_minimal/`.
- Reusable annotation metrics: `annotation/`; manuscript regional AP: `reproducibility/analyses/fig3c/`.
- Current manuscript builders and canonical outputs: `reproducibility/figures/`.
  Reviewed supporting records: `reproducibility/results/`; additional `reproducibility/experiments/` work is not automatic paper approval.

## Scientific rules

Preserve weights, datasets, numerical results and scientific methodology. Render into new external
directories for comparison. For an authorized correction, update the maintained producer in place,
regenerate its canonical outputs and refresh the existing checksum contract after reviewing the diff.
Do not create parallel implementations or require historical correction steps.
Keep original Fig3a/b and corrected Fig3c prediction grids distinct. ED5 is the scratch comparison.
Preserve full-context split separation, coordinate/crop/RC conventions, ordered channels, strict checkpoint
loading, the intended single output activation, precision and explicit missing/nonfinite treatment.
Do not conflate pooled bins, per-track metrics, regions and biological replicates. Recipient-label-guided
selection is adaptation of selection, even with frozen weights.

Scientific changes require scoped authorization, an independently stated invariant and a deterministic
failure-mode regression test. New architectures belong behind explicit model construction and checkpoint
contracts; do not silently change existing preprocessing assumptions or output geometry.

## Execution and validation

Use the exact [workflow environment](docs/CONTAINER_EXECUTION.md); no silent host/Conda replacement,
dependency upgrades or unapproved costly jobs. Native Python is supported for source/identity checks.
Run `python -B tools/check_release_source.py`, `python -B tools/validate_repository_structure.py`,
and the relevant [scientific tests](docs/TESTING.md). Identity verification is not scientific reproduction.
Report actual commands, outcomes, skipped boundaries and external inputs.

Keep scratch/debugging outputs, audits, release notes in progress and agent activity outside tracked
source. Do not add dated correction directories, snapshots, journals or redundant manifests. Use Git
history for development provenance. Retain necessary experimental provenance and independent validation.
Record enduring scientific
decisions in the owning guide, not chronological agent journals. Preserve unrelated working changes.
No push, publication, history changes or external settings without authorization.
Detailed task routing and five explicitly loadable skills are in [the agent guide](docs/AGENT_GUIDE.md).

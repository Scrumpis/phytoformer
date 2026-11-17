# Working on Phytoformer

Start with the [repository map](docs/REPOSITORY_MAP.md), the relevant workflow README and
[testing guide](docs/TESTING.md). Detailed task guidance is in [the agent guide](docs/AGENT_GUIDE.md);
reading the historical development journal is not a prerequisite.

## Architecture and authority

- Maintained software: [preprocess](preprocess/README.md), [prediction](zero_shot/README.md),
  [fine-tuning](finetune/README.md), [annotation/evaluation](annotation/README.md) and [plots](plots/README.md).
- Manuscript work: [reproducibility](reproducibility/README.md) routes every current panel.
  [The scientific manifest](reproducibility/manifests/CANONICAL_SCIENTIFIC_MANIFEST.json) is the
  sole cross-figure authority; component manifests and older snapshots are provenance, not alternatives.
- `manuscript/` contains frozen packages; `analysis_records/` contains reviewed saved results.
  `research/` is not automatic manuscript approval. `archive/`, `audit/`, `publication_audit/`,
  `revalidation/` and `triage/` contain mixed-age evidence; follow a named manifest entry.

## Scientific and execution rules

Preserve frozen figures, numerical records, manifests, weights, raw data, logs and failed attempts.
Never regenerate in place or select authority by filename/date alone. Keep original Fig.3a/b and
corrected annotation-aware Fig.3c prediction generations distinct. Historical paths resolve through
[the location crosswalk](docs/LEGACY_PATHS.md); never rewrite frozen bytes to tidy a path.

Scientific behavior changes need explicit scope, an independently stated invariant, a minimal fix
and a deterministic test for a realistic failure. Preserve full-context split separation, coordinate/crop
and reverse-complement conventions, strict checkpoint loading, single output activation, channel order,
precision and explicit missing/nonfinite handling. Do not conflate pooled-bin metrics, per-track
summaries and biological replication; recipient-label-guided selection is adaptation of selection.

Use the exact workflow SIF or verified OCI counterpart described in
[container execution](docs/CONTAINER_EXECUTION.md). No silent host/Conda fallback or dependency changes.
Native Python is supported for documented source/identity checks. If runtime/data are unavailable,
report the boundary. Prior smoke tests are not a new image build or full-pipeline reproduction.

## Changes and evidence

Use owned physical paths, preserve existing dirty work and keep transient/private evidence out of Git.
Run source checks and structure validation for path changes; run scientific tests only in their mapped
environment. Report exact commands, actual outcomes, skips and remaining prerequisites.
Do not reset/clean history, submit jobs, download large inputs, install shared packages, commit, push,
publish or change external settings without authorization. Protect the original checkout/private archive.
Enduring behavior belongs in the relevant guide; historical journals are read-only context.

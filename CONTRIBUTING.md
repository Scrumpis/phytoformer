# Contributing

Use the stage directories for reusable code. Keep manuscript settings and provenance under
`reproducibility/` and the existing hash-bound manuscript/revalidation packages. Extend shared helpers
when the contract is truly shared; avoid additional wrappers that compete with an existing CLI.
The repository currently uses direct scripts rather than a single installable package.

Develop on `dev` and propose reviewed, tested changes to `main`. Keep `main` for validated
release states. Start from the cleaned remote history; transfer reviewed patches from older clones
instead of merging their ancestors. Do not force-push or publish without maintainer approval.

Read [AGENTS.md](AGENTS.md), [repository map](docs/REPOSITORY_MAP.md), and the relevant stage guide.
Preserve uncommitted work, historical artifacts and failed attempts. Do not modify frozen science as
part of housekeeping. Changes to algorithms, splits, precision, channel order, CLI or output schemas
need explicit scope, an independently stated invariant and a realistic deterministic regression test.

Run [source checks](docs/TESTING.md) for documentation/tooling changes. Scientific tests belong in the
identified workflow image; report the exact image and commands. GPU, dataset and runtime prerequisites
are separate from ordinary pull-request checks. Never report skipped checks as passes.

Document input/output schemas, coordinate conventions, missing-value behavior and strict model loading
at extension boundaries. Model-specific geometry should be explicit, not hidden in generic path helpers.
No additional model implementation or dependency change is needed for release organization.

Original software is Apache-2.0. Preserve upstream notices and review [licensing boundaries](docs/LICENSING.md)
before adding dependencies or distributable assets. Release/upload/push actions require maintainer approval;
see [release policy](docs/RELEASE_POLICY.md).

## Paths and retained evidence

Use physical stage/research paths in new code; do not add historical figure aliases back to the root.
Frozen builders/manifests retain their original spelling and bytes; the
[legacy migration guide](docs/LEGACY_PATHS.md) provides explicit compatibility in a separate copy.
Preserve old figures, source tables, numerical arrays and provenance. A superseded presentation can
still be a required build dependency. No scientific module is changed by alias retirement.

## Development navigation

[The task guide](docs/AGENT_GUIDE.md) locates inference, preprocessing, model-extension contracts,
scientific review and repository skills. [Reproduction](reproducibility/README.md) routes current
figures; dated journals are optional historical context, not task prerequisites. Keep private task
notes local and document lasting interfaces in their owned guides. Do not append to archived journals.

# Contributing

Develop on `dev`; propose reviewed, tested changes to `main` for validated releases.
Read [AGENTS](AGENTS.md), [the repository map](docs/REPOSITORY_MAP.md) and the owning stage README.

Shared software lives in the stage directories. Current paper-specific settings and producers live
under [reproducibility](reproducibility/README.md). Extend an existing calculation where its contract
is shared; avoid competing wrappers. This is a direct-script repository, not a published pip package.

Preserve numerical results, datasets and model weights. Scientific behavior changes need explicit
scope, an independently stated invariant and a deterministic failure-mode test. Document coordinates,
ordered targets, output schemas, missing values, precision and strict checkpoint compatibility.
Use [the mapped scientific environment](docs/CONTAINER_EXECUTION.md) and report actual outcomes,
external prerequisites and skips. [Source checks](docs/TESTING.md) run without weights or GPUs.

Keep scratch outputs/private task evidence outside Git; retain meaningful scientific decisions and
regression tests. Use Git history to preserve development provenance. Preserve unrelated local work.
Authorized corrections update the canonical implementation and outputs
after comparison, with refreshed checksums. Keep validation receipts, release preparation records and
agent journals outside tracked source; use Git history rather than dated snapshots.

Original software is [Apache-2.0](LICENSE); preserve [NOTICE](NOTICE) and third-party headers.
Artwork, datasets and models have separate [redistribution boundaries](docs/LICENSING.md).
Pushes, publication, releases, uploads and remote settings require maintainer authorization.

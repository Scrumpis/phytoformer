# Executed checks and remaining validation

The recovered cleaned dev source passed 24 native engineering tests, maintained source/link/JSON
checks, four bounded YAML/CFF contracts, 65 artifact schema entries, 2083 structure identities and
72 reviewed numerical/provenance identities. The previous standalone review export passed six
checks, including 24 tests and 2082 public-structure identities. These are source/identity checks.

A new engineering-only fixture initially exposed one missing-image test that depended on unapproved
scientific additions. The test now creates inert source-presence fixtures; all 24 engineering tests
pass both with and without those additions. No scientific module was executed by that fixture.

The completed supported-HPC CPU/GPU evidence is retained at `logs/post-cleanup-scientific-smoke.09kThc/`
and `logs/post-cleanup-scientific-smoke.tKA4SS/` in private storage. It covers the identified SIFs,
evaluation, six boundary contracts, terminal merge, metadata fixture, strict checkpoint load and
one-context NVIDIA H200 inference `(1,896,176)`. Those tests were not independently rerun here and
are not full-pipeline validation. See [the handoff boundaries](HPC_VALIDATION.md).

Unexecuted: new OCI builds, candidate package/import/full scientific pytest, OCI-to-SIF conversion,
GitHub Actions, full actionlint/CFF schema certification and complete preprocessing/training/genome
or manuscript reproduction. Docker/Podman are unavailable and the matching immutable model OCI
identity is unresolved. No packages, frozen environments, scientific outputs or checkpoint bytes
were changed. Exact private command receipts distinguish expected negative probes from failures.

Use [the testing commands](../TESTING.md) and [container commands](CONTAINER_COMMANDS.md).
A passing local source test is not a passing container build or a public-release approval.

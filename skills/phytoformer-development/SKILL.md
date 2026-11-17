---
name: phytoformer-development
description: Develop shared Phytoformer software while preserving scientific interfaces.
---

Read AGENTS.md and the affected workflow/manifest before editing. Use the verified workflow container for
canonical execution and tests: Apptainer/Singularity SIF on HPC or corresponding Docker/OCI image on
workstations. Do not silently fall back to host Python/Conda or create an unrelated environment. If the
required image is unavailable or unvalidated, report the blocker and keep validation status explicit.
Enformer-PyTorch validation is pending the maintainer's updated Dockerfile. Read
`docs/CONTAINER_EXECUTION.md` for current image evidence and verification boundaries. State the scientific invariant and
write a deterministic failure-mode test before a scientific correction when practical. Preserve CLI/schema,
precision and selection semantics; avoid unrelated refactoring. Existing tests are under
tests/publication_readiness and tests/h2az_only. Run the narrow relevant test then the available suite.
For path changes also run python tools/validate_repository_structure.py. Report behavior changes,
commands, failures/skips and update the relevant maintained guide. Keep transient task evidence local; do not append to historical journals.

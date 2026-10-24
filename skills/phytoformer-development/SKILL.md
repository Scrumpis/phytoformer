---
name: phytoformer-development
description: Develop shared Phytoformer software while preserving scientific interfaces.
---

Read AGENTS.md and the affected workflow/manifest before editing. State the scientific invariant and
write a deterministic failure-mode test before a scientific correction when practical. Preserve CLI/schema,
precision and selection semantics; avoid unrelated refactoring. Existing tests are under
tests/publication_readiness and tests/h2az_only. Run the narrow relevant test then the available suite.
For path changes also run python tools/validate_repository_structure.py. Report behavior changes,
commands, failures/skips and update PUBLICATION_STATUS.md for substantive publication work.

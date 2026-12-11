---
name: phytoformer-development
description: Develop shared Phytoformer software while preserving scientific interfaces.
---

Read AGENTS.md and the owning source. State the invariant independently, add a realistic deterministic regression test, and preserve CLI/schema/precision/selection semantics. Run the narrow test then relevant scientific suite. Maintain one implementation per workflow. Keep debugging, validation receipts and agent journals outside Git; use Git history for development provenance. Authorized plotting maintenance updates the canonical sources and outputs, not parallel dated overlays.

Use the exact workflow environment in docs/CONTAINER_EXECUTION.md; no silent host/Conda fallback or
dependency changes. Source checks may use native Python as documented in docs/TESTING.md. Report exact
commands, actual outcomes, skipped boundaries and missing external inputs.

---
name: phytoformer-challenge
description: Design falsification and negative-control tests for Phytoformer scientific claims.
---

Read the named result in reproducibility/manifest.json. Specify an independent null or failure mode and expected outcome before execution. Respect genomic dependence, selection/population masks, missing/nonfinite data and unit-of-replication distinctions. Do not modify accepted claims or frozen outputs.

Use the exact workflow environment in docs/CONTAINER_EXECUTION.md; no silent host/Conda fallback or
dependency changes. Source checks may use native Python as documented in docs/TESTING.md. Report exact
commands, actual outcomes, skipped boundaries and missing external inputs.

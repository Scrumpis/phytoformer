---
name: phytoformer-reproduction
description: Trace and reproduce named manuscript panels from recorded evidence.
---

Read reproducibility/README.md and the named entry in reproducibility/manifest.json. Distinguish saved-source rendering, raw-input numerical recomputation and model/preprocessing/training reruns. Original Fig3a/b and corrected Fig3c grids are separate. Never overwrite reference artifacts.

Use the exact workflow environment in docs/CONTAINER_EXECUTION.md; no silent host/Conda fallback or
dependency changes. Source checks may use native Python as documented in docs/TESTING.md. Report exact
commands, actual outcomes, skipped boundaries and missing external inputs.

---
name: phytoformer-reproduction
description: Trace and reproduce named manuscript panels from recorded evidence.
---

Read docs/MANUSCRIPT_REPRODUCTION.md and the named panel in CANONICAL_SCIENTIFIC_MANIFEST.json.
Use docs/reorganization/moves.json for relocated paths; aliases retain old identities. Check the recorded
source dataset, coordinates, splits, ordered tracks, head/checkpoint, preprocessing and metric dimensions.
Use revalidation/PUBLICATION_COMMAND_LEDGER.md and executed run provenance, not reconstructed defaults.
Do not run frozen builders in place. First run python analysis_records/20261022/verify_record.py and
python tools/validate_repository_structure.py. Report a claim-to-input/output map, missing dependencies,
exact commands and which outcomes are reproduced versus independently validated. Figure3 is unfrozen.

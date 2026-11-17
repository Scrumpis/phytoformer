---
name: phytoformer-reproduction
description: Trace and reproduce named manuscript panels from recorded evidence.
---

Read docs/MANUSCRIPT_REPRODUCTION.md, docs/CONTAINER_EXECUTION.md and the named panel in
reproducibility/manifests/CANONICAL_SCIENTIFIC_MANIFEST.json.
Run canonical computational steps only in the verified workflow container: Apptainer/Singularity SIF
on HPC or corresponding Docker/OCI image on workstations. Do not silently substitute host Python/Conda;
if the image is unavailable or unvalidated, report that boundary. Enformer-PyTorch validation is pending
the maintainer's updated Dockerfile.
Use docs/LEGACY_PATHS.md and the existing location crosswalk; frozen source and recorded paths retain their bytes. Check the recorded
source dataset, coordinates, splits, ordered tracks, head/checkpoint, preprocessing and metric dimensions.
Use revalidation/PUBLICATION_COMMAND_LEDGER.md and executed run provenance, not reconstructed defaults.
Do not run frozen builders in place. First run python analysis_records/20261022/verify_record.py and
python tools/validate_repository_structure.py. Report a claim-to-input/output map, missing dependencies, exact commands and which outcomes are reproduced
versus independently validated. Check current freeze state in the manifest; the current Fig.3 freeze is manuscript/figure3_canonical_20261112. Preserve historical
a/b and corrected annotation-aware c prediction generations. Current ED1/2/3/4/6 are the November14 freezes.

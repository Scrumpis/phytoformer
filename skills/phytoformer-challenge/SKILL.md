---
name: phytoformer-challenge
description: Design falsification and negative-control tests for Phytoformer scientific claims.
---

Start from a named claim in the current manuscript and docs/MANUSCRIPT_REPRODUCTION.md.
Read `docs/CONTAINER_EXECUTION.md` for the current verified image map and runtime boundaries.
Run canonical checks in the verified CPU workflow container: Apptainer/Singularity SIF on HPC or the
corresponding Docker/OCI image on workstations. Do not silently substitute host Python/Conda; if the image
is unavailable or unvalidated, record that boundary. Enformer-PyTorch validation is pending the
maintainer's updated Dockerfile.
State an independently predicted outcome and a realistic alternative explanation. Consider shifted targets,
track permutations, full-context split leakage, matched scratch/frozen-trunk controls, whole-window nulls
and validation-only channel selection. Inspect tests/publication_readiness/test_fig1_human_zero_shot.py,
tests/publication_readiness/test_filter_split_input_overlaps.py and tests/h2az_only/test_scientific_contract.py as relevant.
Use deterministic CPU synthetic controls first; do not define success as matching archived numbers.
Report what would weaken/reverse the claim, what was actually tested, limitations and a minimal next
experiment. Expensive computation requires authorization; do not claim causal mechanisms from correlations.

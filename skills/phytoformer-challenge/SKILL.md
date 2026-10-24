---
name: phytoformer-challenge
description: Design falsification and negative-control tests for Phytoformer scientific claims.
---

Start from a named claim in the current manuscript and docs/MANUSCRIPT_REPRODUCTION.md.
State an independently predicted outcome and a realistic alternative explanation. Consider shifted targets,
track permutations, full-context split leakage, matched scratch/frozen-trunk controls, whole-window nulls
and validation-only channel selection. Inspect tests/publication_readiness/test_fig1_human_zero_shot.py,
tests/publication_readiness/test_filter_split_input_overlaps.py and tests/h2az_only/test_scientific_contract.py as relevant.
Use deterministic CPU synthetic controls first; do not define success as matching archived numbers.
Report what would weaken/reverse the claim, what was actually tested, limitations and a minimal next
experiment. Expensive computation requires authorization; do not claim causal mechanisms from correlations.

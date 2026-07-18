# Target review summary

`TARGET_REVIEW_DECISIONS.tsv` contains 30 of the 176 targets: every row with rule-based evidence of a mutant, transgene, treatment, perturbation, non-reference genotype/ecotype, input/control, or ambiguity. No row is automatically excluded.

## Counts

| Flag | Targets |
|---|---:|
| Mutant | 4 |
| Transgenic | 2 |
| Perturbation/treatment | 24 |
| Input/control | 0 |
| Explicit non-reference ecotype distinct from the flagged genotypes | 0 detected in the curated descriptions |

| Preliminary classification | Targets |
|---|---:|
| Likely non-reference genotype | 6 |
| Deliberate experimental perturbation | 23 |
| Ambiguous environmental condition | 1 |

The ambiguous row is a `cold_white_light` growth/illumination description that does not by itself establish a deliberate stress experiment. Ordinary tissue, developmental age, photoperiod, temperature, and stratification descriptions without a deliberate perturbation trigger are not included in the packet. The blank `human_decision` and `human_notes` columns are reserved for review.

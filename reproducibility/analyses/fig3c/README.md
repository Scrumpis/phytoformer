# Primary Figure 3c regional AP

`recompute.py` calculates the approved annotation-aware primary regional AP directly from frozen
BigWigs, FASTA, GFF, controlled peak calls and ordered targets. Inputs and checksums are in
`reproducibility/data/fig3c_inputs.json`. It never runs inference, alignments or peak calling.

- Native128bp bins, common finite/ACGT mask on major scaffolds1–8; partial terminal bins excluded.
- GFF gene features, 0-based half-open coordinates; duplicate coordinates/strand collapse.
  Plus-strand TSS=start; minus-strand TSS=end−1. H3K4me3 region `[TSS−2000,TSS+2000)`;
  H3K27me3 region=gene body. Clip to chromosome boundaries and intersect observable territory.
- Gene regions need at least128 observable bp. A positive label requires at least128 observable bp
  overlapping primary experimental consensus peaks, using the frozen reciprocal50% replicate policy.
- Regional prediction means are weighted by observable overlap bp; maxima use intersecting bins.
  Every coordinate/strand unit has equal weight in region-level AP. Equal score ties remain tied.
- Position controls are the frozen TSS-distance/gene-membership scores, with no recipient-label fit.
  Per-channel AP is averaged within assay:BioProject, then equally across groups; do not pool bins,
  average prediction scores across channels or treat regions as independent biological replicates.
- Original producer functions in `production_math.py` are AST-extracted without changing their
  bodies from the hash-verified historical producer. `independent_math.py` comes from the independent
  reconstruction and uses a sparse-matrix regional calculation. Their values and sklearn AP must
  agree **before** reading frozen expected APs. Source identities are bound by SHA256SUMS.

Expected primary model AP: H3K4me3=0.8755603027409202; H3K27me3=0.6245541878340818.
Selected position-control AP:0.6852512900863097 and0.21223173274991577 respectively.
Population/reference details in `reference/RECONSTRUCTION.json` retain their original bytes.
The small primary regression fixtures cover ties, constant-score prevalence, half-open masks,
overlap weighting, maxima and equal-group aggregation with independently specified expectations.

`--check-inputs` verifies only identities. A full run verifies all62 inputs and compares294 rows and
12 summary values at absolute tolerance1e-12, writing into a new external directory. The corrected
Fig3c grid is distinct from original Fig3a/b. Historical threshold interpolation, diagnostic proxy
strata and abandoned presentation candidates are not part of this current primary command.

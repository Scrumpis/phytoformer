# Uncertainty intervals: separate audit, no error bars added

**Decision: retain the reported point estimates. No 95% CI is estimated or drawn.** Existing donor-group variation does not supply independent biological replication for the headline cross-species result, and the current analysis has no validated genomic-resampling protocol supporting a different, conditional interval.

## Actual aggregation and units

The independent evaluator computes AP separately for each donor output on the same recipient regions/labels. `code/summarize.py` then averages output APs within `mark, group, scoring`, followed by an equal-weight mean over groups for each `mark, scoring`. This is neither pooled gene-by-channel AP nor AP of averaged prediction scores. The copied actual code is `source_data/INDEPENDENT_summarize.py`; formulas are in `source_data/METHODS_RECONSTRUCTION.md`.

Metadata inspection confirms:

| Mark | Model outputs | Donor source-study groups | Recipient validation |
|---|---:|---:|---|
|H3K4me3|17|15|Same *A. lyrata* genome and one experimental study|
|H3K27me3|32|28|Same *A. lyrata* genome and one experimental study|

All outputs share the same fitted model trunk, recipient genomic regions and mark-specific experimental labels. Distinct donor BioProject identifiers do not turn these repeated predictions into independent biological validations. The prior independent audit found high correlations between group-mean regional scores (medians 0.9181/0.9747); these are inherited audited diagnostics, not recomputed here. Group ranges/SDs can describe output-cohort variation but should not be converted into SEs or confidence intervals for recipient biological generalization by dividing by√15 or √28.

The recipient inventory contains five libraries from **PRJNA237509/GSE54727**: two IP libraries per mark (SRR1162929/30, SRR1162931/32), plus one shared input (SRR1162935). Replicate-concordant peak cores define the common positive labels. These are not two independently evaluated AP values per mark in the current calculation. Separate library/BioSample identifiers do not create independent recipient studies, model fits or species-transfer tests.

## Genomic units and the possible conditional estimand

The region observations are appropriate units for AP but not automatically independent statistical replicates. Overlapping promoters share sequence and experimental peak evidence. Even disjoint gene regions can share model input contexts (196,608 bp) and spatially correlated chromatin. Resampling individual bins or genes as IID observations would ignore these dependencies. Genomic-overlap components alone do not establish independence of the resulting clusters, and eight evaluated scaffolds are not eight independent recipient experiments.

A **predeclared spatial-block/cluster resampling procedure** could potentially estimate variability over sampled loci **conditional on this fixed model, recipient genome, label set and study**. It would require an explicit sampling/superpopulation target, a block scheme accounting for full input-context sharing, region widths and chromatin autocorrelation, adequate effective cluster counts, and consistent resampling for model/control comparisons while retaining the same donor-group averaging. Such an interval would not establish uncertainty across new species, tissues, independent studies or model-training runs.

No such validated cluster definition or resampling protocol exists in the current frozen evaluation. This is not a claim that spatial intervals are impossible; it is why an arbitrary block length, chromosome bootstrap or gene-IID percentile interval is not introduced during a final figure pass. **Numerical 95% intervals: not estimated (not zero).** No bootstrap, significance test, new model evaluation or parameter selection was performed.

## Evidence and figure decision

`code/uncertainty_review.py` checks the retained track inventory against17/32outputs and15/28groups, verifies the five recipient libraries/one BioProject, and inspects the actual grouping implementation. `verification/UNCERTAINTY_UNITS.json` records those checks. Source snapshots, original paths and SHA256 identities are in `source_data/INPUTS.json`. The previous independent scientific report and its dependence discussion are preserved as `source_data/PRIOR_SCIENTIFIC_REPORT.md`; this pass does not claim to regenerate its genomic diagnostics or raw experiments.

The appropriate main-figure treatment remains **descriptive equal-group mean AP points without inferential error bars**. Keep the shared-model/one-recipient-study qualification in the caption. The schematic overlays contain no uncertainty information and are not used to invent error estimates. No additional figure clarification or analysis is required to implement this decision.

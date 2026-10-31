# Proposed wording — negative finding only

**Disposition: DROP.** No Results/Methods insertion or replacement artwork is needed
for an omitted panel. The following text is available only if the authors elect to
document the negative assessment in supporting material. It does not justify retention.

**Results.** In a retrospective assessment of 95 held-out *A. lyrata* windows,
a frozen *A. thaliana* Phytoformer H3K4me3 output selected from source-species
metadata did not show a clear advantage over promoter annotation. At approximately
10% selected base coverage, one-to-one matching to 844 input-controlled,
replicate-concordant H3K4me3 cores gave 34.0% precision and 74.8% recall, compared
with 46.3% and 82.6% for a coverage-matched TSS-centered predictor. Reciprocal
50% overlap favored the model (12.8% precision, 28.2% recall versus 9.7%, 17.3%),
but base-pair overlap was similar and the top-1% model predictions recovered no
cores. These results did not support retaining a regulatory-annotation demonstration.

**Methods.** We reused frozen, boundary-corrected 128-bp predictions from the
176-output *A. thaliana* checkpoint and fixed H3K4me3 channel 11
(`SRR19784279_avg5`) from source metadata before new evaluation. Upper-tail
1%, 5% and 10% linear quantile thresholds were calculated over finite full bins
within 95 predefined test windows; all score ties were retained and directly
adjacent qualifying bins merged within each window. No target-species outcomes
informed channel selection, fitting, caller parameters or promoter radii. Predictions
and previously established input-controlled, replicate-concordant MACS3 cores
were intersected with the same callable coverage. An annotation-only comparator
used unions of symmetric intervals around all gene TSSs, with the nearest integer
radius selected to match model-selected base coverage independently of experimental
outcomes. We report maximum one-to-one matching for positive overlap and overlap
of at least 50% of each interval, unrestricted reference recovery, base-pair overlap
and width distributions. The repeatedly examined dataset makes this assessment
retrospective rather than independent prospective validation.

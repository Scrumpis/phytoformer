# Proposed manuscript amendments for Figure 1c

The only located current manuscript artifact is the non-editable PDF
`/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer_paper_NP.pdf`.
Accordingly, that file was not overwritten. The following text is ready to
apply to the editable manuscript source when supplied.

## Figure 1 caption — replace the panel-c description

**c,** For each *A. thaliana* target, the plotted value is the maximum Pearson
correlation across 5,313 human Enformer output tracks, calculated over 41,216
held-out genomic bins. Points represent individual *A. thaliana* recipient
targets and are grouped by recipient signal class, not by the identity of the
winning human donor output. H2A.Z is shown separately as a context-dependent
histone variant. One generic total-H3 nucleosome-occupancy target was excluded
from this biological-class comparison; therefore, the displayed sample sizes
sum to 175 rather than 176. Horizontal black bars indicate medians. For
transcription (CAGE; n = 3), individual points and the median are shown without
a violin-density estimate.

## Results — replace the current best-match/category interpretation

For each of 176 *A. thaliana* targets, we selected the maximum correlation
across 5,313 human Enformer outputs. The median best-match Pearson *r* was
0.196, compared with 0.053 after applying the same maximum-selection procedure
to a genomic-window-shuffled null; 164 of 176 targets (93.2%) exceeded their
paired shuffled maximum. Excluding one generic total-H3 occupancy target from
the biological-class comparison, median best-match correlations were 0.226
for active-associated histone marks (n = 56), 0.210 for H2A.Z (n = 11), 0.172
for accessibility (n = 64), 0.164 for H3K27me3 (n = 41), and 0.102 for
transcription (n = 3).

Recipient-class medians differed globally in a 100,000-label permutation test
(*P* = 5.0 × 10⁻⁵). After Holm correction, active-associated histone marks had
higher median best-match correlations than accessibility (median difference
0.054, 95% target-bootstrap CI 0.033–0.081, adjusted *P* = 1.0 × 10⁻⁴) and
H3K27me3 (difference 0.063, 95% CI 0.023–0.095, adjusted *P* = 1.0 × 10⁻⁴).
No other pairwise median contrast survived correction; comparisons involving
transcription are severely underpowered because n = 3.

The observed maximum exceeded the matched shuffled maximum within each
adequately sampled recipient class: Holm-adjusted one-sided sign-test *P* was
2.2 × 10⁻¹¹ for active-associated histone marks, 9.8 × 10⁻⁴ for H2A.Z,
1.8 × 10⁻¹³ for accessibility, and 1.5 × 10⁻⁷ for H3K27me3. The three
transcription targets all exceeded their paired shuffled maxima, but an exact
test with n = 3 was not informative (adjusted *P* = 0.125).

Raw zero-shot transferability varied among regulatory features. However,
target-specific fine-tuned predictability was associated with zero-shot
performance (Pearson *r* = 0.580; Spearman ρ = 0.536), and recipient category
did not improve a Fisher-*z* model after adjustment for fine-tuned
predictability and matched-null behavior (Freedman–Lane permutation
*P* = 0.563). Thus, much of the apparent raw category hierarchy reflects
intrinsic differences in the sequence predictability of plant regulatory
signals rather than demonstrably disproportionate cross-kingdom transfer by
one recipient class.

Best-matching mammalian outputs did not generally share assay identity with
the *A. thaliana* recipient. Together with the matched-null result, this
suggests that transfer reflects deeply shared sequence-associated regulatory
organization rather than strict assay identity. It does not establish
conservation of specific regulatory elements, binding sites, enhancers, or
molecular mechanisms.

## Discussion — conservative replacement language

These results support conserved statistical relationships between primary
sequence and regulatory genome organization across deeply diverged lineages.
They do not demonstrate conserved enhancer identity, individual transcription
factor binding sites, or an identical regulatory grammar. The association
between fine-tuned and zero-shot predictability indicates that apparent
differences among assay classes partly reflect how readily each plant signal
can be predicted from sequence. Broad regulatory pretraining may therefore be
useful as a prior for species with sparse experimental data, while
transferable sequence-to-regulation models may eventually support regulatory
sequence interpretation or design in poorly characterized taxa. The present
study does not demonstrate transferable synthetic-design rules.

## Methods — add statistical definition

For Figure 1c, Pearson correlations were calculated after pooling 46 held-out
windows containing 896 128-bp output bins each (41,216 bins per track). For
each *A. thaliana* target, the best-match statistic was the maximum correlation
over all 5,313 human outputs. The matched null permuted complete genomic
windows while preserving within-window structure and then applied the same
maximum-over-5,313 selection. Median confidence intervals used 50,000
target-level bootstrap samples. Recipient-class median differences used
100,000 label permutations and pairwise tests were Holm-corrected across ten
comparisons. Study-level identifiers could not be recovered reliably from the
available local metadata, so bootstrap intervals use targets—not independent
studies—as the resampling unit. A Fisher-*z* regression assessed recipient
category after adjustment for the corresponding target's fine-tuned
correlation and shuffled maximum; this model is associational, not causal.

## Figure 3 terminology

Replace “Dual-role” with **“Context-dependent”** in the H2A.Z browser bracket
and describe H2A.Z as a **context-dependent histone variant**.

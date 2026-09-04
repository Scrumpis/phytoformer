# Figure 1c transferability statistics

## Executive interpretation

Cross-kingdom signal is detectable above a maximum-selection-matched genomic
null across active-associated histone marks, H2A.Z, accessibility, and
H3K27me3. Raw recipient distributions differ, and active-associated marks have
higher raw medians than accessibility and H3K27me3. That apparent hierarchy
does **not** persist after controlling for target-specific *A. thaliana*
fine-tuned predictability and matched-null behavior. The appropriate
manuscript interpretation is therefore **Case B**: raw transferability varies,
but much of that variation is explained by intrinsic target predictability.

## Authoritative target table and identity checks

[target_level_transfer.tsv](target_level_transfer.tsv) has exactly 175 rows,
one for every eligible biological-class target. It joins the independently
audited observed winner, the maximum over the identical 5,313-channel shuffled
matrix, and a newly pooled fine-tuned correlation over exactly the same 46 ×
896 = 41,216 bins.

The fine-tuned archive is `predictions_and_targets.npz`, SHA-256
`780e1fcb721326908a79723fb46a1fcfdc08e87119a13b730f2740f8489bfa50`.
Its target archive is the same hash-bound canonical archive used by Figure 1.
The validation-selected checkpoint SHA-256 is
`52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4`.
Independently pooled fine-tuned correlations agree with the retained evaluator
table within `2.31 × 10⁻7` (float32-scale numerical precision).

Across all 176 targets, the independently asserted median observed maximum is
0.196155, the median shuffled maximum is 0.053065, and 164/176 (93.18%)
observed maxima exceed their paired shuffled maxima. The one excluded target
is the previously audited generic total-H3 track at index 27.

Study-level accessions were not recoverable defensibly from local metadata.
SRR identifiers denote sequencing runs and were not treated as studies.
Consequently all bootstrap intervals are explicitly target-level and must not
be interpreted as resampling 175 independent biological studies.

## Recipient medians and uncertainty

| Recipient class | n | Median best *r* | 95% target-bootstrap CI |
|---|---:|---:|---:|
| Active-associated histone marks | 56 | 0.2262 | 0.2155–0.2490 |
| H2A.Z | 11 | 0.2099 | 0.1839–0.2511 |
| Accessibility | 64 | 0.1717 | 0.1606–0.1944 |
| H3K27me3 | 41 | 0.1635 | 0.1453–0.2006 |
| Transcription | 3 | 0.1023 | 0.1005–0.1058 |

Means, SDs, IQRs, and bootstrap metadata are in
[recipient_category_summary.tsv](recipient_category_summary.tsv). The narrow
transcription interval reflects only three values and is not strong population
inference.

## Do recipient medians differ?

Yes globally. The prespecified weighted dispersion of group medians was
0.16306; its 100,000-label permutation *P* was `5.0 × 10⁻5`. Kruskal–Wallis
gave H = 40.02, *P* = `4.28 × 10⁻8`, as a distribution/location sensitivity
analysis rather than a strict median test.

Only two of ten pairwise median contrasts survive Holm correction:

- Active-associated marks versus accessibility: median difference 0.0545,
  95% bootstrap CI 0.0328–0.0812, Cliff's δ = 0.520, adjusted permutation
  *P* = `1.0 × 10⁻4`.
- Active-associated marks versus H3K27me3: median difference 0.0627, 95% CI
  0.0234–0.0949, Cliff's δ = 0.584, adjusted *P* = `1.0 × 10⁻4`.

Active-associated versus H2A.Z, H2A.Z versus accessibility/H3K27me3, and
accessibility versus H3K27me3 are unsupported after correction. No comparison
involving transcription survives correction, and all such inference is
severely underpowered. Full results are in
[recipient_pairwise_median_tests.tsv](recipient_pairwise_median_tests.tsv) and
[recipient_pairwise_sensitivity_tests.tsv](recipient_pairwise_sensitivity_tests.tsv).

## Transfer above the matched maximum null

| Recipient class | n | Median observed | Median shuffled | Median paired Δ*r* | 95% CI | Δ*r* > 0 | Holm sign-test *P* |
|---|---:|---:|---:|---:|---:|---:|---:|
| Active-associated histone marks | 56 | 0.2262 | 0.0838 | 0.1354 | 0.1234–0.1682 | 52/56 | 2.20 × 10⁻11 |
| H2A.Z | 11 | 0.2099 | 0.0840 | 0.1230 | 0.0783–0.1930 | 11/11 | 9.77 × 10⁻4 |
| Accessibility | 64 | 0.1717 | 0.0333 | 0.1399 | 0.1294–0.1508 | 60/64 | 1.84 × 10⁻13 |
| H3K27me3 | 41 | 0.1635 | 0.0527 | 0.1063 | 0.0896–0.1464 | 37/41 | 1.54 × 10⁻7 |
| Transcription | 3 | 0.1023 | 0.0105 | 0.0909 | 0.0906–0.0954 | 3/3 | 0.125 |

Paired Wilcoxon sensitivity tests give the same conclusion for the first four
classes. The null is one deterministic whole-window permutation; these are
matched-null diagnostics with exact paired tests, not a multi-permutation
estimate of the genomic-null distribution. Transcription is descriptive only.

## Fine-tuned predictability control

Overall zero-shot and fine-tuned performance are associated (Pearson *r* =
0.580, *P* = `4.09 × 10⁻17`; Spearman ρ = 0.536, *P* = `2.12 × 10⁻14`). The
association is strongest within accessibility (Pearson *r* = 0.706; Spearman
ρ = 0.656).

In the Fisher-*z* target-level model, adding recipient category to fine-tuned
predictability and shuffled maximum does not improve fit: partial F(4,168) =
0.728, analytical *P* = 0.574, Freedman–Lane permutation *P* = 0.563. Adjusted
R² changes from 0.297 without category to 0.293 with category. Every category
coefficient bootstrap interval crosses zero. Robust HC3 inference agrees.
The transcription coefficient is not interpreted because n=3.

Therefore, the data do not support the claim that active-associated features
are disproportionately transferable after accounting for intrinsic plant
target predictability.

## Exact-mark sensitivity

The active-associated result is not driven by one mark: median observed
maxima are 0.274 for H3K27ac, 0.271 for H3K4me1, 0.247 for H3K9ac, 0.220 for
H3K4me3, and 0.213 for H3K36me3. Median paired Δ*r* values are positive for
all five (0.113–0.233). All targets beat their shuffled maximum for H3K27ac,
H3K4me1, H3K9ac, and H3K36me3; 23/27 H3K4me3 targets do. Small n=5 groups are
descriptive. See [exact_mark_transfer_summary.tsv](exact_mark_transfer_summary.tsv).

## Donor-side interpretation

The prior audited conclusions remain intact beyond top 1. Plant ATAC is often
matched by human active-associated histone outputs, especially H3K4me1;
active plant marks use active PTMs and chromatin-regulator/remodeler outputs;
plant H3K27me3 frequently selects human H2AFZ; plant H2A.Z has heterogeneous
donors and no human histone-variant top-1 winner; plant CAGE selects RNF2 at
top 1. Top-k composition retains the broad mismatches, although proportions
change with k.

These associations do not imply that H3K4me1 mechanistically controls plant
accessibility, that RNF2 mechanistically predicts plant transcription, or that
H2AFZ is intrinsically repressive. The safe conclusion is that donor and
recipient assay identities need not match, consistent with shared
sequence-associated signal organization rather than strict assay identity.
The available shuffled matrix preserves correlations but not a recorded
donor-category winner table; a donor-composition null was therefore not
invented for this report.

## Production changes

Figure 1c now uses exact plant mark parsing and displays, in descending median
order, active-associated histone marks (56), H2A.Z (11), accessibility (64),
H3K27me3 (41), and transcription (3). H2A.Z uses `#6FA8DC`, accessibility
`#C43F45`, H3K27me3 `#7B3294`, and the established green/transcription colors
are retained. Total H3 is excluded by an asserted identifier-specific rule.
The three transcription points and median are retained without a KDE violin.
No significance annotations were added.

The new immutable Figure 1 package is
`/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v4`.
Its validator passed. Pairwise correlations, the binary matrix, and all panel
1d selection/value files are byte-identical to v3; panels 1a, 1b, and 1d were
not scientifically changed.

Figure 3 now uses “Context-dependent” instead of “Dual-role” for the H2A.Z
browser bracket. The immutable package is
`/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_publication_context_dependent_20260904`.
The full validator passed, and the layout-only audit confirms all 11
scientific/provenance artifacts are byte-identical to the previous canonical
Figure 3.

The current manuscript was available only as a PDF and was not overwritten.
[MANUSCRIPT_FIG1C_AMENDMENTS.md](MANUSCRIPT_FIG1C_AMENDMENTS.md) contains exact
replacement caption, Results, Discussion, Methods, and Figure 3 terminology
text. Thus no manuscript source sentence was directly changed; the proposed
amendments are explicit and ready for the editable source.

## Publication-level verdicts

| Claim | Verdict |
|---|---|
| EXISTENCE OF CROSS-KINGDOM TRANSFER | **STRONGLY SUPPORTED** for four adequately sampled classes; matched-null evidence is single-permutation qualified |
| DIFFERENCES AMONG RECIPIENT CLASSES | **SUPPORTED WITH QUALIFICATION** raw; absent after predictability adjustment |
| ACTIVE-ASSOCIATED SELECTIVE TRANSFER | **NOT SUPPORTED** after fine-tuned/null controls |
| H2A.Z TRANSFER | **SUPPORTED WITH QUALIFICATION** (n=11) |
| ACCESSIBILITY TRANSFER | **STRONGLY SUPPORTED** above matched null |
| H3K27me3 TRANSFER | **STRONGLY SUPPORTED** above matched null |
| TRANSCRIPTION TRANSFER | **DESCRIPTIVE ONLY** (n=3) |
| DONOR/RECIPIENT ASSAY-SPECIFICITY | **NOT SUPPORTED** as a strict like-to-like rule |
| EVOLUTIONARY CONSERVATION CLAIM | **SUPPORTED WITH QUALIFICATION** only for shared sequence-associated statistical organization |
| FIG1C PUBLICATION READINESS | **SUPPORTED WITH QUALIFICATION**: figure is corrected and validated; caption/manuscript amendments await editable source |

Claims of conserved specific enhancers, TF binding sites, regulatory elements,
identical regulatory grammar, or conserved molecular mechanism would overreach
these data.

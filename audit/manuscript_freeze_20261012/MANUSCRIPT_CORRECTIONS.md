# Minimal manuscript corrections to apply to the current editable draft

The current editable manuscript was not located. These are **proposed exact
replacement passages**, not a fabricated diff against it. The old NP PDF is
historical only. Apply only where necessary; retain compatible current text.
No figure or scientific result was modified.

## Figure 3c Results

“We next tested whether the A. thaliana-trained model could prioritize regions
with experimentally supported chromatin signal in A. lyrata without retraining
the model. For each observed histone mark, we selected the corresponding
A. thaliana output with the highest correlation on 92 A. lyrata validation
windows and evaluated signal retrieval on 95 separate test windows. At the
top 1% threshold, predicted and measured high-signal 128-bp bins overlapped
12.9-fold and 13.4-fold more often than the random-set expectation for H3K4me3
and H3K27me3, respectively (Fig. 3c). This proof of concept supports
cross-species regulatory-region prioritization using zero-shot sequence
prediction with validation-guided channel selection.”

If confidence dependence is discussed, use:

“Enrichment depended on the threshold and was greatest around the top 1–2%
of bins; the most stringent top 0.1% sets did not overlap.”

Do not retain statements of >160×/84× retrieval from older lineages, monotonic
improvement with confidence, discrete peak recovery, target-annotation-free
output selection, or demonstrated genome-wide annotation accuracy. If current
prose already gives the precise September4 objective, do not expand it.

## Figure 3c Methods

“The final A. thaliana model was applied to A. lyrata MN47 sequence without
training or fine-tuning on A. lyrata. H3K4me3 and H3K27me3 were evaluated using
the available A. lyrata ChIP-seq observations. Among 27 H3K4me3 and 41 H3K27me3
A. thaliana model outputs, the channel with the highest Pearson correlation
on the 92 validation windows was selected for each mark (zero-based indices
42 and 81; SRR31283454_avg2 and SRR25249657_avg2). Retrieval was evaluated
on all 95 distinct test windows, each spanning 114,688 bp, for a total of
85,120 128-bp bins. Validation and test windows had nonoverlapping full
196,608-bp sequence contexts.

“Prediction and measured signal were separately ranked over the test-bin
population. At each cumulative top fraction q, bins at or above the respective
1−q quantile cutoffs were retained, including ties. Overlap required membership
in both sets at the same genomic bin. With N eligible bins, predicted and
measured set sizes n_pred and n_obs, and k overlapping bins, fold enrichment
was k/(n_pred n_obs/N). Bin precision and recall were k/n_pred and k/n_obs,
respectively. The baseline was the analytical random-set expectation; no
discrete peaks were called or spatially shuffled baseline generated.”

Additional preprocessing sentence (elsewhere in Methods if already covered):

“A. lyrata observed targets used 128-bp sum aggregation, scale 1 and the
procedural soft-clipping threshold 192 estimated from the 761 preprocessing
training windows, excluding validation and test windows. Basenji value
quantization and its post-transform extreme-quantile cap were retained.”

The preprocessing calibration uses target-species observations but does not
train model weights. Avoid calling this an entirely annotation-free pipeline.

## Figure 3 legend

“a, Genome-wide Pearson correlations between predicted A. thaliana
output tracks and each of two measured A. lyrata histone-mark tracks.
Groups with at least three outputs are shown (175 of the 176 outputs;
the single total-H3 output is excluded from the violin display).
b, Illustrative predicted and measured profiles at
scaffold_4:21,900,000–21,950,000; annotated correlations are calculated within
the displayed locus. c, Fold enrichment of overlap between cumulative top-q
predicted and measured 128-bp bins in 95 held-out test windows (10.895 Mb;
85,120 bins). Channels were selected on 92 separate validation windows.
The x-axis gives q as a percentage for both signal sets; ties were retained.
The dashed line denotes the analytical random-set expectation (1×).
The threshold illustration is schematic. The calculation evaluates
high-signal bins rather than called peaks or experimentally validated
functional regulatory elements.”

Adapt opening a/b descriptions to existing legend style without changing
their populations. The small schematic is illustrative, not real genomic data.
Do not label scaffold4 as one of the3c held-out examples.

## Full-model Methods

“The final 176-output model was fine-tuned using Adam (learning rate
2×10−4; β1=0.9, β2=0.999, ε=10−8), a microbatch size of 2 with eight
gradient-accumulation steps, 625 optimizer warmup steps and a gradient norm
limit of 0.2. Training used FP16 autocast with gradient scaling and seed 42,
with a maximum of 100 epochs and early-stopping patience of 8 epochs
(minimum improvement 0.001). The checkpoint selected by validation Poisson
loss was from epoch 66; training stopped at epoch 74. This checkpoint was
used for the full-model analyses in Figures 2 and 3.”

Keep existing independently verified architecture, reverse-complement/jitter
augmentation and target protocol text. Do not apply these full-model optimizer
settings indiscriminately to the subset fine-tunes or frozen-trunk probes.
Figure2 uses RC-TTA; Figure3's recorded genome-wide inference is BF16. Do not
assume every evaluation uses the same augmentation or population.

## Numerical and terminology reconciliation checklist

| Location | Verified text/value to retain |
|---|---|
| Figure1a |935,088 all human–plant pairs; observed median r=0.024855 |
| Figure1b |176 plant targets; best-match median r=0.196155; max-selected shuffled median0.053065 |
| Figure1c Results |“Observed best-match correlations differed among regulatory classes (category-label permutation P=5.0×10−5).” This tests raw observed class differences, not null-adjusted separation |
| Figure1c legend/Methods |Five classes, N=175; counts56/11/64/41/3. One TotalH3 excluded. Control also maximizes over5313human channels |
| Assay matching |71of176 (40.3%) differ in assay **technology**. Broad class:30same/143different/2unresolved among175; these definitions are distinct |
| Figure1d |Selected illustrations, not typical performance; local r≈0.84/0.53/0.04 |
| Figure2a |Median r=0.748722; range0.422480–0.869600;176tracks,46test windows |
| Figure2b |Total tracks2/4/8/16/32/64/128; mean of three subset median r values ±SE; frozen-trunk converged probes distinct from full fine-tuning |
| Figure2c |Local ATAC/CAGE/ChIP fine-tunedr≈0.96/0.74/0.83; zero-shot≈0.08/0.11/0.20; whole-test correlations must not be substituted |
| Figure3a same-mark groups |H3K4me3 median0.538720/max0.629785 (n=27);H3K27me3 median0.395967/max0.466426 (n=41);global, not selection validation r |
| Figure3 H2A.Z |AgainstH3K27me3: groupmedian0.245503,max0.315354; individual139global0.315354; local0.637553. AgainstH3K4me3: groupmedian0.281221,max0.425952; individual139global0.281221; local0.380491 |
| ExtendedData2 |176/176 improved; mean **paired** Δr=0.114735,median pairedΔr=0.088320; one model per condition; no across-seed test |

H2A.Z Results should name the statistic actually intended. For example:
“H2A.Z outputs showed positive correlations with measured H3K27me3 signal
(median r=0.246 across 11 outputs; Fig. 3a).” If the intended statement
concerns the displayed H2A.Z profile instead, use local r=0.38/0.64 for
H3K4me3/H3K27me3. Do not combine these scopes or retain the historical
0.31/0.33 local-locus wording.

## Minimal semantic changes, only if the current draft contains them

```diff
- Annotation-free zero-shot transfer / channels chosen as median representatives
+ Zero-shot sequence prediction with validation-guided channel selection
- Genome-wide peak recovery / progressively greater recovery with confidence
+ Held-out-window enrichment of overlapping cumulative top-signal bins
- Random or shuffled peaks
+ Analytical random-set expectation using actual selected-bin counts
- Final model early-stopped at epoch 44 / warmup 5000 / maximum 60 epochs
+ Final checkpoint selected at epoch 66; stopped 74 / warmup 625 / maximum 100
- H2A.Z local correlations 0.31 and 0.33
+ H2A.Z local correlations 0.38 and 0.64 (current displayed locus)
```

These are semantic correction templates, not an actual manuscript-source diff.
Before submission, compare the current editable draft and supplementary
legends with the canonical manifest, then archive the corrected source and
final submission exports. No new biological experiment or model inference
is required by this reconciliation.

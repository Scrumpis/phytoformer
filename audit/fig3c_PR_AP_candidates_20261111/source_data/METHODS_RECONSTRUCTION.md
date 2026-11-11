# Exact reconstruction of the Fig3c_A experiment

This specification describes the audited calculations. It separates the historical producing pipeline from the new independent verifier. Input file hashes are in `INPUT_HASHES.tsv`, `PROVENANCE_HASHES.tsv` and `SOURCE_RECORD_HASHES.tsv`; the complete original source cohort/inclusion policy is `SOURCE_POLICY_INVENTORY.tsv`. No parameter was selected by this audit.

## Computational lineage and supported runtime

1. Mammalian Enformer snapshot `EleutherAI/enformer-official-rough`, revision `affe5713ae9017460706a44108289b13c5fee16c`, supplied the backbone. The retained pretrained model hash is checked freshly. The human output count is 5,313; those are not the plant evaluation outputs.
2. The historical trainer snapshot fine-tuned the backbone and a 176-output `HeadAdapterWrapper`, `post_transformer_embed=False`, one Softplus. Source training targets use sum aggregation, scale 1, softclip thresholds ATAC256/CAGE64/ChIP608. The target manifest and source TFRecord bytes match the producing-run hash records. The retained canonical protocol records seed42, FP16 autocast/GradScaler, Adam LR 2×10⁻⁴, microbatch2×accumulation8, warmup625 optimizer steps, gradient clipping0.2, maximum100 epochs and patience8/min_delta0.001. The selected checkpoint was epoch66; stopping was epoch74. Source sequence and target positions reverse together under RC augmentation; small sequence-only jitter was ±3 bp. These are historical run settings, not a fresh retraining claim. The exact shell-quoted launch command is not present in the bound run record; CLI-only settings such as warmup625 are supported by the canonical protocol record, not independently recovered from this training log. See the provenance boundary in PROVENANCE.md.
3. Inference used strict loading of that single-head checkpoint and bf16, 196,608-bp one-hot DNA contexts, central896×128-bp outputs. The native output offset is40,960 bp. Regular input starts advance114,688 bp. The terminal start is `floor((scaffold_length−196608)/128)*128`; first-emitter deduplication retains earlier coordinates in overlap. The October25 corrected merge overlays re-inferred terminal contributions onto preserved original tracks. Current BigWigs must match the corrected `merged_sha256`, not the old whole-genome hashes.
4. New computations use the repository's verified Enformer SIF, SHA256 `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`. Current library versions are recorded in `verification/PROVENANCE_CHECK.json`. This SIF's publication-runtime release identity remains pending Dockerfile/OCI reconciliation, as documented by the repository; it successfully executes this CPU verification. Original MACS3/SAMtools pipeline modules are separate historical tools, not claimed to have been rerun in this SIF.

## Native-bin universe

Read actual BigWig interval records; do not interpolate with `stats`, expand overlapping intervals, or fill uncovered bins. For each retained-reference scaffold of length L, consider starts `0,128,...,128*(floor(L/128)−1)`. Require records `[start,start+128)` on that exact grid, finite values, no duplicates and no overlaps. Short records ending at L do not enter the full-bin universe.

Regenerate sequence eligibility directly from uppercase FASTA bases. Eligible b satisfies:

```
scaffold(b) ∈ {scaffold_1, ..., scaffold_8}
and all 128 reference bases are A/C/G/T
and all 49 eligible model outputs have finite native-bin values
and both recipient observed-support tracks have finite native-bin values.
```

The reference dictionary is checked against all BigWigs and fresh original-IP/input BAM headers. It totals197,897,279 bp across14 sequences. Scaffolds1–8 total194,182,311 bp, including679 bp outside their full-bin grids. Full bins:1,517,044; finite-paired bins:1,511,924; finite-paired non-ACGT bins:165,362; final bins:1,346,562; eligible bases:172,359,936. Eligible runs join neighboring complete bins and number2,011. The mask has no annotation restriction and is common to both tasks/marks. Ambiguous input-context sequence beyond an otherwise eligible output bin does not independently exclude that output bin. No repeat mask is substituted.

The recipient observed-support BWs are `SRR1162929_avg2.sum1.softclip192.bin128.bw` and `SRR1162931_avg2.sum1.softclip192.bin128.bw`. Their amplitudes do not determine gene labels or peak intervals in this experiment. Prior target-derived coverage preprocessing and channel-selection history must be described separately from source-only model weights.

## Experimental cores from full replicate peak calls

The primary source folder is `revalidation/matched_assay_20261028/symmetric_mapq30/controlled/`.

| Mark | Full replicate source files | Before-mask calls | Paired cores | Cores touching mask |
|---|---|---:|---:|---:|
|H3K4me3|`H3K4me3.SRR1162929_peaks.narrowPeak`; `H3K4me3.SRR1162930_peaks.narrowPeak`|18,972 /18,907|16,841|16,697|
|H3K27me3|`H3K27me3.SRR1162931_peaks.broadPeak`; `H3K27me3.SRR1162932_peaks.broadPeak`|12,606 /15,893|10,278|10,156|

MACS `.xls` headers provide the executed commands, retained tag counts and default duplicate cap. The IP MAPQ30/flag filter and common input are described in `PROVENANCE.md`. BED-style coordinates are zero-based half-open throughout.

For a replicate1 peak a and replicate2 peak b on the same scaffold, define

`o(a,b)=max(0,min(a.end,b.end)−max(a.start,b.start))`.

A pair is eligible if `2o ≥ length(a)` and `2o ≥ length(b)`. Maximum-cardinality one-to-one matching chooses replicate pairs; each core is `[max(starts),min(ends))`. Freshly enumerated qualifying bipartite graphs have **zero vertices with degree>1** in either mark. Thus the independent SciPy matching gives exactly the same core coordinates as the old algorithm without relying on its tie order. Each replicate's peaks and the resulting cores are internally disjoint in the actual inputs.

Drop cores with no eligible bases. Retain partially observable cores as original identities/full widths. Use core∩mask union bases for positive labels and base-pair metrics. Full widths remain relevant only to reciprocal interval criteria. Do not split an original core into several reference identities at mask gaps. The independently rebuilt coordinates match the historical reference arrays exactly; those arrays are comparison targets, not inputs to core construction.

## Gene units, regions, eligibility and labels

Parse `gene` GFF3 features only. GFF `[start1,end1]` becomes BED `[start1−1,end1)`. Assert valid strand and in-reference bounds. Exact duplicate coordinate/strand records would collapse, retaining all IDs; none occur among the30,301 retained-reference genes. Distinct overlapping records remain distinct. The772 genes on sequences absent from the retained FASTA are excluded before region construction. Alternative transcripts are not independent units or additional TSSs.

For g with BED start s, end e and strand:

```
t_g = s        if strand == '+'
t_g = e - 1    if strand == '-'
H3K4me3 primary R_g = [t_g-2000, t_g+2000)
H3K27me3 primary R_g = [s,e)
```

Clip to scaffold bounds, then observe only eligible territory E. Let `B_g=|R_g∩E|`. Keep g if `B_g≥128`, independently of all test labels. Let C be the union of full experimental cores. Label `y_g=1` if `|R_g∩E∩C|≥128`, otherwise0. Bases are union counted, not counted once per overlapping core. Several core fragments may sum to128. There is no required fraction of a gene body covered, and no exclusive core-to-gene assignment. The entire body is the scoring unit, not an assertion of uniform whole-body modification.

Counts: H3K4me3 N29,994/P18,486, H3K27me3 N29,987/P6,364. All outputs for a mark and all control functions use this same ordered unit set. The independent `results/REGIONS.tsv` provides IDs, coordinates, observable bp, labels, positive-overlap bp, positional summaries and proxy composition. Overlapping genes have equal one-unit weight, not weight proportional to length. Their correlated labels must not become inferential biological replicates.

## Prediction and positional scores

Let native eligible bin b have model score `x_cb` and overlap weight `w_gb=|R_g∩bin_b∩E|`. The primary score is `Σ_b w_gb*x_cb/B_g`. Partial boundaries contribute exact covered bases. The sensitivity maximum is `max_{b:w_gb>0} x_cb`. Missing bins are absent, not zero. No model scores, labels or ChIP amplitudes construct the position-only profiles:

`p_b(H3K4me3) = −min_{t∈all retained gene TSSs}|bin_start+63.5−t|`.

`p_b(H3K27me3) = |native bin_b ∩ union(all retained gene bodies)|/128`.

The region controls apply the same weighted mean or maximum to p. Membership uses the **entire native bin**, not the fraction inside an already clipped gene region. This causes edge/length differences in means and almost constant maxima. In the gene-state task, a body-membership maximum is not a rich annotation predictor. H3K4me3 uses the nearest **any** TSS, not a fixed focal-gene template; its mean varies with local annotation geometry and bin phase, even for identical requested widths. Gene/strand orientation affects TSS definition, not the symmetric primary promoter score orientation.

## AP, constant-score reference and averaging

For one output, sort scores descending, group all equal scores, and for each distinct-score group k calculate cumulative positives TP_k and total included observations D_k. With P total positives:

`AP = Σ_k [(TP_k−TP_(k−1))/P] * [TP_k/D_k]`.

All gene units have sample weight1; there is no pooling across outputs, no PR trapezoid and no tie-breaking by coordinates. An undefined no-positive AP should be reported as missing, never invented as zero; all primary/used strata here have positives. The independent implementation agrees with scikit-learn on actual data and deterministic tied-score examples.

Prevalence is `π=P/N`, the exact AP of a constant tied score. For a uniform random permutation of N individually ranked observations with P positives, the exact expected untied AP instead is

`E[AP_random] = P/N + (N−P)/(N*(N−1)) * (H_N−1)`,

where `H_N=Σ_(i=1)^N 1/i`. This follows by conditioning on the positive observation at rank i: the expected number of other positives in the first i−1 places is `(i−1)(P−1)/(N−1)`. The displayed dashed line is π, not this finite expectation. No random simulation or interval-overlap expectation is inferred from π.

For each mark and source group h, average its channel-specific APs: `AP_h=(1/|C_h|)Σ_c AP_c`. Then report `(1/G)Σ_h AP_h`, G15/28. Identical weights apply to every comparator and interval metric. A group mean of metrics differs from AP of averaged scores and from pooling all region-output pairs. Source BioProjects shared between marks do not become independent study counts. Any sampleSD/range describes this output cohort; no independent recipient biological uncertainty is estimated.

## Native-bin percentile selection and interval metrics

For output c with N=1,346,562 eligible bins, compute average-tie ranks r_b, divide by N, and take the linear quantile at `1−q/100`. Select `r_b/N ≥ cutoff`. The independent order-statistic implementation selects all scores ≥ the raw score at sorted zero-based index `ceil((N−1)*(1−q/100))`; this is equivalent and preserves boundary ties. It avoids numerical convex-combination errors when the quantile falls inside an equal-rank plateau.

The same per-channel genome-wide rule is used for q∈{0.1,0.5,1,2,5,10}. Five percent is the fixed displayed illustration. There is no within-gene, within-chromosome, source-group or model-ensemble threshold. Merge selected bins if their starts differ by128; break otherwise. Output calls are disjoint parent intervals fully inside eligible runs. Original raw thresholds, selected-bin counts, tie counts and parent counts are independently reconstructed in `results/CHANNEL_INTERVALS.tsv`.

For predicted parents Q_c and retained original reference cores F:

```
precision_any(c) = #{q in Q_c : exists f in F, overlap(q,f) >= 1}/|Q_c|
recall_any(c)    = #{f in F : exists q in Q_c, overlap(q,f) >= 1}/|F|
```

Overlap means eligible bases. Since each prediction lies wholly inside E, its intersection with an original core already lies inside E. Precision and recall count different identity sets; many-to-many matches are allowed. Under reciprocal50, require one pair with `2*overlap>=length(q)` AND `2*overlap>=length(f)` using full original widths. Several partners cannot combine to meet it. Do not clip parents to annotations or mask fragments before calculating the width criterion.

Base-pair precision is `I/|union Q_c|`, recall `I/|C∩E|`, IoU `I/(|union Q_c|+|C∩E|−I)`. These assess extent separately from interval identities. The output/group averaging procedure is identical to AP. Counts in a group row are channel-average counts and need not be integers; ratios of mean counts are not substituted for mean precision. Reference counts are common for all outputs within a mark.

## Diagnostics, scope and reproducibility boundary

The independent code reproduces the existing quartile×proxy, per-scaffold, ≥80%-coverage and maximum-score checks. Quartile ties remain together; no thresholds are optimized against labels. The proxy arrays are inherited exact-central40mer multiplicity and original-IP MAPQ-start counts, coordinate-bound against the freshly rebuilt mask; their underlying searches/read scans were not rerun. No bin shuffle or extra model evaluation was introduced. Existing alternative windows, reference variants and99-shift distributions are reviewed historical sensitivity evidence, explicitly distinguished from independently rebuilt results.

Audit implementation fixtures detect constant/tied AP, erroneous boundary weights, missing-bin imputation, half-open touching mistakes, many-to-one interval counts, reciprocal-width clipping and loss of percentile boundary ties. A preliminary verifier interpolation arithmetic error affected20 **non-headline** threshold rows; it was detected by exact comparison, preserved under `attempts/`, and corrected using equivalent order statistics. Final independent metrics match all294 original any-overlap channel/threshold rows. No historical calculation was changed to obtain the match.

Freshly hashed checkpoint/FASTA/BWs/peaks and matching source TFRecords establish identity and permit metric reproduction. They do not prove that model inference, raw alignments or donor signal preprocessing are analytically correct. Repeating those upstream computations was outside this CPU-only audit. The released local code has no portable remote input-download contract; retain exact source data or provide a versioned archive before claiming complete public end-to-end reproducibility.

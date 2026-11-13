# Final Fig3c scientific/implementation decision —12November2026

**QUALIFIED GO. Lock the current figure and proceed.** Existing evidence supports a
pilot of zero-shot **gene-associated chromatin-mark annotation/prioritization**.
It does not establish gene-function assignments, exhaustive chromatin-state maps,
precise peak boundaries or distal regulatory attribution. No new scientific
analysis or graphical redesign is required. The necessary qualifications belong
in the caption, Methods and claim wording; most already occur in the frozen legend.

The judgment is not based solely on reproducing a high AP. The experiment retains
positive and negative annotation-defined regions, tests ranking within this
population, uses independently peak-called labels, and has existing position/length/
sequence-ambiguity and scaffold diagnostics. Thus it tests which annotated regions
contain observed marks, beyond merely recognizing that genes/promoters exist.
Controls bound this conclusion to the simple annotation features actually tested;
particularly for H3K27me3, they are not a comprehensive annotation-predictor benchmark.

## Scope and fresh verification

No figure/manuscript/source analysis/prediction was edited and no new model,
threshold, region definition, label criterion or experimental cohort was evaluated.
`code/check.py` imports no historical metric functions. It freshly reads the actual
GFF3 and four full MACS peak files, reconstructs all primary regions, eligible-base
labels and positional scores against the unchanged mask, and compares them with
the retained independent regional arrays. It recomputes all49output APs, the two
macro means, both chosen controls and prevalences, and verifies all6frozen figure
endpoints/labels. All match; maximum scalar difference2.22e-16, tolerance2e-12.
It also checks294regional means (six regions/output) against actual corrected
prediction BigWigs, tolerance1e-10; all pass. All49BWs match recorded upstream
hashes. This is not a new whole-genome prediction/evaluation run.

Existing continuous-correlation per-track results were reaggregated and matched
to their original summary; their signal arrays were **not** reprocessed/recomputed
in this pass. Existing stratification/scaffold/technical results were inspected
with their producing code, not rerun as new experiments. The mask was retained,
not regenerated from FASTA/all51tracks; its construction code and independently
reconstructed prior record were checked. Raw reads, complete inference and training
were not rerun. These boundaries distinguish fresh checks from prior evidence.

Evidence/code/output paths: `EVIDENCE.tsv`; fresh upstream identities:
`results/INPUT_IDENTITIES.tsv`; inspected implementation identities:
`EVIDENCE_IDENTITIES.tsv`. Check details are in `results/CHECK.json` and `README.md`.

## 1. What was actually implemented

Gene features from `Alyrata_384_v2.1.gene.gff3`, paired with the retained v1 reference,
were converted from1-based inclusive to0-based half-open intervals. A plus-strand
TSS is gene start; a minus-strand TSS is gene end−1. H3K4me3 uses
[TSS−2000,TSS+2000), exactly4000bp before clipping. H3K27me3 uses the full annotated
gene span, including introns/UTRs. Bounds are clipped to the scaffold. Transcripts
never multiply observations or supply alternative TSSs. Exact coordinate/strand
duplicates would collapse (none among30,301retained units); distinct overlapping
genes remain separate.772gene features lie outside the retained reference.

The common mask includes1,346,562complete128bp bins on scaffolds1–8
(172,359,936bp): output-bin A/C/G/T only, finite predictions in all49eligible
outputs and finite coverage in both recipient support tracks. Zero signal is
allowed; high observed signal is not an eligibility condition. No explicit repeat
or formal mappability mask is applied. A region needs≥128eligible bp. Regions are
chosen by annotation/coverage, **not by whether MACS finds a peak**. The primary
population is conditional on these annotations and coverage, not the whole genome.

Actual peak calls are MACS3v3.0.1, input-controlled per IP replicate, from
`revalidation/matched_assay_20261028/symmetric_mapq30/controlled/`.
The executed `.xls` headers—not merely a proposed script—record BAM input,
`-g200000000 --nomodel -q0.01`, extension150bp/narrow for H3K4me3 and
extension300bp/`--broad --broad-cutoff0.1` for H3K27me3. The symmetric producer uses
`samtools view -q30 -F3844` on original deduplicated IPs; the shared input was already
high-MAPQ filtered. IP and input have different historical alignment/dedup workflows,
so do not describe all preprocessing as identical. No new peak calling was performed.

Concordant cores are intersections of one-to-one replicate peak pairs with≥50%
reciprocal overlap of both full peaks. Actual eligible matching graphs contain
no competing qualifying partners. Fresh reconstruction matches16,697H3K4me3 and
10,156H3K27me3cores touching eligible territory. These are conservative intersection
cores, not IDR calls or complete broad domains.

For regionR, letB=|R∩eligible| andU be the union of eligible experimental core bases.
The binary label is1 if |R∩U|≥128bp, otherwise0. Multiple core fragments may sum to128;
there is **no minimum fraction of R covered** and no exclusive gene assignment.
A long region can therefore be positive from localized evidence. This label means
“contains qualifying regional mark evidence”, not “every base/whole gene is marked”.
Negative means no qualifying detected evidence, not proven biological absence.

For outputc, score(R)=Σ_b overlap_bp(R,eligible_bin_b)×prediction_cb / B.
The denominator is eligible bases throughout the predefined region, **not only
peak-overlapping bases**, and not all unobservable bases of an incompletely covered
region. Partial bin boundaries receive exact overlap weights; missing bins are not
zero-imputed. Continuous experimental amplitudes never enter AP scores or binary
labels: they enter the finite-coverage mask and a separate descriptive correlation
analysis. MACS uses experimental read enrichment to produce the label evidence.

Each gene-associated region is one equally weighted ranking observation, independent
of its length. AP is non-interpolated Σ(delta_recall×precision), descending scores
with tied scores entering together. It is computed per donor output; metrics are
averaged within mark:BioProject and then equally across BioProjects. No pooling of
region-output pairs or AP of averaged output signals is substituted. Already pooled
donor replicates do not receive extra evaluation weight.

| Mark | Regions/positives | Outputs/groups | ModelAP | Selected positionAP | Prevalence | AP gain |
|---|---:|---:|---:|---:|---:|---:|
|H3K4me3,TSS±2kb|29,994/18,486|17/15|0.8755603|0.6852513|0.6163233|0.1903090|
|H3K27me3,gene bodies|29,987/6,364|32/28|0.6245542|0.2122317|0.2122253|0.4123225|

At a bin midpoint, the H3K4me3 annotation profile is negative distance to the nearest
**any** annotated TSS. Its regional mean varies with neighboring TSS geometry,
coverage and bin phase even for equal-width focal windows. H3K27me3 uses the fraction
of the full native bin covered by the union of gene bodies. Mean and max summaries
were tested on identical populations/labels. The main figure retrospectively displays
the higher-AP summary: H3K4me3mean/H3K27me3max. Profiles were not fitted to labels;
the choice of which summary to display did use their measured AP and must be disclosed.

The H3K27me3max is1for29,906/29,987regions, with81partial-bin exceptions. It is a
near-constant membership null. Its AP exceeds prevalence by only0.00000643512;
0.212equals0.212after display rounding, not in full precision. The dashed reference
is prevalence/exact constant-score AP, not simulated random ranking or the exact
finite-size expected AP of untied random permutations. Current precision is adequate.

## 2. Biological validity: informative but deliberately limited

A fixed minimal overlap label is legitimate for the question “does this predefined
region contain supported mark enrichment?” There is no requirement that this
classification also reconstruct spatial extent. It would be invalid to interpret
the same label as uniform whole-body modification, precise TSS targeting or gene
repression/activation demonstrated experimentally.

Long regions have more opportunities to intersect peaks, while regional means can
dilute focal peaks and favor shorter regions with concentrated signal. Equal region
weights prevent long genes dominating by observation count; they do not eliminate
length-dependent biology/detectability. In these actual labels, H3K27me3positive gene
bodies are shorter in median than negatives (1693vs2049bp), so simple increasing-length
opportunity is not a sufficient explanation. Existing increasing eligible-length
controlAP is0.1844, below prevalence0.2122. That alone would not rule out inverse or
nonlinear length effects; existing length-quartile diagnostics are the stronger
check. Model gains persist within all four length quartiles crossed with the inherited
sequence-ambiguity proxy classes; minimum mean gain over the strongest tested
within-stratum control is0.1857. Residual within-quartile confounding remains possible.

Fresh descriptive inspection of the existing positive labels shows median core
coverage of **79.7% of eligible H3K27me3body bases**;101/6364positives(1.6%) have
<10%eligible-base coverage; minimum2.57%. Thus the rule permits sparse evidence,
but this cohort is not predominantly genes labeled positive from tiny isolated
intersections. This is a label diagnostic, not an alternative cutoff or changed
analysis. H3K4me3positive windows have median17.2%core coverage, consistent with
localized marks inside4kb neighborhoods; the label still concerns the neighborhood.

Existing≥80%-observability sensitivity gives modelAP0.8792/0.6251 versus primary
0.8756/0.6246. Partial coverage is therefore not visibly driving the headline.
The corresponding restricted population differs, so this sensitivity is not an
alternative figure value.

H3K4me3mean positional control is informative; model gain remains within position
quartiles×proxy strata (minimum mean gain0.1456). H3K27me3membership is weak. The
existing diagnostics, not the weak comparator alone, support gene-state ranking
beyond the tested position/length expectations. Do not claim the tested controls
exhaust gene density, GC/composition, conserved architecture, or every technical
covariate. No sequence-feature causal mechanism or architecture-specific benefit
is established.

Most TSS neighborhoods overlap:22,243/29,994regions overlap another; H3K27me3has
331/29,987overlapping bodies in the retained geometry diagnostics. Shared marks can
label several neighboring genes. Counts are annotation units, not independent
biological replicates or uniquely assigned promoters. Descriptive AP is valid on
these units; naïve independent-gene inference would not be.

## 3. Actual tissues, selection and technical limitations

RecipientGSE54727 is MN47young leaves, long days16h/8h at22.5°C, two IP libraries
per mark and one shared inputSRR1162935. Donor matching is broad leaf/vegetative
compatibility, **not exact young-leaf matching**. Track inventory counts:
H3K4me3:3leaf/rosette,13seedling,1mixed stems/leaves of seedlings;
H3K27me3:5leaf/rosette,26seedling,1aerial seedling specimen whose age description
conflicts across metadata fields. Retain that disclosed metadata uncertainty.
The code excludes specified cold/vernalization/humidity treatments, mutants,
engineered/ambiguous lines, dry seed, sperm nuclei and shoot-only samples outside
scope. It does not read target performance to select the present output cohort.
This does not erase earlier recipient-guided selection history or turn this
retrospective benchmark into a blinded/prospective test.

Selection restricts the conclusion to observed, annotation-associated, predominantly
major-scaffold vegetative chromatin. It improves comparability but does not establish
all-tissue/all-scaffold utility. Finite coverage and A/C/G/T remove hard regions;
annotation restriction further changes sequence composition. Existing nonunique40mer
proxy fraction falls from22.1%genomewide to11.6%in TSS regions/7.0%in bodies; original-IP
MAPQ0proxy fractions also decrease. These are detectable composition changes.
Within-region/proxy-stratified gains persist, so removal of difficult regions is not
a complete explanation of ranking. Proxies are not validated mappability maps;
MAPQ0associated predictions are not thereby biologically false.

All15/28source-study groups exceed the selected control; modelAP ranges
0.8484–0.8890 and0.5216–0.6439. Existing scaffold diagnostics retain gains on all8
scaffolds. Outputs are strongly correlated and share the model/recipient labels;
36unique donor BioProjects include7shared across marks. These are descriptive
consistency checks, not43independent recipient validations. One short-read
recipient study and processing-dependent peak detection limit generalizability.
The documented checkpoint transfer uses source-species training; this audit did
not rerun training or genomewide inference and makes no stronger provenance claim.

## 4. Continuous-signal evaluation already exists

Actual producer: annotation-aware `code/analyze.py`, `cached`bin masks and
`weighted_corr`, output`results/BIN_BY_TRACK.tsv`, summarized in`BIN_SUMMARY.tsv`.
The comparison uses eligible native128bp bins touching the **union** of the chosen
annotation regions, counts overlapping annotation territory once, and weights each
bin by eligible bases inside that union. It correlates predictions with the
inherited processed pooled observed-support signal. Spearman is correlation of
rank-transformed signals, with the same base weights; no new profile fitting.

| Existing annotation restriction | Equal-group Pearson | Equal-group Spearman |
|---|---:|---:|
|H3K4me3,TSS±2kb union|0.65035698|0.45907347|
|H3K27me3,gene-body union|0.59722323|0.42880071|

Fresh macro aggregation from original per-output results reproduces all4values.
These were **not** independently recalculated from signal arrays in this pass.
Their source and code are inspected and their identities preserved. They are
already available supporting evidence; no missing continuous-analysis blocker exists.

The observed values are processed pooled coverage (sum/softclip/cap), not
input-subtracted, input-normalized or MAPQ30peak-core labels. Correlations depend
on preprocessing, spatial autocorrelation and common genomic context. They are
not an independent recipient experiment, a calibrated amplitude comparison,
per-gene signal correlation or proof of precise boundaries. They answer a related
spatial-signal question, whereas AP asks which annotated regions contain qualifying
mark evidence. A new continuous-signal analysis is unnecessary for the pilot claim.
These existing descriptive results can remain supplementary without rebuilding3c.

## 5. Current figure and smallest necessary clarification

The frozen standalone c SVG/PNG and renderer were inspected. The six full-precision
endpoints and three-decimal labels match fresh checks. TSS±2kb/gene-body labels,
colors, axes and random references are correct. Profile-generating code explicitly
creates deterministic fictional shapes with no measured amplitude units; the
profiles are not actual loci or input to AP. Their strong visual overlap could
suggest continuous-profile agreement if the caption were omitted. It is acceptable
as a conceptual illustration when the legend explains this; the frozen legend
already says illustrative/not measured loci and AP does not measure continuous
reconstruction or peak-boundary accuracy.

**Graphical changes: NONE.** Retain layout/typography/spacing. Ensure the circulating
caption retains: “Overlaid profiles are conceptual illustrations of the evaluation
regions; AP compares predicted regional means with binary peak-derived labels,
not the illustrated signal overlap.” No new label/arrow/schematic is necessary.
Also retain the near-constant H3K27me3control and prevalence clarification. These
are caption/Methods requirements, not changes made by this audit.

## 6. Manuscript-ready interpretation and essential Methods wording

**Results proposal:**

“To assess cross-species chromatin annotation potential, we tested whether zero-shot
Phytoformer predictions prioritized gene-associated regions containing experimentally
supported histone marks in A.lyrata. Regional mean predictions achieved AP0.876 for
H3K4me3 in TSS±2kb windows and0.625 for H3K27me3 across gene bodies, compared with
the stronger tested positional summaries(AP0.685 and0.212; Fig.3c). Positive
prevalences were0.616 and0.212, respectively. Gains persisted within the tested
position/length and sequence-ambiguity strata. These results support a pilot of
transferred gene-associated chromatin annotation, rather than complete mark-domain
or gene-function reconstruction.”

**Essential Methods clarification:**

“Each annotation-defined region was labeled positive if at least128eligible bp
intersected the union of input-controlled, replicate-concordant peak cores,
irrespective of the fraction of the region covered. Predictions were averaged over
all eligible bases throughout that region, including bases outside peak cores.
Each region had equal weight in non-interpolated AP. Negative labels indicated
absence of qualifying detected enrichment. Donor outputs were broadly matched to
leaf/seedling contexts; the recipient measurements were from young leaves. The
stronger mean/max positional summary was displayed retrospectively; H3K27me3maximum
membership is nearly constant. Metrics were averaged within donor BioProjects and
then equally across groups; one shared model/recipient study precludes treating
these groups as independent biological validation.”

Use MACS`-q0.01`plus broad-cutoff0.1 accurately, rather than implying every broad
region passes the narrower0.01cutoff. Include exact annotations/coordinate rules
and preprocessing details elsewhere in Methods/reproducibility material.

## 7. Decision and stopping rule

**Additional analysis: NONE REQUIRED.** Existing continuous diagnostics and
position/length/proxy/scaffold sensitivities already answer the material questions
for a pilot regional-mark annotation claim. Stronger annotation predictors,
independent recipient tissues/studies, calibrated probabilities and causal/distal
assays would support broader claims, not repair a demonstrated current defect.
Do not initiate another analysis cycle to chase higher metrics.

**Critical concerns:** weak H3K27me3control; retrospective design; nonunique promoter
ownership; recipient detectability/technical composition; one recipient study.
These are real limitations that bound the claim. They do not invalidate the fixed
regional evidence question or demonstrated ranking. A publication-blocking problem
would arise from claiming accurate gene functions, uniform gene-body modification,
precise peak localization, exact tissue matching, independent43-study validation,
or continuous-profile AP. None is necessary for the intended pilot; correct the
wording rather than demand an unrelated assay.

**Final decision: retain the locked Fig3c and move on with the stated caption/Methods
clarifications.** Functional annotation should be described specifically as
chromatin-associated regional annotation, not experimental proof of gene function.
No figure/manuscript/production artifact was modified in this audit.

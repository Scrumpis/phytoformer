**c, Cross-species prioritization of chromatin-associated regions in *Arabidopsis lyrata*.**
Top, average precision(AP) for region-mean Phytoformer predictions of H3K4me3-associated
TSS±2kb neighborhoods and H3K27me3-associated gene bodies. A positive region contains≥128eligible
bp overlapping input-controlled, replicate-concordant experimental peak cores. There are29,994
eligible H3K4me3 regions(18,486positives) and29,987H3K27me3 regions(6,364positives). Position-only
profiles are negative distance from the native-bin midpoint to the nearest annotated gene TSS
(H3K4me3) or the fraction of each native bin inside the annotated gene-body union(H3K27me3),
summarized by region mean or maximum. H3K27me3 maximum membership is nearly constant.
Dashed AP guides show positive prevalence, the conventional random-ranking reference and exact
AP of a constant tied score. AP is calculated per output, averaged within donor assay:BioProject,
then equally across15/28groups(17/32outputs); n denotes eligible regions.

Bottom, the previously evaluated fold enrichment of overlapping top-ranked predicted and measured
128bp bins in95held-out windows(N=84,160bins;10.77Mb), shown for H3K4me3 above H3K27me3.
Predicted and processed replicate-average measured ChIP coverage are independently ranked at
each displayed fraction q. Fold enrichment is `overlap/(n_predicted×n_measured/N)`; the1× guide
is the independent uniform random-set expectation. All17pre-existing fractions are retained,
without smoothing or threshold optimization. These curves use single outputs42/81 previously
selected on separate recipient validation windows; they are not annotation-restricted,
input-controlled peak comparisons or donor-group means. Both sections share the *A.thaliana*
trained model and one recipient young-leaf study(GSE54727), with no recipient-species weight
training. No inferential error bars are shown. These analyses assess region ranking and bin
co-localization, not precise peak-boundary recovery, unique promoter ownership or distal CRE function.

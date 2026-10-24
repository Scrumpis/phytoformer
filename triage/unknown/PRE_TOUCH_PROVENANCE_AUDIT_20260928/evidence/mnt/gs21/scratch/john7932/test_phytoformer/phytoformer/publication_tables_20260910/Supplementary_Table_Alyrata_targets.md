# Canonical A. lyrata experimentally observed target catalog

Canonical target order and all eight original manifest fields retained (index→target_index, genome→source_genome_index, file→source_bigwig, clip_soft→soft_clip). Assay is derived only from the description prefix, with ChIP capitalization normalized. Descriptions are otherwise verbatim. source_genome_index is a pipeline field, not a genome-assembly or chromosome identifier. Separate tissue, strand, experiment-accession and replicate-accession fields are not supplied by this manifest and have not been invented. Exactly two observed ChIP tracks (H3K27me3, H3K4me3), both used by final Figure 3. There are no additional observed tracks in this canonical dataset. Its 176 prediction channels are A. thaliana model outputs, not 176 A. lyrata experimental targets. Target preprocessing is sum/scale1/softclip192. observed_reader_sum_stat=mean reads pretransformed 128-bp BigWig bins without summing them a second time; it does not redefine target aggregation. The observed manifest also records pre-pooling FP16 quantization, FP32 pooling and post-softclip extreme-quantile capping; these fields are retained explicitly.

| target_index | identifier | assay | histone_mark | description | sum_stat | scale | soft_clip | observed_reader_sum_stat |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | SRR1162931_avg2 | ChIP | H3K27me3 | CHIP:Al_H3K27me3_rep1 MN47 H3K27me3 (Millipore, 07-449, lot.#DAM1514011) young leaves \| 16h light/8h dark \| 22.5°C | sum | 1 | 192 | mean |
| 1 | SRR1162929_avg2 | ChIP | H3K4me3 | CHIP:Al_H3K4me3_rep1 MN47 H3K4me3 (Millipore, CS200580, lot.#NG1588301) young leaves \| 16h light/8h dark \| 22.5°C | sum | 1 | 192 | mean |

Rows: 2. Complete, unrounded data are in the adjacent TSV and CSV.

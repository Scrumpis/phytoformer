# Canonical A. thaliana regulatory target catalog

Canonical target order and all eight original manifest fields retained (index→target_index, genome→source_genome_index, file→source_bigwig, clip_soft→soft_clip). Assay is derived only from the description prefix, with ChIP capitalization normalized. Descriptions are otherwise verbatim. source_genome_index is a pipeline field, not a genome-assembly or chromosome identifier. Separate tissue, strand, experiment-accession and replicate-accession fields are not supplied by this manifest and have not been invented. Dataset dataset_403c3e65774b1253; TAIR10. ATAC=64, ChIP=109, CAGE=3; sum, scale1, soft clips256/608/64 respectively.

| target_index | identifier | assay | description | sum_stat | scale | soft_clip |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | SRR31357441_avg2 | ChIP | CHIP:H3K36me3:seedling (14d) | sum | 1 | 608 |
| 1 | SRR31357461_avg2 | ChIP | CHIP:H3K27ac:seedling (14d) | sum | 1 | 608 |
| 2 | SRR31357470_avg2 | ChIP | CHIP:H3K36me3:seedling | sum | 1 | 608 |
| 3 | SRR28566021_avg2 | ChIP | CHIP:H2AZ:rosette_leaf (3rd-4th pair) 16_8h 20C | sum | 1 | 608 |
| 4 | SRR27441436_avg2 | ATAC | ATAC:seedling (14d) 10_14h 22C 3d_strat_4C cold_white_light_120umolm_2s_1 | sum | 1 | 256 |
| 5 | SRR24717967_avg3 | ChIP | CHIP:H3K27me3:seedling (7d) 8_16h 22C ZT0 | sum | 1 | 608 |
| 6 | SRR23350414_avg2 | ChIP | CHIP:H3K9ac:endosperm | sum | 1 | 608 |
| 7 | SRR22253154_avg2 | ChIP | CHIP:H2AZ:seedling | sum | 1 | 608 |
| 8 | SRR21449906_avg3 | ChIP | CHIP:H3K4me3:leaf (14d) 6h_4C_then_18h_21C_4xeach_then_6h_0C | sum | 1 | 608 |
| 9 | SRR21449910_avg3 | ChIP | CHIP:H3K4me3:leaf (14d) 6h_4C_then_18h_21C_4xeach_then_6h_0C | sum | 1 | 608 |

Rows: 176. Complete, unrounded data are in the adjacent TSV and CSV.

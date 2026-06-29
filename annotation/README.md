# Cis-Regulatory Element Annotation from Predicted BigWigs
***THIS METHOD IS FOR ANALYSIS AND PROOF OF CONCEPT, NOT A BENCHMARKED ANNOTATION TOOL***  

## True peak retreival from prediction statistics
```
python regulatory_retrieval_metrics.py \
--pred-bw /mnt/gs21/scratch/john7932/enformer/alyrata/zero_shot/predictions/SRR29564189_avg2.pred.bin128.bw \
--true-bw /mnt/gs21/scratch/john7932/enformer/alyrata/preprocess/averaged_bws/SRR1162929_avg2.dedup.bw \
--out-prefix H3K4me3_genome_top0.01_retrieval \
--bin-size 128 --peak-quantile 0.0001 --scale rank --write-bed
```
Run the wrapper for many comparisons, such as to build line plots of fold enrichment x peak threshold.

## Annotation Experimental
### Alyrata Track0
Best Athaliana track (81) from zero-shot  
Preds
```
python bw2cre.py --bigwig /mnt/gs21/scratch/john7932/enformer/alyrata/zero_shot/predictions/SRR25249657_avg2.pred.bin128.bw \
--assay chip --antibody H3K27me3 --track-label H3K27me3_seedling_2d-4Cstrat_23C_16-8h --out-gff alyrata_track0_pred_annotation.gff --mode region
```
True
```
python bw2cre.py --bigwig /mnt/gs21/scratch/john7932/enformer/alyrata/preprocess/averaged_bws/SRR1162931_avg2.dedup.bw \
--assay chip --antibody H3K27me3 --track-label H3K27me3_young-leaf_16-8h_22.5C --out-gff alyrata_track0_true_annotation.gff --mode region
```
  
### Alyrata Track1
Best Athaliana track (48) from zero-shot  
Preds
```
python bw2cre.py --bigwig /mnt/gs21/scratch/john7932/enformer/alyrata/zero_shot/predictions/SRR27927418_avg2.pred.bin128.bw \
--assay chip --antibody H3K27me3 --track-label H3K4me3_21d-seedling_3d-4C_20C --out-gff alyrata_track1_pred_annotation.gff --mode region
```
True
```
python bw2cre.py --bigwig /mnt/gs21/scratch/john7932/enformer/alyrata/preprocess/averaged_bws/SRR1162929_avg2.dedup.bw \
--assay chip --antibody H3K4me3 --track-label H3K4me3_young-leaf_16-8h_22.5C --out-gff alyrata_track1_true_annotation.gff --mode region
```

## Venn Diagram
Alyrata track0
```
python venn_gff_overlap.py --gffA alyrata_track0_pred_annotation.gff --labelA Predicted --gffB alyrata_track0_true_annotation.gff --labelB Targets --min-overlap-bp 1 --out alyrata0_venn_pred_vs_true.png --out-tsv alyrata0_venn_clusters.tsv
```
Alyrata track1
```
python venn_gff_overlap.py --gffA alyrata_track1_pred_annotation.gff --labelA Predicted \
--gffB alyrata_track1_true_annotation.gff --labelB Targets --min-overlap-bp 1 \
--out alyrata1_venn_pred_vs_true.png --out-tsv alyrata1_venn_clusters.tsv
```

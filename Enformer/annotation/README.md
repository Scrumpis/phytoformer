# Cis-Regulatory Element Annotation from Predicted BigWigs
Alyrata Track0 - Best Athaliana track (81) from zero-shot
```
python bw2cre.py --bigwig /mnt/gs21/scratch/john7932/enformer/alyrata/preprocess/averaged_bws/SRR1162931_avg2.dedup.bw \
--assay chip --antibody H3K27me3 --track-label H3K27me3_seedling_2d-4Cstrat_23C_16-8h --out-gff alyrata_track0_annotation.gff
```

Alyrata Track1 - Best Athaliana track (48) from zero-shot
```
python bw2cre.py --bigwig /mnt/gs21/scratch/john7932/enformer/alyrata/preprocess/averaged_bws/SRR1162929_avg2.dedup.bw \
--assay chip --antibody H3K4me3 --track-label H3K4me3_21d-seedling_3d-4C_20C --out-gff alyrata_track1_annotation.gff
```

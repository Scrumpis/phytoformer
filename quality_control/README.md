# Put all quality control scripts in here


## multi_busco_slurm.sh
Container Image Install:
```singularity pull busco_v5.8.2_cv1.sif docker://ezlabgva/busco:v5.8.2_cv1```

Lineage DB Install: (had corrupt DBs from native busco download command)
Got lineages from https://busco-data.ezlab.org/v5/data/lineages/
```
wget https://busco-data.ezlab.org/v5/data/lineages/embryophyta_odb10.2024-01-08.tar.gz
tar -xvzf embryophyta_odb10.2024-01-08.tar.gz
wget https://busco-data.ezlab.org/v5/data/lineages/poales_odb10.2024-01-08.tar.gz
tar -xvzf poales_odb10.2024-01-08.tar.gz
wget https://busco-data.ezlab.org/v5/data/lineages/eudicots_odb10.2024-01-08.tar.gz
tar -xvzf eudicots_odb10.2024-01-08.tar.gz
```

# Working dbs: embryophyta, poales, eudicots

Input TSV file of file names (fofn):
```
Chenopodium_album	/mnt/gs21/scratch/john7932/whatsaweed/quality_test5/data/Chenopodium_album/Chenopodium_album.genome_v2.fasta
Amaranthus_hypocondriacus	/mnt/gs21/scratch/john7932/whatsaweed/ncbi_downloads_script/Amaranthus_hypocondriacus/ncbi_dataset/data/GCA_000753965.2/GCA_000753
965.2_IBAB_Ahyp_2.0_genomic.fna
Beta_vulgaris	/mnt/gs21/scratch/john7932/whatsaweed/ncbi_downloads_script/Beta_vulgaris/ncbi_dataset/data/GCF_026745355.1/GCF_026745355.1_EL10.2_genomic.fna
Helianthus_annuus	/mnt/gs21/scratch/john7932/whatsaweed/ncbi_downloads_script/Helianthus_annuus/ncbi_dataset/data/GCF_002127325.2/GCF_002127325.2_HanXRQr2.0
-SUNRISE_genomic.fna
```

Run:
```
./busco_slurm.sh /mnt/ufs18/rs-028/Weed_lab/software/testing/busco/updated.test_fofn.tsv /mnt/ufs18/rs-028/Weed_lab/software/testing/busco /mnt/ufs18/rs-028/Weed_lab/software/databases/busco_downloads/lineages/eudicots_odb10 genome /mnt/ufs18/rs-028/Weed_lab/software/singularity/busco_v5.8.2_cv1.sif
```

# Put all quality control scripts in here
The fofn is recyclable for all scripts. If you start with NCBI, it will update the accession numbers in the fofn so it is pipeable directly into QUAST or BUSCO.  

## ncbi_download_slurm.sh
Downloads genomes from NCBI if an accession number exists in column two of input TSV. Updates TSV accession numbers to full local paths in output.  

Container Image Install:  
```singularity pull ncbi_cli.sif docker://biocontainers/ncbi-datasets-cli:16.22.1_cv1```

Input TSV (scientific_name, ncbi_accession_number OR /path/to/local_assembly.fasta) file of file names (fofn):
```
Chenopodium_album	/mnt/gs21/scratch/john7932/whatsaweed/quality_test5/data/Chenopodium_album
Amaranthus_hypocondriacus	GCA_000753965.2
Beta_vulgaris	GCF_026745355.1
Helianthus_annuus	GCF_002127325.2
```

Run:  
Usage: ./ncbi_download_slurm.sh <fofn.tsv> [out_dir] [container]
```
./ncbi_download_slurm.sh /mnt/gs21/scratch/john7932/whatsaweed/ncbi_downloads_script/test_fofn.tsv /mnt/gs21/scratch/john7932/whatsaweed/ncbi_downloads_script /mnt/ufs18/rs-028/Weed_lab/software/singularity/ncbi_cli.sif
```

  
## quast_slurm.sh
Submits a QUAST (N50, L50, etc.) SLURM run for each line in the input TSV.  
Downloads genomes from NCBI if an accession number exists in column two of input TSV. Updates TSV accession numbers to full local paths in output.  

Container Image Install:  
```singularity pull quast_v5.0.2.sif docker://staphb/quast/QUAST:v5.0.2```

Input TSV (scientific_name, path/to/assembly.fasta) file of file names (fofn):
```
Chenopodium_album	/mnt/gs21/scratch/john7932/whatsaweed/quality_test5/data/Chenopodium_album/Chenopodium_album.genome_v2.fasta
Amaranthus_hypocondriacus	/mnt/gs21/scratch/john7932/whatsaweed/ncbi_downloads_script/Amaranthus_hypocondriacus/ncbi_dataset/data/GCA_000753965.2/GCA_000753
965.2_IBAB_Ahyp_2.0_genomic.fna
Beta_vulgaris	/mnt/gs21/scratch/john7932/whatsaweed/ncbi_downloads_script/Beta_vulgaris/ncbi_dataset/data/GCF_026745355.1/GCF_026745355.1_EL10.2_genomic.fna
Helianthus_annuus	/mnt/gs21/scratch/john7932/whatsaweed/ncbi_downloads_script/Helianthus_annuus/ncbi_dataset/data/GCF_002127325.2/GCF_002127325.2_HanXRQr2.0
-SUNRISE_genomic.fna
```

Run:  
Usage: ./quast_slurm.sh <fofn.tsv> [out_dir] [container]  
```
./quast_slurm.sh /path/to/fofn.tsv /path/to/output_dir /path/to/quast_5.0.2.sif
```

    
  
## multi_busco_slurm.sh
Submits a BUSCO SLURM run for each line in the input TSV.  
  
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

Input TSV (scientific_name, path/to/data) file of file names (fofn):
```
Chenopodium_album	/mnt/gs21/scratch/john7932/whatsaweed/quality_test5/data/Chenopodium_album/Chenopodium_album.genome_v2.fasta
Amaranthus_hypocondriacus	/mnt/gs21/scratch/john7932/whatsaweed/ncbi_downloads_script/Amaranthus_hypocondriacus/ncbi_dataset/data/GCA_000753965.2/GCA_000753
965.2_IBAB_Ahyp_2.0_genomic.fna
Beta_vulgaris	/mnt/gs21/scratch/john7932/whatsaweed/ncbi_downloads_script/Beta_vulgaris/ncbi_dataset/data/GCF_026745355.1/GCF_026745355.1_EL10.2_genomic.fna
Helianthus_annuus	/mnt/gs21/scratch/john7932/whatsaweed/ncbi_downloads_script/Helianthus_annuus/ncbi_dataset/data/GCF_002127325.2/GCF_002127325.2_HanXRQr2.0
-SUNRISE_genomic.fna
```

Run:  
Usage: ./busco_slurm.sh <fofn.tsv> [out_dir] [lineage] [mode] [container]
```
./busco_slurm.sh /mnt/ufs18/rs-028/Weed_lab/software/testing/busco/updated.test_fofn.tsv /mnt/ufs18/rs-028/Weed_lab/software/testing/busco /mnt/ufs18/rs-028/Weed_lab/software/databases/busco_downloads/lineages/eudicots_odb10 genome /mnt/ufs18/rs-028/Weed_lab/software/singularity/busco_v5.8.2_cv1.sif
```

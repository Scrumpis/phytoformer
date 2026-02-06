# Preprocessing NCBI SRR and GEO associated data

If using public data, consider finding a genome until after collecting and manually curating metadata if you want assembly genotype to match genotype with highest ATAC and ChIP abundance, if known.
For Athaliana, we just grabbed TAIR10 from the beginning, knowing Col-0 would have sufficient data. download the reference genome and gaps.gff/.txt (used with Athaliana, do not expect to be available for non-model genomes) if needed.  
Pull ncbi_cli from Dockerhub
```
singularity pull ncbi_cli.sif docker://biocontainers/ncbi-datasets-cli:16.22.1_cv1
```
Download genome from NCBI
```
singularity exec --cleanenv ../athaliana/singularity/ncbi_cli.sif \
datasets download genome accession GCF_020379485.1 \
--include genome,gff3 --no-progressbar
unzip ncbi_dataset.zip
rm -r ncbi_dataset.zip
```

Optional Genome QC scripts
- BUSCO
- QUAST
- LAI? Requires time consuming EDTA run

Ensure short chromosome names, especially for public FASTA and GFF3 files. Make sure FASTA and GFF3 chr names match. The below trims all headers at the first space present in each header (```>NC_063434.1 Brassica napus cultivar...``` becomes ```>NC_063434.1```). In this example, GFF3 chr names matched FASTA post-trim.
```
awk ' 
  /^>/ {
    split($0,a," ");
    print a[1];
    next
  }
  { print }
' GCF_020379485.1_Da-Ae_genomic.fna > GCF_020379485.1_Da-Ae_genomic_cleaned.fasta
```


## Basenji Preprocessing
	1. Download metadata (BASH and R script)
		a. could automate from metadata, grep and awk ATAC beyond 2023 publish data or something
			i. This should be separate filter step. Get metadata first, then from there pull filter out all SRAs you want
				1) ATAC, DNAse, etc. and the columns desired like tissue and genotype or anything needed for targets.txt (index, genome, identifier, file, clip, scale, sum_stat, description)
					a) 0
	2. Download SRAs
	3. Clean raw data (trim adapters and other QC)
		a. Multiple options for if ATAC or if ChIP? (I don't think needed)
		b. Expects chr as chromosome prefix (Where? Does capitalization matter? Might want to add a chr rename script for the beginning
	4. BowTie2 alignment with very sensitive parameters
	5. Distribute multimapped reads and estimate genomic coverage with bam_cov.py
	6. Divide data into train/validation/test and bin with basenji_data.py

### Pull containers
Entrez?
```
```
Basenji preprocess - check if we have R in here for GSM_metadata.R, if not, make image with Entrez and GSM R dependencies, unless entrez has a container already
```
singularity pull basenji-preprocess.sif docker://scrumpis/basenji-preprocess:latest
```
SRA toolkit
```
sratoolkit_3.2.1.sif
```

### Pull SRA metadata
Entrez was installed locally using curl (NCBI instructions), although this could be done with conda or a container (find container or make one)
```
esearch -db sra -query 'Arabidopsis thaliana[orgn] AND (ATAC-seq OR DNase-seq OR ChIP-Seq OR CAGE)' | efetch -format runinfo > arabidopsis_epigenomics.csv
```
  
### Pull GSM metadata
The SRA metadata is mostly sufficient, however, important information such as genotype, tissue type, growth stage, etc. appear to only be contained on GEO. Unfortunately, entrez appears to be incapable of pulling this data unless it is from one of the curated GEO datasets, which this data is not.    
GEOquery library in R was used for GEO (GSM) metadata extraction. Just change input file, working directory, and output file and run the script.

### Filter_metadata.py
Metadata were filtered to only include non-mutant, reference genotype (Col-0, MN47, Nipponbare), relevant ChIP, and non-input datasets.  
***Note: filter_metadata_v2.py does not have the same output as v1 with Athaliana. But V1 only works with Athaliana, not lyrata. It appears to have filtered more in v2 than v1. Need to make sure v2 gets same 176 tracks, or more, in the end before overwriting v1.*** - this is maybe not that important as we did manual filtering too for Athaliana and there was plenty of data. This script is meant to speed up filtering, but manual curation is still required.
```
singularity exec ../athaliana/singularity/basenji-preprocess.sif python3 filter_metadata_v2.py \
--input arabidopsis_lyrata_epigenomics_with_geo.tsv --output filtered_metadata.tsv \
--chip-keywords "myc2","h3k27ac","h3k4me3","h3k36me3","ctcf","h3k27me3","h3k4me1","h3k79me2","h2az","h3k9ac"
```
Athaliana (different output than v1, need to check)
```
singularity exec ../singularity/basenji-preprocess.sif python3 ../scripts/filter_metadata_v2.py --input arabidopsis_epigenomics_with_geo.tsv --output test_filtered_metadata.tsv --chip-keywords "myc2","h3k27ac","h3k4me3","h3k36me3","ctcf","h3k27me3","h3k4me1","h3k79me2","h2az","h3k9ac" --required-genotypes "col0","col-0","columbia","columbia-0","columbia0","wildtype (col-0)","wildtype","wild type","wild-type","wt"
```
Brassica napus
```
singularity exec ../singularity/basenji-preprocess.sif python3 ../scripts/filter_metadata_v2.py --input brassica_napus_epigenomics_with_geo.tsv --output brassica_napus_filtered_metadata.tsv --chip-keywords "myc2","h3k27ac","h3k4me3","h3k36me3","ctcf","h3k27me3","h3k4me1","h3k79me2","h2az","h3k9ac"
```

### Download SRRs
SRAs and their associated FASTQs were downloaded with the below command using the filtered metadata.  
```
singularity exec /mnt/gs21/scratch/john7932/enformer/athaliana/singularity/sratoolkit_3.2.1.sif ./fastq_sra_download.sh -l filtered_metadata.tsv
```

### Trim and QC FASTQs
Run one level up from SRRs  
Check parallelization. Currently gives 4 threads per job, so need multiple of 4 for multithreading (I think), so 80 threads gives 20 SRRs running at a time.
```
singularity exec ../athaliana/singularity/basenji-preprocess.sif ./fastq_trim_qc.sh -l filtered_metadata.tsv -s -o .
```
  
### Align FASTQs to Reference Genome
```
sbatch align_dedup.sb
```

### Create BigWigs with bam_cov.py
```
sbatch bam_cov.sb --tsv /mnt/gs21/scratch/john7932/enformer/alyrata/filtered_metadata.tsv
```
  
### Group replicates

**This should be combined with the filtered metadata up front. Otherwise, we end up with a bunch of data we preprocessed for no reason when we find out we don't have the reps we need to average or whatever. It should be an optional, recommended step, however, if a species only has a single dataset with no reps, it should be able to be used with caution. Get the painful metadata manual curation done upfront so the rest is automated with as little unnecessary computation as possible. We will have group numbers early but they won't be used until the average bw step. Also, remove the whole manual column update thing. We have just been manually updating group number. It doesn't have to be sequential from one, reps just need to have the same group number of any integer**

To get a fuller and closer to the true average signal per track (condition, tissue, etc.), technical replicates were grouped and averaged.
Usage: python3 group_by_geotitle.py input.tsv (filtered_metadata.tsv, replicate_groups_to_curate_manual.tsv, etc.) output.tsv path/to/SRR_ID/SRR_ID.dedup.bw
This script automatically groups rows of replicates from ```filtered_metadata.tsv``` based on the presence of rep1, replicate 1, etc. and matching basenames (e.g., Al_H3K27me3_rep1 & Al_H3K27me3_rep2) and assigns them a ```Group_ID``` in column 1. The initial run will also append a final column called ```Manual``` containing only NA values. The user can then look over the automated grouping in the output .tsv and if any groups are missed or incorrect, the user can manually replace NA with the next numerical value proceeding the last called group - for instance, if the rows containing Al_H3K27me3_rep1 & Al_H3K27me3_rep2 were not assigned a ```Group_ID``` but you know they are reps, if the last group to be called automatically was 54, change both of their ```Manual``` values to 55. Afterwards, rerun the ```group_by_geotitle.py``` command using the manually updated .tsv as input to update ```Group_ID``` values with the ```Manual``` values. You can also remove SRRs from further preprocessing by making their ```Manual``` value "x". If no manual adjustments are required, you can skip these manual updates and rerunning the script.
```
singularity exec ../athaliana/singularity/basenji-preprocess.sif python3 ../DL_CRE/preprocess/scripts/group_by_geotitle.py populus_trichocarpa_filtered_metadata.tsv .
```

### Average Replicate BigWigs into a Single BigWig
```
singularity exec ../athaliana/singularity/basenji-preprocess.sif python3 avg_bw_groups.py --tsv replicate_groups_to_curate.tsv --dir .
```
  
### Generate targets.txt
Change genome index based on species: 0 = human, 1 = mouse, 2 = A. thaliana, 3 = Rice eventually, so 4 would be a new genome for fine-tuning (for now its 3)?
```
singularity exec ../singularity/basenji-preprocess.sif python3 ../scripts/make_targets.py --tsv ../data/filtered_metadata_trim.tsv --out tair10_targets.txt
singularity exec ../../athaliana/singularity/basenji-preprocess.sif python3 make_targets.py --tsv averaged_bws/averaged_metadata.tsv --out alyrata_targets.txt --use_raw_paths
```
### Generate TensorFlow Records (TFRs)
Run basenji_data.py to generate tfrs
```
```

### Notes to implement:  
- Make sure if using scaffolds that they have good coverage. Scaffs 1-15 Alyrata, 9-15 no alignments, used 1-8. Use scaffs which are close to chr level.
- Add entrez, SRA, and GEO_meta.R dependencies to Docker image

### Other notes:
- Do we need to add frip, nsc, rsc scores or anything for alignment qc? Do we filter by read QC? All Athaliana were decent when I manually looked over so I skipped filtering. Garbage in garbage out though.
- We generated a bed file of unmappable gaps just using assembly gaps file from NCBI for TAIR10 and grabbed coords for all =>1000, however I see a unmappable_bed.py script on basenji github I should maybe checkout. This takes in a mappability big wig, so need to find out what that is too.
- basenji_data_read.py - applied very small patch so that during clipping, values are converted first to float 32 instead of float16 to avoid np.percentiles unable to handle large values.

# Preprocessing NCBI SRR and GEO associated data
Before getting regulomic data, download the reference genome and gaps.gff/.txt, use rename_chrs.py if needed.  

Do we need to add frip, nsc, rsc scores or anything for alignment qc?  
   
Download metadata as is with BASH and R broad filtering, since harder to do so through NCBI CLI, then have script to filter out SRRs by some given constraints, such as column blah = ATAC, DNAse, CAGE, etc., case-insensitive, and at the end filter any which of NAs in any of the required columns
Then we will have list of SRRs to download, align, etc. and not waste time or resources. QC filtering step on the fastqs. I think the current script does this for all SRR dirs it downloads and then outputs the summary.tsv one level above them all. If I remember right, fastqc would need a little extra to get in there, but probably would be good. Like I think we have to unzip the dir it makes, then grab the values from the file within the unzipped dir. Then from summary.tsv we can further filter based on quality. We may want to pause here for users to manually look over the output SRR list with quality scores and basenji required metadata. If it is not too much processing power to have a bigger metadatafile, we could also take the input sra_geo_metadata.tsv, filter for only rows which make the cut after QC, then append their QC scores to their metadata row by SRR number. 

We generated a bed file of unmappable gaps just using assembly gaps file from NCBI for TAIR10 and grabbed coords for all =>1000, however I see a unmappable_bed.py script on basenji github I should maybe checkout. This takes in a mappability big wig, so need to find out what that is too.

Align any fastqs which make the cut with bowtie2. Then we can use add_nh.py for the NH: tags, before sending through bam_cov.py. Then generate targets.txt file using SRR list with metadata using write_targetstxt.py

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
Divide data into train/validation/test and bin with basenji_data.py


1. get reference genome and gaps file (if available) > rename_chrs.py (optional) - Not part of wrappers



Basenji Preprocessing:
basenji_data_read.py - applied very small patch so that during clipping, values are converted first to float 32 instead of float16 to avoid np.percentiles unable to handle large values.

### Pull containers
```
singularity pull basenji-preprocess.sif docker://scrumpis/basenji-preprocess:latest
```

### Pull SRA metadata
***I don't think Entrez is in either container currently***  
Entrez was installed locally using curl (NCBI instructions), although this could be done with conda or a container (find container or make one)
```
esearch -db sra -query 'Arabidopsis thaliana[orgn] AND (ATAC-seq OR DNase-seq OR ChIP-Seq OR CAGE)' | efetch -format runinfo > arabidopsis_epigenomics.csv
```
  
### Pull GSM metadata
The SRA metadata is mostly sufficient, however, important information such as genotype, tissue type, growth stage, etc. appear to only be contained on GEO. Unfortunately, entrez appears to be incapable of pulling this data unless it is from one of the curated GEO datasets, which this data is not.    
GEOquery library in R was used for GEO (GSM) metadata extraction. Just change input file, working directory, and output file and run the script.
R and dependencies are not in Dockerfile either
  
Filter_metadata.py could optionally be combined GEOmetadata.R to reduce steps, but we need the metadata first to filter.
  
### Filter_metadata.py
Metadata were filtered to only include non-mutant, reference genotype (Col-0, MN47, Nipponbare), relevant ChIP, and non-input datasets.  
***Note: filter_metadata_v2.py does not have the same output as v1 with Athaliana. But V1 only works with Athaliana, not lyrata. It appears to have filtered more in v2 than v1. Need to make sure v2 gets same 176 tracks, or more, in the end before overwriting v1.***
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
To get a fuller and closer to the true average signal per track (condition, tissue, etc.), replicates were grouped and averaged.
Usage: python3 group_by_geotitle.py input.tsv (filtered_metadata.tsv, replicate_groups_to_curate_manual.tsv, etc.) output.tsv path/to/SRR_ID/SRR_ID.dedup.bw
```
singularity exec ../athaliana/singularity/basenji-preprocess.sif python3 group_by_geotitle.py filtered_metadata.tsv /mnt/gs21/scratch/john7932/enformer/alyrata/
```
This script automatically groups rows of replicates from ```filtered_metadata.tsv``` based on the presence of rep1, replicate 1, etc. and matching basenames (e.g., Al_H3K27me3_rep1 & Al_H3K27me3_rep2) and assigns them a ```Group_ID``` in column 1. The initial run will also append a final column called ```Manual``` containing only NA values. The user can then look over the automated grouping in the output .tsv and if any groups are missed or incorrect, the user can manually replace NA with the next numerical value proceeding the last called group - for instance, if the rows containing Al_H3K27me3_rep1 & Al_H3K27me3_rep2 were not assigned a ```Group_ID``` but you know they are reps, if the last group to be called automatically was 54, change both of their ```Manual``` values to 55. Afterwards, rerun the ```group_by_geotitle.py``` command using the manually updated .tsv as input to update ```Group_ID``` values with the ```Manual``` values. You can also remove SRRs from further preprocessing by making their ```Manual``` value "x". If no manual adjustments are required, you can skip these manual updates and rerunning the script.
```
singularity exec ../athaliana/singularity/basenji-preprocess.sif python3 group_by_geotitle.py replicate_groups_to_curate.tsv /mnt/gs21/scratch/john7932/enformer/alyrata/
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


### Notes to implement:  
- Make sure if using scaffolds that they have good coverage. Scaffs 1-15 Alyrata, 9-15 no alignments, used 1-8. Use scaffs which are close to chr level.
- Add entrez, SRA, and GEO_meta.R dependencies to Docker image

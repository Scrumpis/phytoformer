# Preprocessing NCBI SRR and GEO associated data
For convenience, _A. thaliana_ Enformer-style BigWigs are available at https://huggingface.co/datasets/Scrumpis/phytoformer_athaliana_bws.


## Download and Pre-process Reference Genome
- If using public data, consider finding a genome after collecting and manually curating metadata if you want assembly genotype to match genotype with highest ATAC, ChIP, etc. abundance.  
- For _A. thaliana_, we grabbed TAIR10 from the beginning, knowing Col-0 would have sufficient data. Download the reference genome and gaps.gff/.txt (optional; used with _A. thaliana_, not _A. lyrata_).   
  
**Pull ncbi_cli from Dockerhub:**
```
singularity pull ncbi_cli.sif docker://biocontainers/ncbi-datasets-cli:16.22.1_cv1
```
**Download genome from NCBI:**
```
singularity exec --cleanenv ../athaliana/singularity/ncbi_cli.sif \
datasets download genome accession GCF_020379485.1 \
--include genome,gff3 --no-progressbar
unzip ncbi_dataset.zip
rm -r ncbi_dataset.zip
```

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
	1. Download metadata
	2. Download SRAs
	3. Clean raw data (trim adapters and other QC)
	4. BowTie2 alignment with very sensitive parameters
	5. Distribute multimapped reads and estimate genomic coverage with bam_cov.py
	6. Average technical replicates into a single BigWig file
	7. Make targets.txt
	8. Divide data into train/validation/test and generate TensorFlow Record files with basenji_data.py

### Pull SRA metadata with Entrez
Entrez was installed locally using curl (NCBI instructions), although this could be done with conda or a container (find container or make one)  
***Note: May not find all data. For species with limited data, consider searching on GEO or similar website yourself***  
  
**Pull Entrez container image:**
```
singularity pull ncbi_entrez_direct.sif docker://biocontainers/ncbi-entrez-direct:v10.9.20190219ds-1b10-deb_cv1
```
**Run Entrez:**
```
esearch -db sra -query 'Arabidopsis thaliana[orgn] AND (ATAC-seq OR DNase-seq OR ChIP-Seq OR CAGE)' | efetch -format runinfo > arabidopsis_epigenomics.csv
```
  
### Pull GSM metadata with GEOquery
Download biological metadata (genotype, tissue type, growth stage, etc.) from GEO and append to Entrez metadata.  
**Pull GEOquery container image:**
```
singularity pull geoquery.sif docker://scrumpis/geoquery:latest
```
**Run GEOquery:**
```
singularity exec geoquery.sif Rscript GEO_metadata.R \
--input arabidopsis_epigenomics.csv --output arabidopsis_epigenomics_with_geo.tsv
```

### Filter_metadata.py
Metadata were filtered to only include non-mutant, reference genotype (Col-0, MN47, Nipponbare), relevant ChIP, and non-input datasets.  
***Note: This script is meant to get a rough pass with filters on species with lots of data, like A. thaliana, and manual curation is still required. For species with limited data, consider manually curating only.***  
  
**Pull basenji-preprocess container image:**
```
singularity pull basenji-preprocess.sif docker://scrumpis/basenji-preprocess:latest
```
**Run filter_metadata.py:**  
_A. thaliana_:
```
singularity exec basenji-preprocess.sif \
python3 phytoformer/preprocess/scripts/filter_metadata.py \
--input arabidopsis_epigenomics_with_geo.tsv \
--output filtered_metadata.tsv \
--chip-keywords "myc2","h3k27ac","h3k4me3","h3k36me3",\
"ctcf","h3k27me3","h3k4me1","h3k79me2","h2az","h3k9ac" \
--required-genotypes "col0","col-0","columbia",\
"columbia-0","columbia0","wildtype (col-0)",\
"wildtype","wild type","wild-type","wt"
```
_A. lyrata_:
```
singularity exec basenji-preprocess.sif \
python3 phytoformer/preprocess/scripts/filter_metadata.py \
--input arabidopsis_lyrata_epigenomics_with_geo.tsv --output alyrata_filtered_metadata.tsv \
--chip-keywords "myc2","h3k27ac","h3k4me3","h3k36me3","ctcf","h3k27me3","h3k4me1","h3k79me2","h2az","h3k9ac"
```

### Download SRRs
- SRAs and their associated FASTQs were downloaded with the below command using the filtered metadata.  
  
**Pull sratoolkit container image:**
```
singularity pull sratoolkit_3.2.1.sif docker://staphb/sratoolkit:3.2.1
```
**Run sratoolkit:**
```
singularity exec sratoolkit_3.2.1.sif phytoformer/preprocess/scripts/fastq_sra_download.sh -l filtered_metadata.tsv
```

### Trim and QC FASTQs
- Run one level up from SRRs  
- Expects chr as chromosome prefix  
- Check parallelization. Currently gives 4 threads per job, so need multiple of 4 for multithreading (I think), so 80 threads gives 20 SRRs running at a time.
```
singularity exec basenji-preprocess.sif phytoformer/preprocess/scripts/fastq_trim_qc.sh -l filtered_metadata.tsv -s -o .
```
  
### Align FASTQs to Reference Genome
```
sbatch align_dedup.sb
```

### Create BigWigs with bam_cov.py
```
sbatch bam_cov.sb --tsv full_path_to/filtered_metadata.tsv
```
  
### Group replicates (optional)

**This should be combined with the earlier filter_metadata step to reduce unnecessary computation during preprocessing of datasets if they are later not used. Also, remove manual column update function. We have just been manually updating group number. It doesn't have to be sequential from one, reps just need to have the same group number of any integer**

- Technical replicates were grouped and averaged per track to get a fuller signal closer to the true averages
- This script...
	- Automatically groups rows of replicates from ```filtered_metadata.tsv``` based on the presence of rep1, replicate 1, etc. and matching basenames (e.g., Al_H3K27me3_rep1 & Al_H3K27me3_rep2)
    - Assigns them a ```Group_ID``` in column 1
	- Initial run will also append a final column called ```Manual``` containing only NA values
 	- User can look over automated grouping in the output .tsv and if any groups are missed or incorrect, manually replace NA with the next numerical value proceeding the last called group
  	- Example:
  		- If rows containing Al_H3K27me3_rep1 & Al_H3K27me3_rep2 were not assigned a ```Group_ID``` but it is known they are reps and the last group to be called automatically was 54, change both of their ```Manual``` values to 55
  		- Afterwards, rerun the ```group_by_geotitle.py``` command using the manually updated .tsv as input to update ```Group_ID``` values with the ```Manual``` values. 
- Remove SRRs from further preprocessing by making ```Manual``` value "x".
  
**Run group_by_geotitle.py:**
```
singularity exec basenji-preprocess.sif python3 phytoformer/preprocess/scripts/group_by_geotitle.py athaliana_filtered_metadata.tsv .
```
_**NOTE: Manually check groupings before running ```avg_bw_groups.py```**_

### Average Replicate BigWigs into a Single BigWig
```
singularity exec ../athaliana/singularity/basenji-preprocess.sif python3 phytoformer/preprocess/scripts/avg_bw_groups.py --tsv replicate_groups_to_curate.tsv --dir .
```
  
### Generate targets.txt
- Change genome index based on species: 0 = human, 1 = mouse, 2 = A. thaliana, 3 = New species  
_A. thaliana_:
```
singularity exec basenji-preprocess.sif python3 phytoformer/preprocess/scripts/make_targets.py \
--tsv filtered_metadata_trim.tsv --out athaliana_tair10_targets.txt
```
_A. lyrata_:
```
singularity exec basenji-preprocess.sif python3 phytoformer/preprocess/scripts/make_targets.py \
--tsv averaged_bws/averaged_metadata.tsv --out alyrata_targets.txt --use_raw_paths
```

### Generate TensorFlow Records (TFRs)
**Run basenji_data.py to generate tfrs:**
```
sbatch phytoformer/preprocess/scripts/basenji_data.sb
```

### Corrected A. thaliana split inputs

The archived `tair10_targets/sequences.bed` has disjoint 114,688-bp target
regions, but 18 cross-split overlaps after adding the 40,960-bp context on each
side of the 196,608-bp model input. Generate a corrected manifest with fixed
priority `test > valid > train`:

```bash
python3 phytoformer/preprocess/scripts/filter_split_input_overlaps.py \
  --sequences /mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets/sequences.bed \
  --fasta /mnt/gs21/scratch/john7932/enformer/athaliana/data/GCF_000001735.4_TAIR10.1_genomic_clean.fa \
  --outdir /mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap
```

The script first applies cross-split priority, then selects a
maximum-cardinality non-overlapping set within each split and chromosome using
greedy interval scheduling ordered by full-input end, full-input start, and
original source-line number. A within-test overlap is a hard error; test
windows are never silently removed. If validation passes, it writes:

- `sequences.bed`: filtered manifest (expected train/valid/test counts:
  473/46/46);
- `removed_train_cross_split_windows.bed`: 17 training windows;
- `removed_valid_cross_split_windows.bed`: one validation window;
- `removed_train_within_split_windows.bed`: two additional training windows;
- `removed_valid_within_split_windows.bed`: empty for the recovered manifest.

The script reports original and final counts and exits nonzero without writing
outputs if any cross-split or within-split full-input overlap remains.

Inspect and retain the filter's count/validation output. Then submit the
preprocessing job:

```bash
sbatch phytoformer/preprocess/scripts/slurm/basenji_data_no_split_overlap.sb
```

The Slurm wrapper runs the unmodified container
`/opt/basenji_minimal/basenji_data.py` with `--restart`, causing it to consume
the prewritten filtered `sequences.bed` in the new output directory. It refuses
partial prior Basenji outputs because restart would otherwise skip them.

### Other notes:
- basenji_data_read.py - applied very small patch so that during clipping, values are converted first to float 32 instead of float16 to avoid np.percentiles unable to handle large values.
- Make sure if using scaffolds that they have good coverage. Scaffs 1-15 Alyrata, 9-15 no alignments, used 1-8. Use scaffs which are close to chr level.

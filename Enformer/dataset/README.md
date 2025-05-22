# Plant dataset generation

## Arabidopsis thaliana
### Pull SRA metadata
Entrez was installed locally using curl (NCBI instructions), although this could be done with conda or a container
```
esearch -db sra -query 'Arabidopsis thaliana[orgn] AND (ATAC-seq OR DNase-seq OR ChIP-Seq OR CAGE)' | efetch -format runinfo > arabidopsis_epigenomics.csv
```
  
### Pull GSM metadata
The SRA metadata is mostly sufficient, however, important information such as genotype, tissue type, growth stage, etc. appear to only be contained on GEO. Unfortunately, entrez appears to be incapable of pulling this data unless it is from one of the curated GEO datasets, which this data is not.  
GEOquery library in R was used for GEO (GSM) metadata extraction

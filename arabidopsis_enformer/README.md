# Enformer on Arabidopsis thaliana data only
The below command was used to grab NCBI entries after installing Entrez locally on a MacBook Pro M1 10 core 32GBp Memory
```
esearch -db sra -query 'Arabidopsis thaliana[orgn] AND (ATAC-seq OR DNase-seq OR ChIP-Seq OR CAGE)' | efetch -format runinfo > arabidopsis_epigenomics.csv
```
The below R script was then used to download GEO metadata for age, tissue-type, etc. and append these data to the Entrez produced .csv above.
```
# Download GEO Sample (GSM) Metadata

#if (!require("BiocManager", quietly = TRUE))
#  install.packages("BiocManager")
#
#BiocManager::install("GEOquery")

library(GEOquery)
library(dplyr)
library(readr)
library(stringr)


safe_extract <- function(x) {
  if (is.null(x)) return(NA)
  if (length(x) == 0) return(NA)
  if (length(x) > 1) return(paste(x, collapse = "; "))
  return(x)
}

# ---- Step 1: Load your input file ----
setwd("/Users/john7932/Downloads")
input_file <- "arabidopsis_epigenomics.csv"
sra_data <- read_csv(input_file)

# ---- Step 2: Extract GSM IDs from the SampleName column ----
sra_data <- sra_data %>%
  mutate(GSM = str_extract(SampleName, "GSM\\d+")) %>%
  filter(!is.na(GSM))  # Only keep rows with a valid GSM

# ---- Step 3: Get unique GSMs to query ----
gsm_ids <- unique(sra_data$GSM)

# ---- Step 4: Fetch GEO metadata for each GSM ----
gsm_meta <- lapply(gsm_ids, function(id) {
  gsm <- tryCatch(getGEO(id, GSEMatrix = FALSE), error = function(e) NULL)
  if (!is.null(gsm)) {
    data.frame(
      GSM = id,
      GEO_Title = safe_extract(gsm@header$title),
      GEO_Source = safe_extract(gsm@header$source_name_ch1),
      GEO_Characteristics = safe_extract(gsm@header$characteristics_ch1),
      GEO_Molecule = safe_extract(gsm@header$molecule_ch1),
      GEO_Description = safe_extract(gsm@header$description),
      GEO_Growth_Protocol = safe_extract(gsm@header$growth_protocol_ch1),
      GEO_Extraction_Protocol = safe_extract(gsm@header$extract_protocol_ch1),
      stringsAsFactors = FALSE
    )
  }
})

# ---- Step 5: Combine metadata and join back to original ----
gsm_df <- bind_rows(gsm_meta)

# Merge back into sra_data based on GSM ID
merged_data <- left_join(sra_data, gsm_df, by = "GSM")

# ---- Step 6: Write output ----
write_csv(merged_data, "arabidopsis_epigenomics_with_geo.csv")


```


### Dockerfile
Built locally with Docker on Macbook Pro M1 10 core 32GB memory
Lack permissions on MSU HPCC for Docker or building with Singularity


Fastq QC and Trim Dockerfile (Should change to preprocess and add bowtie2 and stuff?)
```
FROM staphb/fastp:0.24.1

# Install fastqc, jq, unzip, curl
RUN apt-get update && apt-get install -y \
    fastqc \
    jq \
    unzip \
    curl \
    && apt-get clean

# Set default command to bash
ENTRYPOINT ["/bin/bash"]
```

Build container
```
docker build --platform linux/amd64 -t fastq-qc-env .
```

Push to DockerHub
```
docker tag fastq-qc-env:latest scrumpis/fastq-qc-env:latest
docker push scrumpis/fastq-qc-env:latest
```

Pull from DockerHub to MSU HPCC
```
singularity pull fastqc.sif docker://scrumpis/fastq-qc-env:latest![image](https://github.com/user-attachments/assets/004ac872-7fd4-4f6a-a5a8-f8fbf2e6354d)
```

# Downloads metadata (growth conditions, genotype, etc.) using GEO Sample IDs (GSM) from the Entrez SRA metadata, then appends the GSM metadata back to the input SRA metadata as a new CSV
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


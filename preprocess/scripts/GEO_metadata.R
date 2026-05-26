#!/usr/bin/env Rscript

suppressPackageStartupMessages({
  library(optparse)
  library(GEOquery)
  library(dplyr)
  library(readr)
  library(stringr)
})

option_list <- list(
  make_option(c("-i", "--input"),
              type = "character",
              help = "Input SRA runinfo CSV file"),

  make_option(c("-o", "--output"),
              type = "character",
              help = "Output TSV file"),

  make_option(c("-c", "--sample_column"),
              type = "character",
              default = "SampleName",
              help = "Column containing GSM IDs [default: %default]")
)

opt <- parse_args(OptionParser(option_list = option_list))

if (is.null(opt$input)) {
  stop("Error: --input is required", call. = FALSE)
}

if (is.null(opt$output)) {
  stop("Error: --output is required", call. = FALSE)
}

if (!file.exists(opt$input)) {
  stop(paste0("Error: input file not found: ", opt$input), call. = FALSE)
}

safe_extract <- function(x) {
  if (is.null(x)) return(NA_character_)
  if (length(x) == 0) return(NA_character_)
  if (length(x) > 1) return(paste(x, collapse = "; "))
  return(as.character(x))
}

message("Reading input: ", opt$input)
sra_data <- read_csv(opt$input, show_col_types = FALSE)

sample_column <- opt$sample_column

if (!sample_column %in% colnames(sra_data)) {
  stop(
    paste0(
      "Error: sample column not found: ", sample_column,
      "\nAvailable columns:\n",
      paste(colnames(sra_data), collapse = ", ")
    ),
    call. = FALSE
  )
}

sra_data <- sra_data %>%
  mutate(GSM = str_extract(as.character(.data[[sample_column]]), "GSM\\d+")) %>%
  filter(!is.na(GSM))

gsm_ids <- unique(sra_data$GSM)

message("Found ", length(gsm_ids), " unique GSM IDs")

if (length(gsm_ids) == 0) {
  stop("Error: no GSM IDs found in column: ", sample_column, call. = FALSE)
}

gsm_meta <- lapply(gsm_ids, function(id) {
  message("Fetching ", id)

  gsm <- tryCatch(
    getGEO(id, GSEMatrix = FALSE),
    error = function(e) {
      warning("Failed to fetch ", id, ": ", conditionMessage(e))
      NULL
    }
  )

  if (is.null(gsm)) {
    return(data.frame(
      GSM = id,
      GEO_Title = NA_character_,
      GEO_Source = NA_character_,
      GEO_Characteristics = NA_character_,
      GEO_Molecule = NA_character_,
      GEO_Description = NA_character_,
      GEO_Growth_Protocol = NA_character_,
      GEO_Extraction_Protocol = NA_character_,
      stringsAsFactors = FALSE
    ))
  }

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
})

gsm_df <- bind_rows(gsm_meta)

merged_data <- left_join(sra_data, gsm_df, by = "GSM")

message("Writing output: ", opt$output)
write_tsv(merged_data, opt$output)

message("Done.")

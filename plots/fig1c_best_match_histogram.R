#!/usr/bin/env Rscript

suppressPackageStartupMessages({
  library(tidyverse)
  library(ggplot2)
  library(scales)
  library(stringr)
})

# =========================
# Args
# =========================

args <- commandArgs(trailingOnly = TRUE)

if (length(args) < 1) {
  stop("Usage: Rscript fig1c_best_match_histogram.R pairwise_metrics.csv [output_dir]")
}

infile <- args[1]
outdir <- ifelse(length(args) >= 2, args[2], "fig1")
dir.create(outdir, showWarnings = FALSE, recursive = TRUE)

# =========================
# Theme
# =========================

theme_pub <- function(base_size = 13) {
  theme_classic(base_size = base_size) +
    theme(
      axis.text = element_text(color = "black"),
      axis.title = element_text(color = "black"),
      plot.title = element_text(face = "bold", hjust = 0),
      plot.subtitle = element_text(color = "gray25"),
      legend.title = element_text(face = "bold"),
      strip.background = element_blank(),
      strip.text = element_text(face = "bold"),
      panel.grid.major.y = element_blank(),
      panel.grid.major.x = element_blank()
    )
}

get_col <- function(data, candidates) {
  hit <- candidates[candidates %in% names(data)]
  if (length(hit) == 0) return(rep(NA_character_, nrow(data)))
  data[[hit[1]]]
}

# =========================
# Assay parsing
# =========================

detect_mark <- function(dtype, desc) {
  dtype_u <- toupper(ifelse(is.na(dtype), "", dtype))
  desc_u  <- toupper(ifelse(is.na(desc), "", desc))
  txt <- paste(dtype_u, desc_u)

  case_when(
    str_detect(txt, "H3K27AC") ~ "H3K27ac",
    str_detect(txt, "H3K4ME3") ~ "H3K4me3",
    str_detect(txt, "H3K36ME3") ~ "H3K36me3",
    str_detect(txt, "H3K27ME3") ~ "H3K27me3",
    str_detect(txt, "H3K4ME1") ~ "H3K4me1",
    str_detect(txt, "H3K4ME2") ~ "H3K4me2",
    str_detect(txt, "H3K79ME2") ~ "H3K79me2",
    str_detect(txt, "H3K79ME1") ~ "H3K79me1",
    str_detect(txt, "H3K9AC") ~ "H3K9ac",
    str_detect(txt, "H3K14AC") ~ "H3K14ac",
    str_detect(txt, "H3K18AC") ~ "H3K18ac",
    str_detect(txt, "H3K23AC") ~ "H3K23ac",
    str_detect(txt, "H3K4AC") ~ "H3K4ac",
    str_detect(txt, "H3K56AC") ~ "H3K56ac",
    str_detect(txt, "H3K9ME3") ~ "H3K9me3",
    str_detect(txt, "H3K9ME2") ~ "H3K9me2",
    str_detect(txt, "H3K9ME1") ~ "H3K9me1",
    str_detect(txt, "H3K23ME2") ~ "H3K23me2",
    str_detect(txt, "H3T11PH") ~ "H3T11ph",
    str_detect(txt, "H4K20ME1") ~ "H4K20me1",
    str_detect(txt, "H4K12AC") ~ "H4K12ac",
    str_detect(txt, "H4K5AC") ~ "H4K5ac",
    str_detect(txt, "H4K8AC") ~ "H4K8ac",
    str_detect(txt, "H4K91AC") ~ "H4K91ac",
    str_detect(txt, "H2AK5AC") ~ "H2AK5ac",
    str_detect(txt, "H2AK9AC") ~ "H2AK9ac",
    str_detect(txt, "H2BK120AC") ~ "H2BK120ac",
    str_detect(txt, "H2BK12AC") ~ "H2BK12ac",
    str_detect(txt, "H2BK15AC") ~ "H2BK15ac",
    str_detect(txt, "H2BK20AC") ~ "H2BK20ac",
    str_detect(txt, "H2BK5AC") ~ "H2BK5ac",
    str_detect(txt, "H2AZ|H2A\\.Z|H2AFZ") ~ "H2A.Z",
    str_detect(txt, "H3F3A") ~ "H3.3",
    str_detect(txt, "\\bH3\\b") ~ "H3",
    str_detect(dtype_u, "DNASE") ~ "DNase",
    str_detect(dtype_u, "ATAC") ~ "ATAC",
    str_detect(dtype_u, "CAGE") ~ "CAGE",
    TRUE ~ "Other"
  )
}

extract_antibody <- function(dtype, desc) {
  dtype_u <- toupper(ifelse(is.na(dtype), "", dtype))
  desc_chr <- ifelse(is.na(desc), "", desc)

  mark <- detect_mark(dtype, desc)
  out <- mark

  has_detected_mark <- !is.na(mark) & mark != "Other"
  chip_without_detected_mark <- !has_detected_mark & str_detect(dtype_u, "CHIP")

  cleaned <- desc_chr %>%
    str_replace("^CHIP:", "") %>%
    str_replace(":.*$", "") %>%
    str_replace("^3xFLAG-", "") %>%
    str_replace("^3XFLAG-", "") %>%
    str_replace("^eGFP-", "") %>%
    str_replace("^EGFP-", "") %>%
    str_replace("^h(?=[A-Z0-9])", "") %>%
    str_trim()

  bad_cleaned <- cleaned == "" |
    cleaned == "." |
    str_to_lower(cleaned) %in% c("abcam", "active")

  out[chip_without_detected_mark & bad_cleaned] <- "Other"
  out[chip_without_detected_mark & !bad_cleaned] <- cleaned[chip_without_detected_mark & !bad_cleaned]

  out
}

# =========================
# Read and clean data
# =========================

message("Reading: ", infile)

df <- readr::read_csv(infile, show_col_types = FALSE, name_repair = "unique")

plot_df <- df %>%
  mutate(
    pearson = as.numeric(get_col(., c("pearson", "pearson...10"))),
    pred_dtype = as.character(get_col(., c("pred_dtype"))),
    targ_dtype = as.character(get_col(., c("targ_dtype"))),
    pred_description = as.character(get_col(., c("pred_description", "pred_desc"))),
    targ_description = as.character(get_col(., c("targ_description", "targ_desc"))),
    pred_identifier = as.character(get_col(., c("pred_identifier"))),
    targ_identifier = as.character(get_col(., c("targ_identifier")))
  ) %>%
  filter(!is.na(pearson), is.finite(pearson)) %>%
  mutate(
    human_assay = extract_antibody(pred_dtype, pred_description),
    plant_assay = extract_antibody(targ_dtype, targ_description)
  ) %>%
  filter(
    human_assay != "H3",
    plant_assay != "H3"
  )

message("Rows retained: ", nrow(plot_df))

# =========================
# Best human match per Arabidopsis target
# =========================

best_matches_by_target <- plot_df %>%
  group_by(targ_identifier, targ_description, plant_assay) %>%
  slice_max(order_by = pearson, n = 1, with_ties = FALSE) %>%
  ungroup() %>%
  arrange(desc(pearson))

best_median_r <- median(best_matches_by_target$pearson, na.rm = TRUE)

# =========================
# Plot
# =========================

p_best_hist <- ggplot(best_matches_by_target, aes(x = pearson)) +
  geom_histogram(
    bins = 45,
    color = "white",
    linewidth = 0.15,
    fill = "#3B6C8E"
  ) +
  annotate(
    "segment",
    x = best_median_r,
    xend = best_median_r,
    y = -Inf,
    yend = Inf,
    linewidth = 0.8,
    linetype = "42"
  ) +
  annotate(
    "text",
    x = best_median_r,
    y = Inf,
    label = paste0("median = ", round(best_median_r, 3)),
    vjust = 1.6,
    hjust = -0.15,
    size = 3
  ) +
  labs(
    x = "Pearson's R",
    y = "A. thaliana tracks"
  ) +
  theme_pub()

ggsave(
  file.path(outdir, "fig1c_best_match_correlation_histogram.png"),
  p_best_hist,
  width = 6.8,
  height = 4.8,
  dpi = 400
)

readr::write_tsv(
  best_matches_by_target,
  file.path(outdir, "fig1c_best_matches_by_target.tsv")
)

message("Done. Outputs written to: ", outdir)

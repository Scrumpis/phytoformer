#!/usr/bin/env Rscript

suppressPackageStartupMessages({
  library(tidyverse)
  library(ggplot2)
  library(stringr)
  library(scales)
})

args <- commandArgs(trailingOnly = TRUE)

if (length(args) < 1) {
  stop("Usage: Rscript fig1b_biological_category_heatmap.R pairwise_metrics.csv [output_dir]")
}

infile <- args[1]
outdir <- ifelse(length(args) >= 2, args[2], "global_biological_category_heatmap")

dir.create(outdir, showWarnings = FALSE, recursive = TRUE)

theme_pub <- function(base_size = 13) {
  theme_classic(base_size = base_size) +
    theme(
      axis.text = element_text(color = "black"),
      axis.title = element_text(color = "black", face = "plain", size = 15),
      plot.title = element_text(face = "plain", hjust = 0),
      plot.subtitle = element_text(color = "gray25"),
      legend.title = element_text(face = "plain", size = 12),
      strip.background = element_blank(),
      strip.text = element_text(face = "plain"),
      panel.grid = element_blank()
    )
}

message("Reading: ", infile)

df <- readr::read_csv(infile, show_col_types = FALSE, name_repair = "unique")

get_col <- function(data, candidates) {
  hit <- candidates[candidates %in% names(data)]
  if (length(hit) == 0) return(rep(NA_character_, nrow(data)))
  data[[hit[1]]]
}

# =========================
# Assay parsing
# =========================

clean_chip_name <- function(x) {
  x %>%
    str_replace("^CHIP:", "") %>%
    str_replace("^(EGFP|3XFLAG|FLAG|HA|MYC)-", "") %>%
    str_replace(":.*$", "") %>%
    str_trim()
}

detect_mark <- function(dtype, desc) {
  dtype_u <- toupper(ifelse(is.na(dtype), "", dtype))
  desc_u  <- toupper(ifelse(is.na(desc), "", desc))
  clean_u <- toupper(clean_chip_name(desc_u))
  txt <- paste(dtype_u, desc_u, clean_u)

  case_when(
    str_detect(txt, "H3K27AC") ~ "H3K27ac",
    str_detect(txt, "H3K4ME3") ~ "H3K4me3",
    str_detect(txt, "H3K36ME3") ~ "H3K36me3",
    str_detect(txt, "H3K27ME3") ~ "H3K27me3",
    str_detect(txt, "H3K4ME1") ~ "H3K4me1",
    str_detect(txt, "H3K79ME2") ~ "H3K79me2",
    str_detect(txt, "H3K9AC") ~ "H3K9ac",
    str_detect(txt, "H3K9ME3") ~ "H3K9me3",
    str_detect(txt, "H3K9ME2") ~ "H3K9me2",
    str_detect(txt, "H2AZ|H2A\\.Z|H2AFZ") ~ "H2A.Z",
    str_detect(txt, "\\bH3\\b") ~ "H3",

    str_detect(txt, "POLR2A|POLR2B|POLR2G|POLR2H|RNAPII|RNA POL") ~ "Transcription machinery",

    str_detect(txt, "CTCF|RAD21|SMC3|COHESIN") ~ "Architectural",

    str_detect(txt, "SMARCA|SMARCB|SMARCC|SMARCE|CHD|HDAC|EZH2|SUZ12|EED|RNF2|BMI1|KDM|KMT|DNMT|SETDB|CBX|ASH1L|ASH2L|CREBBP|EP300") ~ "Chromatin re
modeler",

    str_detect(txt, "PRPF|RBM|HNRNP|SRSF|U2AF|SNRNP|PTBP|FUS|NONO|SFPQ|YBX") ~ "RNA-binding / splicing",

    str_detect(dtype_u, "DNASE") ~ "Accessibility",
    str_detect(dtype_u, "ATAC") ~ "Accessibility",
    str_detect(dtype_u, "CAGE") ~ "Transcription",

    str_detect(dtype_u, "CHIP") ~ clean_chip_name(desc_u),
    TRUE ~ "Other"
  )
}

classify_bio <- function(dtype, desc) {
  dtype_u <- toupper(ifelse(is.na(dtype), "", dtype))
  mark <- detect_mark(dtype, desc)
  mark_u <- toupper(mark)

  case_when(
    mark == "H3" ~ "Exclude H3",

    str_detect(dtype_u, "DNASE|ATAC") ~ "Accessibility",
    str_detect(dtype_u, "CAGE") ~ "Transcription",

    mark_u %in% c(
      "H3K27AC", "H3K4ME3", "H3K36ME3", "H3K4ME1",
      "H3K79ME2", "H3K9AC", "H2A.Z", "H2AZ", "H2AFZ"
    ) ~ "Active histone",

    mark_u %in% c(
      "H3K27ME3", "H3K9ME3", "H3K9ME2"
    ) ~ "Repressive histone",

    mark == "Transcription machinery" ~ "Transcription machinery",
    mark == "Architectural" ~ "Architectural",
    mark == "Chromatin remodeler" ~ "Chromatin remodeler",
    mark == "RNA-binding / splicing" ~ "RNA-binding / splicing",
    
    str_detect(mark_u, "ATF|BACH|BATF|BCL|CEBP|CREB|E2F|ELF|ETS|FOS|FOX|GATA|HIF|HNF|IRF|JUN|KLF|MAF|MAX|MYB|MYC|NF|NR|PAX|POU|REST|RUNX|SMAD|SOX|SP
|STAT|TCF|TEAD|TFAP|USF|YY1|ZBTB|ZEB|ZFP|ZNF|ZSCAN") ~ "TF / cofactor",

    str_detect(dtype_u, "CHIP") ~ "Other ChIP"    
  )
}

extract_assay <- function(dtype, desc) {
  detect_mark(dtype, desc)
}

# =========================
# Clean table
# =========================

df_clean <- df %>%
  mutate(
    pearson = as.numeric(get_col(., c("pearson", "pearson...10", "pearson_raw"))),
    pred_dtype = as.character(get_col(., c("pred_dtype"))),
    targ_dtype = as.character(get_col(., c("targ_dtype"))),
    pred_description = as.character(get_col(., c("pred_description", "pred_desc"))),
    targ_description = as.character(get_col(., c("targ_description", "targ_desc"))),
    pred_identifier = as.character(get_col(., c("pred_identifier", "pred_file", "pred_path"))),
    targ_identifier = as.character(get_col(., c("targ_identifier", "targ_file", "targ_path")))
  ) %>%
  filter(!is.na(pearson), is.finite(pearson))

plot_df <- df_clean %>%
  mutate(
    human_bio_class = classify_bio(pred_dtype, pred_description),
    plant_bio_class = classify_bio(targ_dtype, targ_description),
    human_assay = extract_assay(pred_dtype, pred_description),
    plant_assay = extract_assay(targ_dtype, targ_description)
  ) %>%
  filter(
    human_bio_class != "Exclude H3",
    plant_bio_class != "Exclude H3",
    human_bio_class != "Other",
    plant_bio_class != "Other"
  )

message("Rows retained for global all-vs-all analysis: ", nrow(plot_df))

# =========================
# Global all-vs-all comparisons
# =========================

global_matches <- plot_df

readr::write_csv(
  global_matches,
  file.path(outdir, "global_all_vs_all_pairs.csv")
)

# =========================
# Summarize global comparisons by biological category
# =========================

heat_df <- global_matches %>%
  group_by(human_bio_class, plant_bio_class) %>%
  summarize(
    n = n(),
    mean_pearson = mean(pearson, na.rm = TRUE),
    median_pearson = median(pearson, na.rm = TRUE),
    max_pearson = max(pearson, na.rm = TRUE),
    .groups = "drop"
  ) %>%
  mutate(
    label = paste0(sprintf("%.2f", mean_pearson), "\nn=", scales::comma(n))
  )

readr::write_csv(
  heat_df,
  file.path(outdir, "fig1b_global_biological_category_summary.csv")
)

# =========================
# Factor order
# =========================

human_order <- c(
  "Accessibility",
  "Active histone",
  "Repressive histone",
  "Transcription",
  "Transcription machinery",
  "Architectural",
  "Chromatin remodeler",
  "TF / cofactor",
  "RNA-binding / splicing",
  "Other ChIP"
)

plant_order <- c(
  "Accessibility",
  "Active histone",
  "Repressive histone",
  "Transcription"
)

heat_plot_df <- heat_df %>%
  mutate(
    human_bio_class = factor(human_bio_class, levels = rev(human_order)),
    plant_bio_class = factor(plant_bio_class, levels = plant_order)
  ) %>%
  filter(
    !is.na(human_bio_class),
    !is.na(plant_bio_class)
  ) %>%
  mutate(
    label = ifelse(is.na(mean_pearson), "", label)
  )

# =========================
# Plot
# =========================

p_heat <- ggplot(
  heat_plot_df,
  aes(x = plant_bio_class, y = human_bio_class, fill = mean_pearson)
) +
  geom_tile(color = "white", linewidth = 0.5) +
  geom_text(aes(label = label), size = 3.4, lineheight = 0.9) +
  scale_fill_gradient2(
    low = "#3B4CC0",
    mid = "white",
    high = "#B40426",
    midpoint = 0,
    name = "Mean\nPearson R",
    na.value = "gray90"
  ) +
  labs(
    x = "A. thaliana",
    y = "Human"
  ) +
  theme_pub(base_size = 13) +
  theme(
    axis.title = element_text(size = 15, face = "plain"),
    axis.text.x = element_text(angle = 35, hjust = 1),
    legend.title = element_text(size = 12, face = "plain"),
    plot.title = element_text(size = 16, face = "plain"),
    plot.subtitle = element_text(size = 12)
  )

ggsave(
  file.path(outdir, "fig1b_global_biological_category_heatmap.pdf"),
  p_heat,
  width = 7.2,
  height = 5.4
)

ggsave(
  file.path(outdir, "fig1b_global_biological_category_heatmap.png"),
  p_heat,
  width = 7.2,
  height = 5.4,
  dpi = 400
)

message("Done. Outputs written to: ", outdir)

#!/usr/bin/env Rscript

suppressPackageStartupMessages({
  library(tidyverse)
  library(ggplot2)
  library(scales)
  library(stringr)
})

script_file_arg <- grep("^--file=", commandArgs(FALSE), value = TRUE)
script_dir <- if (length(script_file_arg) > 0) {
  dirname(normalizePath(sub("^--file=", "", script_file_arg[1])))
} else {
  getwd()
}
source(file.path(script_dir, "fig1_theme.R"))

args <- commandArgs(trailingOnly = TRUE)

if (length(args) < 1) {
  stop("Usage: Rscript fig1a_overall_distribution_histogram.R pairwise_metrics.csv [output_dir]")
}

infile <- args[1]
outdir <- ifelse(length(args) >= 2, args[2], "fig1")
dir.create(outdir, showWarnings = FALSE, recursive = TRUE)

get_col <- function(data, candidates) {
  hit <- candidates[candidates %in% names(data)]
  if (length(hit) == 0) return(rep(NA_character_, nrow(data)))
  data[[hit[1]]]
}

message("Reading: ", infile)

df <- readr::read_csv(infile, show_col_types = FALSE, name_repair = "unique")

plot_df <- df %>%
  mutate(
    pearson = as.numeric(get_col(., c("pearson", "pearson...10")))
  ) %>%
  filter(!is.na(pearson), is.finite(pearson))

message("Rows retained: ", nrow(plot_df))

overall_median_r <- median(plot_df$pearson, na.rm = TRUE)

p_overall_hist <- ggplot(plot_df, aes(x = pearson)) +
  geom_histogram(
    bins = 120,
    color = "white",
    linewidth = 0.08,
    fill = "#3B6C8E"
  ) +
  scale_x_continuous(
    expand = expansion(mult = c(0.01, 0.03))
  ) +
  annotate(
    "segment",
    x = overall_median_r,
    xend = overall_median_r,
    y = -Inf,
    yend = Inf,
    linewidth = 0.8,
    linetype = "42"
  ) +
  annotate(
    "text",
    x = overall_median_r,
    y = Inf,
    label = paste0("median = ", round(overall_median_r, 3)),
    vjust = 1.6,
    hjust = -0.15,
    size = ANNOTATION_SIZE
  ) +
  labs(
    x = "Pearson's R",
    y = "Comparisons"
  ) +
  theme_fig1()

save_fig1(
  p_overall_hist,
  "fig1a_overall_pairwise_correlation_histogram",
  outdir = outdir,
  width = 6.8,
  height = 4.8
)

readr::write_tsv(
  plot_df,
  file.path(outdir, "fig1a_overall_pairwise_correlations.tsv")
)

message("Done. Outputs written to: ", outdir)

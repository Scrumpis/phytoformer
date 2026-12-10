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
  stop("Usage: Rscript fig2a_track_correlation_histogram.R per_track_metrics.{csv,tsv} [output_dir]")
}

infile <- args[1]
outdir <- ifelse(length(args) >= 2, args[2], "fig2")
dir.create(outdir, showWarnings = FALSE, recursive = TRUE)

message("Reading: ", infile)

df <- if (grepl("\\.tsv$", infile, ignore.case = TRUE)) {
  readr::read_tsv(infile, show_col_types = FALSE, name_repair = "unique")
} else {
  readr::read_csv(infile, show_col_types = FALSE, name_repair = "unique")
}

required_columns <- c("pearson_r")
missing_columns <- setdiff(required_columns, names(df))
if (length(missing_columns) > 0) {
  stop("Missing required columns: ", paste(missing_columns, collapse = ", "))
}

plot_df <- df %>%
  mutate(
    pearson_r = as.numeric(pearson_r)
  ) %>%
  filter(!is.na(pearson_r), is.finite(pearson_r))

message("Rows retained: ", nrow(plot_df))

median_r <- median(plot_df$pearson_r, na.rm = TRUE)

p_track_hist <- ggplot(plot_df, aes(x = pearson_r)) +
  geom_histogram(
    bins = 40,
    color = "white",
    linewidth = 0.08,
    fill = "#E18AAA"
  ) +
  scale_x_continuous(
    expand = expansion(mult = c(0.01, 0.03))
  ) +
  annotate(
    "segment",
    x = median_r,
    xend = median_r,
    y = -Inf,
    yend = Inf,
    linewidth = 0.8,
    linetype = "42"
  ) +
  annotate(
    "text",
    x = median_r,
    y = Inf,
    label = paste0("median = ", round(median_r, 3)),
    vjust = 1.6,
    hjust = -0.15,
    size = ANNOTATION_SIZE
  ) +
  labs(
    x = expression("Pearson's " * italic(r)),
    y = "Tracks"
  ) +
  theme_fig1()

save_fig1(
  p_track_hist,
  "fig2a_per_track_correlation_histogram",
  outdir = outdir,
  width = 6.8,
  height = 4.8
)

readr::write_tsv(
  plot_df,
  file.path(outdir, "fig2a_per_track_correlations.tsv")
)

message("Done. Outputs written to: ", outdir)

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
  stop("Usage: Rscript fig2b_subset_track_count_performance.R subset_aggregate_metrics.tsv [output_dir]")
}

infile <- args[1]
outdir <- ifelse(length(args) >= 2, args[2], "fig2")
dir.create(outdir, showWarnings = FALSE, recursive = TRUE)

message("Reading: ", infile)

df <- readr::read_tsv(infile, show_col_types = FALSE)

required_columns <- c(
  "model_type", "subset_size", "n_replicate_subsets",
  "mean_of_replicate_median_pearson",
  "se_of_replicate_median_pearson", "plotted_statistic"
)
missing_columns <- setdiff(required_columns, names(df))
if (length(missing_columns) > 0) {
  stop("Input lacks revised Figure 2B columns: ", paste(missing_columns, collapse = ", "))
}
if (any(df$n_replicate_subsets != 3) ||
    any(df$plotted_statistic !=
        "mean of replicate median Pearson R +/- SE across 3 replicates")) {
  stop("Figure 2B input does not encode the approved replicate-median statistic")
}

plot_df <- df %>%
  mutate(
    tracks = as.numeric(subset_size),
    mean_r = as.numeric(mean_of_replicate_median_pearson),
    se = as.numeric(se_of_replicate_median_pearson),
    baseline = case_when(
      model_type == "finetuned" ~ "Fine-tuned",
      model_type == "linear_probe" ~ "Linear probe",
      TRUE ~ model_type
    ),
    baseline = factor(baseline, levels = c("Fine-tuned", "Linear probe"))
  ) %>%
  filter(
    !is.na(tracks),
    !is.na(mean_r),
    !is.na(se),
    is.finite(tracks),
    is.finite(mean_r),
    is.finite(se)
  )

message("Rows retained: ", nrow(plot_df))

baseline_cols <- c(
  "Fine-tuned" = "#E18AAA",
  "Linear probe" = "#7A8F3A"
)

p_subset <- ggplot(
  plot_df,
  aes(
    x = tracks,
    y = mean_r,
    color = baseline,
    group = baseline
  )
) +
  geom_errorbar(
    aes(ymin = mean_r - se, ymax = mean_r + se),
    width = 0,
    linewidth = 0.55
  ) +
  geom_line(
    linewidth = 0.9
  ) +
  geom_point(
    size = 2.2
  ) +
  scale_color_manual(
    values = baseline_cols,
    name = NULL
  ) +
  scale_x_continuous(
    breaks = sort(unique(plot_df$tracks)),
    trans = "log2",
    expand = expansion(mult = c(0.03, 0.05))
  ) +
  scale_y_continuous(
    limits = c(0.25, 0.8),
    breaks = seq(0.3, 0.8, by = 0.1),
    expand = expansion(mult = c(0.02, 0.04))
  ) +
  labs(
    x = "Track Count",
    y = expression("Mean replicate-median Pearson's " * italic(r) * " ± SE")
  ) +
  theme_fig1() +
  theme(
    legend.position = c(0.78, 0.18),
    legend.background = element_blank(),
    legend.key = element_blank()
  )

save_fig1(
  p_subset,
  "fig2b_subset_track_count_performance",
  outdir = outdir,
  width = 6.8,
  height = 4.8
)

readr::write_tsv(
  plot_df,
  file.path(outdir, "fig2b_subset_track_count_performance.tsv")
)

message("Done. Outputs written to: ", outdir)

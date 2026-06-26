#!/usr/bin/env Rscript

suppressPackageStartupMessages({
  library(tidyverse)
  library(ggplot2)
  library(scales)
  library(patchwork)
})

script_file_arg <- grep("^--file=", commandArgs(FALSE), value = TRUE)
script_dir <- if (length(script_file_arg) > 0) {
  dirname(normalizePath(sub("^--file=", "", script_file_arg[1])))
} else {
  getwd()
}

source(file.path(script_dir, "fig1_theme.R"))

args <- commandArgs(trailingOnly = TRUE)

get_arg <- function(flag, default = NULL) {
  hit <- grep(paste0("^", flag, "="), args, value = TRUE)
  if (length(hit) == 0) return(default)
  sub(paste0("^", flag, "="), "", hit[1])
}

input_dir <- get_arg("--input-dir", ".")
out_png <- get_arg("--out-png", "fig3c_alyrata_threshold_auroc.png")
out_pdf <- get_arg("--out-pdf", "fig3c_alyrata_threshold_auroc.pdf")

summary_files <- list.files(
  input_dir,
  pattern = "H3K(4|27)me3_genome_top.*_retrieval\\.summary\\.tsv$",
  full.names = TRUE
)

if (length(summary_files) == 0) {
  stop("No matching summary files found in: ", input_dir)
}

TEXT_SIZE <- AXIS_TITLE_SIZE / .pt
ANNOT_SIZE <- ANNOTATION_SIZE

below_top10_col <- "#A8C8DA"

threshold_cols <- c(
  "Top 1%"  = "#244F73",
  "Top 5%"  = "#4F86A8",
  "Top 10%" = "#7FAFC8"
)

mark_cols <- c(
  "H3K4me3" = "#2E8B57",
  "H3K27me3" = "#7B3294"
)

parse_summary <- function(path) {
  fname <- basename(path)

  mark <- str_extract(fname, "H3K4me3|H3K27me3")

  peak_percent_from_name <- str_match(
    fname,
    "genome_top(.+?)_retrieval\\.summary\\.tsv$"
  )[, 2] %>%
    as.numeric()

  read_tsv(path, show_col_types = FALSE) %>%
    mutate(
      file = fname,
      mark = case_when(
        mark == "H3K4me3" ~ "H3K4me3",
        mark == "H3K27me3" ~ "H3K27me3",
        TRUE ~ mark
      ),
      peak_percent = if_else(
        !is.na(peak_top_percent),
        as.numeric(peak_top_percent),
        peak_percent_from_name
      ),
      auroc = as.numeric(auroc)
    )
}

plot_df <- map_dfr(summary_files, parse_summary) %>%
  filter(
    mark %in% c("H3K4me3", "H3K27me3"),
    !is.na(peak_percent),
    !is.na(auroc),
    peak_percent > 0
  ) %>%
  mutate(
    mark = factor(mark, levels = c("H3K4me3", "H3K27me3"))
  ) %>%
  arrange(mark, peak_percent)

if (nrow(plot_df) == 0) {
  stop("Summary files were found, but no valid AUROC rows were parsed.")
}

make_dummy_signal <- function(n = 900) {
  x <- seq(0, 1, length.out = n)

  gauss <- function(x, mu, sd, amp) {
    amp * exp(-0.5 * ((x - mu) / sd)^2)
  }

  baseline <- 0.03

  signal <-
    baseline +
    gauss(x, 0.22, 0.020, 2.30) +
    gauss(x, 0.50, 0.028, 1.45) +
    gauss(x, 0.76, 0.034, 0.95)

  signal <- signal / max(signal)

  tibble(x = x, signal = signal)
}

make_threshold_df <- function(sig) {
  cut10 <- 0.32
  cut5  <- 0.48
  cut1  <- 0.66

  bind_rows(
    sig %>%
      filter(signal >= cut10) %>%
      mutate(
        threshold = "Top 10%",
        ymin = cut10,
        ymax = pmin(signal, cut5)
      ),

    sig %>%
      filter(signal >= cut5) %>%
      mutate(
        threshold = "Top 5%",
        ymin = cut5,
        ymax = pmin(signal, cut1)
      ),

    sig %>%
      filter(signal >= cut1) %>%
      mutate(
        threshold = "Top 1%",
        ymin = cut1,
        ymax = signal
      )
  ) %>%
    mutate(
      threshold = factor(
        threshold,
        levels = c("Top 10%", "Top 5%", "Top 1%")
      ),
      above = ymax > ymin,
      run_id = cumsum(
        threshold != lag(threshold, default = first(threshold)) |
          x - lag(x, default = first(x)) > 0.01
      ),
      ribbon_group = paste(threshold, run_id, sep = "_")
    ) %>%
    filter(above)
}

make_threshold_schematic <- function() {
  sig <- make_dummy_signal()
  thr <- make_threshold_df(sig)

  cutoff_df <- tibble(
    threshold = factor(
      c("Top 10%", "Top 5%", "Top 1%"),
      levels = c("Top 10%", "Top 5%", "Top 1%")
    ),
    cutoff = c(0.32, 0.48, 0.66),
    label = c("Top 10%", "Top 5%", "Top 1%")
  )

  ggplot() +
    geom_area(
      data = sig,
      aes(x = x, y = signal),
      fill = below_top10_col,
      color = "grey45",
      linewidth = 0.22
    ) +
    geom_ribbon(
      data = thr,
      aes(
        x = x,
        ymin = ymin,
        ymax = ymax,
        fill = threshold,
        group = ribbon_group
      ),
      alpha = 1
    ) +
    geom_segment(
      data = cutoff_df,
      aes(
        x = 0.155,
        xend = 1.0,
        y = cutoff,
        yend = cutoff,
        color = threshold
      ),
      linewidth = 0.35,
      linetype = "22"
    ) +
    geom_text(
      data = cutoff_df,
      aes(
        x = 0.018,
        y = cutoff,
        label = label,
        color = threshold
      ),
      hjust = 0,
      vjust = 0.5,
      size = ANNOT_SIZE
    ) +
    scale_fill_manual(values = threshold_cols, guide = "none") +
    scale_color_manual(values = threshold_cols, guide = "none") +
    scale_x_continuous(expand = c(0, 0), limits = c(0, 1.0)) +
    scale_y_continuous(expand = expansion(mult = c(0.03, 0.08))) +
    coord_cartesian(clip = "off") +
    labs(x = NULL, y = NULL) +
    theme_fig1() +
    theme(
      axis.line = element_blank(),
      axis.text = element_blank(),
      axis.ticks = element_blank(),
      axis.title = element_blank(),
      panel.grid = element_blank(),
      plot.margin = margin(4, 8, 1, 4)
    )
}

make_auroc_plot <- function(plot_df) {
  #x_breaks <- c(0.1, 0.25, 0.5, 1, 2, 4, 8, 10, 20, 30)
  #x_labels <- c("0.1", "0.25", "0.5", "1", "2", "4", "8", "10", "20", "30")
  x_breaks <- c(0.1, 0.25, 0.5, 1, 2, 4, 8, 16, 32)
  x_labels <- c("0.1", "0.25", "0.5", "1", "2", "4", "8", "16", "32")
  x_limits <- c(0.075, 36)

  ggplot(
    plot_df,
    aes(
      x = peak_percent,
      y = auroc,
      color = mark,
      group = mark
    )
  ) +
    geom_hline(
      yintercept = 0.5,
      linewidth = 0.35,
      linetype = "22",
      color = "grey55"
    ) +
    geom_line(linewidth = 0.9, lineend = "round") +
    geom_point(size = 2.1, stroke = 0) +
    scale_color_manual(
      values = mark_cols,
      name = NULL
    ) +
    scale_x_continuous(
      trans = scales::log2_trans(),
      breaks = x_breaks,
      labels = x_labels,
      limits = x_limits,
      expand = expansion(mult = c(0, 0))
    ) +
    scale_y_continuous(
      limits = c(0.45, 0.92),
      breaks = seq(0.5, 0.9, 0.1),
      expand = expansion(mult = c(0.01, 0.03))
    ) +
    labs(
      x = "Top-ranked genome-wide signal (%)",
      y = "AUROC"
    ) +
    guides(
      color = guide_legend(
        ncol = 1,
        byrow = TRUE,
        override.aes = list(linewidth = 0.9, size = 2.1)
      )
    ) +
    theme_fig1() +
    theme(
      panel.grid = element_blank(),
      axis.text = element_text(color = "black"),
      axis.text.x = element_text(size = AXIS_TEXT_SIZE),
      legend.position = c(0.70, 0.36),
      legend.direction = "vertical",
      legend.justification = "center",
      legend.background = element_blank(),
      legend.key = element_blank(),
      legend.text = element_text(size = AXIS_TEXT_SIZE),
      legend.spacing.y = unit(0.02, "in"),
      plot.margin = margin(4, 8, 6, 8)
    )
}

schematic <- make_threshold_schematic()
auroc_plot <- make_auroc_plot(plot_df)

fig <- schematic / auroc_plot +
  plot_layout(heights = c(1, 1.45))

ggsave(out_png, fig, width = 4.8, height = 4.8, dpi = FIG1_DPI)
ggsave(out_pdf, fig, width = 4.8, height = 4.8, device = cairo_pdf)

write_tsv(
  plot_df,
  str_replace(out_png, "\\.png$", "_parsed_auroc.tsv")
)

cat("\nSaved:\n")
cat(out_png, "\n")
cat(out_pdf, "\n")
cat(str_replace(out_png, "\\.png$", "_parsed_auroc.tsv"), "\n")

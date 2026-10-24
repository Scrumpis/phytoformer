#!/usr/bin/env Rscript
# Fig3c Annotation alyrata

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

below_top10_col <- "#A8C8DA"

threshold_cols <- c(
  "Top 1%" = "#244F73",
  "Top 5%" = "#4F86A8",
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
    "(?:genome|test)_top(.+?)_retrieval\\.summary\\.tsv$"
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
      fold_enrichment_over_random = as.numeric(fold_enrichment_over_random)
    )
}

read_fold_enrichment_summaries <- function(input_dir = ".") {
  summary_files <- list.files(
    input_dir,
    pattern = "H3K(4|27)me3_(genome|test)_top.*_retrieval\\.summary\\.tsv$",
    full.names = TRUE
  )

  if (length(summary_files) == 0) {
    stop("No matching summary files found in: ", input_dir, call. = FALSE)
  }

  plot_df <- map_dfr(summary_files, parse_summary) %>%
    filter(
      mark %in% c("H3K4me3", "H3K27me3"),
      !is.na(peak_percent),
      !is.na(fold_enrichment_over_random),
      peak_percent > 0
    ) %>%
    mutate(mark = factor(mark, levels = c("H3K27me3", "H3K4me3"))) %>%
    arrange(mark, peak_percent)

  if (nrow(plot_df) == 0) {
    stop("Summary files were found, but no valid fold-enrichment rows were parsed.", call. = FALSE)
  }

  plot_df
}

make_dummy_signal <- function(n = 1200, seed = 3) {
  set.seed(seed)

  x <- seq(0, 1, length.out = n)

  gauss <- function(x, mu, sd, amp) {
    amp * exp(-0.5 * ((x - mu) / sd)^2)
  }

  baseline <- 0.04

  peak1 <- gauss(x, 0.220, 0.018, 2.20) +
    gauss(x, 0.235, 0.028, 0.50)

  peak2 <- gauss(x, 0.500, 0.027, 1.35) +
    gauss(x, 0.485, 0.020, 0.28)

  peak3 <- gauss(x, 0.760, 0.036, 0.88) +
    gauss(x, 0.785, 0.050, 0.18)

  # Low background bumps below the top-10% threshold.
  # These are intentionally small and smooth so the schematic stays rounded/clean.
  noise_centers <- runif(34, 0.03, 0.97)
  noise_sds <- runif(34, 0.0035, 0.012)
  noise_amps <- runif(34, 0.04, 0.18)

  background_noise <- purrr::map2_dfc(
    noise_centers,
    seq_along(noise_centers),
    ~ gauss(x, .x, noise_sds[.y], noise_amps[.y])
  ) %>%
    rowSums()

  signal <- baseline + background_noise + peak1 + peak2 + peak3
  signal <- pmax(signal, 0)

  # Add gentle smooth texture so peaks are less perfect but still clean
  texture <- rnorm(n, mean = 0, sd = 0.045)
  texture <- as.numeric(stats::filter(texture, rep(1 / 31, 31), sides = 2))
  texture[is.na(texture)] <- 0

  signal <- signal * pmax(0.85, 1 + texture)

  signal <- signal / max(signal)

  tibble(x = x, signal = signal)
}

make_threshold_df <- function(sig) {
  cut10 <- 0.32
  cut5 <- 0.48
  cut1 <- 0.66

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
      threshold = factor(threshold, levels = c("Top 10%", "Top 5%", "Top 1%")),
      above = ymax > ymin,
      run_id = cumsum(
        threshold != dplyr::lag(threshold, default = threshold[1]) |
          x - dplyr::lag(x, default = x[1]) > 0.01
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
    label = c("Top 2%", "Top 1%", "Top 0.5%")
  )

  ggplot() +
    geom_area(
      data = sig,
      aes(x = x, y = signal),
      fill = below_top10_col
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

    # Colored dashed line
    geom_segment(
      data = cutoff_df,
      aes(
        x = -0.007,
        xend = 1.0,
        y = cutoff,
        yend = cutoff,
        color = threshold
      ),
      linewidth = 0.45,
      linetype = "22"
    ) +
    geom_text(
      data = cutoff_df,
      aes(
        x = -0.240,
        y = cutoff,
        label = label,
        color = threshold
      ),
      hjust = 0,
      vjust = 0.5,
      size = text_pt(ANNOTATION_SIZE),
      family = FONT_FAMILY
    ) +
    scale_fill_manual(values = threshold_cols, guide = "none") +
    scale_color_manual(values = threshold_cols, guide = "none") +
    scale_x_continuous(expand = c(0, 0)) +
    scale_y_continuous(expand = expansion(mult = c(0.03, 0.07))) +
    coord_cartesian(xlim = c(0, 1), clip = "off") +
    labs(x = NULL, y = NULL) +
    theme_fig1() +
    theme(
      axis.line = element_blank(),
      axis.text = element_blank(),
      axis.ticks = element_blank(),
      axis.title = element_blank(),
      panel.grid = element_blank(),
      plot.margin = margin(0, 0, 4, 30)
    )
}

make_single_fold_plot <- function(plot_df, mark_name, show_x = FALSE) {
  x_breaks <- c(0.1, 0.2, 0.5, 1, 2, 4, 8, 16, 32)
  x_labels <- c("0.1", "0.2", "0.5", "1", "2", "4", "8", "16", "32")
  x_limits <- c(0.075, 36)

  df_mark <- plot_df %>%
    filter(mark == mark_name) %>%
    arrange(peak_percent)

  y_max <- max(df_mark$fold_enrichment_over_random, na.rm = TRUE)
  y_upper <- ceiling(y_max * 1.12)

  ggplot(df_mark, aes(x = peak_percent, y = fold_enrichment_over_random)) +
    geom_hline(
      yintercept = 1,
      linewidth = 0.35,
      linetype = "22",
      color = "grey55"
    ) +
    geom_line(
      color = mark_cols[[mark_name]],
      linewidth = 0.45,
      lineend = "round",
      linejoin = "round"
    ) +
    annotate(
      "text",
      x = 0.085,
      y = 1 + y_upper * 0.025,
      label = "Random",
      hjust = 0,
      vjust = -0.15,
      size = text_pt(ANNOTATION_SIZE),
      family = FONT_FAMILY,
      color = "grey45"
    ) +
    annotate(
      "text",
      x = 0.085,
      y = y_upper,
      label = mark_name,
      hjust = 0,
      vjust = 1.25,
      size = text_pt(ANNOTATION_SIZE),
      family = FONT_FAMILY,
      color = mark_cols[[mark_name]]
    ) +
    scale_x_continuous(
      trans = scales::log2_trans(),
      breaks = x_breaks,
      labels = if (show_x) x_labels else NULL,
      limits = x_limits,
      expand = expansion(mult = c(0, 0))
    ) +
    scale_y_continuous(
      limits = c(0, y_upper),
      breaks = pretty_breaks(n = 4),
      expand = expansion(mult = c(0.01, 0.03))
    ) +
    labs(
      x = if (show_x) "Signal threshold (%)" else NULL,
      y = NULL
    ) +
    coord_cartesian(clip = "off") +
    theme_fig1() +
    theme(
      panel.grid = element_blank(),
      axis.line = element_line(color = "black", linewidth = 0.35),
      axis.title.x = element_text(size = AXIS_TITLE_SIZE),
      axis.text = element_text(color = "black"),
      axis.text.x = element_text(size = AXIS_TEXT_SIZE),
      axis.title.y = element_blank(),
      axis.title.y.left = element_blank(),
      axis.ticks.x = if (show_x) element_line() else element_blank(),
      axis.text.y = element_text(size = AXIS_TEXT_SIZE),
      plot.margin = margin(1, 2, 1, 0)
    )
}

make_y_axis_label <- function() {
  ggplot() +
    annotate(
      "text",
      x = 0.76,
      y = 0.52,
      label = "Fold enrichment",
      angle = 90,
      hjust = 0.5,
      vjust = 0.5,
      size = text_pt(AXIS_TITLE_SIZE),
      family = FONT_FAMILY
    ) +
    coord_cartesian(xlim = c(0, 1), ylim = c(0, 1), clip = "off") +
    theme_void() +
    theme(plot.margin = margin(0, 0, 0, 0))
}

make_fig3c <- function(
    input_dir = ".",
    verbose = TRUE
) {
  plot_df <- read_fold_enrichment_summaries(input_dir = input_dir)

  if (verbose) {
    cat("\nParsed fold-enrichment rows:\n")
    print(
      plot_df %>%
        count(mark, name = "n") %>%
        arrange(mark)
    )
  }

  schematic <- make_threshold_schematic()

  h3k4_plot <- make_single_fold_plot(
    plot_df = plot_df,
    mark_name = "H3K4me3",
    show_x = FALSE
  )

  h3k27_plot <- make_single_fold_plot(
    plot_df = plot_df,
    mark_name = "H3K27me3",
    show_x = TRUE
  )

  y_axis_label <- make_y_axis_label()

  schematic_row <- plot_spacer() + schematic +
    plot_layout(widths = c(0.27, 1))

  line_plots <- h3k4_plot / h3k27_plot +
    plot_layout(heights = c(1, 1))

  line_plot_block <- y_axis_label + line_plots +
    plot_layout(widths = c(0.12, 1))

  fig <- schematic_row / line_plot_block / plot_spacer() +
    plot_layout(heights = c(0.48, 2.25, 0.01)) &
    theme(plot.margin = margin(2, 2, 2, 2))

  attr(fig, "parsed_fold_enrichment") <- plot_df

  fig
}

run_fig3c_cli <- function() {
  args <- commandArgs(trailingOnly = TRUE)

  get_arg <- function(flag, default = NULL) {
    hit <- grep(paste0("^", flag, "="), args, value = TRUE)
    if (length(hit) == 0) return(default)
    sub(paste0("^", flag, "="), "", hit[1])
  }

  input_dir <- get_arg("--input-dir", ".")
  out_png <- get_arg("--out-png", "fig3c_alyrata_threshold_fold_enrichment.png")
  out_pdf <- get_arg("--out-pdf", "fig3c_alyrata_threshold_fold_enrichment.pdf")

  fig <- make_fig3c(
    input_dir = input_dir,
    verbose = TRUE
  )

  parsed_tsv <- str_replace(out_png, "\\.png$", "_parsed_fold_enrichment.tsv")

  ggsave(
    out_png,
    fig,
    width = 2.94,
    height = 5.38,
    units = "in",
    dpi = FIG1_DPI
  )

  ggsave(
    out_pdf,
    fig,
    width = 2.94,
    height = 5.38,
    units = "in",
    device = cairo_pdf
  )

  write_tsv(
    attr(fig, "parsed_fold_enrichment"),
    parsed_tsv
  )

  cat("\nSaved:\n")
  cat(out_png, "\n")
  cat(out_pdf, "\n")
  cat(parsed_tsv, "\n")

  invisible(fig)
}

if (sys.nframe() == 0) {
  run_fig3c_cli()
}

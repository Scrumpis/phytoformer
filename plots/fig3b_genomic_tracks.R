#!/usr/bin/env Rscript

suppressPackageStartupMessages({
  library(rtracklayer)
  library(GenomicRanges)
  library(ggplot2)
  library(patchwork)
})

script_file_arg <- grep("^--file=", commandArgs(FALSE), value = TRUE)
script_dir <- if (length(script_file_arg) > 0) {
  dirname(normalizePath(sub("^--file=", "", script_file_arg[1])))
} else {
  getwd()
}
source(file.path(script_dir, "fig1_theme.R"))

`%||%` <- function(x, y) if (is.null(x)) y else x

axis_title_pt <- theme_fig1()$axis.title.x$size %||%
  theme_fig1()$axis.title$size %||%
  10

TEXT_SIZE <- axis_title_pt / .pt
TRACK_LABEL_SIZE <- TEXT_SIZE * 0.75
COORD_LABEL_SIZE <- TEXT_SIZE
SCALE_LABEL_SIZE <- TEXT_SIZE * 0.85

args <- commandArgs(trailingOnly = TRUE)
outdir <- ifelse(length(args) >= 1, args[1], ".")
dir.create(outdir, showWarnings = FALSE, recursive = TRUE)

display_bin_bp <- 25
scale_quantile <- 0.995
show_scale_bar <- FALSE

pred_color <- "#3B6C8E"
true_color <- "#f28e1c"

bw_dir <- "/mnt/gs21/scratch/john7932/enformer/alyrata/zero_shot/predictions"

# EDIT THESE TO MATCH THE IGV WINDOW
region_chr <- "scaffold_1"
region_start <- 1
region_end <- 10000

tracks <- data.frame(
  label = c(
    "H3K36me3",
    "H3K9ac",
    "H3K27ac",
    "H3K4me3",
    "True H3K4me3",
    "H2A.Z",
    "H3K27me3",
    "True H3K27me3"
  ),
  path = file.path(
    bw_dir,
    c(
      "SRR17488650_avg2.pred.bin128.bw", # H3K36ME3
      "SRR15853578_avg2.pred.bin128.bw", # H3K9AC
      "SRR15853579_avg2.pred.bin128.bw", # H3K27AC
      "SRR27927418_avg2.pred.bin128.bw", # H3K4ME3
      "SRR1162929_avg2.dedup.bw",        # H3K4ME3 true data
      "SRR11680167_avg2.pred.bin128.bw", # H2AZ
      "SRR25249657_avg2.pred.bin128.bw", # H3K27ME3
      "SRR1162931_avg2.dedup.bw"         # H3K27ME3 true data
    )
  ),
  color = c(
    "#8DAA3B", # H3K36ME3
    "#3CB371", # H3K9AC
    "#66A61E", # H3K27AC
    "#2E8B57", # H3K4ME3
    "#f28e1c", # true data
    "#6FA8DC", # H2AZ
    "#7B3294", # H3K27ME3
    "#f28e1c"  # true data
  ),
  stringsAsFactors = FALSE
)

missing_files <- tracks$path[!file.exists(tracks$path)]
if (length(missing_files) > 0) {
  stop(
    "These bigWig files were not found:\n",
    paste(missing_files, collapse = "\n")
  )
}

read_bw_region <- function(path, chr, start_pos, end_pos) {
  gr <- GRanges(chr, IRanges(start_pos, end_pos))
  x <- import(path, which = gr, as = "GRanges")

  if (length(x) == 0) {
    return(data.frame(start = start_pos, end = end_pos, score = 0))
  }

  data.frame(
    start = start(x),
    end = end(x),
    score = mcols(x)$score
  )
}

bin_signal_mean <- function(df, region_start, region_end, bin_bp = 25) {
  bins <- data.frame(start = seq(region_start, region_end, by = bin_bp))
  bins$end <- pmin(bins$start + bin_bp - 1, region_end)
  bins$score <- 0

  for (i in seq_len(nrow(bins))) {
    hit <- df$start <= bins$end[i] & df$end >= bins$start[i]

    if (any(hit)) {
      overlap_start <- pmax(df$start[hit], bins$start[i])
      overlap_end <- pmin(df$end[hit], bins$end[i])
      overlap_width <- overlap_end - overlap_start + 1

      bins$score[i] <- weighted.mean(
        df$score[hit],
        w = overlap_width,
        na.rm = TRUE
      )
    }
  }

  bins
}

get_track_ymax <- function(dat, q = 0.995) {
  vals <- dat$score[is.finite(dat$score)]
  if (length(vals) == 0 || max(vals, na.rm = TRUE) <= 0) return(1)

  ymax <- as.numeric(quantile(vals, probs = q, na.rm = TRUE))
  if (!is.finite(ymax) || ymax <= 0) ymax <- max(vals, na.rm = TRUE)
  if (!is.finite(ymax) || ymax <= 0) ymax <- 1

  ymax
}

make_track_plot <- function(path, label, color, chr, region_start, region_end) {
  raw <- read_bw_region(path, chr, region_start, region_end)
  dat <- bin_signal_mean(raw, region_start, region_end, bin_bp = display_bin_bp)

  ymax <- get_track_ymax(dat, q = scale_quantile)
  dat$score_plot <- pmin(dat$score, ymax)

  region_width <- region_end - region_start + 1

  ggplot(dat) +
    geom_rect(
      aes(xmin = start, xmax = end + 1, ymin = 0, ymax = score_plot),
      fill = color,
      color = color,
      linewidth = 0
    ) +
    annotate(
      "text",
      x = region_start - 0.018 * region_width,
      y = ymax * 0.65,
      label = label,
      hjust = 1,
      vjust = 0.5,
      size = TRACK_LABEL_SIZE,
      color = "black",
      fontface = "plain"
    ) +
    scale_x_continuous(expand = c(0, 0)) +
    scale_y_continuous(expand = c(0, 0)) +
    coord_cartesian(
      xlim = c(region_start, region_end),
      ylim = c(0, ymax * 1.35),
      clip = "off"
    ) +
    theme_void() +
    theme(plot.margin = margin(5, 8, 5, 80))
}

make_region_label <- function(chr, region_start, region_end) {
  region_label <- paste0(
    chr, ":",
    sprintf("%.2f", region_start / 1e6),
    "\u2013",
    sprintf("%.2f", region_end / 1e6),
    " Mb"
  )

  ggplot() +
    annotate(
      "text",
      x = 0.5,
      y = 0.5,
      label = region_label,
      size = COORD_LABEL_SIZE,
      color = "black",
      fontface = "plain"
    ) +
    theme_void() +
    theme(plot.margin = margin(0, 5, 0, 5))
}

make_scale_bar <- function(region_start, region_end) {
  ggplot() +
    geom_segment(
      aes(x = region_start, xend = region_end, y = 0, yend = 0),
      linewidth = 0.3
    ) +
    annotate(
      "text",
      x = mean(c(region_start, region_end)),
      y = 0.15,
      label = paste0(round((region_end - region_start + 1) / 1000), " kb"),
      size = SCALE_LABEL_SIZE,
      color = "black",
      fontface = "plain"
    ) +
    scale_x_continuous(limits = c(region_start, region_end), expand = c(0, 0)) +
    scale_y_continuous(limits = c(-0.05, 0.3), expand = c(0, 0)) +
    theme_void() +
    theme(plot.margin = margin(0, 8, 0, 80))
}

track_plots <- lapply(seq_len(nrow(tracks)), function(i) {
  make_track_plot(
    path = tracks$path[i],
    label = tracks$label[i],
    color = tracks$color[i],
    chr = region_chr,
    region_start = region_start,
    region_end = region_end
  )
})

track_stack <- wrap_plots(track_plots, ncol = 1)

if (show_scale_bar) {
  fig <- make_scale_bar(region_start, region_end) /
    track_stack /
    make_region_label(region_chr, region_start, region_end) +
    plot_layout(heights = c(0.25, 8, 0.25))
} else {
  fig <- track_stack /
    make_region_label(region_chr, region_start, region_end) +
    plot_layout(heights = c(8, 0.25))
}

save_fig1(
  fig,
  "fig3b_alyrata_zeroshot_tracks",
  outdir = outdir,
  width = 10.8,
  height = 4.2
)

message("Wrote: ", file.path(outdir, "fig3b_alyrata_zeroshot_tracks.pdf"))
message("Wrote: ", file.path(outdir, "fig3b_alyrata_zeroshot_tracks.png"))

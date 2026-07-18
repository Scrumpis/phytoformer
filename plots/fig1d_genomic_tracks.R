#!/usr/bin/env Rscript

library(rtracklayer)
library(GenomicRanges)
library(ggplot2)
library(patchwork)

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
#SCALE_LABEL_SIZE <- ANNOTATION_SIZE

region_chr   <- "Chr4"
region_end   <- 14030000
region_start <- region_end - 10000 + 1

args <- commandArgs(trailingOnly = TRUE)
outdir <- ifelse(length(args) >= 1, args[1], ".")
dir.create(outdir, showWarnings = FALSE, recursive = TRUE)

display_bin_bp <- 25
scale_quantile <- 0.995

tracks <- data.frame(
  label = c("Zero-shot", "R = 0.46", "R = 0.2", "R = 0"),
  path = c(
    "/mnt/gs21/scratch/john7932/enformer/athaliana/zeroshot/predictions/ENCFF033QAN.pred.bin128.fixed.bw",
    "/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/averaged_bws/SRR11685306_avg2.dedup.bw",
    "/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/averaged_bws/SRR15853525_avg2.dedup.bw",
    "/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/averaged_bws/SRR5829231_avg2.dedup.bw"
  ),
  color = c("#3B6C8E", "#f28e1c", "#f28e1c", "#f28e1c"),
  stringsAsFactors = FALSE
)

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

make_scale_bar <- function() {
  ggplot() +
    geom_segment(
      aes(x = region_start, xend = region_end, y = 0, yend = 0),
      linewidth = 0.35
    ) +
    geom_segment(
      aes(x = region_start, xend = region_start, y = -0.06, yend = 0.06),
      linewidth = 0.35
    ) +
    geom_segment(
      aes(x = region_end, xend = region_end, y = -0.06, yend = 0.06),
      linewidth = 0.35
    ) +
    annotate(
      "text",
      x = mean(c(region_start, region_end)),
      y = 0.13,
      label = "10 kb",
      size = ANNOTATION_SIZE,
      color = "black",
      fontface = "plain"
    ) +
    scale_x_continuous(limits = c(region_start, region_end), expand = c(0, 0)) +
    scale_y_continuous(limits = c(-0.10, 0.32), expand = c(0, 0)) +
    theme_void() +
    theme(plot.margin = margin(8, 10, 4, 10))
}

make_track_plot <- function(path, label, color) {
  raw <- read_bw_region(path, region_chr, region_start, region_end)
  dat <- bin_signal_mean(raw, region_start, region_end, bin_bp = display_bin_bp)

  ymax <- get_track_ymax(dat, q = scale_quantile)
  dat$score_plot <- pmin(dat$score, ymax)

  ggplot(dat) +
    geom_rect(
      aes(xmin = start, xmax = end + 1, ymin = 0, ymax = score_plot),
      fill = color,
      color = color,
      linewidth = 0
    ) +
    annotate(
      "text",
      x = mean(c(region_start, region_end)),
      y = ymax * 1.25,
      label = label,
      hjust = 0.5,
      vjust = 0.5,
      size = TEXT_SIZE,
      color = "black",
      fontface = "plain"
    ) +
    scale_x_continuous(limits = c(region_start, region_end), expand = c(0, 0)) +
    scale_y_continuous(limits = c(0, ymax * 1.35), expand = c(0, 0)) +
    coord_cartesian(clip = "off") +
    theme_void() +
    theme(plot.margin = margin(10, 10, 10, 10))
}

make_region_label <- function() {
  region_label <- paste0(
    region_chr, ":",
    sprintf("%.2f", region_start / 1e6),
    "\u2013",
    sprintf("%.2f", region_end / 1e6),
    " Mb"
  )

  ggplot() +
    annotate(
      "text",
      x = 0.5,
      y = 0.75,
      label = region_label,
      size = TEXT_SIZE,
      color = "black",
      fontface = "plain"
    ) +
    theme_void() +
    theme(plot.margin = margin(0, 10, 0, 10))
}

track_plots <- lapply(seq_len(nrow(tracks)), function(i) {
  make_track_plot(
    path = tracks$path[i],
    label = tracks$label[i],
    color = tracks$color[i]
  )
})

fig <- make_scale_bar() /
  wrap_plots(track_plots, ncol = 1) /
  make_region_label() +
  plot_layout(heights = c(0.38, 4.8, 0.25))

save_fig1(
  fig,
  "fig1d_human_zeroshot_athaliana_tracks",
  outdir = outdir,
  width = 6.8,
  height = 4.8
)

message("Wrote: ", file.path(outdir, "fig1d_human_zeroshot_athaliana_tracks.pdf"))
message("Wrote: ", file.path(outdir, "fig1d_human_zeroshot_athaliana_tracks.png"))

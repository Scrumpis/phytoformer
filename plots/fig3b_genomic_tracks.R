#!/usr/bin/env Rscript
#Fig3b genomic tracks alyrata

suppressPackageStartupMessages({
  library(rtracklayer)
  library(GenomicRanges)
  library(ggplot2)
  library(patchwork)
  library(Rsamtools)
})

script_file_arg <- grep("^--file=", commandArgs(FALSE), value = TRUE)
script_dir <- if (length(script_file_arg) > 0) {
  dirname(normalizePath(sub("^--file=", "", script_file_arg[1])))
} else {
  getwd()
}

source(file.path(script_dir, "fig1_theme.R"))

`%||%` <- function(x, y) if (is.null(x)) y else x

TRACK_LABEL_SIZE_MM <- TRACK_LABEL_SIZE # / .pt
R_LABEL_SIZE_MM <- ANNOTATION_SIZE # / .pt
COORD_LABEL_SIZE_MM <- REGION_LABEL_SIZE # / .pt
SCALE_LABEL_SIZE_MM <- AXIS_TEXT_SIZE # / .pt

TRACK_LEFT_MARGIN <- 60
TRACK_RIGHT_MARGIN <- 4
TRACK_VERTICAL_MARGIN <- 4
LABEL_X_OFFSET <- 0.085

make_default_fig3b_tracks <- function(
    pred_bw_dir = "/mnt/gs21/scratch/john7932/enformer/alyrata/zero_shot/predictions",
    true_bw_dir = "/mnt/gs21/scratch/john7932/enformer/alyrata/preprocess/averaged_bws"
) {
  data.frame(
    label = c(
      "H3K36me3",
      "H3K9ac",
      "H3K27ac",
      "H3K4me3",
      "True\nH3K4me3",
      "H2A.Z",
      "H3K27me3",
      "True\nH3K27me3"
    ),
    r_label = c(
      "R = 0.59",
      "R = 0.63",
      "R = 0.66",
      "R = 0.67",
      "",
      "R = 0.31 / 0.33",
      "R = 0.55",
      ""
    ),
    path = c(
      file.path(pred_bw_dir, "SRR17488650_avg2.pred.bin128.bw"),
      file.path(pred_bw_dir, "SRR15853578_avg2.pred.bin128.bw"),
      file.path(pred_bw_dir, "SRR15853579_avg2.pred.bin128.bw"),
      file.path(pred_bw_dir, "SRR27927418_avg2.pred.bin128.bw"),
      file.path(true_bw_dir, "SRR1162929_avg2.dedup.bw"),
      file.path(pred_bw_dir, "SRR11680167_avg2.pred.bin128.bw"),
      file.path(pred_bw_dir, "SRR25249657_avg2.pred.bin128.bw"),
      file.path(true_bw_dir, "SRR1162931_avg2.dedup.bw")
    ),
    color = c(
      "#8DAA3B",
      "#3CB371",
      "#66A61E",
      "#2E8B57",
      "#f28e1c",
      "#6FA8DC",
      "#7B3294",
      "#f28e1c"
    ),
    stringsAsFactors = FALSE
  )
}

validate_fig3b_inputs <- function(fasta_path, region_chr, tracks) {
  if (!file.exists(fasta_path)) {
    stop("FASTA file was not found:\n", fasta_path, call. = FALSE)
  }

  fai_path <- paste0(fasta_path, ".fai")
  if (!file.exists(fai_path)) {
    indexFa(fasta_path)
  }

  fai <- scanFaIndex(fasta_path)
  fai_seqnames <- as.character(seqnames(fai))

  if (!region_chr %in% fai_seqnames) {
    stop(
      "Region chromosome/scaffold was not found in FASTA index:\n",
      region_chr,
      "\nAvailable seqnames include:\n",
      paste(head(fai_seqnames, 20), collapse = "\n"),
      call. = FALSE
    )
  }

  missing_files <- tracks$path[!file.exists(tracks$path)]

  if (length(missing_files) > 0) {
    stop(
      "These bigWig files were not found:\n",
      paste(missing_files, collapse = "\n"),
      call. = FALSE
    )
  }

  invisible(TRUE)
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

  if (length(vals) == 0 || max(vals, na.rm = TRUE) <= 0) {
    return(1)
  }

  ymax <- as.numeric(quantile(vals, probs = q, na.rm = TRUE))

  if (!is.finite(ymax) || ymax <= 0) {
    ymax <- max(vals, na.rm = TRUE)
  }

  if (!is.finite(ymax) || ymax <= 0) {
    ymax <- 1
  }

  ymax
}

make_track_plot <- function(
    path,
    label,
    r_label,
    color,
    chr,
    region_start,
    region_end,
    display_bin_bp = 25,
    scale_quantile = 0.995
) {
  raw <- read_bw_region(path, chr, region_start, region_end)
  dat <- bin_signal_mean(raw, region_start, region_end, bin_bp = display_bin_bp)

  ymax <- get_track_ymax(dat, q = scale_quantile)
  dat$score_plot <- pmin(dat$score, ymax)

  region_width <- region_end - region_start + 1
  label_y <- ifelse(grepl("\n", label), ymax * 0.58, ymax * 0.70)

  p <- ggplot(dat) +
    geom_rect(
      aes(xmin = start, xmax = end + 1, ymin = 0, ymax = score_plot),
      fill = color,
      color = color,
      linewidth = 0
    ) +
    annotate(
      "text",
      x = region_start - LABEL_X_OFFSET * region_width,
      y = label_y,
      label = label,
      hjust = 0.5,
      vjust = 0.5,
      size = TRACK_LABEL_SIZE_MM,
      family = FONT_FAMILY,
      lineheight = 0.175,
      color = "black"
    ) +
    scale_x_continuous(expand = c(0, 0)) +
    scale_y_continuous(expand = c(0, 0)) +
    coord_cartesian(
      xlim = c(region_start, region_end),
      ylim = c(0, ymax * 1.45),
      clip = "off"
    ) +
    theme_void(base_family = FONT_FAMILY) +
    theme(
      text = element_text(family = FONT_FAMILY),
      plot.margin = margin(
        TRACK_VERTICAL_MARGIN,
        TRACK_RIGHT_MARGIN,
        TRACK_VERTICAL_MARGIN,
        TRACK_LEFT_MARGIN
      )
    )

  if (!is.na(r_label) && r_label != "") {
    p <- p +
      annotate(
        "text",
        x = region_end - 0.010 * region_width,
        y = ymax * 1.30,
        label = r_label,
        hjust = 1,
        vjust = 1,
        size = R_LABEL_SIZE_MM,
        family = FONT_FAMILY,
        color = "black"
      )
  }

  p
}

make_spacer_plot <- function() {
  ggplot() +
    theme_void(base_family = FONT_FAMILY) +
    theme(plot.margin = margin(0, 0, 0, 0))
}

make_region_label <- function(region_start, region_end) {
  region_label <- paste0(
    "Scaffold 4:",
    sprintf("%.2f", region_start / 1e6),
    "\u2013",
    sprintf("%.2f", region_end / 1e6),
    " Mb"
  )

  ggplot() +
    annotate(
      "text",
      x = 0.5,
      y = 0.35,
      label = region_label,
      size = COORD_LABEL_SIZE_MM,
      family = FONT_FAMILY,
      color = "black"
    ) +
    xlim(0, 1) +
    ylim(0, 1) +
    theme_void(base_family = FONT_FAMILY) +
    theme(
      text = element_text(family = FONT_FAMILY),
      plot.margin = margin(2, 5, 6, 5)
    )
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
      size = SCALE_LABEL_SIZE_MM,
      family = FONT_FAMILY,
      color = "black"
    ) +
    scale_x_continuous(limits = c(region_start, region_end), expand = c(0, 0)) +
    scale_y_continuous(limits = c(-0.05, 0.3), expand = c(0, 0)) +
    theme_void(base_family = FONT_FAMILY) +
    theme(
      text = element_text(family = FONT_FAMILY),
      plot.margin = margin(0, TRACK_RIGHT_MARGIN, 0, TRACK_LEFT_MARGIN)
    )
}

make_fig3b <- function(
    pred_bw_dir = "/mnt/gs21/scratch/john7932/enformer/alyrata/zero_shot/predictions",
    true_bw_dir = "/mnt/gs21/scratch/john7932/enformer/alyrata/preprocess/averaged_bws",
    fasta_path = "/mnt/gs21/scratch/john7932/enformer/alyrata/preprocess/Alyrata_384_v1_scaffs1-8.fa",
    region_chr = "scaffold_4",
    region_start = 21900000,
    region_end = 21950000,
    display_bin_bp = 25,
    scale_quantile = 0.995,
    show_scale_bar = FALSE,
    tracks = NULL,
    verbose = TRUE
) {
  if (is.null(tracks)) {
    tracks <- make_default_fig3b_tracks(
      pred_bw_dir = pred_bw_dir,
      true_bw_dir = true_bw_dir
    )
  }

  validate_fig3b_inputs(
    fasta_path = fasta_path,
    region_chr = region_chr,
    tracks = tracks
  )

  if (verbose) {
    message("Building Fig3b tracks for ", region_chr, ":", region_start, "-", region_end)
  }

  track_plots <- lapply(seq_len(nrow(tracks)), function(i) {
    make_track_plot(
      path = tracks$path[i],
      label = tracks$label[i],
      r_label = tracks$r_label[i],
      color = tracks$color[i],
      chr = region_chr,
      region_start = region_start,
      region_end = region_end,
      display_bin_bp = display_bin_bp,
      scale_quantile = scale_quantile
    )
  })

  coord_plot <- make_region_label(region_start, region_end)

  spacer_h2az_1 <- make_spacer_plot()
  spacer_h2az_2 <- make_spacer_plot()

  plot_list <- list(
    track_plots[[1]],
    track_plots[[2]],
    track_plots[[3]],
    track_plots[[4]],
    track_plots[[5]],
    spacer_h2az_1,
    track_plots[[6]],
    spacer_h2az_2,
    track_plots[[7]],
    track_plots[[8]],
    coord_plot
  )

  height_vec <- c(
    rep(1.24, 5),
    0.22,
    1.24,
    0.22,
    rep(1.24, 2),
    0.55
  )

  if (show_scale_bar) {
    scale_plot <- make_scale_bar(region_start, region_end)
    plot_list <- c(list(scale_plot), plot_list)
    height_vec <- c(0.24, height_vec)
  }

  fig <- wrap_plots(
    plot_list,
    ncol = 1,
    heights = height_vec
  )

  fig
}

run_fig3b_cli <- function() {
  args <- commandArgs(trailingOnly = TRUE)

  outdir <- ifelse(length(args) >= 1, args[1], ".")
  dir.create(outdir, showWarnings = FALSE, recursive = TRUE)

  fig <- make_fig3b(verbose = TRUE)

  save_fig1(
    fig,
    "fig3b_alyrata_zeroshot_tracks",
    outdir = outdir,
    width = 5.7,
    height = 5.18
  )

  message("Wrote: ", file.path(outdir, "fig3b_alyrata_zeroshot_tracks.pdf"))
  message("Wrote: ", file.path(outdir, "fig3b_alyrata_zeroshot_tracks.png"))

  invisible(fig)
}

if (sys.nframe() == 0) {
  run_fig3b_cli()
}

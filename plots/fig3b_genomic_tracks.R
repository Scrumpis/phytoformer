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

TRACK_LABEL_SIZE_MM <- text_pt(TRACK_LABEL_SIZE)
R_LABEL_SIZE_MM <- text_pt(ANNOTATION_SIZE)
COORD_LABEL_SIZE_MM <- text_pt(REGION_LABEL_SIZE)
SCALE_LABEL_SIZE_MM <- text_pt(AXIS_TEXT_SIZE)

TRACK_LEFT_MARGIN <- 34
TRACK_RIGHT_MARGIN <- 2
TRACK_VERTICAL_MARGIN <- 1
LABEL_X_OFFSET <- 0.065
GROUP_BRACKET_WIDTH_FRACTION <- 0.065
GROUP_BRACKET_COLOR <- "grey25"

make_default_fig3b_tracks <- function(
    pred_bw_dir,
    true_bw_dir,
    observed_manifest = NULL,
    pairwise_metrics,
    metadata_file,
    region_chr,
    region_start,
    region_end,
    display_bin_bp
) {
  metrics <- read.csv(pairwise_metrics, stringsAsFactors = FALSE)
  metadata <- read.delim(metadata_file, stringsAsFactors = FALSE)
  identifiers <- c(
    "SRR17488650_avg2", "SRR15853578_avg2", "SRR15853579_avg2",
    "SRR27927418_avg2", "SRR11680167_avg2", "SRR25249657_avg2"
  )
  indices <- metadata$index[match(identifiers, metadata$identifier)]
  if (anyNA(indices)) stop("Figure 3b identifiers are missing from metadata", call. = FALSE)
  genome_wide_r <- function(identifier, target_index) {
    pred_index <- indices[match(identifier, identifiers)]
    hit <- metrics[metrics$pred_idx == pred_index & metrics$targ_idx == target_index, ]
    if (nrow(hit) != 1 || !is.finite(hit$pearson_raw)) {
      stop("Missing unique canonical Figure 3b correlation for ", identifier,
           " target ", target_index, call. = FALSE)
    }
    as.numeric(hit$pearson_raw)
  }
  observed_path <- function(identifier, legacy_name) {
    if (is.null(observed_manifest)) return(file.path(true_bw_dir, legacy_name))
    manifest <- read.delim(observed_manifest, stringsAsFactors = FALSE)
    hit <- manifest$file[manifest$identifier == identifier]
    if (length(hit) != 1) {
      stop("Missing unique observed BigWig for ", identifier, call. = FALSE)
    }
    hit
  }
  h3k4me3_observed <- observed_path("SRR1162929_avg2", "SRR1162929_avg2.dedup.bw")
  h3k27me3_observed <- observed_path("SRR1162931_avg2", "SRR1162931_avg2.dedup.bw")
  tracks <- data.frame(
    label = c(
      "H3K36me3",
      "H3K9ac",
      "H3K27ac",
      "H3K4me3",
      "Observed\nH3K4me3",
      "H2A.Z",
      "H3K27me3",
      "Observed\nH3K27me3"
    ),
    path = c(
      file.path(pred_bw_dir, "SRR17488650_avg2.pred.bin128.bw"),
      file.path(pred_bw_dir, "SRR15853578_avg2.pred.bin128.bw"),
      file.path(pred_bw_dir, "SRR15853579_avg2.pred.bin128.bw"),
      file.path(pred_bw_dir, "SRR27927418_avg2.pred.bin128.bw"),
      h3k4me3_observed,
      file.path(pred_bw_dir, "SRR11680167_avg2.pred.bin128.bw"),
      file.path(pred_bw_dir, "SRR25249657_avg2.pred.bin128.bw"),
      h3k27me3_observed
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

  comparisons <- data.frame(
    track_row = c(1, 2, 3, 4, 6, 6, 7),
    assay = c(
      "H3K36me3", "H3K9ac", "H3K27ac", "H3K4me3",
      "H2A.Z -> H3K4me3", "H2A.Z -> H3K27me3", "H3K27me3"
    ),
    prediction_identifier = c(
      "SRR17488650_avg2", "SRR15853578_avg2", "SRR15853579_avg2",
      "SRR27927418_avg2", "SRR11680167_avg2", "SRR11680167_avg2",
      "SRR25249657_avg2"
    ),
    target_index = c(1, 1, 1, 1, 1, 0, 0),
    observed_path = c(
      rep(h3k4me3_observed, 4), h3k4me3_observed,
      h3k27me3_observed, h3k27me3_observed
    ),
    stringsAsFactors = FALSE
  )
  comparisons$prediction_path <- tracks$path[comparisons$track_row]
  comparisons$previous_genome_wide_r <- mapply(
    genome_wide_r,
    comparisons$prediction_identifier,
    comparisons$target_index
  )
  local <- lapply(seq_len(nrow(comparisons)), function(i) {
    window_pearson(
      comparisons$prediction_path[i], comparisons$observed_path[i],
      region_chr, region_start, region_end, display_bin_bp
    )
  })
  comparisons$n_valid_bins <- vapply(local, `[[`, integer(1), "n_valid_bins")
  comparisons$window_r <- vapply(local, `[[`, numeric(1), "r")
  comparisons$interval <- paste0(region_chr, ":", region_start, "-", region_end)

  tracks$r_label <- ""
  for (row_index in unique(comparisons$track_row)) {
    values <- comparisons$window_r[comparisons$track_row == row_index]
    if (row_index == 6 && length(values) == 2) {
      tracks$r_label[row_index] <- sprintf(
        "'Active'~italic(r) == '%0.2f' ~~ '/' ~~ 'Repressive'~italic(r) == '%0.2f'",
        values[1], values[2]
      )
    } else {
      labels <- sprintf("italic(r) == '%0.2f'", values)
      tracks$r_label[row_index] <- paste(labels, collapse = " ~~ '/' ~~ ")
    }
  }
  attr(tracks, "window_correlation_audit") <- comparisons
  tracks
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

window_pearson <- function(
    prediction_path,
    observed_path,
    region_chr,
    region_start,
    region_end,
    display_bin_bp = 25
) {
  pred <- bin_signal_mean(
    read_bw_region(prediction_path, region_chr, region_start, region_end),
    region_start, region_end, bin_bp = display_bin_bp
  )
  observed <- bin_signal_mean(
    read_bw_region(observed_path, region_chr, region_start, region_end),
    region_start, region_end, bin_bp = display_bin_bp
  )
  if (!identical(pred[c("start", "end")], observed[c("start", "end")])) {
    stop("Prediction and observed window-bin geometry differs", call. = FALSE)
  }
  valid <- is.finite(pred$score) & is.finite(observed$score)
  if (sum(valid) < 2 || sd(pred$score[valid]) == 0 || sd(observed$score[valid]) == 0) {
    stop("Insufficient finite, variable bins for window Pearson correlation", call. = FALSE)
  }
  list(
    n_valid_bins = as.integer(sum(valid)),
    r = as.numeric(cor(pred$score[valid], observed$score[valid], method = "pearson"))
  )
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

  # Draw one stepwise vector polygon rather than one rectangle per display
  # bin. This preserves every bin's exact constant height while preventing
  # SVG/PDF viewers from exposing anti-aliasing seams between adjacent bins.
  dat <- dat[order(dat$start, dat$end), , drop = FALSE]
  step_polygon <- data.frame(
    x = c(
      dat$start[1],
      as.vector(rbind(dat$start, dat$end + 1)),
      dat$end[nrow(dat)] + 1
    ),
    y = c(0, as.vector(rbind(dat$score_plot, dat$score_plot)), 0)
  )

  region_width <- region_end - region_start + 1
  label_y <- ifelse(grepl("\n", label), ymax * 0.58, ymax * 0.70)

  p <- ggplot() +
    geom_polygon(
      data = step_polygon,
      aes(x = x, y = y),
      fill = color,
      colour = NA,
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
      lineheight = 0.9,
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
        y = ymax * 1.20,
        label = r_label,
        parse = TRUE,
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

make_group_bracket_plot <- function(height_vec) {
  total_height <- sum(height_vec)
  row_bounds <- function(first_row, last_row) {
    c(
      ymin = total_height - sum(height_vec[seq_len(last_row)]),
      ymax = total_height - if (first_row == 1) 0 else sum(height_vec[seq_len(first_row - 1)])
    )
  }
  groups <- data.frame(
    label = c("Active", "Context-dependent", "Repressive"),
    first_row = c(1, 7, 9),
    last_row = c(5, 7, 10),
    stringsAsFactors = FALSE
  )
  bounds <- t(mapply(row_bounds, groups$first_row, groups$last_row))
  groups$ymin <- bounds[, "ymin"]
  groups$ymax <- bounds[, "ymax"]
  groups$ymid <- (groups$ymin + groups$ymax) / 2

  ggplot(groups) +
    geom_segment(
      aes(x = 0.78, xend = 0.78, y = ymin, yend = ymax),
      linewidth = line_pt(0.35), color = GROUP_BRACKET_COLOR
    ) +
    geom_segment(
      aes(x = 0.78, xend = 0.98, y = ymin, yend = ymin),
      linewidth = line_pt(0.35), color = GROUP_BRACKET_COLOR
    ) +
    geom_segment(
      aes(x = 0.78, xend = 0.98, y = ymax, yend = ymax),
      linewidth = line_pt(0.35), color = GROUP_BRACKET_COLOR
    ) +
    geom_text(
      aes(x = 0.28, y = ymid, label = label),
      angle = 90,
      family = FONT_FAMILY,
      size = text_pt(AXIS_TITLE_SIZE),
      color = "black"
    ) +
    scale_x_continuous(limits = c(0, 1), expand = c(0, 0)) +
    scale_y_continuous(limits = c(0, total_height), expand = c(0, 0)) +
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
      # Match the panel-c x-axis-title baseline in the assembled lower row.
      y = 0.08,
      label = region_label,
      size = text_pt(AXIS_TITLE_SIZE),
      family = FONT_FAMILY,
      color = "black"
    ) +
    coord_cartesian(xlim = c(0, 1), ylim = c(0, 1), clip = "off") +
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
    pred_bw_dir,
    true_bw_dir = "/mnt/gs21/scratch/john7932/enformer/alyrata/preprocess/averaged_bws",
    observed_manifest = NULL,
    pairwise_metrics,
    metadata_file,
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
      true_bw_dir = true_bw_dir,
      observed_manifest = observed_manifest,
      pairwise_metrics = pairwise_metrics,
      metadata_file = metadata_file,
      region_chr = region_chr,
      region_start = region_start,
      region_end = region_end,
      display_bin_bp = display_bin_bp
    )
  }

  validate_fig3b_inputs(
    fasta_path = fasta_path,
    region_chr = region_chr,
    tracks = tracks
  )

  correlation_audit <- attr(tracks, "window_correlation_audit")
  if (!is.null(correlation_audit)) {
    print(
      correlation_audit[c(
        "assay", "interval", "n_valid_bins",
        "previous_genome_wide_r", "window_r"
      )],
      row.names = FALSE
    )
  }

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
    rep(1.55, 5),
    0.12,
    1.55,
    0.12,
    rep(1.55, 2),
    0.40
  )

  if (show_scale_bar) {
    scale_plot <- make_scale_bar(region_start, region_end)
    plot_list <- c(list(scale_plot), plot_list)
    height_vec <- c(0.24, height_vec)
  }

  track_stack <- wrap_plots(
    plot_list,
    ncol = 1,
    heights = height_vec
  )
  bracket_plot <- make_group_bracket_plot(height_vec)
  fig <- (bracket_plot | track_stack) +
    plot_layout(widths = c(GROUP_BRACKET_WIDTH_FRACTION, 1 - GROUP_BRACKET_WIDTH_FRACTION))
  attr(fig, "window_correlation_audit") <- correlation_audit
  attr(fig, "track_geometry") <- list(
    chromosome = region_chr,
    start = region_start,
    end = region_end,
    display_bin_bp = display_bin_bp,
    n_display_bins = as.integer(ceiling((region_end - region_start + 1) / display_bin_bp)),
    track_rows = 8L,
    group_bracket_width_fraction = GROUP_BRACKET_WIDTH_FRACTION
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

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
ASSAY_LABEL_SIZE <- TEXT_SIZE * 1.15
COORD_LABEL_SIZE <- TEXT_SIZE
SCALE_LABEL_SIZE <- TEXT_SIZE * 0.85
R_LABEL_SIZE <- ANNOTATION_SIZE
ROW_LABEL_SIZE <- TEXT_SIZE * 0.75

args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 2) {
  stop(
    "Usage: Rscript fig2c_genomic_tracks.R output_dir ",
    "heldout_finetuned_tracks.tsv"
  )
}
outdir <- args[1]
finetuned_tsv <- args[2]
dir.create(outdir, showWarnings = FALSE, recursive = TRUE)

finetuned_tracks <- read.delim(
  finetuned_tsv,
  stringsAsFactors = FALSE,
  check.names = FALSE
)
required_finetuned_columns <- c(
  "assay", "identifier", "chromosome", "start", "end", "score"
)
missing_finetuned_columns <- setdiff(
  required_finetuned_columns,
  names(finetuned_tracks)
)
if (length(missing_finetuned_columns) > 0) {
  stop(
    "Fine-tuned track table is missing columns: ",
    paste(missing_finetuned_columns, collapse = ", ")
  )
}

display_bin_bp <- 25
scale_quantile <- 0.995
show_scale_bar <- FALSE

zeroshot_color <- "#3B6C8E"
finetuned_color <- "#D989A6"
true_color <- "#f28e1c"

region_chr <- "Chr4"
region_start <- 14310000
region_end <- 14325000

assays <- list(
  ATAC = list(
    chr = region_chr,
    start = region_start,
    end = region_end,
    tracks = data.frame(
      label = c("Zero-shot", "Fine-tuned", "True data"),
      r_label = c("", "", ""),
      source_type = c("bigwig", "table", "bigwig"),
      path = c(
        "/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/fig2/fig2c/human_zeroshot/predictions/ENCFF133IZI.pred.bin128.bw",
        finetuned_tsv,
        "/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/averaged_bws/SRR12362023_avg4.dedup.bw"
      ),
      color = c(zeroshot_color, finetuned_color, true_color),
      stringsAsFactors = FALSE
    )
  ),

  CAGE = list(
    chr = region_chr,
    start = region_start,
    end = region_end,
    tracks = data.frame(
      label = c("Zero-shot", "Fine-tuned", "True data"),
      r_label = c("", "", ""),
      source_type = c("bigwig", "table", "bigwig"),
      path = c(
        "/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/fig2/fig2c/human_zeroshot/predictions/ENCFF006FZE.pred.bin128.bw",
        finetuned_tsv,
        "/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/averaged_bws/SRR10881981_avg3.dedup.bw"
      ),
      color = c(zeroshot_color, finetuned_color, true_color),
      stringsAsFactors = FALSE
    )
  ),

  ChIP = list(
    chr = region_chr,
    start = region_start,
    end = region_end,
    tracks = data.frame(
      label = c("Zero-shot", "Fine-tuned", "True data"),
      r_label = c("", "", ""),
      source_type = c("bigwig", "table", "bigwig"),
      path = c(
        "/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/fig2/fig2c/human_zeroshot/predictions/ENCFF967TSR.pred.bin128.bw",
        finetuned_tsv,
        "/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/averaged_bws/SRR31357470_avg2.dedup.bw"
      ),
      color = c(zeroshot_color, finetuned_color, true_color),
      stringsAsFactors = FALSE
    )
  )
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

read_table_region <- function(assay_name, chr, start_pos, end_pos) {
  x <- finetuned_tracks[
    finetuned_tracks$assay == assay_name &
      finetuned_tracks$chromosome == chr &
      finetuned_tracks$start <= end_pos &
      finetuned_tracks$end >= start_pos,
  ]
  if (nrow(x) == 0) {
    stop("No fine-tuned table rows overlap the display region for ", assay_name)
  }
  x[, c("start", "end", "score")]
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

make_assay_title <- function(assay_name) {
  ggplot() +
    annotate(
      "text",
      x = 0.5,
      y = 0.5,
      label = assay_name,
      size = ASSAY_LABEL_SIZE,
      fontface = "plain",
      color = "black"
    ) +
    theme_void() +
    theme(plot.margin = margin(0, 5, 2, 5))
}

make_track_plot <- function(path, source_type, assay_name, row_label, r_label,
                            color, chr, region_start, region_end,
                            show_row_label = FALSE) {
  raw <- if (source_type == "table") {
    read_table_region(assay_name, chr, region_start, region_end)
  } else {
    read_bw_region(path, chr, region_start, region_end)
  }
  dat <- bin_signal_mean(raw, region_start, region_end, bin_bp = display_bin_bp)

  ymax <- get_track_ymax(dat, q = scale_quantile)
  dat$score_plot <- pmin(dat$score, ymax)

  region_width <- region_end - region_start + 1

  p <- ggplot(dat) +
    geom_rect(
      aes(xmin = start, xmax = end + 1, ymin = 0, ymax = score_plot),
      fill = color,
      color = color,
      linewidth = 0
    ) +
    scale_x_continuous(expand = c(0, 0)) +
    scale_y_continuous(expand = c(0, 0)) +
    coord_cartesian(
      xlim = c(region_start, region_end),
      ylim = c(0, ymax * 1.35),
      clip = "off"
    ) +
    theme_void() +
    theme(plot.margin = margin(9, 8, 9, 22))

  if (show_row_label) {
    p <- p +
      annotate(
        "text",
        x = region_start - 0.055 * region_width,
        y = ymax * 0.65,
        label = row_label,
        angle = 90,
        hjust = 0.5,
        vjust = 0.5,
        size = ROW_LABEL_SIZE,
        color = "black",
        fontface = "plain"
      )
  }

  if (!is.na(r_label) && r_label != "") {
    p <- p +
      annotate(
        "text",
        x = region_end - 0.05 * region_width,
        y = ymax * 1.20,
        label = r_label,
        hjust = 1,
        vjust = 0.5,
        size = R_LABEL_SIZE,
        color = "black",
        fontface = "plain"
      )
  }

  p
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
      label = "10 kb",
      size = SCALE_LABEL_SIZE,
      color = "black",
      fontface = "plain"
    ) +
    scale_x_continuous(limits = c(region_start, region_end), expand = c(0, 0)) +
    scale_y_continuous(limits = c(-0.05, 0.3), expand = c(0, 0)) +
    theme_void() +
    theme(plot.margin = margin(0, 8, 0, 8))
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

correlation_rows <- data.frame(
  assay = character(),
  model = character(),
  pearson_r = numeric(),
  prediction_source = character(),
  true_data_source = character(),
  chromosome = character(),
  region_start = integer(),
  region_end = integer(),
  display_bin_bp = integer(),
  stringsAsFactors = FALSE
)

make_assay_stack <- function(assay_name, assay) {
  true_raw <- read_bw_region(
    assay$tracks$path[assay$tracks$label == "True data"],
    assay$chr,
    assay$start,
    assay$end
  )
  true_binned <- bin_signal_mean(
    true_raw, assay$start, assay$end, bin_bp = display_bin_bp
  )
  for (i in which(assay$tracks$label != "True data")) {
    prediction_raw <- if (assay$tracks$source_type[i] == "table") {
      read_table_region(assay_name, assay$chr, assay$start, assay$end)
    } else {
      read_bw_region(
        assay$tracks$path[i], assay$chr, assay$start, assay$end
      )
    }
    prediction_binned <- bin_signal_mean(
      prediction_raw, assay$start, assay$end, bin_bp = display_bin_bp
    )
    if (!identical(prediction_binned$start, true_binned$start)) {
      stop("Prediction and true-data bins are not aligned for ", assay_name)
    }
    valid <- is.finite(prediction_binned$score) &
      is.finite(true_binned$score)
    correlation <- NA_real_
    if (sum(valid) < 2 ||
        sd(prediction_binned$score[valid]) == 0 ||
        sd(true_binned$score[valid]) == 0) {
      assay$tracks$r_label[i] <- "R = undefined"
    } else {
      correlation <- cor(
        prediction_binned$score[valid],
        true_binned$score[valid],
        method = "pearson"
      )
      assay$tracks$r_label[i] <- sprintf("R = %.2f", correlation)
    }
    correlation_rows <<- rbind(
      correlation_rows,
      data.frame(
        assay = assay_name,
        model = assay$tracks$label[i],
        pearson_r = correlation,
        prediction_source = assay$tracks$path[i],
        true_data_source = assay$tracks$path[
          assay$tracks$label == "True data"
        ],
        chromosome = assay$chr,
        region_start = assay$start,
        region_end = assay$end,
        display_bin_bp = display_bin_bp,
        stringsAsFactors = FALSE
      )
    )
  }

  track_plots <- lapply(seq_len(nrow(assay$tracks)), function(i) {
    make_track_plot(
      path = assay$tracks$path[i],
      source_type = assay$tracks$source_type[i],
      assay_name = assay_name,
      row_label = assay$tracks$label[i],
      r_label = assay$tracks$r_label[i],
      color = assay$tracks$color[i],
      chr = assay$chr,
      region_start = assay$start,
      region_end = assay$end,
      show_row_label = assay_name == "ATAC"
    )
  })

  stack_body <- wrap_plots(track_plots, ncol = 1)

  if (show_scale_bar) {
    make_assay_title(assay_name) /
      make_scale_bar(assay$start, assay$end) /
      stack_body +
      plot_layout(heights = c(0.35, 0.25, 3.4))
  } else {
    make_assay_title(assay_name) /
      stack_body +
      plot_layout(heights = c(0.35, 3.4))
  }
}

assay_stacks <- lapply(names(assays), function(nm) {
  make_assay_stack(nm, assays[[nm]])
})

track_grid <- wrap_plots(assay_stacks, nrow = 1) +
  plot_layout(widths = c(1, 1, 1))

fig <- track_grid /
  make_region_label(region_chr, region_start, region_end) +
  plot_layout(heights = c(1, 0.13))

save_fig1(
  fig,
  "fig2_tracks_zeroshot_finetuned_true_by_assay",
  outdir = outdir,
  width = 10.2,
  height = 3.9
)

write.table(
  correlation_rows,
  file.path(outdir, "fig2c_displayed_region_correlations.tsv"),
  sep = "\t",
  quote = FALSE,
  row.names = FALSE
)

message("Wrote: ", file.path(outdir, "fig2_tracks_zeroshot_finetuned_true_by_assay.pdf"))
message("Wrote: ", file.path(outdir, "fig2_tracks_zeroshot_finetuned_true_by_assay.png"))
message("Wrote: ", file.path(outdir, "fig2c_displayed_region_correlations.tsv"))

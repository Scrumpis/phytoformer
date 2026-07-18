#!/usr/bin/env Rscript

suppressPackageStartupMessages({
  library(magick)
})

script_file_arg <- grep("^--file=", commandArgs(FALSE), value = TRUE)
script_dir <- if (length(script_file_arg) > 0) {
  dirname(normalizePath(sub("^--file=", "", script_file_arg[1])))
} else {
  getwd()
}
source(file.path(script_dir, "fig1_theme.R"))

args <- commandArgs(trailingOnly = TRUE)
panel_dir <- ifelse(length(args) >= 1, args[1], ".")
outdir <- ifelse(length(args) >= 2, args[2], panel_dir)
dir.create(outdir, showWarnings = FALSE, recursive = TRUE)

panel_files <- c(
  A = "fig1a_overall_pairwise_correlation_histogram.png",
  B = "fig1b_global_biological_category_heatmap.png",
  C = "fig1c_best_match_correlation_histogram.png",
  D = "fig1d_human_zeroshot_athaliana_tracks.png"
)

find_panel_file <- function(filename) {
  candidates <- unique(file.path(
    c(panel_dir, ".", "fig1", "global_biological_category_heatmap"),
    filename
  ))
  hit <- candidates[file.exists(candidates)]

  if (length(hit) == 0) {
    stop("Could not find panel PNG: ", filename, call. = FALSE)
  }

  hit[1]
}

read_panel <- function(filename) {
  image_read(find_panel_file(filename))
}

dpi <- FIG1_DPI
out_width_in <- 7.6
gutter_px <- round(0.12 * dpi)
row_gap_px <- round(0.16 * dpi)
label_pad_px <- round(0.24 * dpi)
label_offset_px <- round(0.02 * dpi)
col_width_px <- round((out_width_in * dpi - gutter_px) / 2)
label_pointsize <- round(14 * dpi / 72)

resize_to_col <- function(img) {
  image_resize(img, paste0(col_width_px, "x"))
}

make_cell <- function(img, label, row_height_px) {
  panel <- resize_to_col(img)
  cell <- image_blank(col_width_px, row_height_px, color = "white")

  cell <- image_composite(
    cell,
    panel,
    offset = paste0("+0+", label_pad_px)
  )

  image_annotate(
    cell,
    label,
    size = label_pointsize,
    weight = 700,
    font = "DejaVu Sans",
    color = "black",
    location = paste0("+0+", label_offset_px)
  )
}

make_row <- function(left_img, right_img, left_label, right_label) {
  left_panel <- resize_to_col(left_img)
  right_panel <- resize_to_col(right_img)
  row_height_px <- label_pad_px + max(
    image_info(left_panel)$height,
    image_info(right_panel)$height
  )

  left_cell <- make_cell(left_img, left_label, row_height_px)
  right_cell <- make_cell(right_img, right_label, row_height_px)
  spacer <- image_blank(gutter_px, row_height_px, color = "white")

  image_append(c(left_cell, spacer, right_cell), stack = FALSE)
}

panels <- lapply(panel_files, read_panel)

top_row <- make_row(panels$A, panels$B, "A", "B")
bottom_row <- make_row(panels$C, panels$D, "C", "D")
row_spacer <- image_blank(
  image_info(top_row)$width,
  row_gap_px,
  color = "white"
)

fig1 <- image_append(c(top_row, row_spacer, bottom_row), stack = TRUE)

image_write(
  fig1,
  path = file.path(outdir, "fig1_assembled.png"),
  format = "png",
  density = dpi
)

image_write(
  fig1,
  path = file.path(outdir, "fig1_assembled.pdf"),
  format = "pdf",
  density = dpi
)

message("Wrote: ", file.path(outdir, "fig1_assembled.pdf"))
message("Wrote: ", file.path(outdir, "fig1_assembled.png"))

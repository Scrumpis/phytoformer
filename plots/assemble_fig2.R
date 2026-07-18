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
  A = "fig2a_per_track_correlation_histogram.png",
  B = "fig2b_subset_track_count_performance.png",
  C = "fig2_tracks_zeroshot_finetuned_true_by_assay.png"
)

find_panel_file <- function(filename) {
  candidates <- unique(file.path(
    c(panel_dir, ".", "fig2"),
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

full_width_px <- round(out_width_in * dpi)
col_width_px <- round((full_width_px - gutter_px) / 2)

label_pointsize <- round(14 * dpi / 72)

resize_to_col <- function(img) {
  image_resize(img, paste0(col_width_px, "x"))
}

resize_to_full <- function(img) {
  image_resize(img, paste0(full_width_px, "x"))
}

make_cell <- function(img, label, width_px, row_height_px, full_width = FALSE) {
  panel <- if (full_width) resize_to_full(img) else resize_to_col(img)

  cell <- image_blank(width_px, row_height_px, color = "white")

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

make_top_row <- function(left_img, right_img) {
  left_panel <- resize_to_col(left_img)
  right_panel <- resize_to_col(right_img)

  row_height_px <- label_pad_px + max(
    image_info(left_panel)$height,
    image_info(right_panel)$height
  )

  left_cell <- make_cell(left_img, "A", col_width_px, row_height_px)
  right_cell <- make_cell(right_img, "B", col_width_px, row_height_px)
  spacer <- image_blank(gutter_px, row_height_px, color = "white")

  image_append(c(left_cell, spacer, right_cell), stack = FALSE)
}

make_full_row <- function(img, label) {
  panel <- resize_to_full(img)
  row_height_px <- label_pad_px + image_info(panel)$height

  make_cell(
    img = img,
    label = label,
    width_px = full_width_px,
    row_height_px = row_height_px,
    full_width = TRUE
  )
}

panels <- lapply(panel_files, read_panel)

top_row <- make_top_row(panels$A, panels$B)
bottom_row <- make_full_row(panels$C, "C")

row_spacer <- image_blank(
  full_width_px,
  row_gap_px,
  color = "white"
)

fig2 <- image_append(c(top_row, row_spacer, bottom_row), stack = TRUE)

image_write(
  fig2,
  path = file.path(outdir, "fig2_assembled.png"),
  format = "png",
  density = dpi
)

image_write(
  fig2,
  path = file.path(outdir, "fig2_assembled.pdf"),
  format = "pdf",
  density = dpi
)

message("Wrote: ", file.path(outdir, "fig2_assembled.pdf"))
message("Wrote: ", file.path(outdir, "fig2_assembled.png"))

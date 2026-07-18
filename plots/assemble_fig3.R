#!/usr/bin/env Rscript

suppressPackageStartupMessages({
  library(magick)
  library(ggplot2)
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
  A = "fig3a_alyrata_transfer_violin.png",
  B = "fig3b_alyrata_zeroshot_tracks.png",
  C = "fig3c_alyrata_threshold_fold_enrichment.png"
)

find_panel_file <- function(filename) {
  candidates <- unique(file.path(c(panel_dir, ".", "fig3"), filename))
  hit <- candidates[file.exists(candidates)]
  if (length(hit) == 0) stop("Could not find panel PNG: ", filename, call. = FALSE)
  hit[1]
}

read_panel <- function(filename) {
  image_read(find_panel_file(filename))
}

dpi <- FIG1_DPI

out_width_in <- 8.8
top_height_in <- 4.2
bottom_height_in <- 5.6

gutter_in <- 0.16
row_gap_in <- 0.08
label_pad_in <- 0.22
label_offset_in <- 0.02

b_frac <- 0.66
c_frac <- 0.34

full_width_px <- round(out_width_in * dpi)
top_height_px <- round(top_height_in * dpi)
bottom_height_px <- round(bottom_height_in * dpi)

gutter_px <- round(gutter_in * dpi)
row_gap_px <- round(row_gap_in * dpi)
label_pad_px <- round(label_pad_in * dpi)
label_offset_px <- round(label_offset_in * dpi)

resize_exact <- function(img, width_px, height_px) {
  image_resize(img, paste0(width_px, "x", height_px, "!"))
}

render_label_img <- function(label, dpi = FIG1_DPI, pointsize = PANEL_LABEL_SIZE * .pt,
                             width_in = 0.5, height_in = 0.4) {
  tmp <- tempfile(fileext = ".png")

  p <- ggplot() +
    annotate(
      "text",
      x = 0.03,
      y = 0.88,
      label = label,
      family = FONT_FAMILY,
      fontface = "bold",
      color = "black",
      size = pointsize / .pt,
      hjust = 0,
      vjust = 1
    ) +
    coord_cartesian(xlim = c(0, 1), ylim = c(0, 1), clip = "off") +
    theme_void() +
    theme(plot.margin = margin(0, 0, 0, 0))

  ggsave(
    tmp,
    p,
    width = width_in,
    height = height_in,
    units = "in",
    dpi = dpi,
    bg = "transparent"
  )

  image_read(tmp)
}

make_cell <- function(img, label, width_px, height_px, panel_y_offset_px = 0) {
  panel_height_px <- height_px - label_pad_px
  panel <- resize_exact(img, width_px, panel_height_px)

  cell <- image_blank(width_px, height_px, color = "white")

  cell <- image_composite(
    cell,
    panel,
    offset = paste0("+0+", label_pad_px + panel_y_offset_px)
  )

  label_img <- render_label_img(label, dpi = dpi)

  image_composite(
    cell,
    label_img,
    offset = paste0("+0+", label_offset_px)
  )
}

panels <- lapply(panel_files, read_panel)

bottom_panel_width_px <- full_width_px - gutter_px
b_width_px <- round(bottom_panel_width_px * b_frac)
c_width_px <- bottom_panel_width_px - b_width_px

top_row <- make_cell(
  panels$A,
  "A",
  full_width_px,
  top_height_px
)

bottom_b <- make_cell(
  panels$B,
  "B",
  b_width_px,
  bottom_height_px
)

bottom_c <- make_cell(
  panels$C,
  "C",
  c_width_px,
  bottom_height_px,
  panel_y_offset_px = -10
)

bottom_gutter <- image_blank(gutter_px, bottom_height_px, color = "white")

bottom_row <- image_append(
  c(bottom_b, bottom_gutter, bottom_c),
  stack = FALSE
)

row_spacer <- image_blank(full_width_px, row_gap_px, color = "white")

fig3 <- image_append(
  c(top_row, row_spacer, bottom_row),
  stack = TRUE
)

image_write(
  fig3,
  path = file.path(outdir, "fig3_assembled.png"),
  format = "png",
  density = dpi
)

image_write(
  fig3,
  path = file.path(outdir, "fig3_assembled.pdf"),
  format = "pdf",
  density = dpi
)

message("Wrote: ", file.path(outdir, "fig3_assembled.pdf"))
message("Wrote: ", file.path(outdir, "fig3_assembled.png"))

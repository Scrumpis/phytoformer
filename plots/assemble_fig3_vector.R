#!/usr/bin/env Rscript
# Vector-preserving Fig3 assembly for Nature Plants-style submission

suppressPackageStartupMessages({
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

args <- commandArgs(trailingOnly = TRUE)
pos_args <- args[!grepl("^--", args)]

get_arg <- function(flag, default = NULL) {
  hit <- grep(paste0("^", flag, "="), args, value = TRUE)
  if (length(hit) == 0) return(default)
  sub(paste0("^", flag, "="), "", hit[1])
}

# If two positional args are supplied, interpret them old-style:
#   Rscript assemble_fig3_vector.R input_dir outdir
# If one positional arg is supplied, interpret it as outdir:
#   Rscript assemble_fig3_vector.R fig3
input_dir_default <- if (length(pos_args) >= 2) pos_args[1] else "."
outdir_default <- if (length(pos_args) >= 2) {
  pos_args[2]
} else if (length(pos_args) >= 1) {
  pos_args[1]
} else {
  "."
}

input_dir <- get_arg("--input-dir", input_dir_default)
outdir <- get_arg("--outdir", outdir_default)
out_prefix <- get_arg("--out-prefix", "fig3_assembled")

dir.create(outdir, showWarnings = FALSE, recursive = TRUE)

fig3a_script_name <- get_arg("--fig3a-script", "fig3a_alyrata_transfer_violin.R")
fig3b_script_name <- get_arg("--fig3b-script", "fig3b_genomic_tracks.R")
fig3c_script_name <- get_arg("--fig3c-script", "fig3c_threshold_recovery.R")

metadata_file <- get_arg("--metadata", "athaliana_tair10_targets.txt")
rankings_h3k4me3 <- get_arg(
  "--rankings-h3k4me3",
  "alyrata_h3k4me3_track1_rankings.tsv"
)
rankings_h3k27me3 <- get_arg(
  "--rankings-h3k27me3",
  "alyrata_h3k27me3_track0_rankings.tsv"
)
focal_h3k4me3 <- get_arg("--focal-h3k4me3", "CHIP:H3K4ME3")
focal_h3k27me3 <- get_arg("--focal-h3k27me3", "CHIP:H3K27ME3")

find_existing_file <- function(path, base_dir = input_dir) {
  candidates <- unique(c(
    path,
    file.path(base_dir, path),
    file.path(getwd(), path)
  ))

  hit <- candidates[file.exists(candidates)]
  if (length(hit) == 0) {
    stop(
      "Could not find required file:\n",
      path,
      "\nChecked:\n",
      paste(candidates, collapse = "\n"),
      call. = FALSE
    )
  }

  hit[1]
}

find_panel_script <- function(primary, fallbacks = character()) {
  candidates <- unique(c(
    file.path(script_dir, primary),
    file.path(getwd(), primary),
    primary,
    file.path(script_dir, fallbacks),
    file.path(getwd(), fallbacks),
    fallbacks
  ))

  hit <- candidates[file.exists(candidates)]
  if (length(hit) == 0) {
    stop(
      "Could not find panel script:\n",
      primary,
      "\nChecked:\n",
      paste(candidates, collapse = "\n"),
      call. = FALSE
    )
  }

  normalizePath(hit[1])
}

source_panel_script <- function(path) {
  env <- new.env(parent = globalenv())
  source(path, local = env)
  env
}

require_function <- function(env, fun_name, script_path) {
  if (!exists(fun_name, envir = env, inherits = FALSE)) {
    stop(
      "Expected function `", fun_name, "` was not found after sourcing:\n",
      script_path,
      "\nMake sure this panel script is the wrapped version.",
      call. = FALSE
    )
  }

  get(fun_name, envir = env, inherits = FALSE)
}

fig3a_script <- find_panel_script(fig3a_script_name)
fig3b_script <- find_panel_script(
  fig3b_script_name,
  fallbacks = c("fig3b_alyrata_zeroshot_tracks.R")
)
fig3c_script <- find_panel_script(
  fig3c_script_name,
  fallbacks = c("fig3c_alyrata_threshold_fold_enrichment.R")
)

message("Sourcing panel scripts:")
message("  A: ", fig3a_script)
message("  B: ", fig3b_script)
message("  C: ", fig3c_script)

metadata_file <- find_existing_file(metadata_file)
rankings_h3k4me3 <- find_existing_file(rankings_h3k4me3)
rankings_h3k27me3 <- find_existing_file(rankings_h3k27me3)

message("\nBuilding live panel objects...")

message("  Building panel A...")
fig3a_env <- source_panel_script(fig3a_script)
make_fig3a <- require_function(fig3a_env, "make_fig3a", fig3a_script)

pA <- make_fig3a(
  metadata_file = metadata_file,
  rankings_h3k4me3 = rankings_h3k4me3,
  rankings_h3k27me3 = rankings_h3k27me3,
  focal_h3k4me3 = focal_h3k4me3,
  focal_h3k27me3 = focal_h3k27me3,
  verbose = FALSE
)

message("  Building panel B...")
fig3b_env <- source_panel_script(fig3b_script)
make_fig3b <- require_function(fig3b_env, "make_fig3b", fig3b_script)

pB <- make_fig3b(
  verbose = FALSE
)

message("  Building panel C...")
fig3c_env <- source_panel_script(fig3c_script)
make_fig3c <- require_function(fig3c_env, "make_fig3c", fig3c_script)

pC <- make_fig3c(
  input_dir = input_dir,
  verbose = FALSE
)

# Original visual proportions from raster assembly.
# These are used as relative layout units, then scaled to 180 mm width at save time.
out_width_in_original <- 8.8
top_height_in <- 4.2
bottom_height_in <- 5.6

gutter_in <- 0.16
row_gap_in <- 0.08
label_pad_in <- 0.22

b_frac <- 0.66
c_frac <- 0.34

bottom_panel_width_in <- out_width_in_original - gutter_in
b_width_in <- bottom_panel_width_in * b_frac
c_width_in <- bottom_panel_width_in * c_frac

# Old C panel used panel_y_offset_px = -10 at FIG1_DPI.
# Convert that to the same relative inch unit.
c_panel_y_offset_in <- -10 / FIG1_DPI

panel_label_size <- if (exists("PANEL_LABEL_SIZE", inherits = TRUE)) {
  PANEL_LABEL_SIZE
} else {
  REGION_LABEL_SIZE
}

make_panel_tag <- function(label) {
  ggplot() +
    annotate(
      "text",
      x = 0.03,
      y = 0.88,
      label = label,
      family = FONT_FAMILY,
      fontface = "bold",
      color = "black",
      size = panel_label_size,
      hjust = 0,
      vjust = 1
    ) +
    coord_cartesian(xlim = c(0, 1), ylim = c(0, 1), clip = "off") +
    theme_void(base_family = FONT_FAMILY) +
    theme(
      plot.margin = margin(0, 0, 0, 0),
      plot.background = element_rect(fill = "white", color = NA)
    )
}

make_cell <- function(plot, label, cell_height_in, panel_y_offset_in = 0) {
  top_pad_in <- label_pad_in + panel_y_offset_in
  bottom_pad_in <- max(0, -panel_y_offset_in)

  if (top_pad_in <= 0) {
    stop("Computed top padding is <= 0 for panel ", label, call. = FALSE)
  }

  panel_height_in <- cell_height_in - top_pad_in - bottom_pad_in

  if (panel_height_in <= 0) {
    stop("Computed panel height is <= 0 for panel ", label, call. = FALSE)
  }

  tag_plot <- make_panel_tag(label)

  if (bottom_pad_in > 0) {
    wrap_plots(
      list(tag_plot, plot, plot_spacer()),
      ncol = 1,
      heights = c(top_pad_in, panel_height_in, bottom_pad_in)
    )
  } else {
    wrap_plots(
      list(tag_plot, plot),
      ncol = 1,
      heights = c(top_pad_in, panel_height_in)
    )
  }
}

top_row <- make_cell(
  plot = pA,
  label = "A",
  cell_height_in = top_height_in
)

bottom_b <- make_cell(
  plot = pB,
  label = "B",
  cell_height_in = bottom_height_in
)

bottom_c <- make_cell(
  plot = pC,
  label = "C",
  cell_height_in = bottom_height_in,
  panel_y_offset_in = c_panel_y_offset_in
)

bottom_gutter <- plot_spacer() +
  theme_void() +
  theme(plot.background = element_rect(fill = "white", color = NA))

bottom_row <- wrap_plots(
  list(bottom_b, bottom_gutter, bottom_c),
  nrow = 1,
  widths = c(b_width_in, gutter_in, c_width_in)
)

row_spacer <- plot_spacer() +
  theme_void() +
  theme(plot.background = element_rect(fill = "white", color = NA))

fig3 <- wrap_plots(
  list(top_row, row_spacer, bottom_row),
  ncol = 1,
  heights = c(top_height_in, row_gap_in, bottom_height_in)
) &
  theme(
    plot.background = element_rect(fill = "white", color = NA)
  )

# Nature Plants maximum figure width: 180 mm.
# Keep the old aspect ratio, but scale physical output width to 180 mm.
out_width_in <- 180 / 25.4
out_height_in <- out_width_in * (
  (top_height_in + row_gap_in + bottom_height_in) / out_width_in_original
)

out_pdf <- get_arg(
  "--out-pdf",
  file.path(outdir, paste0(out_prefix, ".pdf"))
)

out_png <- get_arg(
  "--out-png",
  file.path(outdir, paste0(out_prefix, ".png"))
)

out_tiff <- get_arg(
  "--out-tiff",
  file.path(outdir, paste0(out_prefix, ".tiff"))
)

message("\nSaving assembled figure:")
message("  Width:  ", round(out_width_in * 25.4, 2), " mm")
message("  Height: ", round(out_height_in * 25.4, 2), " mm")
message("  DPI:    ", FIG1_DPI)

ggsave(
  filename = out_pdf,
  plot = fig3,
  width = out_width_in,
  height = out_height_in,
  units = "in",
  device = cairo_pdf,
  bg = "white"
)

ggsave(
  filename = out_png,
  plot = fig3,
  width = out_width_in,
  height = out_height_in,
  units = "in",
  dpi = FIG1_DPI,
  bg = "white"
)

ggsave(
  filename = out_tiff,
  plot = fig3,
  width = out_width_in,
  height = out_height_in,
  units = "in",
  dpi = FIG1_DPI,
  device = "tiff",
  compression = "lzw",
  bg = "white"
)

message("\nWrote:")
message("  ", out_pdf)
message("  ", out_png)
message("  ", out_tiff)

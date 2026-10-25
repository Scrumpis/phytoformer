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
out_prefix <- get_arg("--out-prefix", "Fig3")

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
pairwise_metrics <- get_arg("--pairwise-metrics", "pairwise_metrics.csv")
pred_bw_dir <- get_arg("--pred-bw-dir", file.path(input_dir, "predictions"))
true_bw_dir <- get_arg(
  "--true-bw-dir",
  "/mnt/gs21/scratch/john7932/enformer/alyrata/preprocess/averaged_bws"
)
observed_manifest <- get_arg("--observed-manifest", NULL)
fasta_path <- get_arg(
  "--fasta",
  "/mnt/gs21/scratch/john7932/enformer/alyrata/preprocess/Alyrata_384_v1_scaffs1-8.fa"
)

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
pairwise_metrics <- find_existing_file(pairwise_metrics)
if (!is.null(observed_manifest)) observed_manifest <- find_existing_file(observed_manifest)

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
  pred_bw_dir = pred_bw_dir,
  true_bw_dir = true_bw_dir,
  observed_manifest = observed_manifest,
  pairwise_metrics = pairwise_metrics,
  metadata_file = metadata_file,
  fasta_path = fasta_path,
  verbose = FALSE
)
fig3b_correlation_audit <- attr(pB, "window_correlation_audit")
fig3b_track_geometry <- attr(pB, "track_geometry")
if (is.null(fig3b_correlation_audit) || nrow(fig3b_correlation_audit) != 7) {
  stop("Figure 3b window-correlation audit is missing or incomplete", call. = FALSE)
}
write.table(
  fig3b_correlation_audit,
  file.path(outdir, "Fig3b_window_correlations.tsv"),
  sep = "\t", quote = FALSE, row.names = FALSE
)

message("  Building panel C...")
fig3c_env <- source_panel_script(fig3c_script)
make_fig3c <- require_function(fig3c_env, "make_fig3c", fig3c_script)

pC <- make_fig3c(
  input_dir = input_dir,
  verbose = FALSE
)

PANEL_A_CONTENT_HEIGHT_MM <- 41.25
PANEL_A_TOP_PADDING_MM <- 1.0
LOWER_ROW_HEIGHT_MM <- 123.75
out_width_mm <- 180
out_height_mm <- PANEL_A_TOP_PADDING_MM + PANEL_A_CONTENT_HEIGHT_MM + LOWER_ROW_HEIGHT_MM
PANEL_A_HEIGHT_FRACTION <-
  (PANEL_A_TOP_PADDING_MM + PANEL_A_CONTENT_HEIGHT_MM) / out_height_mm
PANEL_B_WIDTH_FRACTION <- 0.69
LOWER_GUTTER_WIDTH_FRACTION <- 0.008
PANEL_C_WIDTH_FRACTION <- 0.302

fig3_panel_tag_theme <- function(full_width_panel = FALSE, tag_y = PANEL_TAG_Y) {
  nature_panel_tag_theme(full_width_panel = full_width_panel) +
    theme(
      plot.tag = element_text(size = LARGE_TEXT_SIZE),
      plot.tag.position = c(
        PANEL_TAG_X + if (full_width_panel) PANEL_TAG_FULL_WIDTH_X_CORRECTION else 0,
        tag_y
      )
    )
}

bottom_row <- (
  (wrap_elements(full = pB) + fig3_panel_tag_theme()) |
    plot_spacer() |
    (wrap_elements(full = pC) + fig3_panel_tag_theme())
) + plot_layout(widths = c(
  PANEL_B_WIDTH_FRACTION,
  LOWER_GUTTER_WIDTH_FRACTION,
  PANEL_C_WIDTH_FRACTION
))

pA_with_top_padding <- pA

fig3 <- (wrap_elements(full = pA_with_top_padding) +
  fig3_panel_tag_theme(full_width_panel = TRUE, tag_y = 1.145)) /
  bottom_row +
  plot_layout(heights = c(PANEL_A_HEIGHT_FRACTION, 1 - PANEL_A_HEIGHT_FRACTION)) +
  plot_annotation(tag_levels = "a") &
  theme(
    plot.background = element_rect(fill = "white", color = NA),
    # Keep the total vertical margin constant while moving the complete
    # composition down enough to protect the upper violin contours.
    plot.margin = margin(10, 2, -6, 3, unit = "pt")
  )

layout_geometry <- data.frame(
  panel = c("a", "b", "c"),
  x_mm = c(
    0,
    0,
    out_width_mm * (PANEL_B_WIDTH_FRACTION + LOWER_GUTTER_WIDTH_FRACTION)
  ),
  y_mm = c(0, out_height_mm * PANEL_A_HEIGHT_FRACTION,
           out_height_mm * PANEL_A_HEIGHT_FRACTION),
  width_mm = c(
    out_width_mm,
    out_width_mm * PANEL_B_WIDTH_FRACTION,
    out_width_mm * PANEL_C_WIDTH_FRACTION
  ),
  height_mm = c(out_height_mm * PANEL_A_HEIGHT_FRACTION,
                out_height_mm * (1 - PANEL_A_HEIGHT_FRACTION),
                out_height_mm * (1 - PANEL_A_HEIGHT_FRACTION)),
  stringsAsFactors = FALSE
)
write.table(
  layout_geometry,
  file.path(outdir, "FIG3_PANEL_ALLOCATION_BOUNDS.tsv"),
  sep = "\t", quote = FALSE, row.names = FALSE
)
track_geometry <- data.frame(
  chromosome = fig3b_track_geometry$chromosome,
  start = fig3b_track_geometry$start,
  end = fig3b_track_geometry$end,
  display_bin_bp = fig3b_track_geometry$display_bin_bp,
  n_display_bins = fig3b_track_geometry$n_display_bins,
  track_rows = fig3b_track_geometry$track_rows,
  aligned_x_geometry = TRUE,
  group_bracket_width_fraction = fig3b_track_geometry$group_bracket_width_fraction,
  minimum_font_pt = TEXT_MIN_SIZE,
  maximum_font_pt = LARGE_TEXT_SIZE
)
write.table(
  track_geometry,
  file.path(outdir, "FIG3_LAYOUT_AND_TRACK_GEOMETRY.tsv"),
  sep = "\t", quote = FALSE, row.names = FALSE
)
save_vector_figure(
  fig3, out_prefix, outdir,
  width_mm = out_width_mm, height_mm = out_height_mm,
  preview_png = TRUE, main_figure = FALSE
)

message("\nWrote SVG/PDF/PNG at ", out_width_mm, " x ", out_height_mm, " mm")

# Shared Nature Portfolio theme for Phytoformer main Figures 1--3.
# The historical filename is retained to avoid breaking existing scripts.

FONT_FAMILY <- "Arial"

# Typography at final publication dimensions (typographic points).
TEXT_MIN_SIZE <- 5
AXIS_TEXT_SIZE <- 5
LEGEND_TEXT_SIZE <- 5
ANNOTATION_SIZE <- 5
AXIS_TITLE_SIZE <- 6
LARGE_TEXT_SIZE <- 7
PANEL_LABEL_SIZE <- 8
LEGEND_TITLE_SIZE <- 6
HEATMAP_CELL_SIZE <- 5
TRACK_LABEL_SIZE <- 5
REGION_LABEL_SIZE <- 5

# Nature main-figure dimensions (millimetres).
NATURE_SINGLE_COLUMN_MM <- 89
NATURE_DOUBLE_COLUMN_MM <- 183
NATURE_MAX_MAIN_HEIGHT_MM <- 170

# Intentional final-size stroke widths (typographic points).
STROKE_HAIRLINE_PT <- 0.25
STROKE_AXIS_PT <- 0.5
STROKE_STANDARD_PT <- 0.6
STROKE_EMPHASIS_PT <- 0.9
TICK_LENGTH_PT <- 2.5

# Shared panel-key placement for all main figures. Coordinates are normalized
# to the plot-annotation area; the small negative x offset keeps the key clear
# of the plotting region while the outer main-figure margin prevents clipping.
PANEL_TAG_X <- -0.01494
PANEL_TAG_Y <- 1
PANEL_TAG_HJUST <- 0
PANEL_TAG_VJUST <- 1
# Patchwork computes normalized tag positions within each child plot. A panel
# spanning both columns therefore needs this shared full-width correction to
# retain the same figure-level x coordinate as a left-column panel.
PANEL_TAG_FULL_WIDTH_X_CORRECTION <- 0.00758

FIGURE_PREVIEW_DPI <- 450
# Backward-compatible alias used by existing panel scripts.
FIG1_DPI <- FIGURE_PREVIEW_DPI

pt_to_mm <- function(x) x * 25.4 / 72
mm_to_in <- function(x) x / 25.4

# ggplot2 linewidth and geom-text size are expressed in millimetres.
line_pt <- function(x) pt_to_mm(x)
text_pt <- function(x) pt_to_mm(x)

assert_nature_dimensions <- function(width_mm, height_mm) {
  if (!isTRUE(all.equal(as.numeric(width_mm), NATURE_DOUBLE_COLUMN_MM))) {
    stop("Main figure width must be exactly 183 mm", call. = FALSE)
  }
  if (!is.finite(height_mm) || height_mm <= 0 ||
      height_mm > NATURE_MAX_MAIN_HEIGHT_MM) {
    stop("Main figure height must be in (0, 170] mm", call. = FALSE)
  }
  invisible(TRUE)
}

assert_arial_available <- function() {
  match <- tryCatch(
    system2("fc-match", c("-f", "%{family}", FONT_FAMILY), stdout = TRUE),
    error = function(e) character()
  )
  if (length(match) < 1 || !grepl("Arial", match[1], fixed = TRUE)) {
    stop("Fontconfig does not resolve the required Arial family", call. = FALSE)
  }
  invisible(match[1])
}

theme_fig1 <- function(base_size = AXIS_TITLE_SIZE,
                       base_family = FONT_FAMILY) {
  ggplot2::theme_classic(base_size = base_size, base_family = base_family) +
    ggplot2::theme(
      text = ggplot2::element_text(
        family = base_family, colour = "black", size = TEXT_MIN_SIZE
      ),
      axis.line = ggplot2::element_line(
        colour = "black", linewidth = line_pt(STROKE_AXIS_PT)
      ),
      axis.ticks = ggplot2::element_line(
        colour = "black", linewidth = line_pt(STROKE_AXIS_PT)
      ),
      axis.ticks.length = grid::unit(TICK_LENGTH_PT, "pt"),
      axis.title = ggplot2::element_text(
        face = "plain", colour = "black", size = AXIS_TITLE_SIZE,
        family = base_family
      ),
      axis.text = ggplot2::element_text(
        face = "plain", colour = "black", size = AXIS_TEXT_SIZE,
        family = base_family
      ),
      legend.title = ggplot2::element_text(
        face = "plain", colour = "black", size = LEGEND_TITLE_SIZE,
        family = base_family
      ),
      legend.text = ggplot2::element_text(
        face = "plain", colour = "black", size = LEGEND_TEXT_SIZE,
        family = base_family
      ),
      legend.key = ggplot2::element_blank(),
      panel.grid = ggplot2::element_blank(),
      panel.background = ggplot2::element_blank(),
      plot.background = ggplot2::element_rect(fill = "white", colour = NA)
    )
}

nature_panel_tag_theme <- function(full_width_panel = FALSE) {
  x_position <- PANEL_TAG_X + if (full_width_panel) {
    PANEL_TAG_FULL_WIDTH_X_CORRECTION
  } else 0
  ggplot2::theme(
    plot.tag = ggplot2::element_text(
      family = FONT_FAMILY, face = "bold", colour = "black",
      size = PANEL_LABEL_SIZE, hjust = PANEL_TAG_HJUST,
      vjust = PANEL_TAG_VJUST
    ),
    plot.tag.position = c(x_position, PANEL_TAG_Y)
  )
}

save_vector_figure <- function(plot, filename_base, outdir = ".",
                               width_mm, height_mm, preview_png = FALSE,
                               main_figure = FALSE) {
  dir.create(outdir, showWarnings = FALSE, recursive = TRUE)
  assert_arial_available()
  if (main_figure) assert_nature_dimensions(width_mm, height_mm)
  if (!requireNamespace("svglite", quietly = TRUE)) {
    stop("The svglite package is required for editable SVG output", call. = FALSE)
  }
  ggplot2::ggsave(
    file.path(outdir, paste0(filename_base, ".svg")), plot,
    width = width_mm, height = height_mm, units = "mm",
    device = svglite::svglite, bg = "white"
  )
  ggplot2::ggsave(
    file.path(outdir, paste0(filename_base, ".pdf")), plot,
    width = width_mm, height = height_mm, units = "mm",
    device = grDevices::cairo_pdf, bg = "white"
  )
  if (preview_png) {
    ggplot2::ggsave(
      file.path(outdir, paste0(filename_base, ".png")), plot,
      width = width_mm, height = height_mm, units = "mm",
      dpi = FIGURE_PREVIEW_DPI, bg = "white"
    )
  }
  invisible(plot)
}

# Backward-compatible export helper. New main-figure code should call
# save_vector_figure() with dimensions in millimetres.
save_fig1 <- function(plot, filename_base, outdir = ".", width, height,
                      units = "in", ...) {
  if (units == "in") {
    width_mm <- width * 25.4
    height_mm <- height * 25.4
  } else if (units == "mm") {
    width_mm <- width
    height_mm <- height
  } else {
    stop("save_fig1 supports only inches or millimetres", call. = FALSE)
  }
  save_vector_figure(
    plot, filename_base, outdir, width_mm, height_mm, preview_png = TRUE
  )
}

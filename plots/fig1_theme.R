#fig1_theme.R

AXIS_TITLE_SIZE <- 26
AXIS_TEXT_SIZE <- 20
LEGEND_TITLE_SIZE <- 10
LEGEND_TEXT_SIZE <- 9
ANNOTATION_SIZE <- 18
HEATMAP_CELL_SIZE <- 2.9
TRACK_LABEL_SIZE <- 22
REGION_LABEL_SIZE <- 26
PANEL_LABEL_SIZE <- 48
FIG1_DPI <- 600
FONT_FAMILY <- "Arial"

suppressPackageStartupMessages({
  library(showtext)
  library(sysfonts)
})

theme_source_file <- tryCatch(
  normalizePath(sys.frame(1)$ofile, mustWork = TRUE),
  error = function(e) NA_character_
)
theme_source_dir <- if (!is.na(theme_source_file)) {
  dirname(theme_source_file)
} else {
  getwd()
}

font_add(
  family = FONT_FAMILY,
  regular = file.path(theme_source_dir, "arial.ttf"),
  bold = file.path(theme_source_dir, "ArialBold.ttf")
)

showtext_auto()

theme_fig1 <- function(base_size = AXIS_TITLE_SIZE, base_family = FONT_FAMILY) {
  ggplot2::theme_classic(base_size = base_size, base_family = base_family) +
    ggplot2::theme(
      text = ggplot2::element_text(family = base_family),

      axis.line = ggplot2::element_line(
        color = "black",
        linewidth = 0.35
      ),
      axis.ticks = ggplot2::element_line(
        color = "black",
        linewidth = 0.5
      ),
      axis.ticks.length = grid::unit(3, "pt"),

      axis.title = ggplot2::element_text(
        face = "plain",
        color = "black",
        size = AXIS_TITLE_SIZE,
        family = base_family
      ),
      axis.text = ggplot2::element_text(
        face = "plain",
        color = "black",
        size = AXIS_TEXT_SIZE,
        family = base_family
      ),
      legend.title = ggplot2::element_text(
        face = "plain",
        color = "black",
        size = LEGEND_TITLE_SIZE,
        family = base_family
      ),
      legend.text = ggplot2::element_text(
        face = "plain",
        color = "black",
        size = LEGEND_TEXT_SIZE,
        family = base_family
      )
    )
}

save_fig1 <- function(plot, filename_base, outdir = ".", width, height, units = "in", ...) {
  dir.create(outdir, showWarnings = FALSE, recursive = TRUE)

  pdf_device <- if (capabilities("cairo")) grDevices::cairo_pdf else grDevices::pdf

  ggplot2::ggsave(
    filename = file.path(outdir, paste0(filename_base, ".pdf")),
    plot = plot,
    width = width,
    height = height,
    units = units,
    device = pdf_device,
    ...
  )

  ggplot2::ggsave(
    filename = file.path(outdir, paste0(filename_base, ".png")),
    plot = plot,
    width = width,
    height = height,
    units = units,
    dpi = FIG1_DPI,
    ...
  )
}

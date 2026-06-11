AXIS_TITLE_SIZE <- 12
AXIS_TEXT_SIZE <- 9
LEGEND_TITLE_SIZE <- 10
LEGEND_TEXT_SIZE <- 9
ANNOTATION_SIZE <- 2.7
HEATMAP_CELL_SIZE <- 2.9
TRACK_LABEL_SIZE <- 3.0
REGION_LABEL_SIZE <- 3.6
FIG1_DPI <- 600

theme_fig1 <- function(base_size = AXIS_TITLE_SIZE) {
  ggplot2::theme_classic(base_size = base_size) +
    ggplot2::theme(
      axis.title = ggplot2::element_text(
        face = "plain",
        color = "black",
        size = AXIS_TITLE_SIZE
      ),
      axis.text = ggplot2::element_text(
        face = "plain",
        color = "black",
        size = AXIS_TEXT_SIZE
      ),
      legend.title = ggplot2::element_text(
        face = "plain",
        color = "black",
        size = LEGEND_TITLE_SIZE
      ),
      legend.text = ggplot2::element_text(
        face = "plain",
        color = "black",
        size = LEGEND_TEXT_SIZE
      ),
      strip.background = ggplot2::element_blank(),
      strip.text = ggplot2::element_text(face = "plain", color = "black"),
      plot.title = ggplot2::element_text(face = "plain", color = "black", hjust = 0),
      plot.subtitle = ggplot2::element_text(face = "plain", color = "black")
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

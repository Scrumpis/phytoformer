# Font configuration for new public plots; never sourced by frozen builders.
FONT_FAMILY <- Sys.getenv("PHYTOFORMER_PLOT_FONT", unset = "Liberation Sans")
if (!FONT_FAMILY %in% c("Liberation Sans", "Arial")) {
  stop("PHYTOFORMER_PLOT_FONT must be Liberation Sans or Arial", call. = FALSE)
}

phytoformer_assert_plot_font <- function() {
  if (!nzchar(Sys.which("fc-match"))) {
    stop("Fontconfig (fc-match) is required for public plotting", call. = FALSE)
  }
  resolved <- system2("fc-match", c("-f", shQuote("%{family}"),
                                   shQuote(FONT_FAMILY)), stdout = TRUE)
  families <- trimws(strsplit(paste(resolved, collapse = ","), ",", fixed = TRUE)[[1]])
  if (!is.null(attr(resolved, "status")) || !FONT_FAMILY %in% families) {
    stop(paste0("Required font not installed: ", FONT_FAMILY,
                ". Install Liberation Sans (fonts-liberation2), or select an externally licensed Arial installation."),
         call. = FALSE)
  }
  invisible(FONT_FAMILY)
}

# Compatibility inside the public wrapper only; the historical theme is unchanged.
assert_arial_available <- phytoformer_assert_plot_font
invisible(phytoformer_assert_plot_font())

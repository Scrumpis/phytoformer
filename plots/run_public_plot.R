#!/usr/bin/env Rscript
# Reuse unchanged panel calculations with an explicit public font configuration.
main <- function() {
  script <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE)[1])
  plot_dir <- dirname(normalizePath(script, mustWork = TRUE))
  args <- commandArgs(trailingOnly = TRUE)
  if (identical(args, "--check-font")) {
    source(file.path(plot_dir, "public_font.R"))
    cat("Public plotting font:", FONT_FAMILY, "\n")
    return(0L)
  }
  panels <- c(histogram = "fig2a_track_correlation_histogram.R",
              `subset-comparison` = "fig2b_subset_track_count_performance.R")
  if (length(args) != 3L || !args[1] %in% names(panels)) {
    stop("Usage: Rscript plots/run_public_plot.R histogram|subset-comparison INPUT NEW_OUTPUT_DIR; or --check-font",
         call. = FALSE)
  }
  input <- normalizePath(args[2], mustWork = TRUE)
  if (dir.exists(input) || file.access(input, 4) != 0) stop("Input must be a readable file")
  output <- file.path(normalizePath(dirname(args[3]), mustWork = TRUE), basename(args[3]))
  repo <- dirname(plot_dir)
  link <- Sys.readlink(output)
  if (file.exists(output) || dir.exists(output) || (!is.na(link) && nzchar(link))) {
    stop("Output must be a new directory; existing outputs are never overwritten", call. = FALSE)
  }
  if (output == repo || startsWith(output, paste0(repo, "/"))) {
    stop("Use a new output directory outside the repository", call. = FALSE)
  }
  source(file.path(plot_dir, "public_font.R"))
  # A temporary theme shim avoids editing any hash-bound historical source.
  staging <- tempfile("phytoformer-public-plot-")
  dir.create(staging)
  on.exit(unlink(staging, recursive = TRUE), add = TRUE)
  panel <- unname(panels[args[1]])
  sources <- c(panel, "fig1_theme.R", "public_font.R")
  destinations <- file.path(staging, c(panel, "historical_theme.R", "public_font.R"))
  if (!all(file.copy(file.path(plot_dir, sources), destinations))) stop("Cannot prepare public plot")
  writeLines(vapply(c("historical_theme.R", "public_font.R"), function(name) {
    paste0("source(", encodeString(file.path(staging, name), quote = '"'), ")")
  }, character(1)), file.path(staging, "fig1_theme.R"))
  # Use the same R installation; input and output paths are explicit arguments.
  system2(file.path(R.home("bin"), "Rscript"),
          shQuote(c("--vanilla", file.path(staging, panel), input, output)))
}

quit(status = main())

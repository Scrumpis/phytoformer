#!/usr/bin/env Rscript
# Fig3a Violin plot

suppressPackageStartupMessages({
  library(tidyverse)
  library(patchwork)
  library(ggplot2)
})

script_file_arg <- grep("^--file=", commandArgs(FALSE), value = TRUE)
script_dir <- if (length(script_file_arg) > 0) {
  dirname(normalizePath(sub("^--file=", "", script_file_arg[1])))
} else {
  getwd()
}

source(file.path(script_dir, "fig1_theme.R"))

canonical_chip_label <- function(mark) {
  mark <- toupper(as.character(mark))
  mark <- str_replace_all(mark, "H2A\\.Z", "H2AZ")
  mark <- str_replace_all(mark, "ATH2AZ", "H2AZ")

  recode(
    mark,
    "H3K27AC"  = "ChIP:H3K27ac",
    "H3K4ME3"  = "ChIP:H3K4me3",
    "H3K36ME3" = "ChIP:H3K36me3",
    "H3K27ME3" = "ChIP:H3K27me3",
    "H3K4ME1"  = "ChIP:H3K4me1",
    "H3K79ME2" = "ChIP:H3K79me2",
    "H3K9AC"   = "ChIP:H3K9ac",
    "H2AZ"     = "ChIP:H2A.Z",
    "CTCF"     = "ChIP:CTCF",
    "MYC2"     = "ChIP:MYC2",
    "H3"       = "ChIP:H3",
    .default = "ChIP:other"
  )
}

extract_chip_mark <- function(description) {
  if (is.na(description)) return("ChIP:other")

  desc <- toupper(as.character(description))
  desc <- str_replace_all(desc, "H2A\\.Z", "H2AZ")
  desc <- str_replace_all(desc, "ATH2AZ", "H2AZ")

  patterns <- c(
    "H3K27AC", "H3K4ME3", "H3K36ME3", "H3K27ME3",
    "H3K4ME1", "H3K79ME2", "H3K9AC", "H2AZ",
    "CTCF", "MYC2", "H3"
  )

  for (pat in patterns) {
    if (str_detect(desc, pat)) return(canonical_chip_label(pat))
  }

  "ChIP:other"
}

normalize_group_label <- function(x) {
  x <- as.character(x)
  x <- str_replace(x, "^CHIP:", "ChIP:")
  x <- str_replace(x, "^Chip:", "ChIP:")

  case_when(
    str_detect(toupper(x), "^CHIP:H3K27AC$")  ~ "ChIP:H3K27ac",
    str_detect(toupper(x), "^CHIP:H3K4ME3$")  ~ "ChIP:H3K4me3",
    str_detect(toupper(x), "^CHIP:H3K36ME3$") ~ "ChIP:H3K36me3",
    str_detect(toupper(x), "^CHIP:H3K27ME3$") ~ "ChIP:H3K27me3",
    str_detect(toupper(x), "^CHIP:H3K4ME1$")  ~ "ChIP:H3K4me1",
    str_detect(toupper(x), "^CHIP:H3K79ME2$") ~ "ChIP:H3K79me2",
    str_detect(toupper(x), "^CHIP:H3K9AC$")   ~ "ChIP:H3K9ac",
    str_detect(toupper(x), "^CHIP:H2AZ$") |
      str_detect(toupper(x), "^CHIP:H2A\\.Z$") ~ "ChIP:H2A.Z",
    str_detect(toupper(x), "^CHIP:CTCF$")     ~ "ChIP:CTCF",
    str_detect(toupper(x), "^CHIP:MYC2$")     ~ "ChIP:MYC2",
    str_detect(toupper(x), "^CHIP:H3$")       ~ "ChIP:H3",
    str_detect(toupper(x), "^CHIP:OTHER$")    ~ "ChIP:other",
    TRUE ~ x
  )
}

assign_datatype <- function(pred_dtype, meta_description) {
  pred_dtype <- toupper(as.character(pred_dtype))

  if (!is.na(meta_description)) {
    desc_upper <- toupper(as.character(meta_description))

    if (str_starts(desc_upper, "CHIP:") || pred_dtype == "CHIP") {
      return(extract_chip_mark(meta_description))
    }

    if (str_starts(desc_upper, "ATAC:") || pred_dtype == "ATAC") return("ATAC")
    if (str_starts(desc_upper, "CAGE:") || pred_dtype == "CAGE") return("CAGE")
    if (str_starts(desc_upper, "DNASE:") || pred_dtype == "DNASE") return("DNASE")
  }

  if (pred_dtype == "CHIP") return("ChIP:other")
  if (!is.na(pred_dtype) && pred_dtype != "") return(pred_dtype)

  "OTHER"
}

read_rankings <- function(rankings_file, metadata_file) {
  df <- read_tsv(rankings_file, show_col_types = FALSE)
  meta <- read_tsv(metadata_file, show_col_types = FALSE)

  meta <- meta %>%
    rename(
      meta_index = index,
      meta_description = description
    ) %>%
    select(meta_index, meta_description)

  df %>%
    left_join(meta, by = c("pred_idx" = "meta_index")) %>%
    mutate(
      plot_group = map2_chr(pred_dtype, meta_description, assign_datatype),
      plot_group = normalize_group_label(plot_group),
      pearson_raw = as.numeric(pearson_raw)
    ) %>%
    filter(!is.na(pearson_raw))
}

filter_min_group_n <- function(df, min_group_n = 3) {
  excluded <- df %>%
    count(plot_group, name = "n") %>%
    filter(n < min_group_n) %>%
    arrange(plot_group)

  if (nrow(excluded) > 0) {
    cat("\nExcluded from plotting because n <", min_group_n, ":\n")
    print(excluded)
  }

  df %>%
    add_count(plot_group, name = "group_n") %>%
    filter(group_n >= min_group_n) %>%
    select(-group_n)
}

summarize_and_test <- function(df, focal_group, label = "") {
  cat("\n============================\n")
  cat(label, "\n")
  cat("============================\n")

  print(
    df %>%
      group_by(plot_group) %>%
      summarise(
        count = n(),
        mean = mean(pearson_raw),
        median = median(pearson_raw),
        .groups = "drop"
      ) %>%
      arrange(desc(median))
  )

  focal <- df %>% filter(plot_group == focal_group) %>% pull(pearson_raw)
  other <- df %>% filter(plot_group != focal_group) %>% pull(pearson_raw)

  cat("\nFocal group:", focal_group, "\n")
  cat("n_focal =", length(focal), "\n")
  cat("n_other  =", length(other), "\n")

  if (length(focal) > 0 && length(other) > 0) {
    cat("\nWilcoxon rank-sum test, focal > others:\n")
    print(wilcox.test(focal, other, alternative = "greater", exact = FALSE))
  }
}

repressive_groups <- c("ChIP:H3K27me3")

active_groups <- c(
  "ChIP:H3K27ac",
  "ChIP:H3K36me3",
  "ChIP:H3K4me3",
  "ChIP:H3K9ac",
  "ChIP:H3K4me1",
  "ChIP:H3K79me2",
  "ChIP:H2A.Z"
)

other_groups <- c(
  "DNASE",
  "ChIP:H3",
  "ChIP:CTCF",
  "ChIP:MYC2",
  "ChIP:other",
  "OTHER"
)

make_shared_group_order <- function(df_sort_source, df_other = NULL) {
  all_groups <- unique(c(
    as.character(df_sort_source$plot_group),
    as.character(df_other$plot_group)
  ))

  genome_browser_order <- c(
    "ChIP:H3K36me3",
    "ChIP:H3K9ac",
    "ChIP:H3K27ac",
    "ChIP:H3K4me3",
    "ChIP:H2A.Z",
    "ChIP:H3K27me3",
    "ChIP:H3K4me1",
    "CAGE",
    "ATAC"
  )

  intersect(genome_browser_order, all_groups)
}

color_map <- c(
  "ATAC" = "#CF5A5F",
  "CAGE" = "#D98989",
  "DNASE" = "#44AA99",
  "ChIP:H3K27me3" = "#7B3294",
  "ChIP:H3K27ac" = "#66A61E",
  "ChIP:H3K36me3" = "#8DAA3B",
  "ChIP:H3K4me3" = "#2E8B57",
  "ChIP:H3K9ac" = "#3CB371",
  "ChIP:H3K4me1" = "#D7B84A",
  "ChIP:H3K79me2" = "#BDBDBD",
  "ChIP:H2A.Z" = "#6FA8DC",
  "ChIP:H3" = "#969696",
  "ChIP:CTCF" = "#999999",
  "ChIP:MYC2" = "#8C8C8C",
  "ChIP:other" = "#737373",
  "OTHER" = "#525252"
)

theme_transfer <- function() {
  theme_fig1() +
    theme(
      axis.title = element_blank(),
      axis.text = element_text(
        color = "black",
        size = AXIS_TEXT_SIZE,
        family = FONT_FAMILY
      ),
      axis.text.x = element_text(
        angle = 0,
        hjust = 0.5,
        vjust = 1,
        margin = margin(t = 4),
        size = AXIS_TEXT_SIZE,
        family = FONT_FAMILY,
        lineheight = 0.9
      ),
      axis.ticks.x = element_blank(),
      axis.line.x = element_blank(),
      axis.line.y = element_line(color = "black", linewidth = 0.35),
      panel.grid.major.y = element_blank(),
      panel.grid.minor.y = element_blank(),
      plot.margin = margin(0, 0, 0, 0),
      legend.position = "none"
    )
}

make_violin_panel <- function(df, focal_group, group_order, show_x = FALSE) {
  df <- df %>%
    mutate(plot_group = factor(plot_group, levels = group_order))

  label_df <- df %>%
    count(plot_group, name = "n") %>%
    complete(plot_group = factor(group_order, levels = group_order), fill = list(n = 0)) %>%
    mutate(
      display_name = str_remove(as.character(plot_group), "^ChIP:"),
      label = if_else(
        n > 0,
        paste0(display_name, "\n(n=", n, ")"),
        display_name
      )
    )

  axis_labels <- setNames(label_df$label, as.character(label_df$plot_group))
  focal_x <- match(focal_group, group_order)

  if (is.na(focal_x)) {
    warning("Focal group not found after filtering: ", focal_group)
  }

  y_rng <- range(df$pearson_raw, na.rm = TRUE)
  y_pad <- diff(y_rng) * 0.08
  if (y_pad == 0) y_pad <- 0.05

  violin_probe <- ggplot(df, aes(x = plot_group, y = pearson_raw, fill = plot_group)) +
    geom_violin(
      width = 0.78,
      alpha = 0.76,
      linewidth = 0.35,
      color = "grey25",
      trim = FALSE,
      scale = "width"
    )
  violin_layer <- ggplot_build(violin_probe)$data[[1]]
  focal_violin <- violin_layer[abs(violin_layer$x - focal_x) < 1e-8, , drop = FALSE]
  if (nrow(focal_violin) == 0) {
    stop("Could not resolve focal violin geometry for matching-assay box", call. = FALSE)
  }
  violin_ymin <- min(focal_violin$y, na.rm = TRUE)
  violin_ymax <- max(focal_violin$y, na.rm = TRUE)
  box_pad <- (violin_ymax - violin_ymin) * 0.03
  box_ymin <- violin_ymin - box_pad
  box_ymax <- violin_ymax + box_pad

  ggplot(df, aes(x = plot_group, y = pearson_raw, fill = plot_group)) +
    geom_hline(
      yintercept = 0,
      linewidth = 0.35,
      color = "grey45"
    ) +
    geom_violin(
      width = 0.78,
      alpha = 0.76,
      linewidth = 0.35,
      color = "grey25",
      trim = FALSE,
      scale = "width"
    ) +
    geom_jitter(
      aes(color = plot_group),
      width = 0.13,
      size = 1.35,
      alpha = 0.80,
      stroke = 0,
      show.legend = FALSE
    ) +
    stat_summary(
      fun = median,
      geom = "crossbar",
      width = 0.28,
      linewidth = 0.30,
      fatten = 1,
      color = "black"
    ) +
    {
      if (!is.na(focal_x)) {
        annotate(
          "rect",
          xmin = focal_x - 0.48,
          xmax = focal_x + 0.48,
          ymin = box_ymin,
          ymax = box_ymax,
          fill = NA,
          color = "black",
          linewidth = 0.2
        )
      }
    } +
    scale_fill_manual(values = color_map, drop = FALSE) +
    scale_color_manual(values = color_map, drop = FALSE) +
    scale_x_discrete(
      limits = group_order,
      labels = axis_labels,
      drop = FALSE
    ) +
    coord_cartesian(
      ylim = c(y_rng[1] - y_pad, y_rng[2] + y_pad),
      clip = "off"
    ) +
    theme_transfer() +
    {
      if (!show_x) {
        theme(
          axis.text.x = element_blank(),
          axis.ticks.x = element_blank(),
          axis.line.x = element_blank()
        )
      }
    }
}

make_y_axis_label <- function() {
  ggplot() +
    annotate(
      "text",
      x = 0.775,
      y = 0.50,
      label = expression("Pearson's " * italic(r)),
      angle = 90,
      hjust = 0.5,
      vjust = 0.5,
      size = text_pt(AXIS_TITLE_SIZE),
      family = FONT_FAMILY
    ) +
    coord_cartesian(xlim = c(0, 1), ylim = c(0, 1), clip = "off") +
    theme_void(base_family = FONT_FAMILY) +
    theme(plot.margin = margin(0, 0, 0, 0))
}

make_fig3a <- function(
    rankings_h3k4me3 = "h3k4me3_rankings.tsv",
    rankings_h3k27me3 = "h3k27me3_rankings.tsv",
    metadata_file = NULL,
    min_group_n = 3,
    focal_h3k4me3 = "ChIP:H3K4me3",
    focal_h3k27me3 = "ChIP:H3K27me3",
    verbose = TRUE
) {
  focal_h3k4me3 <- normalize_group_label(focal_h3k4me3)
  focal_h3k27me3 <- normalize_group_label(focal_h3k27me3)

  if (is.null(metadata_file)) {
    stop("Please provide metadata_file, e.g. metadata_file = 'tair10_targets.txt'", call. = FALSE)
  }

  df_h3k4me3_raw <- read_rankings(rankings_h3k4me3, metadata_file)
  df_h3k27me3_raw <- read_rankings(rankings_h3k27me3, metadata_file)

  if (verbose) {
    cat("\nFiltering groups with fewer than", min_group_n, "tracks.\n")
  }

  df_h3k4me3 <- filter_min_group_n(df_h3k4me3_raw, min_group_n)
  df_h3k27me3 <- filter_min_group_n(df_h3k27me3_raw, min_group_n)

  shared_group_order <- make_shared_group_order(
    df_sort_source = df_h3k4me3,
    df_other = df_h3k27me3
  )

  if (verbose) {
    cat("\nShared x-axis order:\n")
    print(shared_group_order)

    summarize_and_test(df_h3k27me3, focal_h3k27me3, "A. lyrata H3K27me3 target")
    summarize_and_test(df_h3k4me3, focal_h3k4me3, "A. lyrata H3K4me3 target")
  }

  p_top <- make_violin_panel(
    df = df_h3k4me3,
    focal_group = focal_h3k4me3,
    group_order = shared_group_order,
    show_x = FALSE
  )

  p_bottom <- make_violin_panel(
    df = df_h3k27me3,
    focal_group = focal_h3k27me3,
    group_order = shared_group_order,
    show_x = TRUE
  )

  y_axis_label <- make_y_axis_label()

  violin_plots <- p_top /
    plot_spacer() /
    p_bottom +
    # This yields twice the rendered inter-panel clearance of the canonical
    # 0.07-spacer layout after removal of the obsolete outer top spacer.
    plot_layout(heights = c(1, 0.105, 1))

  combined <- y_axis_label + violin_plots +
    plot_layout(widths = c(0.025, 1)) &
    # Extend the plotting bodies slightly upward while retaining the unchanged
    # bottom anchor, which keeps the assay-label baselines fixed.
    theme(plot.margin = margin(-1, 2, 0, 1))

  combined
}

run_fig3a_cli <- function() {
  args <- commandArgs(trailingOnly = TRUE)

  get_arg <- function(flag, default = NULL) {
    hit <- grep(paste0("^", flag, "="), args, value = TRUE)
    if (length(hit) == 0) return(default)
    sub(paste0("^", flag, "="), "", hit[1])
  }

  rankings_h3k4me3 <- get_arg("--rankings-h3k4me3", "h3k4me3_rankings.tsv")
  rankings_h3k27me3 <- get_arg("--rankings-h3k27me3", "h3k27me3_rankings.tsv")
  metadata_file <- get_arg("--metadata", NULL)

  out_png <- get_arg("--out-png", "fig3a_alyrata_transfer_violin.png")
  out_pdf <- get_arg("--out-pdf", "fig3a_alyrata_transfer_violin.pdf")

  min_group_n <- as.integer(get_arg("--min-group-n", "3"))

  focal_h3k4me3 <- get_arg("--focal-h3k4me3", "ChIP:H3K4me3")
  focal_h3k27me3 <- get_arg("--focal-h3k27me3", "ChIP:H3K27me3")

  combined <- make_fig3a(
    rankings_h3k4me3 = rankings_h3k4me3,
    rankings_h3k27me3 = rankings_h3k27me3,
    metadata_file = metadata_file,
    min_group_n = min_group_n,
    focal_h3k4me3 = focal_h3k4me3,
    focal_h3k27me3 = focal_h3k27me3,
    verbose = TRUE
  )

  ggsave(
    out_png,
    combined,
    width = 8.8,
    height = 4.1,
    units = "in",
    dpi = FIG1_DPI
  )

  ggsave(
    out_pdf,
    combined,
    width = 8.8,
    height = 4.1,
    units = "in",
    device = cairo_pdf
  )

  cat("\nSaved:\n")
  cat(out_png, "\n")
  cat(out_pdf, "\n")
  cat("\nNote: assay groups represented by fewer than", min_group_n, "tracks were excluded from violin plots.\n")

  invisible(combined)
}

if (sys.nframe() == 0) {
  run_fig3a_cli()
}

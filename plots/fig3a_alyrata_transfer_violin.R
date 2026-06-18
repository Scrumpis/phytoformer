#!/usr/bin/env Rscript

suppressPackageStartupMessages({
  library(tidyverse)
  library(patchwork)
  library(ggplot2)
})

# -------------------------
# Helpers
# -------------------------

extract_chip_mark <- function(description) {
  if (is.na(description)) return("CHIP:other")

  desc <- toupper(as.character(description))
  desc <- str_replace_all(desc, "H2A\\.Z", "H2AZ")
  desc <- str_replace_all(desc, "ATH2AZ", "H2AZ")

  patterns <- c(
    "H3K27AC",
    "H3K4ME3",
    "H3K36ME3",
    "H3K27ME3",
    "H3K4ME1",
    "H3K79ME2",
    "H3K9AC",
    "H2AZ",
    "CTCF",
    "MYC2"
  )

  for (pat in patterns) {
    if (str_detect(desc, pat)) return(paste0("CHIP:", pat))
  }

  "CHIP:other"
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

  if (pred_dtype == "CHIP") return("CHIP:other")
  if (!is.na(pred_dtype) && pred_dtype != "") return(pred_dtype)

  "OTHER"
}

read_rankings <- function(rankings_file, metadata_file) {
  df <- read_tsv(rankings_file, show_col_types = FALSE)
  meta <- read_tsv(metadata_file, show_col_types = FALSE)

  required_rank_cols <- c("pred_idx", "pearson_raw", "pred_dtype")
  missing_rank <- setdiff(required_rank_cols, colnames(df))
  if (length(missing_rank) > 0) {
    stop("Rankings file missing required columns: ", paste(missing_rank, collapse = ", "))
  }

  required_meta_cols <- c("index", "description")
  missing_meta <- setdiff(required_meta_cols, colnames(meta))
  if (length(missing_meta) > 0) {
    stop("Metadata file missing required columns: ", paste(missing_meta, collapse = ", "))
  }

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
      pearson_raw = as.numeric(pearson_raw)
    ) %>%
    filter(!is.na(pearson_raw))
}

summarize_and_test <- function(df, focal_group, label = "") {
  cat("\n============================\n")
  cat(label, "\n")
  cat("============================\n")

  summary_tbl <- df %>%
    group_by(plot_group) %>%
    summarise(
      count = n(),
      mean = mean(pearson_raw, na.rm = TRUE),
      median = median(pearson_raw, na.rm = TRUE),
      .groups = "drop"
    ) %>%
    arrange(desc(count))

  print(summary_tbl)

  kw_df <- df %>%
    group_by(plot_group) %>%
    filter(n() > 1) %>%
    ungroup()

  if (n_distinct(kw_df$plot_group) >= 2) {
    kw <- kruskal.test(pearson_raw ~ plot_group, data = kw_df)
    cat("\nKruskal-Wallis test:\n")
    print(kw)
  } else {
    cat("\nNot enough groups with >1 observation for Kruskal-Wallis.\n")
  }

  focal <- df %>% filter(plot_group == focal_group) %>% pull(pearson_raw)
  other <- df %>% filter(plot_group != focal_group) %>% pull(pearson_raw)

  cat("\nFocal group:", focal_group, "\n")
  cat("n_focal =", length(focal), "\n")
  cat("n_other  =", length(other), "\n")

  if (length(focal) > 0 && length(other) > 0) {
    cat("\nMann-Whitney / Wilcoxon rank-sum test, focal > others:\n")
    print(wilcox.test(focal, other, alternative = "greater", exact = FALSE))

    cat("\nMann-Whitney / Wilcoxon rank-sum test, two-sided:\n")
    print(wilcox.test(focal, other, alternative = "two.sided", exact = FALSE))
  } else {
    cat("\nCannot run Mann-Whitney test because focal or other group is empty.\n")
  }
}

# -------------------------
# CLI args
# -------------------------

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

focal_h3k4me3 <- get_arg("--focal-h3k4me3", "CHIP:H3K4ME3")
focal_h3k27me3 <- get_arg("--focal-h3k27me3", "CHIP:H3K27ME3")

if (is.null(metadata_file)) {
  stop("Usage: Rscript fig3a_alyrata_transfer_violin.R ",
       "--metadata=tair10_targets.txt ",
       "--rankings-h3k4me3=h3k4me3_rankings.tsv ",
       "--rankings-h3k27me3=h3k27me3_rankings.tsv")
}

# -------------------------
# Styling
# -------------------------

preferred_order <- c(
  "ATAC",
  "CAGE",
  "DNASE",
  "CHIP:H3K4ME3",
  "CHIP:H3K27ME3",
  "CHIP:H3K36ME3",
  "CHIP:H3K27AC",
  "CHIP:H3K9AC",
  "CHIP:H2AZ",
  "CHIP:H3K4ME1",
  "CHIP:H3K79ME2",
  "CHIP:CTCF",
  "CHIP:MYC2",
  "CHIP:other",
  "OTHER"
)

# Avoiding blue/orange/pink as much as possible.
# Muted, color-blind-conscious, assay-distinct palette.
color_map <- c(
  "ATAC" = "#1B9E77",          # green
  "CAGE" = "#B8860B",          # dark goldenrod
  "DNASE" = "#66A61E",         # olive green
  "CHIP:H3K4ME3" = "#6A3D9A",  # purple
  "CHIP:H3K27ME3" = "#8B1A1A", # deep red
  "CHIP:H3K36ME3" = "#A6761D", # brown
  "CHIP:H3K27AC" = "#B3A214",  # muted yellow
  "CHIP:H3K9AC" = "#5D4037",   # dark brown
  "CHIP:H2AZ" = "#4B8B3B",     # green
  "CHIP:H3K4ME1" = "#7B5EA7",  # lavender-purple
  "CHIP:H3K79ME2" = "#8C6D31", # bronze
  "CHIP:CTCF" = "#117733",     # dark green
  "CHIP:MYC2" = "#882255",     # wine
  "CHIP:other" = "#999933",    # muted olive
  "OTHER" = "#6B6B2E"
)

theme_transfer <- function(base_size = 12) {
  theme_classic(base_size = base_size) +
    theme(
      axis.text = element_text(color = "black"),
      axis.title = element_text(color = "black"),
      axis.text.x = element_text(angle = 45, hjust = 1, vjust = 1, size = 9),
      axis.title.x = element_blank(),
      axis.title.y = element_text(size = 11),
      plot.title = element_text(size = 12, hjust = 0, face = "plain"),
      plot.margin = margin(6, 8, 4, 8),
      panel.grid.major.y = element_line(linewidth = 0.25, color = "grey88"),
      panel.grid.minor.y = element_blank(),
      legend.position = "none"
    )
}

make_violin_panel <- function(df, target_label, focal_group, show_x = FALSE) {
  groups_present <- preferred_order[preferred_order %in% unique(df$plot_group)]
  remaining <- sort(setdiff(unique(df$plot_group), groups_present))
  group_order <- c(groups_present, remaining)

  df <- df %>%
    mutate(
      plot_group = factor(plot_group, levels = group_order),
      focal = plot_group == focal_group
    )

  label_df <- df %>%
    count(plot_group, name = "n") %>%
    mutate(
      label = paste0(as.character(plot_group), "\n(n=", n, ")")
    )

  focal_x <- match(focal_group, group_order)

  y_rng <- range(df$pearson_raw, na.rm = TRUE)
  y_pad <- diff(y_rng) * 0.08
  if (y_pad == 0) y_pad <- 0.05

  p <- ggplot(df, aes(x = plot_group, y = pearson_raw, fill = plot_group)) +
    annotate(
      "rect",
      xmin = focal_x - 0.48,
      xmax = focal_x + 0.48,
      ymin = y_rng[1] - y_pad,
      ymax = y_rng[2] + y_pad,
      fill = NA,
      color = "black",
      linewidth = 0.75
    ) +
    geom_violin(
      width = 0.78,
      alpha = 0.72,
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
      color = "black"
    ) +
    scale_fill_manual(values = color_map, drop = FALSE) +
    scale_color_manual(values = color_map, drop = FALSE) +
    scale_x_discrete(
      labels = setNames(label_df$label, label_df$plot_group),
      drop = FALSE
    ) +
    coord_cartesian(
      ylim = c(y_rng[1] - y_pad, y_rng[2] + y_pad),
      clip = "off"
    ) +
    labs(
      title = target_label,
      y = "Pearson's R"
    ) +
    theme_transfer()

  if (!show_x) {
    p <- p +
      theme(
        axis.text.x = element_blank(),
        axis.ticks.x = element_blank()
      )
  }

  p
}

# -------------------------
# Read data
# -------------------------

df_h3k4me3 <- read_rankings(rankings_h3k4me3, metadata_file)
df_h3k27me3 <- read_rankings(rankings_h3k27me3, metadata_file)

summarize_and_test(df_h3k4me3, focal_h3k4me3, "A. lyrata H3K4me3 target")
summarize_and_test(df_h3k27me3, focal_h3k27me3, "A. lyrata H3K27me3 target")

# -------------------------
# Plot
# -------------------------

p1 <- make_violin_panel(
  df = df_h3k4me3,
  target_label = "A. lyrata H3K4me3 target",
  focal_group = focal_h3k4me3,
  show_x = FALSE
)

p2 <- make_violin_panel(
  df = df_h3k27me3,
  target_label = "A. lyrata H3K27me3 target",
  focal_group = focal_h3k27me3,
  show_x = TRUE
)

combined <- p1 / p2 +
  plot_layout(heights = c(1, 1)) +
  plot_annotation(
    title = "Zero-shot transfer from A. thaliana source tracks to A. lyrata",
    theme = theme(
      plot.title = element_text(size = 14, hjust = 0.5, face = "plain"),
      plot.margin = margin(4, 4, 4, 4)
    )
  )

ggsave(out_png, combined, width = 8.8, height = 6.4, dpi = 600)
ggsave(out_pdf, combined, width = 8.8, height = 6.4, device = cairo_pdf)

cat("\nSaved:\n")
cat(out_png, "\n")
cat(out_pdf, "\n")

#!/usr/bin/env Rscript

suppressPackageStartupMessages({
  library(tidyverse)
  library(patchwork)
  library(ggplot2)
})

extract_chip_mark <- function(description) {
  if (is.na(description)) return("ChIP:other")

  desc <- toupper(as.character(description))
  desc <- str_replace_all(desc, "H2A\\.Z", "H2AZ")
  desc <- str_replace_all(desc, "ATH2AZ", "H2AZ")

  patterns <- c(
    "H3K27AC", "H3K4ME3", "H3K36ME3", "H3K27ME3",
    "H3K4ME1", "H3K79ME2", "H3K9AC", "H2AZ",
    "CTCF", "MYC2"
  )

  for (pat in patterns) {
    if (str_detect(desc, pat)) return(paste0("ChIP:", pat))
  }

  "ChIP:other"
}

normalize_group_label <- function(x) {
  x <- as.character(x)
  x <- str_replace(x, "^CHIP:", "ChIP:")
  x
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
      arrange(desc(count))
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

focal_h3k4me3 <- normalize_group_label(get_arg("--focal-h3k4me3", "ChIP:H3K4ME3"))
focal_h3k27me3 <- normalize_group_label(get_arg("--focal-h3k27me3", "ChIP:H3K27ME3"))

if (is.null(metadata_file)) {
  stop("Please provide --metadata=tair10_targets.txt")
}

preferred_order <- c(
  "ATAC",
  "CAGE",
  "DNASE",
  "ChIP:H3K4ME3",
  "ChIP:H3K27ME3",
  "ChIP:H3K36ME3",
  "ChIP:H3K27AC",
  "ChIP:H3K9AC",
  "ChIP:H2AZ",
  "ChIP:H3K4ME1",
  "ChIP:H3K79ME2",
  "ChIP:CTCF",
  "ChIP:MYC2",
  "ChIP:other",
  "OTHER"
)

color_map <- c(
  "ATAC" = "#117733",
  "CAGE" = "#999933",
  "DNASE" = "#44AA99",
  "ChIP:H3K4ME3" = "#6A3D9A",
  "ChIP:H3K27ME3" = "#882255",
  "ChIP:H3K36ME3" = "#8C6D31",
  "ChIP:H3K27AC" = "#AA4499",
  "ChIP:H3K9AC" = "#994433",
  "ChIP:H2AZ" = "#669933",
  "ChIP:H3K4ME1" = "#7B5EA7",
  "ChIP:H3K79ME2" = "#996633",
  "ChIP:CTCF" = "#228833",
  "ChIP:MYC2" = "#AA3377",
  "ChIP:other" = "#777711",
  "OTHER" = "#555522"
)

theme_transfer <- function(base_size = 12) {
  theme_classic(base_size = base_size) +
    theme(
      axis.title = element_blank(),
      axis.text = element_text(color = "black"),
      axis.text.x = element_text(angle = 45, hjust = 1, vjust = 1, size = 9),
      axis.ticks.x = element_blank(),
      axis.line.x = element_blank(),
      axis.line.y = element_line(color = "black", linewidth = 0.35),
      panel.grid.major.y = element_line(linewidth = 0.25, color = "grey88"),
      panel.grid.minor.y = element_blank(),
      plot.margin = margin(3, 8, 3, 8),
      legend.position = "none"
    )
}

make_violin_panel <- function(df, focal_group, show_x = FALSE) {
  groups_present <- preferred_order[preferred_order %in% unique(df$plot_group)]
  remaining <- sort(setdiff(unique(df$plot_group), groups_present))
  group_order <- c(groups_present, remaining)

  df <- df %>%
    mutate(plot_group = factor(plot_group, levels = group_order))

  label_df <- df %>%
    count(plot_group, name = "n") %>%
    mutate(label = paste0(as.character(plot_group), "\n(n=", n, ")"))

  focal_x <- match(focal_group, group_order)

  if (is.na(focal_x)) {
    warning("Focal group not found: ", focal_group)
  }

  y_rng <- range(df$pearson_raw, na.rm = TRUE)
  y_pad <- diff(y_rng) * 0.08
  if (y_pad == 0) y_pad <- 0.05

  p <- ggplot(df, aes(x = plot_group, y = pearson_raw, fill = plot_group)) +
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
    annotate(
      "rect",
      xmin = focal_x - 0.48,
      xmax = focal_x + 0.48,
      ymin = y_rng[1] - y_pad,
      ymax = y_rng[2] + y_pad,
      fill = NA,
      color = "black",
      linewidth = 0.9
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
    theme_transfer()

  if (!show_x) {
    p <- p +
      theme(
        axis.text.x = element_blank(),
        axis.ticks.x = element_blank(),
        axis.line.x = element_blank()
      )
  }

  p
}

df_h3k4me3 <- read_rankings(rankings_h3k4me3, metadata_file)
df_h3k27me3 <- read_rankings(rankings_h3k27me3, metadata_file)

summarize_and_test(df_h3k27me3, focal_h3k27me3, "A. lyrata H3K27me3 target")
summarize_and_test(df_h3k4me3, focal_h3k4me3, "A. lyrata H3K4me3 target")

p_top <- make_violin_panel(
  df = df_h3k27me3,
  focal_group = focal_h3k27me3,
  show_x = FALSE
)

p_bottom <- make_violin_panel(
  df = df_h3k4me3,
  focal_group = focal_h3k4me3,
  show_x = TRUE
)

y_label <- ggplot() +
  annotate(
    "text",
    x = 0.5,
    y = 0.5,
    label = "Pearson's R",
    angle = 90,
    size = 4.2
  ) +
  theme_void() +
  theme(plot.margin = margin(0, 0, 0, 0))

plot_stack <- p_top / p_bottom +
  plot_layout(heights = c(1, 1))

combined <- (y_label | plot_stack) +
  plot_layout(widths = c(0.035, 1))

ggsave(out_png, combined, width = 8.8, height = 6.4, dpi = 600)
ggsave(out_pdf, combined, width = 8.8, height = 6.4, device = cairo_pdf)

cat("\nSaved:\n")
cat(out_png, "\n")
cat(out_pdf, "\n")

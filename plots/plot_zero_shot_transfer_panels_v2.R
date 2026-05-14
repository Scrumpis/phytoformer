#!/usr/bin/env Rscript

suppressPackageStartupMessages({
  library(tidyverse)
  library(ggplot2)
  library(scales)
  library(stringr)
})

args <- commandArgs(trailingOnly = TRUE)

if (length(args) < 1) {
  stop("Usage: Rscript plot_zero_shot_transfer_panels.R pairwise_metrics.csv [output_dir]")
}

infile <- args[1]
outdir <- ifelse(length(args) >= 2, args[2], "zero_shot_transfer_plots")

dir.create(outdir, showWarnings = FALSE, recursive = TRUE)

theme_pub <- function(base_size = 13) {
  theme_classic(base_size = base_size) +
    theme(
      axis.text = element_text(color = "black"),
      axis.title = element_text(color = "black"),
      plot.title = element_text(face = "bold", hjust = 0),
      plot.subtitle = element_text(color = "gray25"),
      legend.title = element_text(face = "bold"),
      strip.background = element_blank(),
      strip.text = element_text(face = "bold"),
      #panel.grid.major.y = element_line(color = "gray90", linewidth = 0.25),
      panel.grid.major.y = element_blank(),
      panel.grid.major.x = element_blank()
    )
}

message("Reading: ", infile)

df <- readr::read_csv(infile, show_col_types = FALSE, name_repair = "unique")

get_col <- function(data, candidates) {
  hit <- candidates[candidates %in% names(data)]
  if (length(hit) == 0) return(rep(NA_character_, nrow(data)))
  data[[hit[1]]]
}

# =========================
# Assay parsing
# =========================

histone_active <- c(
  "H3K27AC", "H3K4ME3", "H3K36ME3", "H3K4ME1",
  "H3K79ME2", "H3K9AC", "H2AZ", "H2AFZ"
)

histone_repressive <- c(
  "H3K27ME3", "H3K9ME3", "H3K9ME2"
)

tf_or_factor <- c(
  "CTCF", "MYC2", "SMARCA4", "ZBTB33", "CLOCK", "HDAC2",
  "BMAL1", "POLR2A", "POLR2APHOSPHOS5", "EZH2", "PRPF4",
  "MYC", "RBM39", "RNF2", "HIF1A"
)

detect_mark <- function(dtype, desc) {
  dtype_u <- toupper(ifelse(is.na(dtype), "", dtype))
  desc_u  <- toupper(ifelse(is.na(desc), "", desc))
  txt <- paste(dtype_u, desc_u)

  case_when(
    str_detect(txt, "H3K27AC") ~ "H3K27ac",
    str_detect(txt, "H3K4ME3") ~ "H3K4me3",
    str_detect(txt, "H3K36ME3") ~ "H3K36me3",
    str_detect(txt, "H3K27ME3") ~ "H3K27me3",
    str_detect(txt, "H3K4ME1") ~ "H3K4me1",
    str_detect(txt, "H3K79ME2") ~ "H3K79me2",
    str_detect(txt, "H3K9AC") ~ "H3K9ac",
    str_detect(txt, "H3K9ME3") ~ "H3K9me3",
    str_detect(txt, "H3K9ME2") ~ "H3K9me2",
    str_detect(txt, "H2AZ|H2A\\.Z|H2AFZ") ~ "H2A.Z",
    str_detect(txt, "CTCF") ~ "CTCF",
    str_detect(txt, "MYC2") ~ "MYC2",
    str_detect(txt, "SMARCA4") ~ "SMARCA4",
    str_detect(txt, "ZBTB33") ~ "ZBTB33",
    str_detect(txt, "CLOCK") ~ "CLOCK",
    str_detect(txt, "HDAC2") ~ "HDAC2",
    str_detect(txt, "BMAL1|ABCAM") ~ "BMAL1",
    str_detect(txt, "POLR2A") ~ "POLR2A",
    str_detect(txt, "EZH2") ~ "EZH2",
    str_detect(txt, "PRPF4") ~ "PRPF4",
    str_detect(txt, "\\bMYC\\b") ~ "MYC",
    str_detect(txt, "RBM39") ~ "RBM39",
    str_detect(txt, "RNF2") ~ "RNF2",
    str_detect(txt, "HIF1A|HIF1") ~ "HIF1A",
    str_detect(dtype_u, "DNASE") ~ "DNase",
    str_detect(dtype_u, "ATAC") ~ "ATAC",
    str_detect(dtype_u, "CAGE") ~ "CAGE",
    TRUE ~ "Other"
  )
}

classify_assay <- function(dtype, desc) {
  dtype_u <- toupper(ifelse(is.na(dtype), "", dtype))
  mark <- toupper(detect_mark(dtype, desc))

  case_when(
    str_detect(dtype_u, "DNASE|ATAC") ~ "Accessibility",
    str_detect(dtype_u, "CAGE") ~ "Transcription",
    mark %in% histone_active ~ "Active histone",
    mark %in% histone_repressive ~ "Repressive histone",
    mark %in% tf_or_factor ~ "TF/cofactor ChIP",
    str_detect(dtype_u, "CHIP") ~ "Other ChIP",
    TRUE ~ "Other"
  )
}

extract_antibody <- function(dtype, desc) {
  detect_mark(dtype, desc)
}

# =========================
# Helper: clustered ordering for heatmaps
# =========================

cluster_order <- function(data, row_col, col_col, value_col) {
  wide <- data %>%
    select(
      row_name = {{ row_col }},
      col_name = {{ col_col }},
      value = {{ value_col }}
    ) %>%
    pivot_wider(names_from = col_name, values_from = value)

  mat_df <- as.data.frame(wide)
  rownames(mat_df) <- mat_df$row_name
  mat_df$row_name <- NULL

  mat <- as.matrix(mat_df)
  mat[is.na(mat)] <- mean(mat, na.rm = TRUE)

  if (nrow(mat) <= 1) {
    row_order <- rownames(mat)
  } else {
    row_order <- hclust(dist(mat))$labels[hclust(dist(mat))$order]
  }

  if (ncol(mat) <= 1) {
    col_order <- colnames(mat)
  } else {
    col_order <- hclust(dist(t(mat)))$labels[hclust(dist(t(mat)))$order]
  }

  list(rows = row_order, cols = col_order)
}

# =========================
# Clean table
# =========================

df_clean <- df %>%
  mutate(
    pearson = as.numeric(get_col(., c("pearson", "pearson...10"))),
    pred_dtype = as.character(get_col(., c("pred_dtype"))),
    targ_dtype = as.character(get_col(., c("targ_dtype"))),
    pred_description = as.character(get_col(., c("pred_description", "pred_desc"))),
    targ_description = as.character(get_col(., c("targ_description", "targ_desc"))),
    pred_identifier = as.character(get_col(., c("pred_identifier"))),
    targ_identifier = as.character(get_col(., c("targ_identifier")))
  ) %>%
  filter(!is.na(pearson), is.finite(pearson))

plot_df <- df_clean %>%
  mutate(
    human_assay_class = classify_assay(pred_dtype, pred_description),
    plant_assay_class = classify_assay(targ_dtype, targ_description),
    human_assay = extract_antibody(pred_dtype, pred_description),
    plant_assay = extract_antibody(targ_dtype, targ_description),
    assay_pair_class = paste(human_assay_class, plant_assay_class, sep = " -> "),
    assay_pair = paste(human_assay, plant_assay, sep = " -> ")
  ) %>%
  mutate(
    human_assay_class = factor(
      human_assay_class,
      levels = c(
        "Accessibility",
        "Active histone",
        "Repressive histone",
        "TF/cofactor ChIP",
        "Transcription",
        "Other ChIP",
        "Other"
      )
    ),
    plant_assay_class = factor(
      plant_assay_class,
      levels = c(
        "Accessibility",
        "Active histone",
        "Repressive histone",
        "TF/cofactor ChIP",
        "Transcription",
        "Other ChIP",
        "Other"
      )
    )
  )

message("Rows retained: ", nrow(plot_df))

# =========================
# Summary tables
# =========================

global_summary <- plot_df %>%
  summarize(
    n = n(),
    mean_pearson = mean(pearson, na.rm = TRUE),
    median_pearson = median(pearson, na.rm = TRUE),
    sd_pearson = sd(pearson, na.rm = TRUE),
    min_pearson = min(pearson, na.rm = TRUE),
    max_pearson = max(pearson, na.rm = TRUE)
  )

class_summary <- plot_df %>%
  group_by(human_assay_class, plant_assay_class) %>%
  summarize(
    n = n(),
    mean_pearson = mean(pearson, na.rm = TRUE),
    median_pearson = median(pearson, na.rm = TRUE),
    sd_pearson = sd(pearson, na.rm = TRUE),
    se_pearson = sd_pearson / sqrt(n),
    ci95_low = mean_pearson - 1.96 * se_pearson,
    ci95_high = mean_pearson + 1.96 * se_pearson,
    .groups = "drop"
  ) %>%
  arrange(desc(mean_pearson))

assay_summary <- plot_df %>%
  group_by(human_assay, plant_assay) %>%
  summarize(
    n = n(),
    mean_pearson = mean(pearson, na.rm = TRUE),
    median_pearson = median(pearson, na.rm = TRUE),
    sd_pearson = sd(pearson, na.rm = TRUE),
    se_pearson = sd_pearson / sqrt(n),
    ci95_low = mean_pearson - 1.96 * se_pearson,
    ci95_high = mean_pearson + 1.96 * se_pearson,
    .groups = "drop"
  ) %>%
  arrange(desc(mean_pearson))

readr::write_csv(global_summary, file.path(outdir, "global_summary.csv"))
readr::write_csv(class_summary, file.path(outdir, "assay_class_pair_summary.csv"))
readr::write_csv(assay_summary, file.path(outdir, "specific_assay_pair_summary.csv"))
readr::write_csv(plot_df, file.path(outdir, "cleaned_pairwise_metrics_with_assay_classes.csv"))

# =========================
# Panel A: global histogram
# =========================

#mean_r <- mean(plot_df$pearson, na.rm = TRUE)
median_r <- median(plot_df$pearson, na.rm = TRUE)

p_hist <- ggplot(plot_df, aes(x = pearson)) +
  geom_histogram(bins = 80, color = "white", linewidth = 0.15, fill = "#3B6C8E") +
  annotate(
    "segment",
    x = median_r,
    xend = median_r,
    y = -Inf,
    yend = Inf,
    linewidth = 0.8,
    linetype = "42"
  ) +
#  geom_vline(xintercept = mean_r, linewidth = 0.8, linetype = "dashed") +
#  geom_vline(xintercept = median_r, linewidth = 0.8, linetype = "dashed", lineend = "butt") +
#  annotate(
#    "text",
#    x = mean_r,
#    y = Inf,
#    label = paste0("mean = ", round(mean_r, 3)),
#    vjust = 1.6,
#    hjust = -0.05,
#    size = 4
#  ) +
  annotate(
    "text",
    x = median_r,
    y = 85000,
    label = paste0("median = ", round(median_r, 3)),
    vjust = 3.0,
    hjust = -0.15,
    size = 3
  ) +
  labs(
    #title = "Human-to-Arabidopsis zero-shot transfer",
    #subtitle = "Distribution of pairwise genome-wide Pearson correlations",
    x = "Pearson's R",
    y = "Pairwise comparisons"
  ) +
  theme_pub()

ggsave(file.path(outdir, "panel_A_global_correlation_histogram.pdf"), p_hist, width = 6.8, height = 4.8)
ggsave(file.path(outdir, "panel_A_global_correlation_histogram.png"), p_hist, width = 6.8, height = 4.8, dpi = 400)

# =========================
# Panel B: assay-class heatmap
# =========================

heat_df <- class_summary %>%
  filter(n >= 5) %>%
  mutate(
    label = paste0(sprintf("%.2f", mean_pearson), "\nn=", n)
  )

class_orders <- cluster_order(
  heat_df,
  human_assay_class,
  plant_assay_class,
  mean_pearson
)

heat_df <- heat_df %>%
  mutate(
    human_assay_class = factor(human_assay_class, levels = class_orders$rows),
    plant_assay_class = factor(plant_assay_class, levels = class_orders$cols)
  )

p_heat <- ggplot(heat_df, aes(x = plant_assay_class, y = human_assay_class, fill = mean_pearson)) +
  geom_tile(color = "white", linewidth = 0.5) +
  geom_text(aes(label = label), size = 3.4, lineheight = 0.9) +
  scale_fill_viridis_c(
    option = "magma",
    name = "Mean Pearson\ncorrelation"
  ) +
  labs(
    title = "Assay-class structure of cross-kingdom transfer",
    subtitle = "Rows and columns are hierarchically clustered; cells show mean Pearson correlation and n",
    x = "Arabidopsis assay class",
    y = "Human assay class"
  ) +
  theme_pub() +
  theme(
    axis.text.x = element_text(angle = 35, hjust = 1),
    panel.grid = element_blank()
  )

ggsave(file.path(outdir, "panel_B_assay_class_transfer_heatmap.pdf"), p_heat, width = 7.2, height = 5.6)
ggsave(file.path(outdir, "panel_B_assay_class_transfer_heatmap.png"), p_heat, width = 7.2, height = 5.6, dpi = 400)

# =========================
# Supplemental: class-level violin
# =========================

pair_order <- plot_df %>%
  group_by(assay_pair_class) %>%
  summarize(median_pearson = median(pearson), n = n(), .groups = "drop") %>%
  filter(n >= 5) %>%
  arrange(median_pearson) %>%
  pull(assay_pair_class)

p_violin <- plot_df %>%
  filter(assay_pair_class %in% pair_order) %>%
  mutate(assay_pair_class = factor(assay_pair_class, levels = pair_order)) %>%
  ggplot(aes(x = assay_pair_class, y = pearson)) +
  geom_violin(trim = TRUE, linewidth = 0.3) +
  geom_boxplot(width = 0.12, outlier.shape = NA, linewidth = 0.35) +
  stat_summary(fun = median, geom = "point", size = 1.4) +
  coord_flip() +
  labs(
    title = "Distribution of correlations by assay-class pair",
    subtitle = "Only groups with n >= 5 are shown",
    x = "Assay-class pair",
    y = "Pearson correlation"
  ) +
  theme_pub()

ggsave(file.path(outdir, "supp_assay_class_pair_violins.pdf"), p_violin, width = 7.4, height = 7.8)
ggsave(file.path(outdir, "supp_assay_class_pair_violins.png"), p_violin, width = 7.4, height = 7.8, dpi = 400)

# =========================
# Supplemental: specific assay heatmap
# Excludes "Other" from the displayed heatmap but keeps it in output tables.
# =========================

specific_heat_df <- assay_summary %>%
  filter(n >= 5) %>%
  filter(human_assay != "Other", plant_assay != "Other") %>%
  mutate(
    label = paste0(sprintf("%.2f", mean_pearson), "\nn=", n)
  )

top_human <- specific_heat_df %>%
  group_by(human_assay) %>%
  summarize(best = max(mean_pearson), total_n = sum(n), .groups = "drop") %>%
  arrange(desc(best), desc(total_n)) %>%
  slice_head(n = 20) %>%
  pull(human_assay)

top_plant <- specific_heat_df %>%
  group_by(plant_assay) %>%
  summarize(best = max(mean_pearson), total_n = sum(n), .groups = "drop") %>%
  arrange(desc(best), desc(total_n)) %>%
  slice_head(n = 20) %>%
  pull(plant_assay)

specific_heat_plot_df <- specific_heat_df %>%
  filter(human_assay %in% top_human, plant_assay %in% top_plant)

specific_orders <- cluster_order(
  specific_heat_plot_df,
  human_assay,
  plant_assay,
  mean_pearson
)

specific_heat_plot_df <- specific_heat_plot_df %>%
  mutate(
    human_assay = factor(human_assay, levels = specific_orders$rows),
    plant_assay = factor(plant_assay, levels = specific_orders$cols)
  ) %>%
  complete(human_assay, plant_assay) %>%
  mutate(
    label = ifelse(is.na(mean_pearson), "", label)
  )

p_specific_heat <- specific_heat_plot_df %>%
  ggplot(aes(x = plant_assay, y = human_assay, fill = mean_pearson)) +
  geom_tile(color = "white", linewidth = 0.35) +
  geom_text(aes(label = label), size = 2.55, lineheight = 0.85) +
  scale_fill_viridis_c(
    option = "magma",
    na.value = "gray90",
    name = "Mean Pearson\ncorrelation"
  ) +
  labs(
    title = "Cross-kingdom regulatory transfer is assay-specific",
    subtitle = "Rows and columns are hierarchically clustered; cells show mean Pearson correlation and n; groups with n >= 5",
    x = "Arabidopsis assay",
    y = "Human assay"
  ) +
  theme_pub(base_size = 11) +
  theme(
    axis.text.x = element_text(angle = 45, hjust = 1),
    panel.grid = element_blank()
  )
ggsave(file.path(outdir, "supp_specific_assay_transfer_heatmap.pdf"), p_specific_heat, width = 9.5, height = 7.5)
ggsave(file.path(outdir, "supp_specific_assay_transfer_heatmap.png"), p_specific_heat, width = 9.5, height = 7.5, dpi = 400)

# =========================
# Supplemental: specific assay heatmap with Other retained
# Useful for checking whether the removed row/column changes interpretation.
# =========================

specific_heat_with_other_df <- assay_summary %>%
  filter(n >= 5) %>%
  mutate(
    label = paste0(sprintf("%.2f", mean_pearson), "\nn=", n)
  )

top_human_with_other <- specific_heat_with_other_df %>%
  group_by(human_assay) %>%
  summarize(best = max(mean_pearson), total_n = sum(n), .groups = "drop") %>%
  arrange(desc(best), desc(total_n)) %>%
  slice_head(n = 20) %>%
  pull(human_assay)

top_plant_with_other <- specific_heat_with_other_df %>%
  group_by(plant_assay) %>%
  summarize(best = max(mean_pearson), total_n = sum(n), .groups = "drop") %>%
  arrange(desc(best), desc(total_n)) %>%
  slice_head(n = 20) %>%
  pull(plant_assay)

specific_heat_with_other_plot_df <- specific_heat_with_other_df %>%
  filter(human_assay %in% top_human_with_other, plant_assay %in% top_plant_with_other)

specific_with_other_orders <- cluster_order(
  specific_heat_with_other_plot_df,
  human_assay,
  plant_assay,
  mean_pearson
)

specific_heat_with_other_plot_df <- specific_heat_with_other_plot_df %>%
  mutate(
    human_assay = factor(human_assay, levels = specific_with_other_orders$rows),
    plant_assay = factor(plant_assay, levels = specific_with_other_orders$cols)
  )

p_specific_heat_with_other <- specific_heat_with_other_plot_df %>%
  ggplot(aes(x = plant_assay, y = human_assay, fill = mean_pearson)) +
  geom_tile(color = "white", linewidth = 0.35) +
  geom_text(aes(label = label), size = 2.55, lineheight = 0.85) +
  scale_fill_viridis_c(
    option = "magma",
    na.value = "gray90",
    name = "Mean Pearson\ncorrelation"
  ) +
  labs(
    title = "Specific assay-level transfer patterns including Other",
    subtitle = "Rows and columns are hierarchically clustered; cells show mean Pearson correlation and n; groups with n >= 5",
    x = "Arabidopsis assay",
    y = "Human assay"
  ) +
  theme_pub(base_size = 11) +
  theme(
    axis.text.x = element_text(angle = 45, hjust = 1),
    panel.grid = element_blank()
  )

ggsave(file.path(outdir, "supp_specific_assay_transfer_heatmap_with_other.pdf"), p_specific_heat_with_other, width = 9.5, height = 7.5)
ggsave(file.path(outdir, "supp_specific_assay_transfer_heatmap_with_other.png"), p_specific_heat_with_other, width = 9.5, height = 7.5, dpi = 400)

# =========================
# Top matches table
# =========================

top_matches <- plot_df %>%
  arrange(desc(pearson)) %>%
  select(
    pearson,
    human_assay_class,
    plant_assay_class,
    human_assay,
    plant_assay,
    pred_identifier,
    targ_identifier,
    pred_description,
    targ_description
  ) %>%
  slice_head(n = 200)

readr::write_csv(top_matches, file.path(outdir, "top_200_pairwise_correlations.csv"))

message("Done. Outputs written to: ", outdir)

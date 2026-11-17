#!/usr/bin/env Rscript
# Authoritative vector-preserving Figure 2 assembly.

suppressPackageStartupMessages({
  library(ggplot2)
  library(patchwork)
  library(readr)
  library(dplyr)
})

script_arg <- grep("^--file=", commandArgs(FALSE), value = TRUE)
script_dir <- if (length(script_arg)) {
  dirname(normalizePath(sub("^--file=", "", script_arg[1])))
} else getwd()
source(file.path(script_dir, "../../../plots/fig1_theme.R"))

args <- commandArgs(trailingOnly = TRUE)
get_arg <- function(flag, default = NULL) {
  hit <- grep(paste0("^", flag, "="), args, value = TRUE)
  if (!length(hit)) default else sub(paste0("^", flag, "="), "", hit[1])
}
source_dir <- get_arg("--source-dir")
outdir <- get_arg("--outdir")
if (is.null(source_dir) || is.null(outdir)) {
  stop("Required: --source-dir=PATH --outdir=PATH", call. = FALSE)
}
dir.create(outdir, recursive = TRUE, showWarnings = FALSE)
panel_dir <- file.path(outdir, "panels")
dir.create(panel_dir, recursive = TRUE, showWarnings = FALSE)

pink <- "#E18AAA"
probe_green <- "#7A8F3A"
prediction_pink <- "#D989A6"
truth_orange <- "#F28E1C"
zeroshot_blue <- "#3B6C8E"

make_fig2a <- function(path) {
  x <- read_tsv(path, show_col_types = FALSE) %>%
    mutate(pearson_r = as.numeric(pearson_r)) %>%
    filter(is.finite(pearson_r))
  if (nrow(x) != 176) stop("Figure 2a requires 176 finite tracks")
  med <- median(x$pearson_r)
  original <- ggplot(x, aes(pearson_r)) +
    geom_histogram(
      bins = 32, fill = pink, colour = "white",
      linewidth = line_pt(STROKE_HAIRLINE_PT)
    ) +
    geom_vline(
      xintercept = med, linetype = "42",
      linewidth = line_pt(STROKE_STANDARD_PT)
    ) +
    annotate(
      "text", x = med, y = Inf, label = sprintf("median = %.3f", med),
      hjust = -0.08, vjust = 1.35, size = text_pt(ANNOTATION_SIZE),
      family = FONT_FAMILY
    ) +
    scale_x_continuous(breaks = seq(0.4, 0.9, 0.1),
                       expand = expansion(mult = c(0.01, 0.02))) +
    coord_cartesian(xlim = c(0.4, 0.9)) +
    labs(x = expression(Pearson~italic(r)), y = "Tracks") +
    theme_fig1() +
    theme(plot.margin = margin(5, 6, 4, 5, unit = "pt"))
  paired_path <- get_arg("--scratch-paired")
  if (is.null(paired_path)) return(original)
  paired <- read_tsv(paired_path, show_col_types = FALSE)
  stopifnot(nrow(paired) == 176, identical(paired$index, x$index),
            identical(paired$identifier, x$identifier),
            identical(paired$description, x$description),
            identical(paired$finetuned_pearson, x$pearson_r),
            all(is.finite(paired$scratch_pearson)))
  # Recover the frozen histogram's actual edges, then extend its lattice.
  frozen <- ggplot_build(original)$data[[1]]
  width <- frozen$xmax[1] - frozen$xmin[1]
  edges <- c(frozen$xmin[1], frozen$xmax)
  while (min(edges) > min(paired$scratch_pearson)) edges <- c(edges[1]-width, edges)
  fine <- ggplot_build(ggplot(x, aes(pearson_r)) +
    geom_histogram(breaks = edges))$data[[1]]
  scratch <- ggplot_build(ggplot(paired, aes(scratch_pearson)) +
    geom_histogram(breaks = edges))$data[[1]]
  stopifnot(identical(fine$xmin, scratch$xmin), identical(fine$xmax, scratch$xmax),
            sum(fine$count) == 176, sum(scratch$count) == 176,
            identical(tail(fine$count, nrow(frozen)), frozen$count))
  write_tsv(data.frame(xmin=fine$xmin,xmax=fine$xmax,
                      fine_tuning=fine$count,scratch_training=scratch$count),
            file.path(outdir,"histogram_bins.tsv"))
  outline <- data.frame(x=c(scratch$xmin[1],as.vector(rbind(scratch$xmin,scratch$xmax)),tail(scratch$xmax,1)),
                        y=c(0,rep(scratch$count,each=2),0))
  charcoal <- "#4D4D4D"
  top <- max(c(fine$count,scratch$count))*1.27
  smed <- median(paired$scratch_pearson)
  ggplot() +
    geom_rect(data=fine,aes(xmin=xmin,xmax=xmax,ymin=0,ymax=count),
              fill=pink,colour="white",linewidth=line_pt(STROKE_HAIRLINE_PT)) +
    geom_path(data=outline,aes(x,y),colour=charcoal,linewidth=line_pt(STROKE_STANDARD_PT)) +
    geom_vline(xintercept=med,colour=pink,linetype="42",linewidth=line_pt(STROKE_STANDARD_PT)) +
    geom_vline(xintercept=smed,colour=charcoal,linetype="22",linewidth=line_pt(STROKE_STANDARD_PT)) +
    annotate("rect",xmin=.272,xmax=.292,ymin=top*.925,ymax=top*.96,fill=pink,colour=NA) +
    annotate("segment",x=.272,xend=.292,y=top*.875,yend=top*.875,colour=charcoal,linewidth=line_pt(STROKE_STANDARD_PT)) +
    annotate("text",x=.30,y=c(top*.943,top*.875),label=c("Fine-tuning","Scratch training"),hjust=0,family=FONT_FAMILY,size=text_pt(LEGEND_TEXT_SIZE)) +
    annotate("text",x=med+.009,y=top*.99,label=sprintf("median = %.3f",med),hjust=0,vjust=1,colour=pink,family=FONT_FAMILY,size=text_pt(ANNOTATION_SIZE)) +
    annotate("text",x=smed-.009,y=top*.99,label=sprintf("median = %.3f",smed),hjust=1,vjust=1,colour=charcoal,family=FONT_FAMILY,size=text_pt(ANNOTATION_SIZE)) +
    scale_x_continuous(breaks=seq(.3,.9,.1),expand=expansion(mult=c(.01,.02))) +
    coord_cartesian(xlim=c(.25,.9),ylim=c(0,top)) +
    labs(x=expression("Pearson's "*italic(r)),y="Tracks") + theme_fig1() +
    theme(plot.margin=margin(5,6,4,5,unit="pt"))
}

make_fig2b <- function(path) {
  x <- read_tsv(path, show_col_types = FALSE)
  required <- c("model_type", "subset_size", "n_replicate_subsets",
                "mean_of_replicate_median_pearson",
                "se_of_replicate_median_pearson", "plotted_statistic")
  if (!all(required %in% names(x)) || nrow(x) != 14 ||
      any(x$n_replicate_subsets != 3)) stop("Figure 2b contract failed")
  x <- x %>% transmute(
    tracks = as.numeric(subset_size),
    mean_r = as.numeric(mean_of_replicate_median_pearson),
    se = as.numeric(se_of_replicate_median_pearson),
    model = factor(if_else(model_type == "finetuned", "Fine-tuned", "Linear probe"),
                   levels = c("Fine-tuned", "Linear probe"))
  )
  # Fixed in-panel key coordinates intentionally preserve the lower
  # Linear-probe entry while compacting only the upper Fine-tuned entry.
  legend_keys <- tibble(
    model = factor(c("Fine-tuned", "Linear probe"),
                   levels = c("Fine-tuned", "Linear probe")),
    y = c(0.472, 0.440), x_start = 37, x_end = 45,
    x_point = 41, x_text = 49
  )
  ggplot(x, aes(tracks, mean_r, colour = model, group = model)) +
    geom_errorbar(aes(ymin = mean_r - se, ymax = mean_r + se), width = 0,
                  linewidth = line_pt(STROKE_STANDARD_PT)) +
    geom_line(linewidth = line_pt(STROKE_EMPHASIS_PT)) +
    geom_point(size = 1.4, stroke = line_pt(STROKE_HAIRLINE_PT)) +
    geom_segment(
      data = legend_keys,
      aes(x = x_start, xend = x_end, y = y, yend = y, colour = model),
      inherit.aes = FALSE, linewidth = line_pt(STROKE_EMPHASIS_PT)
    ) +
    geom_point(
      data = legend_keys, aes(x = x_point, y = y, colour = model),
      inherit.aes = FALSE, size = 1.4
    ) +
    geom_text(
      data = legend_keys, aes(x = x_text, y = y, label = model),
      inherit.aes = FALSE, hjust = 0, vjust = 0.5, colour = "black",
      size = text_pt(LEGEND_TEXT_SIZE), family = FONT_FAMILY
    ) +
    scale_colour_manual(values = c("Fine-tuned" = pink, "Linear probe" = probe_green),
                        name = NULL) +
    scale_x_continuous(trans = "log2", breaks = sort(unique(x$tracks)),
                       expand = expansion(mult = c(0.03, 0.05))) +
    scale_y_continuous(limits = c(0.4, 0.8), breaks = seq(0.4, 0.8, 0.1),
                       expand = expansion(mult = c(0.02, 0.03))) +
    guides(colour = "none") +
    labs(x = "Number of tracks",
         y = expression("Median Pearson's "*italic(r)*" (mean ± SE)")) +
    theme_fig1() +
    theme(
      plot.margin = margin(5, 5, 4, 6, unit = "pt")
    )
}

make_fig2c <- function(path) {
  x <- read_tsv(path, show_col_types = FALSE) %>%
    mutate(
      assay = factor(assay, levels = c("ATAC", "CAGE", "ChIP")),
      signal_type = factor(signal_type, levels = c("zero_shot", "prediction", "truth")),
      trace = factor(case_when(
        signal_type == "zero_shot" ~ "Zero-shot",
        signal_type == "prediction" ~ "Fine-tuned",
        TRUE ~ "Observed"
      ), levels = c("Zero-shot", "Fine-tuned", "Observed")),
      start = as.numeric(start), end = as.numeric(end), score = as.numeric(score)
    ) %>%
    filter(is.finite(score))
  if (nrow(x) == 0 || n_distinct(x$assay) != 3 || n_distinct(x$trace) != 3) {
    stop("Figure 2c track table is incomplete")
  }
  if (n_distinct(x$chromosome) != 1 || n_distinct(x$region_start) != 1 ||
      n_distinct(x$region_end) != 1) {
    stop("Figure 2c assays do not share one genomic locus")
  }
  display_chrom <- unique(x$chromosome)
  display_start <- unique(x$region_start)
  display_end <- unique(x$region_end)
  display_mid <- (display_start + display_end) / 2
  caps <- x %>% group_by(assay, trace) %>%
    summarise(cap = quantile(score, 0.995, na.rm = TRUE), .groups = "drop")
  x <- left_join(x, caps, by = c("assay", "trace")) %>%
    mutate(
      score_plot = pmin(score, cap) / cap,
      xmin_plot = pmax(start, display_start),
      xmax_plot = pmin(end + 1, display_end)
    )
  # One stepwise polygon per assay/trace preserves the exact constant height
  # of every genomic bin while eliminating SVG anti-aliasing seams between
  # adjacent rectangle elements. No interpolation or signal smoothing occurs.
  step_polygons <- x %>%
    arrange(assay, trace, xmin_plot) %>%
    group_by(assay, trace) %>%
    group_modify(~ {
      tibble(
        x_poly = c(.x$xmin_plot[1],
                   as.vector(rbind(.x$xmin_plot, .x$xmax_plot)),
                   .x$xmax_plot[nrow(.x)]),
        y_poly = c(0, as.vector(rbind(.x$score_plot, .x$score_plot)), 0),
        vertex_order = seq_len(2 * nrow(.x) + 2)
      )
    }) %>%
    ungroup()
  # Filled SVG polygons necessarily close along their left and right edges.
  # Although they have no stroke, some viewers anti-alias those vertical
  # closures as faint colour-matched hairlines. Cover only the two closure
  # edges with background-coloured vector segments; the lower horizontal
  # baseline and every signal value remain unchanged.
  vertical_edge_masks <- tidyr::expand_grid(
    assay = levels(x$assay), trace = levels(x$trace),
    x_mask = c(display_start, display_end)
  ) %>%
    mutate(
      assay = factor(assay, levels = levels(x$assay)),
      trace = factor(trace, levels = levels(x$trace))
    )
  row_labels <- tibble(
    assay = factor("ATAC", levels = levels(x$assay)),
    trace = factor(c("Zero-shot", "Fine-tuned", "Observed"),
                   levels = levels(x$trace)),
    x = display_start, y = 0.5,
    label = c("Zero-shot", "Fine-tuned", "Observed")
  )
  obs <- x %>% filter(trace == "Observed") %>% select(assay, start, obs = score)
  correlations <- x %>% filter(trace != "Observed") %>%
    select(assay, trace, start, pred = score) %>%
    inner_join(obs, by = c("assay", "start")) %>%
    group_by(assay, trace) %>% summarise(pearson_r = cor(pred, obs), .groups = "drop") %>%
    mutate(label = sprintf("italic(r) == %.2f", pearson_r),
           x = display_end - 400, y = Inf)
  write_tsv(correlations %>% select(assay, trace, pearson_r),
            file.path(outdir, "fig2c_displayed_region_correlations.tsv"))
  ggplot() +
    geom_polygon(
      data = step_polygons,
      aes(x = x_poly, y = y_poly, group = interaction(assay, trace),
          fill = trace),
      colour = NA, linewidth = 0
    ) +
    geom_segment(
      data = vertical_edge_masks,
      aes(x = x_mask, xend = x_mask, y = 0, yend = Inf),
      inherit.aes = FALSE, colour = "white",
      linewidth = line_pt(STROKE_AXIS_PT), lineend = "butt"
    ) +
    geom_text(
      data = row_labels, aes(x = x, y = y, label = label),
      inherit.aes = FALSE, angle = 90, hjust = 0.5, vjust = -1.893,
      size = LARGE_TEXT_SIZE / ggplot2::.pt, family = FONT_FAMILY
    ) +
    geom_text(data = correlations, aes(x = x, y = y, label = label),
              inherit.aes = FALSE, hjust = 1, vjust = 1.8,
              size = text_pt(ANNOTATION_SIZE), family = FONT_FAMILY,
              parse = TRUE) +
    facet_grid(trace ~ assay, scales = "free_y", switch = "y") +
    scale_fill_manual(values = c("Zero-shot" = zeroshot_blue,
                                 "Fine-tuned" = prediction_pink,
                                 "Observed" = truth_orange), guide = "none") +
    scale_x_continuous(limits = c(display_start, display_end),
                       breaks = display_mid,
                       labels = sprintf("%.3f", display_mid / 1e6),
                       expand = c(0, 0)) +
    scale_y_continuous(expand = expansion(mult = c(0, 0.15))) +
    labs(x = sprintf("%s:%.3f–%.3f Mb", display_chrom,
                     display_start / 1e6, display_end / 1e6), y = NULL) +
    theme_fig1() +
    theme(
      strip.background = element_blank(),
      strip.text = element_text(family = FONT_FAMILY, size = LARGE_TEXT_SIZE,
                                face = "plain", colour = "black"),
      # Keep the original facet-strip geometry for cross-panel alignment;
      # visible row labels are facet-bound annotations at the shared x zone.
      strip.text.y.left = element_text(colour = NA, size = 1.04),
      axis.title.y = element_blank(), axis.line.y = element_blank(),
      axis.text.y = element_blank(), axis.ticks.y = element_blank(),
      panel.spacing.x = grid::unit(5, "pt"), panel.spacing.y = grid::unit(8, "pt"),
      plot.margin = margin(4, 5, 3, 5, unit = "pt")
    ) +
    coord_cartesian(clip = "off")
}

p_a <- make_fig2a(file.path(source_dir, "fig2a_per_track_metrics.tsv"))
p_b <- make_fig2b(file.path(source_dir, "fig2b_subset_aggregate_metrics.tsv"))
p_c <- make_fig2c(file.path(source_dir, "fig2c_track_values.tsv"))

save_vector_figure(p_a, "Fig2a", panel_dir, 87, 57, preview_png = FALSE)
save_vector_figure(p_b, "Fig2b", panel_dir, 87, 57, preview_png = FALSE)
save_vector_figure(p_c, "Fig2c", panel_dir, 179, 86.233, preview_png = FALSE)

p_a_tagged <- p_a + nature_panel_tag_theme()
p_b_tagged <- p_b + nature_panel_tag_theme()
p_c_tagged <- p_c + nature_panel_tag_theme(full_width_panel = TRUE)

figure <- (p_a_tagged | p_b_tagged) / p_c_tagged +
  plot_layout(widths = c(1, 1), heights = c(0.8, 1.2710)) +
  plot_annotation(tag_levels = "a") &
  theme(plot.margin = margin(7, 5, 4, 7, unit = "pt"))

save_vector_figure(
  figure, "Fig2", outdir, NATURE_DOUBLE_COLUMN_MM, 149.233,
  preview_png = TRUE, main_figure = TRUE
)
message("Wrote vector Figure 2 to ", outdir)

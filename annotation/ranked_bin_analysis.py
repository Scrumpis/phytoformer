#!/usr/bin/env python3

# ranked_bin_analysis.py

import argparse
import gzip
import sys
import numpy as np
import pandas as pd
import pyBigWig
from scipy.stats import spearmanr, pearsonr


def open_text(path):
    return gzip.open(path, "rt") if path.endswith(".gz") else open(path, "r")


def parse_gff3_tss(gff3):
    rows = []
    with open_text(gff3) as f:
        for line in f:
            if line.startswith("#"):
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 9:
                continue

            chrom, source, feature, start, end, score, strand, phase, attrs = parts

            if feature.lower() != "gene":
                continue

            start = int(start)
            end = int(end)

            # GFF3: 1-based inclusive
            # BED/bigWig: 0-based half-open
            if strand == "-":
                tss = end - 1
            else:
                tss = start - 1

            gene_id = "unknown"
            for field in attrs.split(";"):
                if field.startswith("ID="):
                    gene_id = field.replace("ID=", "")
                    break
                if field.startswith("Name="):
                    gene_id = field.replace("Name=", "")
                    break

            rows.append((chrom, tss, strand, gene_id))

    return pd.DataFrame(rows, columns=["chrom", "tss", "strand", "gene_id"])


def merge_intervals(intervals):
    if not intervals:
        return []

    intervals = sorted(intervals)
    merged = [list(intervals[0])]

    for chrom, start, end in intervals[1:]:
        last = merged[-1]
        if chrom == last[0] and start <= last[2]:
            last[2] = max(last[2], end)
        else:
            merged.append([chrom, start, end])

    return [tuple(x) for x in merged]


def make_tss_windows(gff3, chrom_sizes, window_bp):
    tss_df = parse_gff3_tss(gff3)
    half = window_bp // 2

    intervals = []
    for _, row in tss_df.iterrows():
        chrom = row["chrom"]
        if chrom not in chrom_sizes:
            continue

        tss = int(row["tss"])
        start = max(0, tss - half)
        end = min(chrom_sizes[chrom], tss + half)

        if end > start:
            intervals.append((chrom, start, end))

    return merge_intervals(intervals)


def make_genome_intervals(chrom_sizes):
    return [(chrom, 0, size) for chrom, size in chrom_sizes.items()]


def iter_bins(intervals, bin_size):
    for chrom, start, end in intervals:
        pos = start
        while pos + bin_size <= end:
            yield chrom, pos, pos + bin_size
            pos += bin_size


def bw_bin_mean(bw, chrom, start, end):
    try:
        vals = bw.values(chrom, start, end, numpy=True)
    except RuntimeError:
        return np.nan

    if vals is None or len(vals) == 0:
        return np.nan

    vals = np.asarray(vals, dtype=float)

    if np.all(np.isnan(vals)):
        return 0.0

    return float(np.nanmean(vals))


def load_bins(pred_bw, true_bw, intervals, bin_size):
    pred = pyBigWig.open(pred_bw)
    true = pyBigWig.open(true_bw)

    rows = []
    for chrom, start, end in iter_bins(intervals, bin_size):
        p = bw_bin_mean(pred, chrom, start, end)
        t = bw_bin_mean(true, chrom, start, end)

        if np.isfinite(p) and np.isfinite(t):
            rows.append((chrom, start, end, p, t))

    pred.close()
    true.close()

    return pd.DataFrame(rows, columns=["chrom", "start", "end", "pred", "true"])


def add_scaled_columns(df, method):
    df = df.copy()

    if method == "none":
        df["pred_scaled"] = df["pred"]
        df["true_scaled"] = df["true"]

    elif method == "minmax":
        for col in ["pred", "true"]:
            mn = df[col].min()
            mx = df[col].max()
            if mx > mn:
                df[col + "_scaled"] = (df[col] - mn) / (mx - mn)
            else:
                df[col + "_scaled"] = 0.0

    elif method == "zscore":
        for col in ["pred", "true"]:
            sd = df[col].std()
            if sd > 0:
                df[col + "_scaled"] = (df[col] - df[col].mean()) / sd
            else:
                df[col + "_scaled"] = 0.0

    elif method == "rank":
        df["pred_scaled"] = df["pred"].rank(pct=True)
        df["true_scaled"] = df["true"].rank(pct=True)

    else:
        raise ValueError(f"Unknown scaling method: {method}")

    return df


def safe_corr(x, y, method):
    if len(x) < 3:
        return np.nan

    if np.nanstd(x) == 0 or np.nanstd(y) == 0:
        return np.nan

    if method == "spearman":
        return spearmanr(x, y).statistic

    if method == "pearson":
        return pearsonr(x, y).statistic

    raise ValueError(method)


def compute_metrics(df, quantile, keep_mode):
    df = df.copy()

    if quantile == 1:
        pred_cut = df["pred_scaled"].min()
        true_cut = df["true_scaled"].min()
    else:
        pred_cut = df["pred_scaled"].quantile(1 - quantile)
        true_cut = df["true_scaled"].quantile(1 - quantile)

    df["top_pred"] = df["pred_scaled"] >= pred_cut
    df["top_true"] = df["true_scaled"] >= true_cut

    if keep_mode == "either":
        df["keep"] = df["top_pred"] | df["top_true"]
    elif keep_mode == "both":
        df["keep"] = df["top_pred"] & df["top_true"]
    elif keep_mode == "pred":
        df["keep"] = df["top_pred"]
    elif keep_mode == "true":
        df["keep"] = df["top_true"]
    else:
        raise ValueError(f"Unknown keep mode: {keep_mode}")

    kept = df[df["keep"]].copy()

    n = len(df)
    n_kept = len(kept)

    n_top_pred = int(df["top_pred"].sum())
    n_top_true = int(df["top_true"].sum())
    n_overlap = int((df["top_pred"] & df["top_true"]).sum())

    precision = n_overlap / n_top_pred if n_top_pred else np.nan
    recall = n_overlap / n_top_true if n_top_true else np.nan
    expected_overlap = (n_top_pred * n_top_true) / n if n else np.nan
    fold_enrichment = n_overlap / expected_overlap if expected_overlap else np.nan

    metrics = {
        "n_bins_total": n,
        "n_bins_kept_for_correlation": n_kept,
        "fraction_bins_kept": n_kept / n if n else np.nan,

        "spearman_kept": safe_corr(
            kept["pred_scaled"].values,
            kept["true_scaled"].values,
            "spearman"
        ),
        "pearson_kept": safe_corr(
            kept["pred_scaled"].values,
            kept["true_scaled"].values,
            "pearson"
        ),

        "spearman_all_bins": safe_corr(
            df["pred_scaled"].values,
            df["true_scaled"].values,
            "spearman"
        ),
        "pearson_all_bins": safe_corr(
            df["pred_scaled"].values,
            df["true_scaled"].values,
            "pearson"
        ),

        "quantile": quantile,
        "top_percent": quantile * 100,
        "keep_mode": keep_mode,

        "pred_cutoff_scaled": pred_cut,
        "true_cutoff_scaled": true_cut,

        "n_top_pred": n_top_pred,
        "n_top_true": n_top_true,
        "n_overlap": n_overlap,

        "precision_top_pred_vs_top_true": precision,
        "recall_top_true_recovered": recall,
        "fold_enrichment_over_random": fold_enrichment,

        "mean_true_signal_in_top_pred_bins": df.loc[df["top_pred"], "true_scaled"].mean(),
        "mean_true_signal_in_non_top_pred_bins": df.loc[~df["top_pred"], "true_scaled"].mean(),

        "mean_pred_signal_in_top_true_bins": df.loc[df["top_true"], "pred_scaled"].mean(),
        "mean_pred_signal_in_non_top_true_bins": df.loc[~df["top_true"], "pred_scaled"].mean(),
    }

    return df, metrics


def main():
    parser = argparse.ArgumentParser(
        description="Ranked-bin analysis comparing predicted and true bigWig signal."
    )

    parser.add_argument("--pred-bw", required=True)
    parser.add_argument("--true-bw", required=True)
    parser.add_argument("--out-prefix", required=True)

    parser.add_argument("--bin-size", type=int, default=128)

    parser.add_argument(
        "--quantile",
        type=float,
        default=0.01,
        help="Top fraction of bins to retain/compare. Example: 0.01 = top 1%%. Use 1 for all bins."
    )

    parser.add_argument(
        "--keep-mode",
        choices=["either", "both", "pred", "true"],
        default="either",
        help=(
            "How to retain bins for correlation after thresholding. "
            "'either' keeps bins high in prediction OR true data; "
            "'both' keeps only bins high in both; "
            "'pred' keeps top predicted bins only; "
            "'true' keeps top true bins only. "
            "Default: either."
        )
    )

    parser.add_argument("--gff3", default=None)

    parser.add_argument(
        "--tss-window-bp",
        type=int,
        default=None,
        help="If set with --gff3, restrict analysis to merged windows centered on gene TSSs."
    )

    parser.add_argument(
        "--scale",
        choices=["none", "minmax", "zscore", "rank"],
        default="rank",
        help="Scaling before thresholding/correlation. rank is usually safest."
    )

    parser.add_argument(
        "--write-bed",
        action="store_true",
        help="Write top predicted, top true, kept, and overlapping bins as BED files."
    )

    args = parser.parse_args()

    if args.quantile <= 0 or args.quantile > 1:
        sys.exit("ERROR: --quantile must be > 0 and <= 1. Example: 0.01, 0.05, 0.10, or 1.")

    pred = pyBigWig.open(args.pred_bw)
    true = pyBigWig.open(args.true_bw)

    pred_chroms = pred.chroms()
    true_chroms = true.chroms()

    pred.close()
    true.close()

    chrom_sizes = {
        chrom: min(pred_chroms[chrom], true_chroms[chrom])
        for chrom in pred_chroms
        if chrom in true_chroms
    }

    if not chrom_sizes:
        sys.exit("ERROR: No shared chromosome names between predicted and true bigWigs.")

    if args.gff3 and args.tss_window_bp:
        intervals = make_tss_windows(args.gff3, chrom_sizes, args.tss_window_bp)
        region_mode = f"TSS_{args.tss_window_bp}bp"
    else:
        intervals = make_genome_intervals(chrom_sizes)
        region_mode = "genome_wide"

    if not intervals:
        sys.exit("ERROR: No valid intervals found.")

    df = load_bins(args.pred_bw, args.true_bw, intervals, args.bin_size)

    if df.empty:
        sys.exit("ERROR: No valid bins extracted.")

    df = add_scaled_columns(df, args.scale)
    df, metrics = compute_metrics(df, args.quantile, args.keep_mode)

    metrics["region_mode"] = region_mode
    metrics["bin_size"] = args.bin_size
    metrics["scale"] = args.scale
    metrics["pred_bw"] = args.pred_bw
    metrics["true_bw"] = args.true_bw

    df.to_csv(f"{args.out_prefix}.ranked_bins.tsv", sep="\t", index=False)
    pd.DataFrame([metrics]).to_csv(f"{args.out_prefix}.summary.tsv", sep="\t", index=False)

    if args.write_bed:
        df.loc[df["top_pred"], ["chrom", "start", "end"]].to_csv(
            f"{args.out_prefix}.top_predicted_bins.bed",
            sep="\t",
            header=False,
            index=False
        )

        df.loc[df["top_true"], ["chrom", "start", "end"]].to_csv(
            f"{args.out_prefix}.top_true_bins.bed",
            sep="\t",
            header=False,
            index=False
        )

        df.loc[df["top_pred"] & df["top_true"], ["chrom", "start", "end"]].to_csv(
            f"{args.out_prefix}.overlapping_top_bins.bed",
            sep="\t",
            header=False,
            index=False
        )

        df.loc[df["keep"], ["chrom", "start", "end"]].to_csv(
            f"{args.out_prefix}.kept_for_correlation_bins.bed",
            sep="\t",
            header=False,
            index=False
        )

    print(pd.DataFrame([metrics]).T)


if __name__ == "__main__":
    main()

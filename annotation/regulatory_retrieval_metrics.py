#!/usr/bin/env python3

import argparse
import gzip
import sys
import numpy as np
import pandas as pd
import pyBigWig

from sklearn.metrics import (
    precision_recall_curve,
    roc_curve,
    auc,
    average_precision_score,
    roc_auc_score,
)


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


def read_bed_intervals(path, chrom_sizes):
    """Read, clip, and merge 0-based half-open BED intervals."""
    intervals = []
    with open_text(str(path)) as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip() or line.startswith("#"):
                continue
            fields = line.rstrip("\n").split("\t")
            if len(fields) < 3:
                raise ValueError(f"BED line {line_number} has fewer than 3 columns")
            chrom = fields[0]
            if chrom not in chrom_sizes:
                continue
            start, end = int(fields[1]), int(fields[2])
            start = max(0, start)
            end = min(chrom_sizes[chrom], end)
            if end > start:
                intervals.append((chrom, start, end))
    return merge_intervals(intervals)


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


def quantile_cutoff(values, q):
    if q == 1:
        return values.min()
    return values.quantile(1 - q)


def safe_metric(y_true, y_score, metric):
    if len(np.unique(y_true)) < 2:
        return np.nan

    if metric == "auroc":
        return roc_auc_score(y_true, y_score)

    if metric == "auprc":
        return average_precision_score(y_true, y_score)

    raise ValueError(metric)


def compute_peak_metrics(df, peak_quantile):
    df = df.copy()

    true_cut = quantile_cutoff(df["true_scaled"], peak_quantile)
    pred_cut = quantile_cutoff(df["pred_scaled"], peak_quantile)

    df["true_peak"] = df["true_scaled"] >= true_cut
    df["pred_peak"] = df["pred_scaled"] >= pred_cut

    n = len(df)
    n_true = int(df["true_peak"].sum())
    n_pred = int(df["pred_peak"].sum())
    n_overlap = int((df["true_peak"] & df["pred_peak"]).sum())

    precision = n_overlap / n_pred if n_pred else np.nan
    recall = n_overlap / n_true if n_true else np.nan
    expected_overlap = (n_true * n_pred) / n if n else np.nan
    fold_enrichment = n_overlap / expected_overlap if expected_overlap else np.nan

    y_true = df["true_peak"].astype(int).values
    y_score = df["pred_scaled"].values

    auprc = safe_metric(y_true, y_score, "auprc")
    auroc = safe_metric(y_true, y_score, "auroc")

    precision_curve, recall_curve, pr_thresholds = precision_recall_curve(y_true, y_score)
    fpr, tpr, roc_thresholds = roc_curve(y_true, y_score)

    pr_df = pd.DataFrame({
        "recall": recall_curve,
        "precision": precision_curve,
        "threshold": np.append(pr_thresholds, np.nan),
    })

    roc_df = pd.DataFrame({
        "false_positive_rate": fpr,
        "true_positive_rate": tpr,
        "threshold": roc_thresholds,
    })

    summary = {
        "n_bins_total": n,
        "peak_quantile": peak_quantile,
        "peak_top_percent": peak_quantile * 100,

        "true_cutoff_scaled": true_cut,
        "pred_cutoff_scaled": pred_cut,

        "n_true_peak_bins": n_true,
        "n_predicted_peak_bins": n_pred,
        "n_overlap_bins": n_overlap,

        "precision": precision,
        "recall": recall,
        "fraction_peaks_recovered": recall,
        "fold_enrichment_over_random": fold_enrichment,
        "expected_overlap_random": expected_overlap,

        "baseline_random_precision": n_true / n if n else np.nan,
        "auprc_average_precision": auprc,
        "auroc": auroc,
        "auprc_trapezoid": auc(recall_curve, precision_curve),

        "false_positive_bins": n_pred - n_overlap,
        "false_negative_bins": n_true - n_overlap,

        "mean_true_signal_in_predicted_peak_bins": df.loc[df["pred_peak"], "true_scaled"].mean(),
        "mean_true_signal_in_non_predicted_peak_bins": df.loc[~df["pred_peak"], "true_scaled"].mean(),

        "median_true_signal_in_predicted_peak_bins": df.loc[df["pred_peak"], "true_scaled"].median(),
        "median_true_signal_in_non_predicted_peak_bins": df.loc[~df["pred_peak"], "true_scaled"].median(),

        "mean_pred_signal_in_true_peak_bins": df.loc[df["true_peak"], "pred_scaled"].mean(),
        "mean_pred_signal_in_non_true_peak_bins": df.loc[~df["true_peak"], "pred_scaled"].mean(),

        "median_pred_signal_in_true_peak_bins": df.loc[df["true_peak"], "pred_scaled"].median(),
        "median_pred_signal_in_non_true_peak_bins": df.loc[~df["true_peak"], "pred_scaled"].median(),
    }

    return df, summary, pr_df, roc_df


def write_beds(df, out_prefix):
    df.loc[df["pred_peak"], ["chrom", "start", "end"]].to_csv(
        f"{out_prefix}.predicted_peak_bins.bed",
        sep="\t",
        header=False,
        index=False,
    )

    df.loc[df["true_peak"], ["chrom", "start", "end"]].to_csv(
        f"{out_prefix}.true_peak_bins.bed",
        sep="\t",
        header=False,
        index=False,
    )

    df.loc[df["pred_peak"] & df["true_peak"], ["chrom", "start", "end"]].to_csv(
        f"{out_prefix}.overlapping_peak_bins.bed",
        sep="\t",
        header=False,
        index=False,
    )

    df.loc[df["pred_peak"] & ~df["true_peak"], ["chrom", "start", "end"]].to_csv(
        f"{out_prefix}.predicted_only_peak_bins.bed",
        sep="\t",
        header=False,
        index=False,
    )

    df.loc[~df["pred_peak"] & df["true_peak"], ["chrom", "start", "end"]].to_csv(
        f"{out_prefix}.true_only_peak_bins.bed",
        sep="\t",
        header=False,
        index=False,
    )


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Evaluate predicted regulatory signal as an annotation/retrieval problem. "
            "True peaks are top observed-signal bins, predicted peaks are top predicted-signal bins, "
            "using the same --peak-quantile."
        )
    )

    parser.add_argument("--pred-bw", required=True)
    parser.add_argument("--true-bw", required=True)
    parser.add_argument("--out-prefix", required=True)

    parser.add_argument("--bin-size", type=int, default=128)

    parser.add_argument(
        "--peak-quantile",
        type=float,
        default=0.001,
        help="Top fraction of bins called as peaks in both true and predicted tracks. Example: 0.001 = top 0.1%%.",
    )

    parser.add_argument("--gff3", default=None)

    parser.add_argument(
        "--tss-window-bp",
        type=int,
        default=None,
        help="If set with --gff3, restrict analysis to merged windows centered on gene TSSs.",
    )

    parser.add_argument(
        "--scale",
        choices=["none", "minmax", "zscore", "rank"],
        default="rank",
        help="Scaling before peak calling/ranking. For cross-track annotation evaluation, rank is usually safest.",
    )

    parser.add_argument(
        "--write-ranked-bins",
        action="store_true",
        help="Write the full per-bin table with pred/true values and peak labels.",
    )

    parser.add_argument(
        "--write-bed",
        action="store_true",
        help="Write BED files for predicted peaks, true peaks, overlap, predicted-only, and true-only bins.",
    )

    args = parser.parse_args()

    if args.peak_quantile <= 0 or args.peak_quantile > 1:
        sys.exit("ERROR: --peak-quantile must be > 0 and <= 1.")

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

    df, summary, pr_df, roc_df = compute_peak_metrics(df, args.peak_quantile)

    summary["region_mode"] = region_mode
    summary["bin_size"] = args.bin_size
    summary["scale"] = args.scale
    summary["pred_bw"] = args.pred_bw
    summary["true_bw"] = args.true_bw

    pd.DataFrame([summary]).to_csv(
        f"{args.out_prefix}.summary.tsv",
        sep="\t",
        index=False,
    )

    pr_df.to_csv(
        f"{args.out_prefix}.precision_recall_curve.tsv",
        sep="\t",
        index=False,
    )

    roc_df.to_csv(
        f"{args.out_prefix}.roc_curve.tsv",
        sep="\t",
        index=False,
    )

    if args.write_ranked_bins:
        df.to_csv(
            f"{args.out_prefix}.ranked_bins.tsv",
            sep="\t",
            index=False,
        )

    if args.write_bed:
        write_beds(df, args.out_prefix)

    print("\nSummary:")
    print(pd.DataFrame([summary]).T)


if __name__ == "__main__":
    main()

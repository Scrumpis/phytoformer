#!/usr/bin/env python3
"""Compute a retrieval threshold grid after loading and rank-scaling tracks once."""

import argparse
from pathlib import Path
import sys

import pandas as pd
import pyBigWig

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from annotation import regulatory_retrieval_metrics as retrieval


SUFFIXES = (
    "summary.tsv",
    "precision_recall_curve.tsv",
    "roc_curve.tsv",
    "predicted_peak_bins.bed",
    "true_peak_bins.bed",
    "overlapping_peak_bins.bed",
    "predicted_only_peak_bins.bed",
    "true_only_peak_bins.bed",
)


def output_prefix(outdir, mark, percent, region="genome"):
    return Path(outdir) / f"{mark}_{region}_top{percent}_retrieval"


def complete_threshold(prefix, quantile, write_bed):
    required = SUFFIXES if write_bed else SUFFIXES[:3]
    paths = [Path(f"{prefix}.{suffix}") for suffix in required]
    present = [path.is_file() for path in paths]
    if any(present) and not all(present):
        raise RuntimeError(f"partial retrieval threshold output: {prefix}")
    if not all(present):
        return False
    summary = pd.read_csv(paths[0], sep="\t")
    if len(summary) != 1 or abs(float(summary.iloc[0]["peak_quantile"]) - quantile) > 1e-12:
        raise RuntimeError(f"existing retrieval threshold has wrong quantile: {prefix}")
    return True


def write_threshold(df_scaled, prefix, quantile, metadata, write_bed):
    df, summary, pr_df, roc_df = retrieval.compute_peak_metrics(df_scaled, quantile)
    summary.update(metadata)
    pd.DataFrame([summary]).to_csv(f"{prefix}.summary.tsv", sep="\t", index=False)
    pr_df.to_csv(f"{prefix}.precision_recall_curve.tsv", sep="\t", index=False)
    roc_df.to_csv(f"{prefix}.roc_curve.tsv", sep="\t", index=False)
    if write_bed:
        retrieval.write_beds(df, str(prefix))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pred-bw", required=True)
    parser.add_argument("--true-bw", required=True)
    parser.add_argument("--outdir", required=True)
    parser.add_argument("--mark", required=True)
    parser.add_argument("--percents", nargs="+", required=True)
    parser.add_argument("--bin-size", type=int, default=128)
    parser.add_argument("--scale", choices=["none", "minmax", "zscore", "rank"], default="rank")
    parser.add_argument("--write-bed", action="store_true")
    parser.add_argument("--bed", help="Restrict calculation to BED intervals")
    parser.add_argument("--region-label", default="genome")
    args = parser.parse_args()

    percents = args.percents
    quantiles = [float(percent) / 100 for percent in percents]
    if len(set(percents)) != len(percents) or any(q <= 0 or q > 1 for q in quantiles):
        raise SystemExit("retrieval percentages must be unique and in (0, 100]")
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    missing = []
    for percent, quantile in zip(percents, quantiles):
        prefix = output_prefix(outdir, args.mark, percent, args.region_label)
        if not complete_threshold(prefix, quantile, args.write_bed):
            missing.append((prefix, quantile))
    if not missing:
        print(f"{args.mark}: all {len(percents)} thresholds already complete")
        return

    pred = pyBigWig.open(args.pred_bw)
    true = pyBigWig.open(args.true_bw)
    pred_chroms, true_chroms = pred.chroms(), true.chroms()
    pred.close()
    true.close()
    chrom_sizes = {
        chrom: min(pred_chroms[chrom], true_chroms[chrom])
        for chrom in pred_chroms if chrom in true_chroms
    }
    if not chrom_sizes:
        raise SystemExit("no shared chromosomes between prediction and target")
    intervals = (retrieval.read_bed_intervals(args.bed, chrom_sizes)
                 if args.bed else retrieval.make_genome_intervals(chrom_sizes))
    if not intervals:
        raise SystemExit("no usable intervals")
    df = retrieval.load_bins(args.pred_bw, args.true_bw, intervals, args.bin_size)
    if df.empty:
        raise SystemExit("no valid bins extracted")
    df = retrieval.add_scaled_columns(df, args.scale)
    metadata = {
        "region_mode": "bed" if args.bed else "genome_wide",
        "region_bed": args.bed or "", "region_label": args.region_label,
        "bin_size": args.bin_size, "scale": args.scale,
        "pred_bw": args.pred_bw, "true_bw": args.true_bw,
    }
    for prefix, quantile in missing:
        write_threshold(df, prefix, quantile, metadata, args.write_bed)
        print(f"wrote {prefix} (peak_quantile={quantile})", flush=True)


if __name__ == "__main__":
    main()

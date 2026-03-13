#!/usr/bin/env python3

import re
import argparse
import pandas as pd
import matplotlib.pyplot as plt


def extract_chip_mark(description: str) -> str:
    """
    Extract a useful CHIP subtype from the metadata description.
    Returns values like:
      CHIP:H3K4me3
      CHIP:H3K27me3
      CHIP:H3K36me3
      CHIP:H3K27ac
      CHIP:H3K9ac
      CHIP:H2AZ
      CHIP:other
    """
    if pd.isna(description):
        return "CHIP:other"

    desc = str(description).upper()

    # Normalize some common variants
    desc = desc.replace("H2A.Z", "H2AZ")
    desc = desc.replace("ATH2AZ", "H2AZ")

    patterns = [
        r"H3K27AC",
        r"H3K4ME3",
        r"H3K36ME3",
        r"H3K27ME3",
        r"H3K4ME1",
        r"H3K79ME2",
        r"H3K9AC",
        r"H2AZ",
        r"CTCF",
        r"MYC2",
    ]

    for pat in patterns:
        if re.search(pat, desc):
            return f"CHIP:{pat}"

    return "CHIP:other"


def assign_datatype(row) -> str:
    """
    Assign plotting class based on joined metadata.
    Prefer metadata description because it is more informative than pred_dtype alone.
    """
    pred_dtype = str(row.get("pred_dtype", "")).upper()
    desc = row.get("meta_description", None)

    if pd.notna(desc):
        desc_upper = str(desc).upper()

        if desc_upper.startswith("CHIP:") or pred_dtype == "CHIP":
            return extract_chip_mark(desc)

        if desc_upper.startswith("ATAC:") or pred_dtype == "ATAC":
            return "ATAC"

        if desc_upper.startswith("CAGE:") or pred_dtype == "CAGE":
            return "CAGE"

        if desc_upper.startswith("DNASE:") or pred_dtype == "DNASE":
            return "DNASE"

    # fallback to pred_dtype if metadata is missing or unclear
    if pred_dtype == "CHIP":
        return "CHIP:other"
    if pred_dtype:
        return pred_dtype

    return "OTHER"


def main():
    parser = argparse.ArgumentParser(
        description="Plot Pearson histogram colored by prediction data type/subtype."
    )
    parser.add_argument(
        "--rankings",
        default="rankings.tsv",
        help="Path to rankings.tsv"
    )
    parser.add_argument(
        "--metadata",
        required=True,
        help="Path to track metadata TSV with columns including: index, description"
    )
    parser.add_argument(
        "--out",
        default="pearson_histogram_by_datatype.png",
        help="Output figure filename"
    )
    parser.add_argument(
        "--bins",
        type=int,
        default=30,
        help="Number of histogram bins"
    )
    args = parser.parse_args()

    # Read files
    df = pd.read_csv(args.rankings, sep="\t")
    meta = pd.read_csv(args.metadata, sep="\t")

    # Sanity checks
    required_rank_cols = {"pred_idx", "pearson_raw"}
    missing_rank = required_rank_cols - set(df.columns)
    if missing_rank:
        raise ValueError(f"rankings file missing required columns: {missing_rank}")

    required_meta_cols = {"index", "description"}
    missing_meta = required_meta_cols - set(meta.columns)
    if missing_meta:
        raise ValueError(f"metadata file missing required columns: {missing_meta}")

    # Keep only the metadata columns we need and rename to avoid collisions
    meta = meta.rename(columns={
        "index": "meta_index",
        "description": "meta_description"
    })

    # Join rankings.tsv pred_idx -> metadata index
    df = df.merge(
        meta[["meta_index", "meta_description"]],
        left_on="pred_idx",
        right_on="meta_index",
        how="left"
    )

    # Assign subtype/datatype
    df["plot_group"] = df.apply(assign_datatype, axis=1)

    # Keep valid pearson values
    df = df[pd.notna(df["pearson_raw"])].copy()

    # Order groups in a sensible way
    preferred_order = [
        "ATAC",
        "CAGE",
        "DNASE",
        "CHIP:H3K4ME3",
        "CHIP:H3K27ME3",
        "CHIP:H3K36ME3",
        "CHIP:H3K27AC",
        "CHIP:H3K9AC",
        "CHIP:H2AZ",
        "CHIP:other",
        "OTHER",
    ]

    groups_present = [g for g in preferred_order if g in df["plot_group"].unique()]
    remaining = sorted(set(df["plot_group"].unique()) - set(groups_present))
    group_order = groups_present + remaining

    # Okabe-Ito style colorblind-friendly palette
    color_map = {
        "ATAC": "#009E73",           # bluish green
        "CAGE": "#E69F00",           # orange
        "DNASE": "#56B4E9",          # sky blue
        "CHIP:H3K4ME3": "#0072B2",   # blue
        "CHIP:H3K27ME3": "#CC79A7",  # reddish purple
        "CHIP:H3K36ME3": "#D55E00",  # vermillion
        "CHIP:H3K27AC": "#F0E442",   # yellow
        "CHIP:H3K9AC": "#000000",    # black
        "CHIP:H2AZ": "#999999",      # grey
        "CHIP:other": "#7F7F7F",     # dark grey
        "OTHER": "#BBBBBB",
    }

    data_list = []
    colors = []
    labels = []

    for group in group_order:
        vals = df.loc[df["plot_group"] == group, "pearson_raw"].dropna().values
        if len(vals) > 0:
            data_list.append(vals)
            colors.append(color_map.get(group, "#BBBBBB"))
            labels.append(f"{group} (n={len(vals)})")

    # Plot stacked histogram
    plt.figure(figsize=(8, 5.5))
    plt.hist(
        data_list,
        bins=args.bins,
        stacked=True,
        color=colors,
        edgecolor="black",
        linewidth=0.4,
        label=labels
    )

    plt.xlabel("Pearson's R")
    plt.ylabel("Count")
    plt.title("Prediction accuracy by source track datatype")
    plt.legend(frameon=False, fontsize=9)
    plt.tight_layout()
    plt.savefig(args.out, dpi=300)
    plt.show()

    # Print a quick summary table to stdout
    summary = (
        df.groupby("plot_group")["pearson_raw"]
        .agg(["count", "mean", "median"])
        .sort_values("count", ascending=False)
    )
    print(summary.to_string())


if __name__ == "__main__":
    main()

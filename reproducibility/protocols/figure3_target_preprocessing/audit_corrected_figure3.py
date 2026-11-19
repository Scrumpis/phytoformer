#!/usr/bin/env python3
"""Write manuscript-facing numerical tables for the corrected Figure 3."""
import argparse
import json
import re
from pathlib import Path

import pandas as pd


DISPLAYED = (
    ("H3K36me3", "SRR17488650_avg2", 1),
    ("H3K9ac", "SRR15853578_avg2", 1),
    ("H3K27ac", "SRR15853579_avg2", 1),
    ("H3K4me3", "SRR27927418_avg2", 1),
    ("H2A.Z -> H3K4me3", "SRR11680167_avg2", 1),
    ("H2A.Z -> H3K27me3", "SRR11680167_avg2", 0),
    ("H3K27me3", "SRR25249657_avg2", 0),
)
MARKS = ("H3K27AC", "H3K4ME3", "H3K36ME3", "H3K27ME3", "H3K4ME1",
         "H3K79ME2", "H3K9AC", "H2AZ", "CTCF", "MYC2", "H3")
LABEL = {
    "H3K27AC": "ChIP:H3K27ac", "H3K4ME3": "ChIP:H3K4me3",
    "H3K36ME3": "ChIP:H3K36me3", "H3K27ME3": "ChIP:H3K27me3",
    "H3K4ME1": "ChIP:H3K4me1", "H3K79ME2": "ChIP:H3K79me2",
    "H3K9AC": "ChIP:H3K9ac", "H2AZ": "ChIP:H2A.Z",
    "CTCF": "ChIP:CTCF", "MYC2": "ChIP:MYC2", "H3": "ChIP:H3",
}


def group(description, pred_dtype):
    desc = str(description).upper().replace("H2A.Z", "H2AZ").replace("ATH2AZ", "H2AZ")
    dtype = str(pred_dtype).upper()
    if desc.startswith("CHIP:") or dtype == "CHIP":
        return next((LABEL[m] for m in MARKS if m in desc), "ChIP:other")
    for assay in ("ATAC", "CAGE", "DNASE"):
        if desc.startswith(assay + ":") or dtype == assay:
            return assay
    return dtype if dtype and dtype != "NAN" else "OTHER"


def one_value(df, identifier, target):
    hit = df[(df.pred_identifier == identifier) & (df.targ_idx == target)]
    if len(hit) != 1:
        raise ValueError(f"non-unique pair: {identifier}, target {target}")
    return float(hit.iloc[0].pearson_raw)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--old-evaluation", required=True, type=Path)
    p.add_argument("--new-evaluation", required=True, type=Path)
    p.add_argument("--metadata", required=True, type=Path)
    p.add_argument("--old-retrieval", required=True, type=Path)
    p.add_argument("--retrieval", required=True, type=Path)
    p.add_argument("--outdir", required=True, type=Path)
    args = p.parse_args()
    args.outdir.mkdir(parents=True, exist_ok=False)
    old = pd.read_csv(args.old_evaluation / "pairwise_metrics.csv")
    new = pd.read_csv(args.new_evaluation / "pairwise_metrics.csv")

    displayed = []
    for assay, identifier, target in DISPLAYED:
        old_r, new_r = one_value(old, identifier, target), one_value(new, identifier, target)
        displayed.append({"assay": assay, "prediction_identifier": identifier,
                          "target_index": target, "previous_r": old_r,
                          "new_r": new_r, "delta": new_r - old_r})
    pd.DataFrame(displayed).to_csv(args.outdir / "fig3b_previous_vs_new.tsv", sep="\t", index=False)
    all_pairs = old[["targ_idx", "pred_identifier", "pearson_raw"]].merge(
        new[["targ_idx", "pred_identifier", "pearson_raw"]],
        on=["targ_idx", "pred_identifier"], suffixes=("_previous", "_new"), validate="one_to_one")
    all_pairs["delta"] = all_pairs.pearson_raw_new - all_pairs.pearson_raw_previous
    all_pairs.to_csv(args.outdir / "all_pairwise_previous_vs_new.tsv", sep="\t", index=False)

    meta = pd.read_csv(args.metadata, sep="\t").set_index("index")
    group_rows = []
    for version, frame in (("previous", old), ("new", new)):
        for target, target_name in ((0, "H3K27me3"), (1, "H3K4me3")):
            subset = frame[frame.targ_idx == target].copy()
            subset["plot_group"] = [group(meta.loc[i, "description"], d)
                                    for i, d in zip(subset.pred_idx, subset.pred_dtype)]
            counts = subset.groupby("plot_group").size()
            subset = subset[subset.plot_group.isin(counts[counts >= 3].index)]
            for name, values in subset.groupby("plot_group").pearson_raw:
                group_rows.append({"version": version, "target": target_name,
                                   "plot_group": name, "n": len(values),
                                   "mean": values.mean(), "median": values.median(),
                                   "q25": values.quantile(.25), "q75": values.quantile(.75),
                                   "min": values.min(), "max": values.max()})
    pd.DataFrame(group_rows).sort_values(["target", "plot_group"]).to_csv(
        args.outdir / "fig3a_group_summaries.tsv", sep="\t", index=False)

    pattern = re.compile(
        r"^(H3K4me3|H3K27me3)_(genome|test)_top(.+?)_retrieval\.summary\.tsv$"
    )
    retrieval_rows = []
    for version, directory in (("previous", args.old_retrieval), ("new", args.retrieval)):
        for path in sorted(directory.glob("*.summary.tsv")):
            match = pattern.match(path.name)
            if not match:
                continue
            row = pd.read_csv(path, sep="\t").iloc[0].to_dict()
            row.update({"version": version, "mark": match.group(1),
                        "region_label": match.group(2),
                        "peak_percent": float(match.group(3)), "source_file": path.name})
            retrieval_rows.append(row)
    retrieval = pd.DataFrame(retrieval_rows).sort_values(["mark", "peak_percent"])
    if len(retrieval) != 48:
        raise ValueError(f"expected 48 previous/new Figure 3c rows, found {len(retrieval)}")
    retrieval.to_csv(args.outdir / "fig3c_all_values.tsv", sep="\t", index=False)
    comparison = retrieval.pivot(index=["mark", "peak_percent"], columns="version",
                                 values="fold_enrichment_over_random").reset_index()
    comparison["delta"] = comparison["new"] - comparison["previous"]
    comparison.to_csv(args.outdir / "fig3c_previous_vs_new.tsv", sep="\t", index=False)

    old_summary = json.loads((args.old_evaluation / "summary.json").read_text())
    new_summary = json.loads((args.new_evaluation / "summary.json").read_text())
    summary = {"previous_best_per_target": old_summary,
               "new_best_per_target": new_summary,
               "mean_pearson_delta": new_summary["mean_pearson"] - old_summary["mean_pearson"]}
    (args.outdir / "best_per_target_previous_vs_new.json").write_text(
        json.dumps(summary, indent=2) + "\n")
    print(args.outdir)


if __name__ == "__main__":
    main()

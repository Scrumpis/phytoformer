#!/usr/bin/env python3
"""Fail-closed comparison of regenerated and historical Figure 3 results."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--new-root", required=True)
    parser.add_argument("--old-root", required=True)
    parser.add_argument("--outdir", required=True)
    args = parser.parse_args()
    new = Path(args.new_root)
    old = Path(args.old_root)
    out = Path(args.outdir)
    if out.exists():
        raise SystemExit(f"refusing existing comparison directory: {out}")
    out.mkdir(parents=True)

    old_pair = pd.read_csv(old / "eval_zero_shot/pairwise_metrics.tsv", sep="\t")
    new_pair = pd.read_csv(new / "evaluation/pairwise_metrics.csv")
    keys = ["targ_idx", "pred_idx"]
    if old_pair.duplicated(keys).any() or new_pair.duplicated(keys).any():
        raise ValueError("duplicate target/prediction keys")
    if set(map(tuple, old_pair[keys].to_numpy())) != set(map(tuple, new_pair[keys].to_numpy())):
        raise ValueError("old and new pair grids differ")
    merged = old_pair.merge(new_pair, on=keys, suffixes=("_old", "_new"), validate="one_to_one")
    for metric in ["pearson_raw", "pearson", "mse", "mae", "explained_variance", "r2"]:
        merged[f"delta_{metric}"] = merged[f"{metric}_new"] - merged[f"{metric}_old"]
    merged.to_csv(out / "pairwise_metric_differences.tsv", sep="\t", index=False)

    rank_rows = []
    for targ_idx, ident in [(0, "SRR1162931_avg2"), (1, "SRR1162929_avg2")]:
        old_rank = pd.read_csv(old / f"eval_zero_shot/per_target/idx{targ_idx}__{ident}/rankings.tsv", sep="\t")
        new_rank = pd.read_csv(new / f"evaluation/per_target/idx{targ_idx}__{ident}/rankings.tsv", sep="\t")
        om = old_rank.set_index("pred_idx")["rank"]
        nm = new_rank.set_index("pred_idx")["rank"]
        if set(om.index) != set(nm.index):
            raise ValueError(f"ranking membership differs for target {targ_idx}")
        for pred_idx in sorted(om.index):
            rank_rows.append({"targ_idx": targ_idx, "pred_idx": pred_idx,
                              "rank_old": int(om[pred_idx]), "rank_new": int(nm[pred_idx]),
                              "rank_change_new_minus_old": int(nm[pred_idx] - om[pred_idx])})
    pd.DataFrame(rank_rows).to_csv(out / "ranking_differences.tsv", sep="\t", index=False)

    retrieval = []
    for mark in ["H3K4me3", "H3K27me3"]:
        for new_path in sorted((new / "retrieval").glob(f"{mark}_genome_top*_retrieval.summary.tsv")):
            old_path = old / "eval_zero_shot/per_target" / new_path.name
            if not old_path.is_file():
                raise FileNotFoundError(old_path)
            n = pd.read_csv(new_path, sep="\t").iloc[0]
            o = pd.read_csv(old_path, sep="\t").iloc[0]
            row = {"mark": mark, "file": new_path.name}
            for metric in ["fraction_peaks_recovered", "fold_enrichment_over_random",
                           "auprc_average_precision", "auroc"]:
                row[f"{metric}_old"] = float(o[metric])
                row[f"{metric}_new"] = float(n[metric])
                row[f"delta_{metric}"] = float(n[metric] - o[metric])
            retrieval.append(row)
    pd.DataFrame(retrieval).to_csv(out / "retrieval_metric_differences.tsv", sep="\t", index=False)

    summary = {
        "pair_count": int(len(merged)),
        "maximum_absolute_pearson_delta": float(np.nanmax(np.abs(merged["delta_pearson_raw"]))),
        "pearson_delta_median": float(np.nanmedian(merged["delta_pearson_raw"])),
        "pairs_with_absolute_pearson_delta_over_0.01": int((merged["delta_pearson_raw"].abs() > 0.01).sum()),
        "top_rank_changes": int(sum(r["rank_change_new_minus_old"] != 0 for r in rank_rows if r["rank_old"] == 1)),
        "retrieval_rows": len(retrieval),
    }
    (out / "comparison_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

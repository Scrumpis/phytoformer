#!/usr/bin/env python3
"""Select Fig. 3c channels on A. lyrata validation windows only."""

import argparse
from pathlib import Path
import pandas as pd


MARKS = {"H3K4me3": "CHIP:H3K4ME3:", "H3K27me3": "CHIP:H3K27ME3:"}


def select(metrics):
    rows = []
    for mark, prefix in MARKS.items():
        target = metrics[metrics["targ_description"].str.upper().str.contains(mark.upper())]
        candidates = target[target["pred_description"].str.upper().str.startswith(prefix)]
        if candidates.empty:
            raise ValueError(f"no assay-matched {mark} candidates")
        best = candidates.sort_values(
            ["pearson", "pred_index"], ascending=[False, True]
        ).iloc[0]
        rows.append({
            "mark": mark,
            "selection_partition": "valid",
            "selection_rule": "maximum Pearson among same-mark A. thaliana outputs",
            "n_candidates": len(candidates),
            "prediction_index": int(best.pred_index),
            "prediction_identifier": best.pred_identifier,
            "prediction_description": best.pred_description,
            "prediction_path": best.pred_file,
            "validation_pearson": best.pearson,
            "target_identifier": best.targ_identifier,
            "target_path": best.targ_file,
        })
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--metrics", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    result = select(pd.read_csv(args.metrics))
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.out, sep="\t", index=False)
    print(result.to_string(index=False))


if __name__ == "__main__":
    main()

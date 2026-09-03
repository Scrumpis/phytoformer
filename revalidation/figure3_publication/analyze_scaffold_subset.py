#!/usr/bin/env python3
"""Recalculate canonical Figure 3 Pearson values on selected scaffolds.

This reuses the provenance-bound, exact-bin vectors cached by the canonical
whole-genome evaluator; it changes only which complete scaffold vectors are
concatenated before Pearson correlation is calculated.
"""
import argparse
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--repo", required=True, type=Path)
    p.add_argument("--canonical-root", required=True, type=Path)
    p.add_argument("--scaffolds", nargs="+", required=True)
    p.add_argument("--output-prefix", required=True, type=Path)
    args = p.parse_args()

    spec = importlib.util.spec_from_file_location(
        "fig3_evaluator", args.repo / "zero_shot/eval_zero_shot.py"
    )
    evaluator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(evaluator)
    root = args.canonical_root
    new_entries, _ = evaluator.read_list_with_meta(
        str(root / "prediction_stage/preds_list.tsv"), True, "mean"
    )
    old_entries, _ = evaluator.read_list_with_meta(
        str(root / "provenance/historical_preds_list_absolute.tsv"), True, "mean"
    )
    targets, _ = evaluator.read_list_with_meta(
        str(args.repo / "preprocess/alyrata_targets.txt"), True, "mean"
    )
    regions = evaluator.derive_common_regions_abs(
        {e.idx: e.path for e in new_entries}, {e.idx: e.path for e in targets}
    )
    wanted = set(args.scaffolds)
    available = {chrom for chrom, _, _ in regions}
    if not wanted <= available:
        raise ValueError(f"Missing scaffolds: {sorted(wanted - available)}")
    slices, position = [], 0
    for chrom, start, end in regions:
        bins = int(np.ceil((end - start) / 128))
        if chrom in wanted:
            slices.append(slice(position, position + bins))
        position += bins

    def subset(vector):
        return np.concatenate([vector[x] for x in slices])

    def evaluate(entries, cache):
        target_vectors = {
            t.idx: subset(evaluator.get_binned_vector_abs_cached(
                t.path, regions, 128, t.meta.get("sum_stat", "mean"), str(cache)
            )) for t in targets
        }
        rows = []
        for entry in entries:
            prediction = subset(evaluator.get_binned_vector_abs_cached(
                entry.path, regions, 128, entry.meta.get("sum_stat", "mean"), str(cache)
            ))
            for target in targets:
                rows.append({
                    "targ_idx": target.idx, "pred_idx": entry.idx,
                    "pearson_raw": evaluator.pearson_raw(
                        prediction, target_vectors[target.idx]
                    ),
                })
        return pd.DataFrame(rows)

    args.output_prefix.parent.mkdir(parents=True, exist_ok=True)
    evaluate(new_entries, root / "evaluation_cache").to_csv(
        str(args.output_prefix) + ".new_predictions.csv", index=False
    )
    evaluate(old_entries, root / "historical_predictions_reconciled_cache").to_csv(
        str(args.output_prefix) + ".historical_predictions.csv", index=False
    )
    selected_bins = sum(x.stop - x.start for x in slices)
    print(f"selected_bins={selected_bins} all_bins={position} fraction={selected_bins/position:.9f}")


if __name__ == "__main__":
    main()

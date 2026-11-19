#!/usr/bin/env python3
"""Aggregate completed publication subset evaluations across replicate subsets."""

import argparse
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path


def load_runs(root):
    runs = []
    for provenance_path in sorted(root.glob(
        "tair10_targets_*_rep*/publication_eval_*/provenance.json"
    )):
        with provenance_path.open() as handle:
            provenance = json.load(handle)
        if provenance.get("final_exit_status") != 0:
            raise ValueError(f"Incomplete evaluation: {provenance_path}")
        evaluation = provenance["evaluation"]
        selected = provenance["dataset"]["selected_targets"]
        runs.append({
            "model_type": evaluation["model_type"],
            "subset_size": evaluation["tracks"],
            "replicate": int(
                provenance_path.parents[1].name.rsplit("rep", 1)[1]
            ),
            "mean_pearson": evaluation["mean_pearson"],
            "median_pearson": evaluation["median_pearson"],
            "mean_spearman": evaluation["mean_spearman"],
            "median_spearman": evaluation["median_spearman"],
            "selected_parent_indices_zero_based":
                selected["parent_indices_zero_based"],
            "selected_identifiers": selected["identifiers"],
            "provenance": str(provenance_path),
        })
    return runs


def aggregate(runs):
    groups = defaultdict(list)
    for run in runs:
        groups[(run["model_type"], run["subset_size"])].append(run)
    output = []
    for (model_type, subset_size), values in sorted(groups.items()):
        values.sort(key=lambda row: row["replicate"])
        if len(values) != 3 or [row["replicate"] for row in values] != [1, 2, 3]:
            raise ValueError(
                f"{model_type} size {subset_size} lacks exactly replicates 1,2,3"
            )
        pearson_values = [row["mean_pearson"] for row in values]
        spearman_values = [row["mean_spearman"] for row in values]
        output.append({
            "model_type": model_type,
            "subset_size": subset_size,
            "evaluated_replicates": len(values),
            "central_mean_pearson": statistics.mean(pearson_values),
            "se_mean_pearson_across_subsets": (
                statistics.stdev(pearson_values) / math.sqrt(len(values))
            ),
            "central_mean_spearman": statistics.mean(spearman_values),
            "se_mean_spearman_across_subsets": (
                statistics.stdev(spearman_values) / math.sqrt(len(values))
            ),
            "replicates": values,
            "statistical_unit": "independently selected target subset",
        })
    return output


def write_outputs(rows, output_prefix):
    output_prefix.parent.mkdir(parents=True, exist_ok=True)
    json_path = output_prefix.with_suffix(".json")
    tsv_path = output_prefix.with_suffix(".tsv")
    json_path.write_text(json.dumps(rows, indent=2) + "\n")
    fields = [
        "model_type", "subset_size", "evaluated_replicates",
        "central_mean_pearson", "se_mean_pearson_across_subsets",
        "central_mean_spearman", "se_mean_spearman_across_subsets",
        "statistical_unit", "replicate_mean_pearsons",
        "replicate_mean_spearmans", "selected_identifiers_by_replicate",
    ]
    with tsv_path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fields, delimiter="\t")
        writer.writeheader()
        for row in rows:
            writer.writerow({
                **{field: row[field] for field in fields[:8]},
                "replicate_mean_pearsons": json.dumps([
                    value["mean_pearson"] for value in row["replicates"]
                ]),
                "replicate_mean_spearmans": json.dumps([
                    value["mean_spearman"] for value in row["replicates"]
                ]),
                "selected_identifiers_by_replicate": json.dumps([
                    value["selected_identifiers"] for value in row["replicates"]
                ]),
            })


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output-prefix", type=Path, required=True)
    args = parser.parse_args()
    write_outputs(aggregate(load_runs(args.root)), args.output_prefix)


if __name__ == "__main__":
    main()

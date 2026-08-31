#!/usr/bin/env python3
"""Strict numerical comparison of two publication-evaluator output folders."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np


def read_json(path):
    with path.open() as handle:
        return json.load(handle)


def read_tsv(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def differences(left, right):
    delta = np.asarray(left, dtype=np.float64) - np.asarray(right, dtype=np.float64)
    absolute = np.abs(delta)
    denominator = np.maximum(np.abs(np.asarray(right, dtype=np.float64)), 1e-6)
    return {
        "shape_equal": list(np.shape(left)) == list(np.shape(right)),
        "shape": list(np.shape(left)),
        "exact_equal": bool(np.array_equal(left, right)),
        "maximum_absolute_difference": float(absolute.max(initial=0)),
        "mean_absolute_difference": float(absolute.mean()) if absolute.size else 0.0,
        "maximum_relative_difference": float((absolute / denominator).max(initial=0)),
        "allclose_rtol_1e-5_atol_1e-6": bool(np.allclose(left, right, rtol=1e-5, atol=1e-6)),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--left", type=Path, required=True)
    parser.add_argument("--right", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--output-md", type=Path, required=True)
    args = parser.parse_args()
    for output in (args.output_json, args.output_md):
        if output.exists():
            raise FileExistsError(f"Refusing existing report: {output}")
    required = ("summary.json", "per_track_metrics.tsv", "predictions_and_targets.npz", "provenance.json")
    for root in (args.left, args.right):
        for name in required:
            if not (root / name).is_file():
                raise FileNotFoundError(root / name)

    left_summary, right_summary = read_json(args.left / "summary.json"), read_json(args.right / "summary.json")
    summary_keys = ("mean_poisson_nll_full", "mean_pearson", "median_pearson", "mean_spearman", "median_spearman")
    summary = {
        key: {
            "left": left_summary[key], "right": right_summary[key],
            "absolute_difference": abs(left_summary[key] - right_summary[key]),
        }
        for key in summary_keys
    }
    left_tracks, right_tracks = read_tsv(args.left / "per_track_metrics.tsv"), read_tsv(args.right / "per_track_metrics.tsv")
    identities_left = [(r["identifier"], r["parent_index"]) for r in left_tracks]
    identities_right = [(r["identifier"], r["parent_index"]) for r in right_tracks]
    if identities_left != identities_right:
        raise ValueError("Per-track identities/order differ")
    per_track = {}
    for key in ("pearson_r", "spearman_rho"):
        per_track[key] = differences(
            [float(r[key]) for r in left_tracks],
            [float(r[key]) for r in right_tracks],
        )
    with np.load(args.left / "predictions_and_targets.npz") as left_npz, np.load(args.right / "predictions_and_targets.npz") as right_npz:
        arrays = {key: differences(left_npz[key], right_npz[key]) for key in ("predictions", "targets")}
    report = {
        "left": str(args.left.resolve()), "right": str(args.right.resolve()),
        "track_identity_and_order_equal": True,
        "summary_metrics": summary, "per_track_metrics": per_track, "arrays": arrays,
        "scientifically_equivalent_strict_tolerance": bool(
            arrays["predictions"]["allclose_rtol_1e-5_atol_1e-6"]
            and arrays["targets"]["exact_equal"]
        ),
    }
    args.output_json.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    lines = [
        "# Evaluation parity comparison", "",
        f"- Left: `{report['left']}`", f"- Right: `{report['right']}`",
        f"- Track identity/order equal: {report['track_identity_and_order_equal']}",
        f"- Strict scientific equivalence: {report['scientifically_equivalent_strict_tolerance']}", "",
        "## Array comparison", "",
    ]
    for name, values in arrays.items():
        lines.append(f"- {name}: `{json.dumps(values, sort_keys=True)}`")
    lines.extend(["", "## Aggregate metric differences", ""])
    for name, values in summary.items():
        lines.append(f"- {name}: `{json.dumps(values, sort_keys=True)}`")
    args.output_md.write_text("\n".join(lines) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

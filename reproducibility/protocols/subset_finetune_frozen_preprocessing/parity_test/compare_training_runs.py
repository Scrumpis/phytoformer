#!/usr/bin/env python3
"""Compare independently trained subset runs without assuming bitwise identity."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_json(path):
    with path.open() as handle:
        return json.load(handle)


def trajectory(path):
    events = {"epoch_training_metrics": {}, "epoch_validation_metrics": {}}
    with path.open() as handle:
        for line in handle:
            row = json.loads(line)
            if row.get("event") in events:
                events[row["event"]][int(row["epoch_one_based"])] = float(row["mean_poisson_nll"])
    return events


def compare_series(left, right):
    common = sorted(set(left) & set(right))
    delta = np.array([left[e] - right[e] for e in common], dtype=np.float64)
    return {
        "left_epochs": sorted(left), "right_epochs": sorted(right),
        "common_epochs": common,
        "maximum_absolute_difference_common_epochs": float(np.abs(delta).max(initial=0)),
        "mean_absolute_difference_common_epochs": float(np.abs(delta).mean()) if delta.size else None,
        "exact_equal_common_epochs": bool(np.array_equal(
            [left[e] for e in common], [right[e] for e in common]
        )),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--conda-run", type=Path, required=True)
    parser.add_argument("--singularity-run", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(f"Refusing existing report: {args.output}")
    required = ("run_manifest.json", "training_summary.json", "checkpoint_metadata.json", "numerical_diagnostics.jsonl", "model.pth")
    for root in (args.conda_run, args.singularity_run):
        for name in required:
            if not (root / name).is_file():
                raise FileNotFoundError(root / name)
    left_manifest, right_manifest = read_json(args.conda_run / "run_manifest.json"), read_json(args.singularity_run / "run_manifest.json")
    for key in ("run_id", "subset_id", "indices", "config", "manifest_sha256"):
        if left_manifest[key] != right_manifest[key]:
            raise ValueError(f"Material run manifest mismatch: {key}")
    left_summary, right_summary = read_json(args.conda_run / "training_summary.json"), read_json(args.singularity_run / "training_summary.json")
    left_checkpoint, right_checkpoint = read_json(args.conda_run / "checkpoint_metadata.json"), read_json(args.singularity_run / "checkpoint_metadata.json")
    left_trajectory, right_trajectory = trajectory(args.conda_run / "numerical_diagnostics.jsonl"), trajectory(args.singularity_run / "numerical_diagnostics.jsonl")
    report = {
        "scientific_run_configuration_equal": True,
        "conda_run": str(args.conda_run.resolve()),
        "singularity_run": str(args.singularity_run.resolve()),
        "checkpoint_sha256": {
            "conda": sha256(args.conda_run / "model.pth"),
            "singularity": sha256(args.singularity_run / "model.pth"),
        },
        "checkpoint_exact_equal": sha256(args.conda_run / "model.pth") == sha256(args.singularity_run / "model.pth"),
        "checkpoint_selection": {
            "conda_epoch": left_checkpoint["checkpoint_epoch_one_based"],
            "singularity_epoch": right_checkpoint["checkpoint_epoch_one_based"],
            "conda_validation_poisson_nll": left_checkpoint["validation_poisson_nll"],
            "singularity_validation_poisson_nll": right_checkpoint["validation_poisson_nll"],
        },
        "termination": {
            "conda_epoch": left_summary["termination_epoch_one_based"],
            "singularity_epoch": right_summary["termination_epoch_one_based"],
            "conda_status": left_summary["status"],
            "singularity_status": right_summary["status"],
        },
        "training_trajectory": compare_series(left_trajectory["epoch_training_metrics"], right_trajectory["epoch_training_metrics"]),
        "validation_trajectory": compare_series(left_trajectory["epoch_validation_metrics"], right_trajectory["epoch_validation_metrics"]),
        "interpretation": "Independent GPU training may diverge despite identical seed/configuration; test metrics must not be used to select or retry a run.",
    }
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

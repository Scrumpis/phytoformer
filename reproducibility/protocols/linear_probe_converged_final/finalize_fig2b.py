#!/usr/bin/env python3
"""Validate the converged probes and create publication Figure 2B input."""

import argparse
import csv
import hashlib
import json
import math
import statistics
from pathlib import Path


DATASET_ID = "dataset_403c3e65774b1253"
SIZES = (1, 2, 4, 8, 16, 32, 64)
PLOTTED = "mean of replicate median Pearson R +/- SE across 3 replicates"


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(8 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def read_tsv(path):
    with Path(path).open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_tsv(path, rows):
    with Path(path).open("x", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t",
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def verify_sha_manifest(root):
    manifest = Path(root) / "SHA256SUMS"
    for line in manifest.read_text().splitlines():
        digest, relative = line.split("  ", 1)
        path = Path(root) / relative
        if not path.is_file() or sha256(path) != digest:
            raise ValueError(f"historical Figure 2B hash mismatch: {path}")


def validate_probes(root, registry_path):
    registry = {row["subset"]: row for row in read_tsv(registry_path)}
    if len(registry) != 21:
        raise ValueError("subset registry is not the complete 21-cell matrix")
    completion = json.loads((root / "completion.json").read_text())
    curve = root / "linear_probe_curve.tsv"
    if (completion.get("dataset_id") != DATASET_ID or completion.get("runs") != 21 or
            sha256(curve) != completion.get("curve_sha256")):
        raise ValueError("final probe-grid completion contract mismatch")
    protocol = completion.get("global_protocol", {})
    expected_protocol = {
        "lr": 0.001, "maximum_steps": 120000, "validation_interval": 500,
        "selection": "minimum finite validation Poisson NLL", "precision": "FP32",
        "optimizer": "AdamW", "weight_decay": 0.0001, "batch_size": 2,
        "gradient_clip": 1.0, "shuffle": "deterministic bounded buffer 128",
        "training_rc": True,
    }
    if protocol != expected_protocol:
        raise ValueError("final probe-grid protocol mismatch")
    cells = []
    for per_assay in SIZES:
        for replicate in (1, 2, 3):
            subset = f"tair10_targets_{per_assay}_rep{replicate}"
            expected_tracks = 2 * per_assay
            entry = registry[subset]
            if int(entry["tracks"]) != expected_tracks:
                raise ValueError(f"{subset}: registry track count mismatch")
            run = root / "runs" / subset / "seed42"
            training = json.loads((run / "training_completion.json").read_text())
            best = run / "best_head.pt"
            trajectory = run / "validation_trajectory.tsv"
            if (training.get("dataset_id") != DATASET_ID or
                    training.get("subset") != subset or
                    training.get("tracks") != expected_tracks or
                    training.get("lr") != 0.001 or
                    training.get("maximum_steps") != 120000 or
                    training.get("test_used") is not False or
                    sha256(best) != training.get("best_head_sha256")):
                raise ValueError(f"{subset}: training completion mismatch")
            trace = read_tsv(trajectory)
            steps = [int(row["optimizer_step"]) for row in trace]
            values = [float(row["validation_poisson_nll"]) for row in trace]
            if (steps != list(range(0, 120001, 500)) or
                    not all(math.isfinite(value) for value in values)):
                raise ValueError(f"{subset}: incomplete/nonfinite validation trajectory")
            best_index = min(range(len(values)), key=values.__getitem__)
            if (steps[best_index] != training.get("best_step") or
                    not math.isclose(values[best_index], training.get("best_validation_nll"),
                                     rel_tol=0, abs_tol=1e-12)):
                raise ValueError(f"{subset}: checkpoint was not selected by minimum validation NLL")
            evaluation = run / "evaluation"
            eval_completion = json.loads((evaluation / "completion.json").read_text())
            summary_path = evaluation / "summary.json"
            tracks_path = evaluation / "per_track_metrics.tsv"
            if (sha256(summary_path) != eval_completion.get("summary_sha256") or
                    sha256(tracks_path) != eval_completion.get("per_track_sha256")):
                raise ValueError(f"{subset}: evaluation output hash mismatch")
            summary = json.loads(summary_path.read_text())
            track_rows = read_tsv(tracks_path)
            pearson = [float(row["pearson_r"]) for row in track_rows]
            identifiers = [row["identifier"] for row in track_rows]
            selected_identifiers = [row["identifier"] for row in read_tsv(entry["manifest"])]
            if (summary.get("subset") != subset or summary.get("tracks") != expected_tracks or
                    summary.get("test_examples") != 46 or summary.get("rc_tta") is not True or
                    summary.get("evaluation_autocast") != "bfloat16" or
                    summary.get("metric_precision") != "float32" or
                    summary.get("test_used_only_after_protocol_frozen") is not True or
                    len(pearson) != expected_tracks or not all(math.isfinite(x) for x in pearson) or
                    identifiers != selected_identifiers):
                raise ValueError(f"{subset}: held-out evaluation contract mismatch")
            median = statistics.median(pearson)
            # NumPy scalar strings in the per-track TSV are rounded to roughly
            # eight decimal places; the JSON retains the original float32
            # median. Require agreement within that serialization precision.
            if not math.isclose(median, summary["median_pearson"], rel_tol=0, abs_tol=5e-8):
                raise ValueError(f"{subset}: summary/per-track Pearson mismatch")
            cells.append({
                "model_type": "linear_probe", "subset": subset,
                "per_assay": per_assay, "subset_size": expected_tracks,
                "replicate": replicate, "run_id": "converged_120k_seed42",
                "checkpoint_sha256": training["best_head_sha256"],
                "median_pearson": summary["median_pearson"], "mean_pearson": summary["mean_pearson"],
                "median_spearman": summary["median_spearman"],
                "evaluation_provenance": str(summary_path.resolve()),
            })
    return cells


def aggregate(cells):
    rows = []
    for model_type in ("finetuned", "linear_probe"):
        for total in (2, 4, 8, 16, 32, 64, 128):
            group = sorted(
                [row for row in cells if row["model_type"] == model_type and
                 int(row["subset_size"]) == total],
                key=lambda row: int(row["replicate"]),
            )
            if [int(row["replicate"]) for row in group] != [1, 2, 3]:
                raise ValueError(f"{model_type} {total}: incomplete replicate matrix")
            values = [float(row["median_pearson"]) for row in group]
            sd = statistics.stdev(values)
            rows.append({
                "model_type": model_type, "subset_size": total,
                "n_replicate_subsets": 3,
                "replicate_1_median_pearson": values[0],
                "replicate_2_median_pearson": values[1],
                "replicate_3_median_pearson": values[2],
                "mean_of_replicate_median_pearson": statistics.mean(values),
                "sd_of_replicate_median_pearson": sd,
                "se_of_replicate_median_pearson": sd / math.sqrt(3),
                "statistical_unit": "independently selected target subset",
                "plotted_statistic": PLOTTED,
            })
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--probe-root", type=Path, required=True)
    parser.add_argument("--prior-figure-root", type=Path, required=True)
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--outdir", type=Path, required=True)
    args = parser.parse_args()
    if args.outdir.exists():
        raise FileExistsError(f"refusing existing output: {args.outdir}")
    verify_sha_manifest(args.prior_figure_root)
    prior_cells = read_tsv(args.prior_figure_root / "subset_cell_metrics.tsv")
    finetuned = [row for row in prior_cells if row["model_type"] == "finetuned"]
    if len(finetuned) != 21:
        raise ValueError("prior canonical Figure 2B lacks 21 fine-tuned cells")
    probes = validate_probes(args.probe_root, args.registry)
    cells = finetuned + probes
    aggregates = aggregate(cells)
    # Independently verify the grid's own aggregate table.
    grid_curve = {int(row["total_tracks"]): row for row in
                  read_tsv(args.probe_root / "linear_probe_curve.tsv")}
    for row in [x for x in aggregates if x["model_type"] == "linear_probe"]:
        source = grid_curve[int(row["subset_size"])]
        if (not math.isclose(float(source["replicate_mean"]),
                             row["mean_of_replicate_median_pearson"], rel_tol=0, abs_tol=1e-12) or
                not math.isclose(float(source["standard_error"]),
                                 row["se_of_replicate_median_pearson"], rel_tol=0, abs_tol=1e-12)):
            raise ValueError("independent aggregate disagrees with final grid")
    args.outdir.mkdir(parents=True)
    write_tsv(args.outdir / "subset_cell_metrics.tsv", cells)
    write_tsv(args.outdir / "subset_aggregate_metrics.tsv", aggregates)
    manifest = {
        "record_type": "figure2b_converged_linear_probe_completion",
        "dataset_id": DATASET_ID, "complete_task_count": 42,
        "fine_tuned_cells": 21, "converged_linear_probe_cells": 21,
        "probe_protocol": json.loads((args.probe_root / "completion.json").read_text())["global_protocol"],
        "sources": {
            "probe_root": str(args.probe_root.resolve()),
            "probe_completion_sha256": sha256(args.probe_root / "completion.json"),
            "prior_figure_root": str(args.prior_figure_root.resolve()),
            "prior_sha_manifest_sha256": sha256(args.prior_figure_root / "SHA256SUMS"),
            "registry": str(args.registry.resolve()),
            "registry_sha256": sha256(args.registry),
        },
    }
    (args.outdir / "completion_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    print(json.dumps({"status": "PASS", "cells": 42, "aggregates": 14,
                      "outdir": str(args.outdir.resolve())}, indent=2))


if __name__ == "__main__":
    main()

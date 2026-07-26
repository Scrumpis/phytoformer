#!/usr/bin/env python3
"""Validate and aggregate the isolated 42-cell publication subset grid."""

import argparse
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path


SIZES_PER_ASSAY = (1, 2, 4, 8, 16, 32, 64)
EXPECTED_LEARNING_RATE = "0.0001"
EXPECTED_CLIP = "0.2"


def read_tsv_pairs(path):
    values = {}
    with path.open() as handle:
        for line in handle:
            key, value = line.rstrip("\n").split("\t", 1)
            values[key] = value
    return values


def expected_cells():
    cells = []
    for task_id in range(42):
        base = task_id % 21
        per_assay = SIZES_PER_ASSAY[base // 3]
        replicate = base % 3 + 1
        cells.append({
            "task_id": task_id,
            "per_assay": per_assay,
            "subset_size": per_assay * 2,
            "replicate": replicate,
            "subset_name": f"tair10_targets_{per_assay}_rep{replicate}",
            "model_type": "finetuned" if task_id < 21 else "linear_probe",
        })
    return cells


def validate_cell(root, spec, fine_tune_amp_mode):
    cell_dir = root / spec["subset_name"] / spec["model_type"]
    accepted_path = cell_dir / "accepted_attempt.tsv"
    classification_path = cell_dir / "pilot_or_cell_classification.tsv"
    eval_dir = cell_dir / "accepted_plotting_outputs"
    errors = []
    if not accepted_path.is_file():
        errors.append("missing accepted_attempt.tsv")
    if not classification_path.is_file():
        errors.append("missing pilot_or_cell_classification.tsv")
    if errors:
        return {**spec, "status": "incomplete", "errors": errors}

    accepted = read_tsv_pairs(accepted_path)
    classification = read_tsv_pairs(classification_path)
    attempt_dir = Path(accepted.get("attempt_dir", ""))
    expected_attempt_root = (cell_dir / "attempts").resolve()
    try:
        attempt_dir.resolve().relative_to(expected_attempt_root)
    except (ValueError, OSError):
        errors.append("accepted attempt is outside this final output root")

    allowed = {"clean_pass", "recovered_pass"}
    accepted_class = accepted.get("classification")
    final_class = classification.get("classification")
    if accepted_class not in allowed or final_class != accepted_class:
        errors.append("invalid or inconsistent accepted classification")
    if accepted.get("test_used_for_retry_acceptance_or_selection") != "false":
        errors.append("retry acceptance provenance does not exclude test use")
    if classification.get("test_used_for_checkpoint_selection") != "false":
        errors.append("checkpoint-selection provenance does not exclude test use")
    expected_amp_mode = (
        fine_tune_amp_mode if spec["model_type"] == "finetuned"
        else "not_applicable"
    )
    if spec["model_type"] == "finetuned":
        if accepted.get("amp_mode") != expected_amp_mode:
            errors.append("accepted attempt AMP mode mismatch")
        if classification.get("amp_mode") != expected_amp_mode:
            errors.append("cell classification AMP mode mismatch")

    eval_complete = attempt_dir / "evaluate" / "complete.tsv"
    if not eval_complete.is_file():
        errors.append("missing evaluation complete marker")
    else:
        marker = read_tsv_pairs(eval_complete)
        if marker.get("status") != "complete" or marker.get("final_exit_status") != "0":
            errors.append("evaluation marker is not a zero-status completion")

    provenance_path = eval_dir / "provenance.json"
    metrics_path = eval_dir / "per_track_metrics.tsv"
    if not provenance_path.is_file() or not metrics_path.is_file():
        errors.append("missing accepted plotting provenance or per-track table")
        return {**spec, "status": "invalid" if errors else "incomplete",
                "errors": errors}

    with provenance_path.open() as handle:
        provenance = json.load(handle)
    evaluation = provenance.get("evaluation", {})
    selected = provenance.get("dataset", {}).get("selected_targets", {})
    if provenance.get("final_exit_status") != 0:
        errors.append("evaluation provenance has nonzero status")
    if provenance.get("checkpoint_strict_load", {}).get("succeeded") is not True:
        errors.append("checkpoint strict load did not succeed")
    if evaluation.get("model_type") != spec["model_type"]:
        errors.append("evaluation model type mismatch")
    if evaluation.get("tracks") != spec["subset_size"]:
        errors.append("evaluation track count mismatch")
    if evaluation.get("test_examples") != 46:
        errors.append("evaluation did not use the corrected 46-window test set")
    finite_tracks = evaluation.get("finite_pearson_tracks")
    undefined_tracks = evaluation.get("undefined_pearson_tracks")
    if (not isinstance(finite_tracks, int) or
            not isinstance(undefined_tracks, int) or
            finite_tracks + undefined_tracks != spec["subset_size"]):
        errors.append("finite/undefined Pearson track counts are invalid")
    precision = provenance.get("numerical_precision", {})
    if (precision.get("evaluation_autocast_dtype") != "bfloat16" or
            precision.get("prediction_tensor_dtype_after_autocast") != "float32"):
        errors.append("evaluation precision provenance is invalid")
    activation = provenance.get("activation_contract", {})
    if (activation.get("internal_activation") != "Softplus" or
            activation.get("evaluator_side_activation") is not None or
            activation.get("activation_count") != 1):
        errors.append("evaluation does not prove exactly one internal Softplus")

    paired_model = (
        "linear_probe" if spec["model_type"] == "finetuned" else "finetuned"
    )
    paired_provenance_path = (
        root / spec["subset_name"] / paired_model /
        "accepted_plotting_outputs" / "provenance.json"
    )
    if paired_provenance_path.is_file():
        with paired_provenance_path.open() as handle:
            paired_provenance = json.load(handle)
        paired_selected = (
            paired_provenance.get("dataset", {}).get("selected_targets", {})
        )
        if (paired_selected.get("parent_indices_zero_based") !=
                selected.get("parent_indices_zero_based") or
                paired_selected.get("identifiers") !=
                selected.get("identifiers")):
            errors.append("paired model types do not use identical selected tracks")

    train_provenance_path = attempt_dir / "train" / "provenance.tsv"
    if not train_provenance_path.is_file():
        errors.append("missing training provenance")
    else:
        train_provenance = read_tsv_pairs(train_provenance_path)
        if Path(train_provenance.get("output_root", "")).resolve() != root.resolve():
            errors.append("training provenance output root mismatch")
        if spec["model_type"] == "finetuned":
            if train_provenance.get("learning_rate") != EXPECTED_LEARNING_RATE:
                errors.append("fine-tuning learning rate is not 1e-4")
            if train_provenance.get("gradient_clip_max_norm") != EXPECTED_CLIP:
                errors.append("fine-tuning gradient clip is not 0.2")
        if (spec["model_type"] == "finetuned" and
                train_provenance.get("amp_mode") != expected_amp_mode):
            errors.append("training provenance AMP mode mismatch")

    return {
        **spec,
        "status": "complete" if not errors else "invalid",
        "errors": errors,
        "classification": final_class,
        "accepted_attempt": accepted.get("attempt_number"),
        "accepted_seed": accepted.get("seed"),
        "amp_mode": expected_amp_mode,
        "attempt_dir": str(attempt_dir),
        "evaluation_provenance": str(provenance_path),
        "selected_parent_indices_zero_based":
            selected.get("parent_indices_zero_based"),
        "selected_identifiers": selected.get("identifiers"),
        "mean_pearson": evaluation.get("mean_pearson"),
        "median_pearson": evaluation.get("median_pearson"),
        "mean_spearman": evaluation.get("mean_spearman"),
        "median_spearman": evaluation.get("median_spearman"),
        "finite_pearson_tracks": finite_tracks,
        "undefined_pearson_tracks": undefined_tracks,
        "mean_poisson_nll_full": evaluation.get("mean_poisson_nll_full"),
    }


def aggregate(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[(row["model_type"], row["subset_size"])].append(row)
    output = []
    for (model_type, subset_size), values in sorted(groups.items()):
        values.sort(key=lambda row: row["replicate"])
        if len(values) != 3 or [row["replicate"] for row in values] != [1, 2, 3]:
            raise ValueError(
                f"{model_type} size {subset_size} lacks exactly replicates 1,2,3"
            )
        pearson_medians = [row["median_pearson"] for row in values]
        pearson_means = [row["mean_pearson"] for row in values]
        spearman_medians = [row["median_spearman"] for row in values]
        pearson_sd = statistics.stdev(pearson_medians)
        output.append({
            "model_type": model_type,
            "subset_size": subset_size,
            "n_replicate_subsets": 3,
            "replicate_1_median_pearson": pearson_medians[0],
            "replicate_2_median_pearson": pearson_medians[1],
            "replicate_3_median_pearson": pearson_medians[2],
            "mean_of_replicate_median_pearson": statistics.mean(pearson_medians),
            "sd_of_replicate_median_pearson": pearson_sd,
            "se_of_replicate_median_pearson": pearson_sd / math.sqrt(3),
            "replicate_1_mean_pearson": pearson_means[0],
            "replicate_2_mean_pearson": pearson_means[1],
            "replicate_3_mean_pearson": pearson_means[2],
            "mean_of_replicate_median_spearman":
                statistics.mean(spearman_medians),
            "statistical_unit": "independently selected target subset",
            "plotted_statistic":
                "mean of replicate median Pearson R +/- SE across 3 replicates",
        })
    return output


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def write_tsv(path, rows, fields):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fields, delimiter="\t",
                                extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def completion_manifest(root, fine_tune_amp_mode="fp16"):
    rows = [
        validate_cell(root, spec, fine_tune_amp_mode)
        for spec in expected_cells()
    ]
    complete = [row for row in rows if row["status"] == "complete"]
    invalid = [row for row in rows if row["status"] == "invalid"]
    manifest = {
        "record_type": "publication_subset_grid_completion_manifest",
        "output_root": str(root.resolve()),
        "expected_task_count": 42,
        "fine_tune_amp_mode": fine_tune_amp_mode,
        "complete_task_count": len(complete),
        "all_tasks_complete": len(complete) == 42 and not invalid,
        "fine_tuned_complete": sum(
            row["model_type"] == "finetuned" for row in complete
        ),
        "linear_probe_complete": sum(
            row["model_type"] == "linear_probe" for row in complete
        ),
        "cells": rows,
    }
    return manifest


def finalize(root, allow_incomplete, fine_tune_amp_mode="fp16"):
    output_dir = root / "final_plotting_tables"
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest = completion_manifest(root, fine_tune_amp_mode)
    complete = [
        row for row in manifest["cells"] if row["status"] == "complete"
    ]
    invalid = [
        row for row in manifest["cells"] if row["status"] == "invalid"
    ]
    write_json(output_dir / "completion_manifest.json", manifest)
    write_tsv(
        output_dir / "completion_manifest.tsv",
        [{
            **row,
            "errors": json.dumps(row["errors"]),
        } for row in manifest["cells"]],
        ["task_id", "subset_name", "model_type", "subset_size", "replicate",
         "status", "classification", "accepted_attempt", "accepted_seed",
         "amp_mode", "errors"],
    )
    if manifest["all_tasks_complete"]:
        write_json(output_dir / "subset_cell_metrics.json", complete)
        write_tsv(
            output_dir / "subset_cell_metrics.tsv", complete,
            ["task_id", "subset_name", "model_type", "subset_size",
             "replicate", "classification", "accepted_attempt",
             "accepted_seed", "amp_mode", "mean_pearson", "median_pearson",
             "mean_spearman", "median_spearman",
             "finite_pearson_tracks", "undefined_pearson_tracks",
             "mean_poisson_nll_full",
             "evaluation_provenance"],
        )
        aggregates = aggregate(complete)
        write_json(output_dir / "subset_aggregate_metrics.json", aggregates)
        write_tsv(
            output_dir / "subset_aggregate_metrics.tsv", aggregates,
            ["model_type", "subset_size", "n_replicate_subsets",
             "replicate_1_median_pearson", "replicate_2_median_pearson",
             "replicate_3_median_pearson",
             "mean_of_replicate_median_pearson",
             "sd_of_replicate_median_pearson",
             "se_of_replicate_median_pearson",
             "replicate_1_mean_pearson", "replicate_2_mean_pearson",
             "replicate_3_mean_pearson",
             "mean_of_replicate_median_spearman", "statistical_unit",
             "plotted_statistic"],
        )
    else:
        # A forced rerun or interrupted resume invalidates any former complete
        # aggregate. Keep the current completion manifest, but never leave a
        # stale plotting table that could be mistaken for the current grid.
        for name in (
            "subset_cell_metrics.json", "subset_cell_metrics.tsv",
            "subset_aggregate_metrics.json", "subset_aggregate_metrics.tsv",
        ):
            (output_dir / name).unlink(missing_ok=True)
        if not allow_incomplete:
            raise SystemExit(
                f"Grid incomplete: {len(complete)}/42 complete, "
                f"{len(invalid)} invalid; see "
                f"{output_dir / 'completion_manifest.tsv'}"
            )
    return manifest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--allow-incomplete", action="store_true")
    parser.add_argument(
        "--fine-tune-amp-mode",
        choices=("fp16", "bf16", "off"),
        default="fp16",
    )
    parser.add_argument(
        "--validate-only-model-type",
        choices=("finetuned", "linear_probe"),
        help="Read-only eligibility check; do not write completion outputs.",
    )
    args = parser.parse_args()
    if args.validate_only_model_type:
        manifest = completion_manifest(args.root, args.fine_tune_amp_mode)
        scoped = [
            row for row in manifest["cells"]
            if row["model_type"] == args.validate_only_model_type
        ]
        complete_count = sum(row["status"] == "complete" for row in scoped)
        report = {
            "output_root": manifest["output_root"],
            "model_type": args.validate_only_model_type,
            "expected_task_count": len(scoped),
            "complete_task_count": complete_count,
            "all_tasks_complete": complete_count == len(scoped),
            "invalid_or_incomplete": [
                {
                    "task_id": row["task_id"],
                    "status": row["status"],
                    "errors": row["errors"],
                }
                for row in scoped if row["status"] != "complete"
            ],
        }
        print(json.dumps(report, indent=2))
        if not report["all_tasks_complete"]:
            raise SystemExit(1)
        return
    manifest = finalize(args.root, args.allow_incomplete,
                        args.fine_tune_amp_mode)
    print(json.dumps({
        key: manifest[key] for key in (
            "output_root", "expected_task_count", "complete_task_count",
            "all_tasks_complete", "fine_tuned_complete",
            "linear_probe_complete",
        )
    }, indent=2))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Validate and aggregate the 21 frozen-preprocessing fine-tuned subsets."""

import argparse
import csv
import hashlib
import json
import math
import statistics
from pathlib import Path


EXPECTED_CONFIG = {
    "precision": "bf16",
    "learning_rate": 0.0001,
    "batch_size": 2,
    "gradient_accumulation": 8,
    "epochs": 100,
    "gradient_clip_max_norm": 0.2,
    "seed": 42,
}


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def read_registry(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def successful_evaluation(run_dir):
    candidates = []
    for path in sorted(run_dir.glob("evaluation*/provenance.json")):
        provenance = json.loads(path.read_text())
        if provenance.get("final_exit_status") == 0:
            candidates.append((path, provenance))
    if len(candidates) != 1:
        raise ValueError(
            f"{run_dir}: expected exactly one successful evaluation, "
            f"found {len(candidates)}"
        )
    return candidates[0]


def validate(root, registry_path):
    rows = []
    registry = read_registry(registry_path)
    if len(registry) != 21:
        raise ValueError(f"expected 21 registry rows, found {len(registry)}")
    for entry in registry:
        subset = entry["subset"]
        expected_tracks = int(entry["tracks"])
        eligible = []
        for manifest_path in sorted((root / subset).glob("run_*/run_manifest.json")):
            run_dir = manifest_path.parent
            if (run_dir / "model.pth").is_file():
                eligible.append((run_dir, json.loads(manifest_path.read_text())))
        if len(eligible) != 1:
            raise ValueError(
                f"{subset}: expected exactly one completed checkpoint, "
                f"found {len(eligible)}"
            )
        run_dir, manifest = eligible[0]
        config = manifest["config"]
        for key, expected in EXPECTED_CONFIG.items():
            if config.get(key) != expected:
                raise ValueError(
                    f"{subset}: config {key}={config.get(key)!r}, "
                    f"expected {expected!r}"
                )
        if manifest.get("tracks") != expected_tracks:
            raise ValueError(f"{subset}: run/registry track-count mismatch")
        if manifest.get("manifest_sha256") != entry["manifest_sha256"]:
            raise ValueError(f"{subset}: selected-target manifest mismatch")

        evaluation_path, provenance = successful_evaluation(run_dir)
        evaluation = provenance.get("evaluation", {})
        selected = provenance.get("dataset", {}).get("selected_targets", {})
        activation = provenance.get("activation_contract", {})
        precision = provenance.get("numerical_precision", {})
        checkpoint = run_dir / "model.pth"
        if provenance.get("checkpoint_sha256") != sha256(checkpoint):
            raise ValueError(f"{subset}: checkpoint hash mismatch")
        if provenance.get("checkpoint_strict_load", {}).get("succeeded") is not True:
            raise ValueError(f"{subset}: checkpoint strict load failed")
        if evaluation.get("model_type") != "finetuned":
            raise ValueError(f"{subset}: evaluation is not fine-tuned")
        if evaluation.get("tracks") != expected_tracks or evaluation.get("test_examples") != 46:
            raise ValueError(f"{subset}: evaluation geometry mismatch")
        if evaluation.get("finite_pearson_tracks") != expected_tracks:
            raise ValueError(f"{subset}: not all Pearson tracks are finite")
        if evaluation.get("undefined_pearson_tracks") != 0:
            raise ValueError(f"{subset}: undefined Pearson tracks present")
        if selected.get("sha256") != entry["manifest_sha256"]:
            raise ValueError(f"{subset}: evaluated selected-target identity mismatch")
        if (precision.get("evaluation_autocast_dtype") != "bfloat16" or
                precision.get("prediction_tensor_dtype_after_autocast") != "float32"):
            raise ValueError(f"{subset}: evaluation precision mismatch")
        if (activation.get("internal_activation") != "Softplus" or
                activation.get("evaluator_side_activation") is not None or
                activation.get("activation_count") != 1):
            raise ValueError(f"{subset}: activation contract mismatch")

        rows.append({
            "model_type": "finetuned",
            "subset": subset,
            "per_assay": int(entry["per_assay"]),
            "subset_size": expected_tracks,
            "replicate": int(subset.rsplit("rep", 1)[1]),
            "run_id": manifest["run_id"],
            "checkpoint_sha256": provenance["checkpoint_sha256"],
            "median_pearson": evaluation["median_pearson"],
            "mean_pearson": evaluation["mean_pearson"],
            "median_spearman": evaluation["median_spearman"],
            "evaluation_provenance": str(evaluation_path.resolve()),
        })
    return sorted(rows, key=lambda row: (row["subset_size"], row["replicate"]))


def validate_probes(root, registry_path):
    rows = []
    registry = read_registry(registry_path)
    if len(registry) != 21:
        raise ValueError(f"expected 21 registry rows, found {len(registry)}")
    for entry in registry:
        subset = entry["subset"]
        expected_tracks = int(entry["tracks"])
        run_dir = root / subset / "probe_v1_seed42"
        checkpoint = run_dir / "linear_probe.pth"
        metadata_path = run_dir / "checkpoint_metadata.json"
        provenance_path = run_dir / "evaluation" / "provenance.json"
        if not all(path.is_file() for path in (
                checkpoint, metadata_path, provenance_path,
                run_dir / "evaluation" / "summary.tsv",
                run_dir / "run_provenance.tsv")):
            raise ValueError(f"{subset}: incomplete linear-probe output")

        metadata = json.loads(metadata_path.read_text())
        provenance = json.loads(provenance_path.read_text())
        evaluation = provenance.get("evaluation", {})
        selected = provenance.get("dataset", {}).get("selected_targets", {})
        activation = provenance.get("activation_contract", {})
        precision = provenance.get("numerical_precision", {})
        checkpoint_digest = sha256(checkpoint)
        metadata_contract = {
            "record_type": "validation_selected_linear_probe_checkpoint",
            "probe_learning_rate": 0.0003,
            "probe_weight_decay": 0.0001,
            "probe_steps_maximum": 5000,
            "probe_validation_interval": 200,
            "probe_shuffle_buffer": 128,
            "probe_reverse_complement": True,
            "seed": 42,
            "test_used_for_selection": False,
            "checkpoint_sha256": checkpoint_digest,
        }
        for key, expected in metadata_contract.items():
            if metadata.get(key) != expected:
                raise ValueError(
                    f"{subset}: probe metadata {key}={metadata.get(key)!r}, "
                    f"expected {expected!r}"
                )
        selected_step = metadata.get("selected_optimizer_step")
        if not isinstance(selected_step, int) or not 1 <= selected_step <= 5000:
            raise ValueError(f"{subset}: invalid selected optimizer step")
        validation_loss = metadata.get("validation_poisson_nll")
        if not isinstance(validation_loss, (int, float)) or not math.isfinite(validation_loss):
            raise ValueError(f"{subset}: invalid validation selection loss")
        if provenance.get("final_exit_status") != 0:
            raise ValueError(f"{subset}: evaluation did not exit successfully")
        if provenance.get("checkpoint_sha256") != checkpoint_digest:
            raise ValueError(f"{subset}: evaluated checkpoint hash mismatch")
        if provenance.get("checkpoint_strict_load", {}).get("succeeded") is not True:
            raise ValueError(f"{subset}: checkpoint strict load failed")
        if evaluation.get("model_type") != "linear_probe":
            raise ValueError(f"{subset}: evaluation is not a linear probe")
        if evaluation.get("tracks") != expected_tracks or evaluation.get("test_examples") != 46:
            raise ValueError(f"{subset}: evaluation geometry mismatch")
        if (evaluation.get("finite_pearson_tracks") != expected_tracks or
                evaluation.get("undefined_pearson_tracks") != 0):
            raise ValueError(f"{subset}: incomplete finite Pearson metrics")
        if selected.get("sha256") != entry["manifest_sha256"]:
            raise ValueError(f"{subset}: selected-target identity mismatch")
        if (precision.get("training_amp_mode") != "not_applicable" or
                precision.get("evaluation_autocast_dtype") != "bfloat16" or
                precision.get("prediction_tensor_dtype_after_autocast") != "float32"):
            raise ValueError(f"{subset}: evaluation precision mismatch")
        if (activation.get("internal_activation") != "Softplus" or
                activation.get("evaluator_side_activation") is not None or
                activation.get("activation_count") != 1):
            raise ValueError(f"{subset}: activation contract mismatch")
        rows.append({
            "model_type": "linear_probe",
            "subset": subset,
            "per_assay": int(entry["per_assay"]),
            "subset_size": expected_tracks,
            "replicate": int(subset.rsplit("rep", 1)[1]),
            "run_id": "probe_v1_seed42",
            "checkpoint_sha256": checkpoint_digest,
            "median_pearson": evaluation["median_pearson"],
            "mean_pearson": evaluation["mean_pearson"],
            "median_spearman": evaluation["median_spearman"],
            "evaluation_provenance": str(provenance_path.resolve()),
        })
    return sorted(rows, key=lambda row: (row["subset_size"], row["replicate"]))


def aggregate(rows):
    output = []
    groups = sorted({(row.get("model_type", "finetuned"), row["subset_size"])
                     for row in rows})
    for model_type, subset_size in groups:
        group = [row for row in rows
                 if row.get("model_type", "finetuned") == model_type
                 and row["subset_size"] == subset_size]
        if [row["replicate"] for row in group] != [1, 2, 3]:
            raise ValueError(
                f"{model_type} size {subset_size}: expected replicates 1,2,3"
            )
        medians = [row["median_pearson"] for row in group]
        sd = statistics.stdev(medians)
        output.append({
            "model_type": model_type,
            "subset_size": subset_size,
            "n_replicate_subsets": 3,
            "replicate_1_median_pearson": medians[0],
            "replicate_2_median_pearson": medians[1],
            "replicate_3_median_pearson": medians[2],
            "mean_of_replicate_median_pearson": statistics.mean(medians),
            "sd_of_replicate_median_pearson": sd,
            "se_of_replicate_median_pearson": sd / math.sqrt(3),
            "statistical_unit": "independently selected target subset",
            "plotted_statistic": (
                "mean of replicate median Pearson R +/- SE across 3 replicates"
            ),
        })
    return output


def write_tsv(path, rows):
    with path.open("x", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--probe-root", type=Path)
    parser.add_argument("--outdir", type=Path, required=True)
    args = parser.parse_args()
    if args.outdir.exists():
        raise FileExistsError(f"refusing existing output: {args.outdir}")
    rows = validate(args.root, args.registry)
    if args.probe_root is not None:
        rows.extend(validate_probes(args.probe_root, args.registry))
        rows.sort(key=lambda row: (
            row["model_type"], row["subset_size"], row["replicate"]
        ))
    aggregates = aggregate(rows)
    args.outdir.mkdir(parents=True)
    write_tsv(args.outdir / "subset_cell_metrics.tsv", rows)
    write_tsv(args.outdir / "subset_aggregate_metrics.tsv", aggregates)
    (args.outdir / "completion_manifest.json").write_text(json.dumps({
        "record_type": "frozen_preprocessing_subset_finetune_completion",
        "all_tasks_complete": len(rows) == (42 if args.probe_root else 21),
        "complete_task_count": len(rows),
        "expected_task_count": 42 if args.probe_root else 21,
        "fine_tune_amp_mode": "bf16",
        "dataset_id": "dataset_403c3e65774b1253",
        "cells": rows,
    }, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "all_tasks_complete": len(rows) == (42 if args.probe_root else 21),
        "complete_task_count": len(rows),
        "aggregate_rows": len(aggregates),
        "outdir": str(args.outdir.resolve()),
    }, indent=2))


if __name__ == "__main__":
    main()

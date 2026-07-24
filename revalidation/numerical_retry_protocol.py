#!/usr/bin/env python3
"""Classify numerical attempts and audit accepted subset cells."""

import argparse
import json
from pathlib import Path


MIN_RECOVERY_EPOCH = 10


def classify(summary):
    status = summary.get("status")
    event = summary.get("event") or {}
    checkpoint = summary.get("checkpoint") or {}
    termination_epoch = event.get(
        "epoch_one_based", summary.get("termination_epoch_one_based")
    )
    result = {
        "attempt_status": "failed",
        "termination_epoch_one_based": termination_epoch,
        "termination_reason": summary.get("reason", "unknown"),
        "best_checkpoint_epoch_one_based": checkpoint.get(
            "checkpoint_epoch_one_based"
        ),
        "best_validation_poisson_nll": checkpoint.get("validation_poisson_nll"),
        "checkpoint_sha256": checkpoint.get("sha256"),
        "acceptable": False,
    }
    if status == "clean_complete":
        checkpoint = summary.get("checkpoint") or {}
        result.update({
            "attempt_status": "clean_pass",
            "termination_reason": summary.get("reason", "normal_completion"),
            "best_checkpoint_epoch_one_based": checkpoint.get(
                "checkpoint_epoch_one_based"
            ),
            "best_validation_poisson_nll": checkpoint.get(
                "validation_poisson_nll"
            ),
            "checkpoint_sha256": checkpoint.get("sha256"),
            "acceptable": bool(checkpoint.get("sha256")),
        })
    elif status == "recovered_from_nonfinite":
        if termination_epoch is not None and termination_epoch < MIN_RECOVERY_EPOCH:
            result.update({
                "attempt_status": "failed_early_nonfinite",
                "termination_reason": "nonfinite_before_epoch_10",
            })
        else:
            result.update({
                "attempt_status": "recovered_pass",
                "termination_reason": "nonfinite_at_or_after_epoch_10",
                "acceptable": (
                    termination_epoch is not None
                    and termination_epoch >= MIN_RECOVERY_EPOCH
                    and bool(checkpoint.get("sha256"))
                    and checkpoint.get("strict_load", {}).get("succeeded") is True
                ),
            })
    elif summary.get("reason") == "nonfinite_detected":
        result.update({
            "attempt_status": (
                "failed_early_nonfinite"
                if termination_epoch is not None
                and termination_epoch < MIN_RECOVERY_EPOCH
                else "failed"
            ),
            "termination_reason": (
                "nonfinite_before_epoch_10"
                if termination_epoch is not None
                and termination_epoch < MIN_RECOVERY_EPOCH
                else "nonfinite_without_valid_checkpoint"
            ),
        })
    return result


def audit(root):
    findings = []
    for classification in sorted(root.glob(
        "tair10_targets_*_rep*/finetuned/pilot_or_cell_classification.tsv"
    )):
        values = {}
        for line in classification.read_text().splitlines():
            key, _, value = line.partition("\t")
            values[key] = value
        if values.get("classification") != "recovered_pass":
            continue
        summary_path = classification.parent / "training_summary.json"
        if not summary_path.is_file():
            continue
        summary = json.loads(summary_path.read_text())
        result = classify(summary)
        checkpoint_epoch = result["best_checkpoint_epoch_one_based"]
        termination_epoch = result["termination_epoch_one_based"]
        if (
            termination_epoch is not None
            and termination_epoch < MIN_RECOVERY_EPOCH
            and checkpoint_epoch is not None
            and checkpoint_epoch < MIN_RECOVERY_EPOCH
        ):
            cell = classification.parent.parent.name
            per_assay = int(cell.split("_")[2])
            replicate = int(cell.rsplit("rep", 1)[1])
            task_id = [1, 2, 4, 8, 16, 32, 64].index(per_assay) * 3 + replicate - 1
            findings.append({
                "cell": cell,
                "task_id": task_id,
                "termination_epoch_one_based": termination_epoch,
                "checkpoint_epoch_one_based": checkpoint_epoch,
                "checkpoint_sha256": result["checkpoint_sha256"],
                "action": "force_rerun",
            })
    return findings


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    classify_parser = sub.add_parser("classify")
    classify_parser.add_argument("summary", type=Path)
    audit_parser = sub.add_parser("audit")
    audit_parser.add_argument("root", type=Path)
    args = parser.parse_args()
    if args.command == "classify":
        output = classify(json.loads(args.summary.read_text()))
    else:
        output = {
            "root": str(args.root.resolve()),
            "minimum_recovery_epoch": MIN_RECOVERY_EPOCH,
            "force_rerun": audit(args.root),
        }
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

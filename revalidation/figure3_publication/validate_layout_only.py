#!/usr/bin/env python3
"""Verify that a Figure 3 layout revision preserves every scientific artifact."""
import argparse
import hashlib
import json
from pathlib import Path


SCIENTIFIC_FILES = (
    "EVALUATION_SUMMARY.json",
    "Fig3b_window_correlations.tsv",
    "TARGET_VALIDATION.json",
    "all_pairwise_previous_vs_new.tsv",
    "best_per_target_previous_vs_new.json",
    "fig3a_group_summaries.tsv",
    "fig3b_previous_vs_new.tsv",
    "fig3c_all_values.tsv",
    "fig3c_previous_vs_new.tsv",
    "observed_bigwig_provenance.json",
    "threshold_selection_provenance.json",
)


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            value.update(block)
    return value.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--before", required=True, type=Path)
    parser.add_argument("--after", required=True, type=Path)
    args = parser.parse_args()
    results = {}
    for name in SCIENTIFIC_FILES:
        before, after = args.before / name, args.after / name
        if not before.is_file() or not after.is_file():
            raise SystemExit(f"missing scientific artifact: {name}")
        before_hash, after_hash = digest(before), digest(after)
        if before_hash != after_hash:
            raise SystemExit(f"scientific artifact changed during layout revision: {name}")
        results[name] = before_hash
    report = {
        "status": "passed",
        "scientific_artifacts_identical": True,
        "files": results,
    }
    (args.after / "LAYOUT_ONLY_SCIENTIFIC_AUDIT.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

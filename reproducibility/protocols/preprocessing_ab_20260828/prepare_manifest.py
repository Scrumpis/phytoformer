#!/usr/bin/env python3
"""Create the noncanonical sum x1, assay-soft-clipped target manifest."""

import argparse
import csv
from pathlib import Path


THRESHOLDS = {"ATAC": "256", "CHIP": "608", "CAGE": "64"}
OUTPUT_FIELDS = [
    "index", "genome", "identifier", "file", "clip_soft", "scale",
    "sum_stat", "description",
]


def assay(row):
    prefix = row["description"].split(":", 1)[0].upper()
    if prefix not in THRESHOLDS:
        raise ValueError(f"unknown assay prefix for {row['identifier']}: {prefix!r}")
    return prefix


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(f"refusing to overwrite {args.output}")
    with args.source.open(newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    if len(rows) != 176 or [int(row["index"]) for row in rows] != list(range(176)):
        raise ValueError("source must contain exactly ordered indices 0..175")
    if len({row["identifier"] for row in rows}) != 176:
        raise ValueError("source identifiers are not unique")
    if len({row["file"] for row in rows}) != 176:
        raise ValueError("source BigWig paths are not unique")
    counts = {name: 0 for name in THRESHOLDS}
    output = []
    for row in rows:
        name = assay(row)
        counts[name] += 1
        output.append({
            "index": row["index"], "genome": row["genome"],
            "identifier": row["identifier"], "file": row["file"],
            "clip_soft": THRESHOLDS[name], "scale": "1",
            "sum_stat": "sum", "description": row["description"],
        })
    if counts != {"ATAC": 64, "CHIP": 109, "CAGE": 3}:
        raise ValueError(f"unexpected assay counts: {counts}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_FIELDS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(output)
    print(f"wrote {len(output)} rows to {args.output}")
    print(f"assay counts: {counts}")


if __name__ == "__main__":
    main()

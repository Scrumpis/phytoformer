#!/usr/bin/env python3
"""Resolve an ordered subset target table to parent zero-based indices."""

import argparse
import csv
import json
from pathlib import Path


def read_rows(path):
    with Path(path).open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def resolve(parent_path, selected_path):
    parent = read_rows(parent_path)
    selected = read_rows(selected_path)
    parent_map = {row["identifier"]: index for index, row in enumerate(parent)}
    if len(parent_map) != len(parent):
        raise ValueError("Parent identifiers are not unique")
    identifiers = [row["identifier"] for row in selected]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError("Selected identifiers are not unique")
    missing = [value for value in identifiers if value not in parent_map]
    if missing:
        raise ValueError(f"Selected identifiers absent from parent: {missing}")
    indices = [parent_map[value] for value in identifiers]
    for selected_row, parent_index in zip(selected, indices):
        parent_row = parent[parent_index]
        if selected_row["description"] != parent_row["description"]:
            raise ValueError(
                f"Description mismatch for {selected_row['identifier']}"
            )
    return indices


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--parent", required=True)
    parser.add_argument("--selected", required=True)
    parser.add_argument("--format", choices=("csv", "json"), default="csv")
    args = parser.parse_args()
    indices = resolve(args.parent, args.selected)
    print(
        ",".join(map(str, indices))
        if args.format == "csv" else json.dumps(indices)
    )


if __name__ == "__main__":
    main()

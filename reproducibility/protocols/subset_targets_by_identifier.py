#!/usr/bin/env python3
"""Create new nested assay-balanced subsets using stable target identifiers."""

import argparse
import csv
import hashlib
import json
import random
from pathlib import Path


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_targets(path):
    with path.open(newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        rows = list(reader)
        fields = reader.fieldnames
    identifiers = [row["identifier"] for row in rows]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError("Target identifiers must be unique")
    return fields, rows


def assay(row):
    return row["description"].split(":", 1)[0].strip().upper()


def make_ladders(rows, sizes, seed, replicates):
    if not sizes or any(size <= 0 for size in sizes):
        raise ValueError("Subset sizes must be positive")
    sizes = sorted(set(sizes))
    pools = {name: [row for row in rows if assay(row) == name] for name in ("ATAC", "CHIP")}
    maximum = max(sizes)
    for name, pool in pools.items():
        if len(pool) < maximum:
            raise ValueError(f"Need {maximum} {name} tracks; found {len(pool)}")
    ladders = []
    for replicate in range(1, replicates + 1):
        rng = random.Random(seed + replicate - 1)
        orders = {}
        for name, pool in pools.items():
            order = list(pool)
            rng.shuffle(order)
            orders[name] = order[:maximum]
        ladders.append((replicate, orders))
    return sizes, ladders


def write_subset(path, fields, selected):
    if len(selected) != len({row["identifier"] for row in selected}):
        raise RuntimeError("Selection contains duplicate identifiers")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for new_index, row in enumerate(selected):
            output = dict(row)
            output["index"] = str(new_index)
            writer.writerow(output)


def generate(parent, outdir, sizes, seed=43, replicates=3, prefix="tair10_targets"):
    fields, rows = read_targets(parent)
    sizes, ladders = make_ladders(rows, sizes, seed, replicates)
    manifest = {
        "schema_version": 1,
        "selection_unit": "stable_target_identifier",
        "sampling": "without_replacement_nested_within_replicate",
        "parent_target_table": str(parent.resolve()),
        "parent_target_table_sha256": sha256(parent),
        "seed": seed,
        "replicates": replicates,
        "sizes_per_assay": sizes,
        "subsets": [],
    }
    for replicate, orders in ladders:
        previous = {"ATAC": set(), "CHIP": set()}
        for size in sizes:
            chosen = {name: orders[name][:size] for name in ("ATAC", "CHIP")}
            current = {name: {row["identifier"] for row in chosen[name]} for name in chosen}
            if not all(previous[name] <= current[name] for name in previous):
                raise RuntimeError("Nested subset contract violated")
            selected = chosen["ATAC"] + chosen["CHIP"]
            if len(chosen["ATAC"]) != size or len(chosen["CHIP"]) != size or len(selected) != 2 * size:
                raise RuntimeError(f"Requested {size}+{size}, produced {len(chosen['ATAC'])}+{len(chosen['CHIP'])}")
            filename = f"{prefix}_{size}_rep{replicate}.txt"
            write_subset(outdir / filename, fields, selected)
            manifest["subsets"].append({
                "file": filename, "replicate": replicate, "requested_per_assay": size,
                "produced_total": len(selected),
                "ATAC_identifiers": [row["identifier"] for row in chosen["ATAC"]],
                "CHIP_identifiers": [row["identifier"] for row in chosen["CHIP"]],
            })
            previous = current
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("targets", type=Path)
    parser.add_argument("--outdir", type=Path, required=True)
    parser.add_argument("--sizes", default="1,2,4,8,16,32,64")
    parser.add_argument("--seed", type=int, default=43)
    parser.add_argument("--replicates", type=int, default=3)
    parser.add_argument("--prefix", default="tair10_targets")
    args = parser.parse_args()
    sizes = [int(value) for value in args.sizes.split(",") if value.strip()]
    manifest = generate(args.targets, args.outdir, sizes, args.seed, args.replicates, args.prefix)
    print(json.dumps({"subsets_written": len(manifest["subsets"]), "manifest": str(args.outdir / "manifest.json")}))


if __name__ == "__main__":
    main()

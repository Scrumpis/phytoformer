#!/usr/bin/env python3
"""Migrate curated descriptions into a generated sum-x1 target candidate."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path


ACCESSION_RE = re.compile(r"(?:SRR|ERR|DRR)\d+", re.IGNORECASE)
SCHEMA = ["index", "genome", "identifier", "file", "clip", "scale", "sum_stat", "description"]


def read_tsv(path: Path):
    with path.open(newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if reader.fieldnames != SCHEMA:
            raise ValueError(f"unexpected target schema in {path}: {reader.fieldnames}")
        return list(reader)


def accessions_from_text(*values):
    return frozenset(x.upper() for value in values for x in ACCESSION_RE.findall(str(value)))


def sha256(path: Path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(16 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def write_tsv(path, fieldnames, rows):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, delimiter="\t", fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--generated", required=True, type=Path)
    parser.add_argument("--curated-old", required=True, type=Path)
    parser.add_argument("--runtime-old", required=True, type=Path)
    parser.add_argument("--replicate-provenance", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    generated = read_tsv(args.generated)
    curated = read_tsv(args.curated_old)
    runtime = read_tsv(args.runtime_old)
    with args.replicate_provenance.open(newline="") as handle:
        replicate_rows = list(csv.DictReader(handle, delimiter="\t"))
    group_accessions = defaultdict(set)
    for row in replicate_rows:
        group_accessions[row["final_target"]].update(accessions_from_text(row["replicate"]))

    def identity(row):
        direct = accessions_from_text(row["identifier"], row["file"])
        full = frozenset(group_accessions.get(row["identifier"], direct))
        if not full:
            raise ValueError(f"no accession identity for {row['identifier']}")
        return full

    old_by_accessions = defaultdict(list)
    for row in curated:
        old_by_accessions[identity(row)].append(row)
    if any(len(rows) != 1 for rows in old_by_accessions.values()):
        raise ValueError("curated manifest has ambiguous accession sets")
    runtime_by_accessions = defaultdict(list)
    for row in runtime:
        runtime_by_accessions[identity(row)].append(row)
    if set(runtime_by_accessions) != set(old_by_accessions) or any(len(rows) != 1 for rows in runtime_by_accessions.values()):
        raise ValueError("runtime and curated manifests do not contain the same unique accession identities")
    stable_fields = ["index", "genome", "identifier", "file", "clip", "scale", "sum_stat"]
    for key, rows in old_by_accessions.items():
        if any(rows[0][field] != runtime_by_accessions[key][0][field] for field in stable_fields):
            raise ValueError(f"runtime/curated scientific fields differ for {sorted(key)}")

    migrated = []
    mappings = []
    validations = []
    used_old = Counter()
    for new in generated:
        new_acc = identity(new)
        matches = old_by_accessions.get(new_acc, [])
        if len(matches) != 1:
            raise ValueError(f"new target {new['identifier']} has {len(matches)} curated matches")
        old = matches[0]
        used_old[old["identifier"]] += 1
        final = dict(new)
        final["description"] = old["description"]
        migrated.append(final)
        mappings.append({
            "new_index": new["index"],
            "new_identifier": new["identifier"],
            "new_accessions": ",".join(sorted(new_acc)),
            "old_index": old["index"],
            "old_identifier": old["identifier"],
            "old_accessions": ",".join(sorted(identity(old))),
            "match_method": "exact_full_constituent_accession_set",
            "description_match_status": "copied_exactly" if final["description"] == old["description"] else "changed",
        })
        status = {"identifier": new["identifier"], "matched_by": "exact_full_constituent_accession_set"}
        for field in SCHEMA:
            status[f"{field}_changed"] = str(new[field] != old[field]).lower() if field != "description" else str(final[field] != old[field]).lower()
            status[f"old_{field}"] = old[field]
            status[f"new_{field}"] = final[field]
        validations.append(status)

    if len(migrated) != len(curated) or set(used_old) != {r["identifier"] for r in curated} or any(v != 1 for v in used_old.values()):
        raise ValueError("old/new mapping is not one-to-one and onto")
    if len({r["index"] for r in migrated}) != len(migrated):
        raise ValueError("duplicate generated indices")
    if sorted(int(r["index"]) for r in migrated) != list(range(len(migrated))):
        raise ValueError("missing/non-contiguous generated indices")
    if any(r["scale"] != "1" or r["sum_stat"] != "sum" for r in migrated):
        raise ValueError("candidate violates sum x1 representation")

    final_path = args.output_dir / "targets_sum_scale1.with_curated_descriptions.txt"
    write_tsv(final_path, SCHEMA, migrated)
    write_tsv(args.output_dir / "description_mapping.tsv", list(mappings[0]), mappings)
    write_tsv(args.output_dir / "targets_validation.tsv", list(validations[0]), validations)
    summary = {
        "row_count": len(migrated),
        "old_row_count": len(curated),
        "runtime_old_row_count": len(runtime),
        "exact_description_copies": sum(r["description_match_status"] == "copied_exactly" for r in mappings),
        "ambiguous": 0,
        "missing": 0,
        "changed_descriptions": sum(r["description_match_status"] != "copied_exactly" for r in mappings),
        "same_index_and_identity": sum(r["new_index"] == r["old_index"] for r in mappings),
        "index_changes": sum(r["new_index"] != r["old_index"] for r in mappings),
        "identifiers_preserved": sum(r["new_identifier"] == r["old_identifier"] for r in mappings),
        "runtime_and_curated_stable_fields_identical": True,
        "missing_indices": [],
        "duplicated_indices": [],
        "unexpected_new_accession_sets": 0,
        "unexpected_missing_accession_sets": 0,
        "hashes": {str(p.resolve()): sha256(p) for p in [args.curated_old, args.runtime_old, args.generated, final_path]},
        "command": sys.argv,
    }
    (args.output_dir / "validation_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

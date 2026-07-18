"""Coordinate-derived sequence filtering for TFRecord evaluation."""

import csv
import hashlib
from pathlib import Path


def file_sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_sequence_bed(path):
    rows = []
    with Path(path).open() as handle:
        for sequence_id, line in enumerate(handle):
            if not line.strip() or line.startswith("#"):
                continue
            chrom, start, end, split = line.split()[:4]
            rows.append({"sequence_id": sequence_id, "chrom": chrom, "start": int(start), "end": int(end), "split": split})
    return rows


def read_id_list(path):
    ids = []
    with Path(path).open(newline="") as handle:
        first = handle.readline()
        handle.seek(0)
        if "sequence_id" in first.strip().split("\t"):
            for row in csv.DictReader(handle, delimiter="\t"):
                ids.append(int(row["sequence_id"]))
        else:
            for line in handle:
                value = line.strip().split("\t", 1)[0]
                if value and not value.startswith("#"):
                    ids.append(int(value))
    if len(ids) != len(set(ids)):
        raise ValueError(f"Duplicate sequence identifier in {path}")
    return ids


def resolve_selection(rows, split, include_path=None, exclude_path=None):
    if include_path and exclude_path:
        raise ValueError("Use either an inclusion list or an exclusion list, not both")
    split_ids = [row["sequence_id"] for row in rows if row["split"] == split]
    known = set(split_ids)
    requested = read_id_list(include_path or exclude_path) if (include_path or exclude_path) else []
    unknown = sorted(set(requested) - known)
    if unknown:
        raise ValueError(f"Unknown sequence identifiers for split {split}: {unknown}")
    selected = set(requested) if include_path else known - set(requested)
    if not include_path and not exclude_path:
        selected = known
    return {
        "split": split,
        "all_ids": split_ids,
        "included_ids": [value for value in split_ids if value in selected],
        "excluded_ids": [value for value in split_ids if value not in selected],
        "include_path": str(include_path) if include_path else None,
        "exclude_path": str(exclude_path) if exclude_path else None,
        "list_sha256": file_sha256(include_path or exclude_path) if (include_path or exclude_path) else None,
    }


def filter_pairs(sequence_ids, pairs, included_ids):
    """Pure helper used by tests and stream adapters."""
    if len(sequence_ids) != len(pairs):
        raise ValueError("Sequence identifiers and predictions have different lengths")
    included = set(included_ids)
    return [(sid, pair) for sid, pair in zip(sequence_ids, pairs) if sid in included]

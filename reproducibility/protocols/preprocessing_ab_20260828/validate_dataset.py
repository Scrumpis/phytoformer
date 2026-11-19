#!/usr/bin/env python3
"""Fail-closed validation for the isolated preprocessing A/B dataset."""

import argparse
import csv
import glob
import hashlib
import json
from collections import Counter
from pathlib import Path

REFERENCE_SEQUENCE_SHA = "ddacc644a52006574df2d0182c13079e28d15b76b5721b9b37151c816fd682a0"
EXPECTED_STATS = {"num_targets": 176, "seq_length": 196608, "seq_1hot": True,
                  "pool_width": 128, "crop_bp": 40960, "target_length": 896,
                  "train_seqs": 473, "valid_seqs": 46, "test_seqs": 46}


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_manifest(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def read_bed(path):
    rows = []
    with path.open() as handle:
        for number, line in enumerate(handle, 1):
            fields = line.rstrip("\n").split("\t")
            if len(fields) < 4:
                raise ValueError(f"{path}:{number}: expected >=4 fields")
            rows.append((fields[0], int(fields[1]), int(fields[2]), fields[3]))
    return rows


def overlap_counts(rows, context=40960):
    splits = ("train", "valid", "test")
    expanded = {s: [(c, max(0, a-context), b+context) for c,a,b,x in rows if x == s] for s in splits}
    counts = {}
    for i, left in enumerate(splits):
        for right in splits[i:]:
            n = 0
            for ai, a in enumerate(expanded[left]):
                candidates = expanded[right][ai+1:] if left == right else expanded[right]
                n += sum(a[0] == b[0] and max(a[1], b[1]) < min(a[2], b[2]) for b in candidates)
            counts[f"{left}-{right}"] = n
    return counts


def validate_manifest(source, generated):
    old, new = read_manifest(source), read_manifest(generated)
    if len(old) != 176 or len(new) != 176:
        raise ValueError("both manifests must contain 176 tracks")
    stable = ("index", "genome", "identifier", "file", "description")
    for index, (a, b) in enumerate(zip(old, new)):
        if any(a[field] != b[field] for field in stable):
            raise ValueError(f"identity/order mismatch at row {index}")
        prefix = b["description"].split(":", 1)[0].upper()
        expected = {"ATAC": "256", "CHIP": "608", "CAGE": "64"}[prefix]
        if b.get("clip_soft") != expected or b.get("scale") != "1" or b.get("sum_stat") != "sum":
            raise ValueError(f"target settings mismatch at row {index}")
    if "clip" in new[0]:
        raise ValueError("hard clip column must not be present")


def validate_records(root, rows, fasta_path):
    try:
        import numpy as np
        from tfrecord.reader import tfrecord_loader
    except ImportError as error:
        raise RuntimeError("--records requires the enformer environment (numpy, tfrecord)") from error
    fasta = {}
    chrom, pieces = None, []
    with fasta_path.open() as handle:
        for line in handle:
            if line.startswith(">"):
                if chrom is not None:
                    fasta[chrom] = "".join(pieces).upper()
                chrom, pieces = line[1:].split()[0], []
            else:
                pieces.append(line.strip())
    if chrom is not None:
        fasta[chrom] = "".join(pieces).upper()
    encoding = np.full(256, 4, dtype=np.uint8)
    for base, code in ((b"A", 0), (b"C", 1), (b"G", 2), (b"T", 3)):
        encoding[base[0]] = code
    description = {"sequence": "byte", "target": "byte"}
    observed = {}
    for split in ("train", "valid", "test"):
        paths = sorted(glob.glob(str(root / "tfrecords" / f"{split}-*.tfr")))
        records = []
        for path in paths:
            records.extend(tfrecord_loader(path, None, description, compression_type="gzip"))
        expected = sum(row[3] == split for row in rows)
        if len(records) != expected:
            raise ValueError(f"{split}: {len(records)} TFRecord examples != {expected}")
        split_rows = [row for row in rows if row[3] == split]
        for i, (record, (chrom, start, end, _)) in enumerate(zip(records, split_rows)):
            sequence = np.frombuffer(record["sequence"], dtype=np.uint8)
            target = np.frombuffer(record["target"], dtype=np.float16)
            if sequence.size != 196608 or target.size != 896 * 176 or not np.isfinite(target).all():
                raise ValueError(f"{split} record {i}: invalid geometry or nonfinite target")
            left, right = start - 40960, end + 40960
            clipped_left, clipped_right = max(0, left), min(len(fasta[chrom]), right)
            expected_sequence = np.full(196608, 4, dtype=np.uint8)
            encoded = encoding[np.frombuffer(
                fasta[chrom][clipped_left:clipped_right].encode(), dtype=np.uint8
            )]
            destination = max(0, -left)
            expected_sequence[destination:destination + encoded.size] = encoded
            if not np.array_equal(sequence, expected_sequence):
                raise ValueError(f"{split} record {i}: sequence/order differs from sequences.bed")
        observed[split] = len(records)
    return observed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reference-root", type=Path, required=True)
    parser.add_argument("--data-root", type=Path, required=True)
    parser.add_argument("--source-manifest", type=Path, required=True)
    parser.add_argument("--candidate-manifest", type=Path, required=True)
    parser.add_argument("--records", action="store_true")
    parser.add_argument("--windows-only", action="store_true")
    parser.add_argument("--fasta", type=Path)
    args = parser.parse_args()
    reference_bed = args.reference_root / "sequences.bed"
    candidate_bed = args.data_root / "sequences.bed"
    if sha256(reference_bed) != REFERENCE_SEQUENCE_SHA:
        raise ValueError("reference sequences.bed checksum mismatch")
    if candidate_bed.read_bytes() != reference_bed.read_bytes():
        raise ValueError("new sequences.bed is not byte-identical to corrected reference")
    rows = read_bed(candidate_bed)
    counts = Counter(row[3] for row in rows)
    if dict(counts) != {"train": 473, "valid": 46, "test": 46}:
        raise ValueError(f"split counts mismatch: {dict(counts)}")
    if len(set(rows)) != len(rows):
        raise ValueError("duplicate BED windows detected")
    overlaps = overlap_counts(rows)
    if any(overlaps.values()):
        raise ValueError(f"full-input overlaps detected: {overlaps}")
    validate_manifest(args.source_manifest, args.candidate_manifest)
    if not args.windows_only and (args.data_root / "targets.txt").exists():
        if (args.data_root / "targets.txt").read_bytes() != args.candidate_manifest.read_bytes():
            raise ValueError("runtime targets.txt differs from candidate manifest")
    stats = None
    if not args.windows_only and (args.data_root / "statistics.json").exists():
        stats = json.loads((args.data_root / "statistics.json").read_text())
        if stats != EXPECTED_STATS:
            raise ValueError(f"statistics mismatch: {stats}")
    if args.records and args.fasta is None:
        raise ValueError("--records requires --fasta")
    record_counts = validate_records(args.data_root, rows, args.fasta) if args.records else None
    print("LEAKAGE VALIDATION")
    print(f"train-valid overlapping input windows: {overlaps['train-valid']}")
    print(f"train-test overlapping input windows: {overlaps['train-test']}")
    print(f"valid-test overlapping input windows: {overlaps['valid-test']}")
    print("duplicate windows across folds: 0")
    print("window identities vs previous no-overlap dataset: MATCH")
    print("STATUS: PASS")
    print(json.dumps({"split_counts": dict(counts), "all_overlap_counts": overlaps,
                      "statistics": stats, "record_counts": record_counts}, sort_keys=True))


if __name__ == "__main__":
    main()

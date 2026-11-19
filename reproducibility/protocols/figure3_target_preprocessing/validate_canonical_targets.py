#!/usr/bin/env python3
"""Fail-closed validation of canonical A. lyrata targets and derived BigWigs."""
import argparse
import csv
import glob
import hashlib
import json
from collections import Counter
from pathlib import Path

import h5py
import numpy as np
import pyBigWig
from tfrecord.reader import tfrecord_loader

from preprocess.scripts.filter_split_input_overlaps import (
    fasta_lengths, read_windows, overlap_count, SPLITS,
)
from zero_shot.eval_zero_shot import _build_maps, bw_binned_vector_abs


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dataset", required=True, type=Path)
    p.add_argument("--fasta", required=True, type=Path)
    p.add_argument("--observed-manifest", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    args = p.parse_args()
    lengths = fasta_lengths(args.fasta)
    windows = read_windows(args.dataset / "sequences.bed", lengths)
    counts = Counter(w.split for w in windows)
    overlaps = {
        f"{a}-{b}": overlap_count(windows, a, b, lengths, 40960)
        for i, a in enumerate(SPLITS) for b in SPLITS[i:]
    }
    if any(overlaps.values()):
        raise ValueError(f"input overlaps remain: {overlaps}")
    stats = json.loads((args.dataset / "statistics.json").read_text())
    expected_stats = {
        "num_targets": 2, "seq_length": 196608, "seq_1hot": True,
        "pool_width": 128, "crop_bp": 40960, "target_length": 896,
        "train_seqs": counts["train"], "valid_seqs": counts["valid"],
        "test_seqs": counts["test"],
    }
    if stats != expected_stats:
        raise ValueError(f"statistics mismatch: {stats}")
    with (args.dataset / "targets.txt").open() as handle:
        targets = list(csv.DictReader(handle, delimiter="\t"))
    if len(targets) != 2 or any(
        row["sum_stat"] != "sum" or row["scale"] != "1" or
        row["clip_soft"] != "192" for row in targets
    ):
        raise ValueError("target transform contract failed")
    with args.observed_manifest.open() as handle:
        observed = list(csv.DictReader(handle, delimiter="\t"))
    if [x["identifier"] for x in targets] != [x["identifier"] for x in observed]:
        raise ValueError("observed target identity/order mismatch")

    h5_arrays = []
    derived_arrays = []
    regions = [(w.chrom, w.start, w.end) for w in windows]
    for index, row in enumerate(observed):
        with h5py.File(args.dataset / f"seqs_cov/{index}.h5") as handle:
            h5_values = handle["targets"][:]
        bw = pyBigWig.open(row["file"])
        raw_map, _ = _build_maps(bw)
        derived = bw_binned_vector_abs(bw, raw_map, regions, 128, "mean").reshape(len(windows), 896)
        bw.close()
        if not np.array_equal(h5_values, derived.astype(np.float16)):
            delta = np.max(np.abs(h5_values.astype(np.float32) - derived.astype(np.float32)))
            raise ValueError(f"derived BigWig != canonical coverage target {index}; max delta {delta}")
        h5_arrays.append(h5_values)
        derived_arrays.append(derived)

    description = {"sequence": "byte", "target": "byte"}
    split_rows = {split: [w for w in windows if w.split == split] for split in SPLITS}
    offset = {"train": 0, "valid": counts["train"], "test": counts["train"] + counts["valid"]}
    record_counts = {}
    for split in SPLITS:
        records = []
        for path in sorted(glob.glob(str(args.dataset / f"tfrecords/{split}-*.tfr"))):
            records.extend(tfrecord_loader(path, None, description, compression_type="gzip"))
        if len(records) != counts[split]:
            raise ValueError(f"{split} record count mismatch")
        for i, record in enumerate(records):
            target = np.frombuffer(record["target"], dtype=np.float16).reshape(896, 2)
            source_i = offset[split] + i
            expected = np.stack([array[source_i] for array in h5_arrays], axis=1)
            if not np.array_equal(target, expected):
                raise ValueError(f"{split} TFRecord target mismatch at record {i}")
        record_counts[split] = len(records)
    report = {
        "status": "passed", "split_counts": dict(counts),
        "full_input_overlap_counts": overlaps, "statistics": stats,
        "record_counts": record_counts, "target_identifiers": [x["identifier"] for x in targets],
        "target_semantics": {"aggregation": "sum", "scale": 1, "clip_soft": 192},
        "derived_bigwigs_equal_tfr_coverage_float16": True,
        "hashes": {
            "fasta": sha256(args.fasta), "sequences_bed": sha256(args.dataset / "sequences.bed"),
            "targets": sha256(args.dataset / "targets.txt"),
            **{Path(x["file"]).name: sha256(x["file"]) for x in observed},
        },
    }
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

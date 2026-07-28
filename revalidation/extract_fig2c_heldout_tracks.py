#!/usr/bin/env python3
"""Extract Figure 2C fine-tuned tracks from held-out evaluation arrays."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np


EXPECTED_EXAMPLES = 46
EXPECTED_BINS = 896
BIN_BP = 128
TRACKS = {
    "ATAC": "SRR12362023_avg4",
    "CAGE": "SRR10881981_avg3",
    "ChIP": "SRR31357470_avg2",
}


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--evaluation-npz", required=True)
    parser.add_argument("--sequences-bed", required=True)
    parser.add_argument("--targets", required=True)
    parser.add_argument("--chromosome", default="Chr4")
    parser.add_argument("--region-start", type=int, default=14_310_000)
    parser.add_argument("--region-end", type=int, default=14_325_000)
    parser.add_argument("--output-tsv", required=True)
    parser.add_argument("--provenance-json", required=True)
    return parser.parse_args()


def main():
    args = parse_args()
    npz_path = Path(args.evaluation_npz).resolve()
    bed_path = Path(args.sequences_bed).resolve()
    targets_path = Path(args.targets).resolve()
    output_path = Path(args.output_tsv).resolve()
    provenance_path = Path(args.provenance_json).resolve()
    for path in (output_path, provenance_path):
        if path.exists():
            raise FileExistsError(f"Refusing to overwrite existing output: {path}")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if provenance_path.parent != output_path.parent:
        provenance_path.parent.mkdir(parents=True, exist_ok=True)

    test_windows = []
    with bed_path.open() as handle:
        for source_line, line in enumerate(handle, start=1):
            fields = line.rstrip("\n").split("\t")
            if len(fields) < 4 or fields[3] != "test":
                continue
            test_windows.append({
                "chromosome": fields[0],
                "start": int(fields[1]),
                "end": int(fields[2]),
                "source_line": source_line,
            })
    if len(test_windows) != EXPECTED_EXAMPLES:
        raise ValueError(
            f"Found {len(test_windows)} test windows, expected {EXPECTED_EXAMPLES}"
        )
    containing = [
        (index, window) for index, window in enumerate(test_windows)
        if window["chromosome"] == args.chromosome
        and window["start"] <= args.region_start
        and window["end"] >= args.region_end
    ]
    if len(containing) != 1:
        raise ValueError(f"Expected one containing test window, found {containing}")
    example_index, window = containing[0]
    if window["end"] - window["start"] != EXPECTED_BINS * BIN_BP:
        raise ValueError("Containing test window has unexpected target geometry")

    with targets_path.open(newline="") as handle:
        targets = list(csv.DictReader(handle, delimiter="\t"))
    indices = [int(row["index"]) for row in targets]
    if indices != list(range(len(targets))):
        raise ValueError("Target indices are not contiguous and ordered from zero")
    by_identifier = {row["identifier"]: row for row in targets}
    if len(by_identifier) != len(targets):
        raise ValueError("Target identifiers are not unique")
    missing = sorted(set(TRACKS.values()) - set(by_identifier))
    if missing:
        raise ValueError(f"Figure 2C target identifiers are missing: {missing}")

    with np.load(npz_path) as arrays:
        if set(arrays.files) != {"predictions", "targets"}:
            raise ValueError(f"Unexpected evaluation arrays: {arrays.files}")
        predictions = arrays["predictions"]
        observed = arrays["targets"]
        expected_shape = (EXPECTED_EXAMPLES, EXPECTED_BINS, len(targets))
        if predictions.shape != expected_shape or observed.shape != expected_shape:
            raise ValueError(
                f"Evaluation shapes {predictions.shape}/{observed.shape}, "
                f"expected {expected_shape}"
            )
        if predictions.dtype != np.float32 or observed.dtype != np.float32:
            raise ValueError("Evaluation predictions and targets must be float32")
        if not np.isfinite(predictions).all() or (predictions < 0).any():
            raise ValueError("Evaluation predictions are nonfinite or negative")

        rows = []
        for assay, identifier in TRACKS.items():
            target_index = int(by_identifier[identifier]["index"])
            values = predictions[example_index, :, target_index]
            for bin_index, value in enumerate(values):
                rows.append({
                    "assay": assay,
                    "identifier": identifier,
                    "target_index_zero_based": target_index,
                    "test_example_index_zero_based": example_index,
                    "chromosome": window["chromosome"],
                    "start": window["start"] + bin_index * BIN_BP,
                    "end": window["start"] + (bin_index + 1) * BIN_BP - 1,
                    "score": float(value),
                })

    fieldnames = list(rows[0])
    temporary = output_path.with_name(output_path.name + ".tmp")
    with temporary.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(output_path)

    provenance = {
        "record_type": "figure_2c_heldout_track_extraction",
        "evaluation_npz": str(npz_path),
        "evaluation_npz_sha256": sha256(npz_path),
        "sequences_bed": str(bed_path),
        "sequences_bed_sha256": sha256(bed_path),
        "targets": str(targets_path),
        "targets_sha256": sha256(targets_path),
        "output_tsv": str(output_path),
        "output_tsv_sha256": sha256(output_path),
        "test_example_index_zero_based": example_index,
        "test_window": window,
        "display_region": {
            "chromosome": args.chromosome,
            "start": args.region_start,
            "end": args.region_end,
        },
        "bin_bp": BIN_BP,
        "tracks": [
            {
                "assay": assay,
                "identifier": identifier,
                "target_index_zero_based": int(by_identifier[identifier]["index"]),
            }
            for assay, identifier in TRACKS.items()
        ],
    }
    temporary = provenance_path.with_name(provenance_path.name + ".tmp")
    temporary.write_text(json.dumps(provenance, indent=2) + "\n")
    temporary.replace(provenance_path)
    print(f"Wrote {output_path}")
    print(f"Wrote {provenance_path}")


if __name__ == "__main__":
    main()

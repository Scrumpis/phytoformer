#!/usr/bin/env python3
"""Apply the canonical training-only soft-clip procedure to A. lyrata."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from reproducibility.protocols.determine_softclip_thresholds import (
    PRIMARY_METHOD, extract_track, positive_log_fence, round32, diagnostics,
)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--metadata", required=True, type=Path)
    p.add_argument("--sequences", required=True, type=Path)
    p.add_argument("--output-dir", required=True, type=Path)
    args = p.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=False)
    metadata = pd.read_csv(args.metadata, sep="\t")
    windows = pd.read_csv(
        args.sequences, sep="\t", header=None,
        names=["chrom", "start", "end", "split"]
    )
    train = windows[windows.split.eq("train")].reset_index(drop=True)
    if not len(train) or set(windows.split) != {"train", "valid", "test"}:
        raise ValueError("invalid split manifest")
    if not ((train.end - train.start) == 114688).all():
        raise ValueError("target spans must be 114,688 bp")
    payloads = []
    window_rows = list(train[["chrom", "start", "end"]].itertuples(index=False, name=None))
    for i, row in metadata.iterrows():
        if row.sum_stat != "sum" or float(row.scale) != 1:
            raise ValueError("preclip metadata must specify sum and scale 1")
        payloads.append((i, row.file, "sum", 1.0, window_rows, 896))
    arrays = [None] * len(payloads)
    for payload in payloads:
        index, array = extract_track(payload)
        arrays[index] = array
    per_track = []
    for i, row in metadata.iterrows():
        values = arrays[i].ravel()
        threshold = positive_log_fence(values, 3.0)
        per_track.append({
            "track_id": int(row["index"]), "identifier": row.identifier,
            "assay": "CHIP", "n_observations": int(values.size),
            "n_positive": int((values > 0).sum()),
            "primary_candidate_threshold": threshold,
            "input_path": row.file, "scale": 1.0, "pooling": "sum",
        })
    per_track_df = pd.DataFrame(per_track)
    raw = float(np.median(per_track_df.primary_candidate_threshold))
    rounded = round32(raw)
    pooled = np.concatenate([a.ravel() for a in arrays])
    diag = diagnostics(pooled, rounded)
    per_track_df.to_csv(args.output_dir / "per_track_thresholds.tsv", sep="\t", index=False)
    pd.DataFrame([{
        "assay": "CHIP", "number_of_tracks": len(metadata),
        "number_of_training_windows": len(train), "bins_per_window": 896,
        "number_of_training_observations": int(pooled.size),
        "raw_estimated_threshold": raw, "rounded_threshold": rounded,
        "fraction_entering_softclip_region": diag["fraction_entering_softclip"],
        "fraction_signal_mass_above_threshold": diag["fraction_signal_mass_above"],
        "method_used": PRIMARY_METHOD,
        "notes": "positive signal; post-scale/post-128bp-sum; training split only; assay median of track estimates",
    }]).to_csv(args.output_dir / "softclip_thresholds.tsv", sep="\t", index=False)
    final = metadata.copy()
    final.insert(4, "clip_soft", rounded)
    final.to_csv(args.output_dir / "alyrata_targets_sum1_softclip.tsv", sep="\t", index=False)
    provenance = {
        "primary_method": PRIMARY_METHOD,
        "parameters": {"outer_fence_k": 3.0, "rounding_multiple": 32},
        "split": {
            "training_windows": len(train),
            "validation_windows_excluded": int((windows.split == "valid").sum()),
            "test_windows_excluded": int((windows.split == "test").sum()),
            "training_bins_per_track": len(train) * 896,
            "split_sha256": sha256(args.sequences),
        },
        "inputs": {
            "track_metadata": {"path": str(args.metadata.resolve()), "sha256": sha256(args.metadata)},
            "split_definitions": {"path": str(args.sequences.resolve()), "sha256": sha256(args.sequences)},
        },
        "independence": "No model prediction, metric, validation-target, or test-target input is read.",
    }
    (args.output_dir / "threshold_selection_provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    print(json.dumps({"raw_threshold": raw, "rounded_threshold": rounded, "training_windows": len(train)}, indent=2))


if __name__ == "__main__":
    main()

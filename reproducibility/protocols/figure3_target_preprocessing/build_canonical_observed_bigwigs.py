#!/usr/bin/env python3
"""Build full-genome 128-bp observed BigWigs matching canonical TFR targets."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import pyBigWig
import h5py

from reproducibility.protocols.determine_softclip_thresholds import soft_clip


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--targets", required=True, type=Path)
    p.add_argument("--fai", required=True, type=Path)
    p.add_argument("--coverage-dir", required=True, type=Path)
    p.add_argument("--output-dir", required=True, type=Path)
    args = p.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=False)
    with args.targets.open() as handle:
        targets = list(csv.DictReader(handle, delimiter="\t"))
    chroms = []
    with args.fai.open() as handle:
        for line in handle:
            fields = line.split("\t")
            chroms.append((fields[0], int(fields[1])))
    records = []
    for row in targets:
        if row["sum_stat"] != "sum" or float(row["scale"]) != 1:
            raise ValueError("canonical source target must be sum, scale 1")
        threshold = float(row["clip_soft"])
        with h5py.File(args.coverage_dir / f"{row['index']}.h5") as handle:
            # basenji_data_read.py applies its default 0.9999999 quantile cap
            # across the generated sequence matrix and then serializes float16.
            # This is the effective canonical ceiling after those operations.
            extreme_ceiling = float(np.max(handle["targets"][:]))
        source = Path(row["file"])
        output = args.output_dir / f"{row['identifier']}.sum1.softclip{threshold:g}.bin128.bw"
        raw = pyBigWig.open(str(source))
        if raw.chroms() != dict(chroms):
            raise ValueError(f"source geometry mismatch: {source}")
        out = pyBigWig.open(str(output), "w")
        out.addHeader(chroms)
        total_bins = 0
        for chrom, length in chroms:
            # Match basenji_data_read.py exactly: pyBigWig base values are first
            # quantized to float16, promoted to float32, and only then summed.
            # Summing the source BigWig's higher-precision interval values is not
            # numerically equivalent and can change the downstream correlations.
            base_values = raw.values(chrom, 0, length, numpy=True).astype(np.float16)
            if np.isnan(base_values).any():
                raise ValueError(
                    f"uncovered source bases require window-specific Basenji "
                    f"baseline handling and cannot be derived unambiguously: {chrom}"
                )
            complete = length // 128
            values = base_values[:complete * 128].reshape(complete, 128).sum(
                axis=1, dtype=np.float32
            )
            if complete * 128 < length:
                tail = base_values[complete * 128:].sum(dtype=np.float32)
                values = np.concatenate((values, np.asarray([tail], dtype=np.float32)))
            values = soft_clip(values, threshold).astype(np.float64)
            values = np.minimum(values, extreme_ceiling)
            starts = np.arange(values.size, dtype=np.int64) * 128
            ends = np.minimum(starts + 128, length)
            for offset in range(0, values.size, 200000):
                sl = slice(offset, min(offset + 200000, values.size))
                out.addEntries(
                    [chrom] * len(starts[sl]), starts[sl].tolist(),
                    ends=ends[sl].tolist(), values=values[sl].tolist()
                )
            total_bins += values.size
        raw.close()
        out.close()
        records.append({
            "index": row["index"], "genome": row["genome"],
            "identifier": row["identifier"], "file": str(output),
            "sum_stat": "mean", "source_aggregation": "sum", "source_scale": "1",
            "source_clip_soft": row["clip_soft"],
            "representation": "pretransformed_exact_coordinate_128bp_bins",
            "source_value_dtype_before_pooling": "float16",
            "pool_accumulator_dtype": "float32",
            "post_softclip_extreme_clip_quantile": "0.9999999",
            "effective_float16_extreme_ceiling": f"{extreme_ceiling:.17g}",
            "description": row["description"], "source_bigwig": str(source),
            "source_bigwig_sha256": sha256(source), "derived_bigwig_sha256": sha256(output),
            "scaffolds": len(chroms), "bins": total_bins,
        })
    manifest = args.output_dir / "canonical_observed_targets.tsv"
    with manifest.open("x", newline="") as handle:
        writer = csv.DictWriter(handle, delimiter="\t", fieldnames=records[0].keys())
        writer.writeheader(); writer.writerows(records)
    (args.output_dir / "observed_bigwig_provenance.json").write_text(json.dumps({
        "target_manifest": str(args.targets.resolve()),
        "target_manifest_sha256": sha256(args.targets),
        "fai": str(args.fai.resolve()), "fai_sha256": sha256(args.fai),
        "bin_width": 128, "aggregation_before_clip": "sum", "scale": 1,
        "source_value_dtype_before_pooling": "float16",
        "pool_accumulator_dtype": "float32",
        "post_softclip_extreme_clip_quantile": 0.9999999,
        "effective_extreme_ceilings_from_canonical_coverage": {
            record["identifier"]: record["effective_float16_extreme_ceiling"]
            for record in records
        },
        "soft_clip_formula": "T - 1 + sqrt(x - T + 1) for x > T",
        "records": records,
    }, indent=2) + "\n")
    print(manifest)


if __name__ == "__main__":
    main()

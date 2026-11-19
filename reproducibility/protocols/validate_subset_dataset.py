#!/usr/bin/env python3
"""Fail-closed validation of the canonical no-overlap subset data inputs."""

import argparse
import csv
import glob
import hashlib
import json
from collections import Counter
from pathlib import Path


CANONICAL_ROOT = Path(
    "/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/"
    "tair10_targets_no_overlap"
)
FASTA = Path(
    "/mnt/gs21/scratch/john7932/enformer/athaliana/data/"
    "GCF_000001735.4_TAIR10.1_genomic_clean.fa"
)
SUBSET_ROOT = Path(
    "/mnt/gs21/scratch/john7932/enformer/athaliana/evaluation/subsets"
)
EXPECTED_STATISTICS = {
    "num_targets": 176,
    "seq_length": 196608,
    "seq_1hot": True,
    "pool_width": 128,
    "crop_bp": 40960,
    "target_length": 896,
    "train_seqs": 473,
    "valid_seqs": 46,
    "test_seqs": 46,
}
EXPECTED_HASHES = {
    "sequences.bed": "ddacc644a52006574df2d0182c13079e28d15b76b5721b9b37151c816fd682a0",
    "statistics.json": "d56584cf1c28dff4ac283c20a056d86e2c666d40443b6dfcabadf6e5722b09f5",
    "targets.txt": "c7c8e41c54beb6626272133f44244f0bea21aed0ecebbea2985516d638d82543",
    "tfrecords/train-0.tfr": "a21379438c3d11fc41ca8ece8bfe78ac6efa0092dc1bae2b69acbb264db56c7e",
    "tfrecords/train-1.tfr": "396fe8fceef78817526ea7f4ed15baebd8438c73a4f2d1f76d1a3598ebf75276",
    "tfrecords/valid-0.tfr": "efe5586e78eea51d916b68e66b704fd84a2ea4c08e883519967e86741a053ae8",
    "tfrecords/test-0.tfr": "1a6db237ee589ef6e2e0cd15096de521c728e5027fc0c64b7de81bc23b61be8a",
}
EXPECTED_FASTA_SHA256 = "6d1af248f5361fadac8d177fc33bb907314596defccad4e317b75704f312ea60"
EXPECTED_SUBSET_HASHES = {
    "tair10_targets_1_rep1.txt": "1adcc57f427d5dbf895e61545d800c1d197aad298dff6fc8eaf7d7870a371b89",
    "tair10_targets_1_rep2.txt": "5a144a812a8e8ae855a561d6ca40c4a26e7cde72074448a7481d76afb7d912ec",
    "tair10_targets_1_rep3.txt": "0fee29c6e361963c67fad479e196fa68cad674d0d70e611165b56ef022bb6124",
    "tair10_targets_2_rep1.txt": "3559ef5d85ece72718b782f6117e1301ef78386ad57e13ee43e03b7d5261915d",
    "tair10_targets_2_rep2.txt": "de3f168b6ceb6cc186f2e5821f42fd75f1578a82b1eace7a583a67d22bb2110d",
    "tair10_targets_2_rep3.txt": "e21482175d8590c0e8ea351a82e46af74b7a88cb3c00381039a1899eed881253",
    "tair10_targets_4_rep1.txt": "a584c6404074782e108d69e19e578b3bfe69fe1d2a23ed8244092006ede56040",
    "tair10_targets_4_rep2.txt": "1be865e6e7633b6a6d493058f5dc32e05d059f4061b4f9a81b366a73135235fa",
    "tair10_targets_4_rep3.txt": "bb0d7eb130ec97ef203ff97f652c9b2b626b42ef5b2ccd44e77501c18509c3cb",
    "tair10_targets_8_rep1.txt": "46a5bf9921f778c1e78aa18ac2a70da27c17cd6c97f8b7e69229d8efdab3052d",
    "tair10_targets_8_rep2.txt": "25c20440ca54f71bd056dd8b038dfcaa0b5e905e27375bc716fb3ea12833156f",
    "tair10_targets_8_rep3.txt": "f01b82ffb9594d2065621ae34c08c4929a80e8b7d778f579c9a75f6fecc4caaf",
    "tair10_targets_16_rep1.txt": "b14c3f71c7859aaad8ac0cba935d68c20284837e6e18e5119173eaa16bcf25e4",
    "tair10_targets_16_rep2.txt": "db85e65fe849b466a564319aa2c272c5386c3dddfa5098459af9ef6a219e28e0",
    "tair10_targets_16_rep3.txt": "252e18da26edd2799ff3a6c0d785ebb270d07cc89e70086dde96a81660897787",
    "tair10_targets_32_rep1.txt": "23d010fe9b492d1edce407c76c3257a6916ff3a41c5b5f6393296895ab3535fa",
    "tair10_targets_32_rep2.txt": "6a188838bb387928b4f862a0b26c3c2322caab6c4161c8e325a0002450cd1727",
    "tair10_targets_32_rep3.txt": "c061ae1ea5c53b12829f27a89ea5710f137ab6aadce6afea9e3ba05ae52038f2",
    "tair10_targets_64_rep1.txt": "a5da6b63652c7ca81cf123e25d7ed9109b5c79e6a685157712e44680e8827ecc",
    "tair10_targets_64_rep2.txt": "0580180414d07987d63dc5f7382aad8439fe8404fa5cb580aa1f21e30c7ec14d",
    "tair10_targets_64_rep3.txt": "4ef6a37fc889c08dc3275b783b370273dcc6041eb7ac37cd11dd86e460f8e32d",
}


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_tsv(path):
    with path.open() as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def read_bed(path):
    rows = []
    with path.open() as handle:
        for line_number, line in enumerate(handle, 1):
            fields = line.rstrip("\n").split("\t")
            if len(fields) < 4:
                raise ValueError(f"{path}:{line_number}: expected four columns")
            rows.append((fields[0], int(fields[1]), int(fields[2]), fields[3]))
    return rows


def overlap_counts(rows, context=40960):
    counts = {}
    splits = ("train", "valid", "test")
    expanded = {
        split: [(c, max(0, s - context), e + context) for c, s, e, x in rows if x == split]
        for split in splits
    }
    for left_index, left in enumerate(splits):
        for right in splits[left_index:]:
            count = 0
            for i, a in enumerate(expanded[left]):
                candidates = expanded[right][i + 1 :] if left == right else expanded[right]
                for b in candidates:
                    if a[0] == b[0] and max(a[1], b[1]) < min(a[2], b[2]):
                        count += 1
            counts[f"{left}-{right}"] = count
    return counts


def resolve_indices(parent_rows, subset_rows):
    by_identifier = {row["identifier"]: (index, row) for index, row in enumerate(parent_rows)}
    if len(by_identifier) != len(parent_rows):
        raise ValueError("canonical target identifiers are not unique")
    indices = []
    for row in subset_rows:
        if row["identifier"] not in by_identifier:
            raise ValueError(f"missing target identifier {row['identifier']}")
        index, parent = by_identifier[row["identifier"]]
        for field in ("genome", "identifier", "file", "clip", "scale", "sum_stat", "description"):
            if row[field] != parent[field]:
                raise ValueError(f"target metadata mismatch for {row['identifier']} field {field}")
        indices.append(index)
    if len(indices) != len(set(indices)):
        raise ValueError("duplicate selected target index")
    return indices


def validate_records(root, rows, fasta_path):
    try:
        import numpy as np
        from tfrecord.reader import tfrecord_loader
    except ImportError as error:
        raise RuntimeError("--check-records requires numpy and tfrecord") from error

    fasta = {}
    chrom = None
    pieces = []
    with fasta_path.open() as handle:
        for line in handle:
            if line.startswith(">"):
                if chrom is not None:
                    fasta[chrom] = "".join(pieces).upper()
                chrom = line[1:].split()[0]
                pieces = []
            else:
                pieces.append(line.strip())
    if chrom is not None:
        fasta[chrom] = "".join(pieces).upper()
    encoding = np.full(256, 4, dtype=np.uint8)
    for base, code in ((b"A", 0), (b"C", 1), (b"G", 2), (b"T", 3)):
        encoding[base[0]] = code
    description = {"sequence": "byte", "target": "byte"}
    observed_counts = {}
    for split in ("train", "valid", "test"):
        expected = [row for row in rows if row[3] == split]
        observed = []
        for path_text in sorted(glob.glob(str(root / "tfrecords" / f"{split}-*.tfr"))):
            observed.extend(
                tfrecord_loader(path_text, None, description, compression_type="gzip")
            )
        if len(observed) != len(expected):
            raise ValueError(f"{split} TFRecord count {len(observed)} != BED count {len(expected)}")
        for index, (record, (chrom, start, end, _)) in enumerate(zip(observed, expected)):
            sequence = np.frombuffer(record["sequence"], dtype=np.uint8)
            left, right = start - 40960, end + 40960
            clipped_left, clipped_right = max(0, left), min(len(fasta[chrom]), right)
            expected_sequence = np.full(196608, 4, dtype=np.uint8)
            encoded = encoding[
                np.frombuffer(
                    fasta[chrom][clipped_left:clipped_right].encode(), dtype=np.uint8
                )
            ]
            destination = max(0, -left)
            expected_sequence[destination : destination + encoded.size] = encoded
            if not np.array_equal(sequence, expected_sequence):
                raise ValueError(f"{split} record {index} sequence/order differs from sequences.bed")
            target = np.frombuffer(record["target"], dtype=np.float16)
            if target.size != 896 * 176 or not np.isfinite(target).all():
                raise ValueError(f"{split} record {index} has invalid target geometry/values")
        observed_counts[split] = len(observed)
    return observed_counts


def iter_records(root, split):
    from tfrecord.reader import tfrecord_loader

    description = {"sequence": "byte", "target": "byte"}
    for path_text in sorted(glob.glob(str(root / "tfrecords" / f"{split}-*.tfr"))):
        yield from tfrecord_loader(
            path_text, None, description, compression_type="gzip"
        )


def audit_legacy_subsets(canonical_root, subset_root, canonical_rows, parent):
    """Prove how the archived per-subset TFRecords relate to canonical data."""
    import numpy as np

    legacy_root = canonical_root.parent / "tair10_targets"
    legacy_rows = read_bed(legacy_root / "sequences.bed")
    legacy_counts = Counter(row[3] for row in legacy_rows)
    if dict(legacy_counts) != {"train": 492, "valid": 47, "test": 46}:
        raise ValueError("unexpected legacy split counts")
    canonical_records = {}
    for split in ("train", "valid", "test"):
        coordinates = [row[:3] for row in canonical_rows if row[3] == split]
        records = list(iter_records(canonical_root, split))
        canonical_records.update(
            {
                (split, coordinate): (record["sequence"], record["target"])
                for coordinate, record in zip(coordinates, records)
            }
        )
    shared_examples = 0
    compared_target_values = 0
    target_mismatch_examples = 0
    target_mismatch_values = 0
    maximum_target_absolute_difference = 0.0
    for filename in EXPECTED_SUBSET_HASHES:
        subset_dir = subset_root / filename.removesuffix(".txt")
        if (subset_dir / "targets.txt").read_bytes() != (
            subset_root / filename
        ).read_bytes():
            raise ValueError(f"original Figure 2 target selection differs: {subset_dir}")
        if (subset_dir / "sequences.bed").read_bytes() != (
            legacy_root / "sequences.bed"
        ).read_bytes():
            raise ValueError(f"legacy subset coordinate manifest differs: {subset_dir}")
        selected_rows = read_tsv(subset_root / filename)
        indices = resolve_indices(parent, selected_rows)
        stats = json.loads((subset_dir / "statistics.json").read_text())
        expected_stats = {
            **EXPECTED_STATISTICS,
            "num_targets": len(indices),
            "train_seqs": 492,
            "valid_seqs": 47,
        }
        if stats != expected_stats:
            raise ValueError(f"legacy subset statistics mismatch: {subset_dir}")
        for split in ("train", "valid", "test"):
            coordinates = [row[:3] for row in legacy_rows if row[3] == split]
            records = list(iter_records(subset_dir, split))
            if len(records) != len(coordinates):
                raise ValueError(f"legacy subset TFRecord count mismatch: {subset_dir}")
            for coordinate, record in zip(coordinates, records):
                canonical = canonical_records.get((split, coordinate))
                if canonical is None:
                    continue
                canonical_sequence, canonical_target_bytes = canonical
                if record["sequence"] != canonical_sequence:
                    raise ValueError(f"shared sequence differs: {subset_dir} {coordinate}")
                canonical_target = np.frombuffer(
                    canonical_target_bytes, dtype=np.float16
                ).reshape(896, 176)[:, indices]
                subset_target = np.frombuffer(
                    record["target"], dtype=np.float16
                ).reshape(896, len(indices))
                unequal = canonical_target != subset_target
                if unequal.any():
                    target_mismatch_examples += 1
                    target_mismatch_values += int(unequal.sum())
                    maximum_target_absolute_difference = max(
                        maximum_target_absolute_difference,
                        float(
                            np.max(
                                np.abs(
                                    canonical_target.astype(np.float32)
                                    - subset_target.astype(np.float32)
                                )
                            )
                        ),
                    )
                shared_examples += 1
                compared_target_values += subset_target.size
    return {
        "legacy_root": str(legacy_root),
        "legacy_split_counts": dict(legacy_counts),
        "legacy_subset_manifests_identical_to_legacy": 21,
        "shared_record_comparisons": shared_examples,
        "shared_target_values_compared": compared_target_values,
        "shared_sequences_exact": True,
        "shared_selected_targets_exact": target_mismatch_values == 0,
        "target_mismatch_examples": target_mismatch_examples,
        "target_mismatch_values": target_mismatch_values,
        "maximum_target_absolute_difference": maximum_target_absolute_difference,
    }


def validate(data_root, subset_root, expected_data_root, check_records=False):
    data_root = data_root.resolve()
    subset_root = subset_root.resolve()
    if data_root != CANONICAL_ROOT or expected_data_root.resolve() != CANONICAL_ROOT:
        raise ValueError(f"legacy/noncanonical data root rejected: {data_root}")
    for relative, expected in EXPECTED_HASHES.items():
        path = data_root / relative
        if not path.is_file() or sha256(path) != expected:
            raise ValueError(f"canonical input checksum mismatch: {path}")
    statistics = json.loads((data_root / "statistics.json").read_text())
    if statistics != EXPECTED_STATISTICS:
        raise ValueError("statistics.json differs from publication geometry/count contract")
    rows = read_bed(data_root / "sequences.bed")
    if any(end - start != 896 * 128 for _, start, end, _ in rows):
        raise ValueError("target region geometry differs from 896 bins x 128 bp")
    if sha256(FASTA) != EXPECTED_FASTA_SHA256:
        raise ValueError(f"canonical FASTA checksum mismatch: {FASTA}")
    counts = Counter(row[3] for row in rows)
    expected_counts = {"train": 473, "valid": 46, "test": 46}
    if dict(counts) != expected_counts:
        raise ValueError(f"split counts differ: {dict(counts)}")
    overlaps = overlap_counts(rows)
    if any(overlaps.values()):
        raise ValueError(f"full-input overlap detected: {overlaps}")

    parent = read_tsv(data_root / "targets.txt")
    resolved = {}
    for filename, expected_hash in EXPECTED_SUBSET_HASHES.items():
        path = subset_root / filename
        if not path.is_file() or sha256(path) != expected_hash:
            raise ValueError(f"selected-target manifest changed or redrawn: {path}")
        subset = read_tsv(path)
        per_assay = int(filename.split("_")[2])
        if len(subset) != 2 * per_assay:
            raise ValueError(f"wrong target count in {path}")
        descriptions = [row["description"] for row in subset]
        if not all(text.startswith("ATAC:") for text in descriptions[:per_assay]):
            raise ValueError(f"ATAC order/composition mismatch in {path}")
        if not all(text.startswith("CHIP:") for text in descriptions[per_assay:]):
            raise ValueError(f"ChIP order/composition mismatch in {path}")
        resolved[filename] = resolve_indices(parent, subset)
    expected_size_two = {
        "tair10_targets_1_rep1.txt": [105, 32],
        "tair10_targets_1_rep2.txt": [101, 102],
        "tair10_targets_1_rep3.txt": [39, 38],
    }
    for filename, indices in expected_size_two.items():
        if resolved[filename] != indices:
            raise ValueError(f"size-2 selection changed for {filename}")
    record_counts = validate_records(data_root, rows, FASTA) if check_records else None
    return {
        "canonical_root": str(data_root),
        "split_counts": expected_counts,
        "full_input_overlap_pairs": overlaps,
        "subset_manifests": len(resolved),
        "paired_model_dataset_contract": "same canonical full-width TFRecords and ordered target indices",
        "record_counts": record_counts,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=CANONICAL_ROOT)
    parser.add_argument("--subset-root", type=Path, default=SUBSET_ROOT)
    parser.add_argument("--expected-data-root", type=Path, default=CANONICAL_ROOT)
    parser.add_argument("--check-records", action="store_true")
    parser.add_argument("--audit-legacy-subsets", action="store_true")
    args = parser.parse_args()
    result = validate(
        args.data_root,
        args.subset_root,
        args.expected_data_root,
        args.check_records,
    )
    if args.audit_legacy_subsets:
        result["legacy_subset_audit"] = audit_legacy_subsets(
            args.data_root.resolve(),
            args.subset_root.resolve(),
            read_bed(args.data_root / "sequences.bed"),
            read_tsv(args.data_root / "targets.txt"),
        )
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

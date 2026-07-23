#!/usr/bin/env python3
"""Filter Basenji sequences.bed so full genomic inputs do not overlap.

Intervals are BED0, half-open target regions. Full input footprints are formed
by adding context on both sides and clipping to FASTA chromosome boundaries.
Cross-split priority is test > valid > train. Within each split/chromosome,
maximum-cardinality interval scheduling uses end, start, and source-line order.
"""

import argparse
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Set, Tuple


SPLITS = ("train", "valid", "test")
PAIR_NAMES = (("train", "valid"), ("train", "test"), ("valid", "test"))


@dataclass(frozen=True)
class Window:
    line_number: int
    chrom: str
    start: int
    end: int
    split: str
    fields: Tuple[str, ...]


def fasta_lengths(path: Path) -> Dict[str, int]:
    lengths: Dict[str, int] = {}
    chrom = None
    length = 0
    with path.open() as handle:
        for line_number, line in enumerate(handle, 1):
            if line.startswith(">"):
                if chrom is not None:
                    lengths[chrom] = length
                chrom = line[1:].split()[0]
                if not chrom or chrom in lengths:
                    raise ValueError(
                        f"{path}:{line_number}: empty or duplicate FASTA name"
                    )
                length = 0
            else:
                if chrom is None:
                    raise ValueError(f"{path}:{line_number}: sequence before header")
                length += len(line.strip())
    if chrom is not None:
        lengths[chrom] = length
    if not lengths:
        raise ValueError(f"{path}: no FASTA records")
    return lengths


def read_windows(path: Path, lengths: Dict[str, int]) -> List[Window]:
    windows = []
    with path.open() as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip() or line.startswith("#"):
                raise ValueError(
                    f"{path}:{line_number}: blank/comment lines are not supported"
                )
            fields = tuple(line.rstrip("\n").split("\t"))
            if len(fields) < 4:
                fields = tuple(line.split())
            if len(fields) < 4:
                raise ValueError(f"{path}:{line_number}: expected at least 4 columns")
            chrom, start_text, end_text, split = fields[:4]
            try:
                start, end = int(start_text), int(end_text)
            except ValueError as error:
                raise ValueError(
                    f"{path}:{line_number}: start/end must be integers"
                ) from error
            if chrom not in lengths:
                raise ValueError(
                    f"{path}:{line_number}: chromosome {chrom!r} absent from FASTA"
                )
            if not 0 <= start < end <= lengths[chrom]:
                raise ValueError(
                    f"{path}:{line_number}: invalid BED interval for "
                    f"{chrom} length {lengths[chrom]}"
                )
            if split not in SPLITS:
                raise ValueError(
                    f"{path}:{line_number}: split must be one of {SPLITS}, got {split!r}"
                )
            windows.append(
                Window(line_number, chrom, start, end, split, fields)
            )
    if not windows:
        raise ValueError(f"{path}: no windows")
    return windows


def full_interval(
    window: Window, lengths: Dict[str, int], context: int
) -> Tuple[int, int]:
    return max(0, window.start - context), min(
        lengths[window.chrom], window.end + context
    )


def overlap_pairs(
    left: Iterable[Window],
    right: Iterable[Window],
    lengths: Dict[str, int],
    context: int,
) -> List[Tuple[Window, Window]]:
    pairs = []
    right_by_chrom: Dict[str, List[Window]] = {}
    for window in right:
        right_by_chrom.setdefault(window.chrom, []).append(window)
    for a in left:
        a_start, a_end = full_interval(a, lengths, context)
        for b in right_by_chrom.get(a.chrom, []):
            b_start, b_end = full_interval(b, lengths, context)
            if max(a_start, b_start) < min(a_end, b_end):
                pairs.append((a, b))
    return pairs


def overlap_count(
    windows: Sequence[Window],
    first_split: str,
    second_split: str,
    lengths: Dict[str, int],
    context: int,
) -> int:
    first = [w for w in windows if w.split == first_split]
    second = [w for w in windows if w.split == second_split]
    if first_split == second_split:
        return sum(
            1
            for index, a in enumerate(first)
            for b in first[index + 1 :]
            if a.chrom == b.chrom
            and max(full_interval(a, lengths, context)[0],
                    full_interval(b, lengths, context)[0])
            < min(full_interval(a, lengths, context)[1],
                  full_interval(b, lengths, context)[1])
        )
    return len(overlap_pairs(first, second, lengths, context))


def maximum_nonoverlapping_set(
    windows: Iterable[Window], lengths: Dict[str, int], context: int
) -> Tuple[Set[int], List[Window]]:
    """Return retained source lines and greedy interval-scheduling rejections."""
    retained: Set[int] = set()
    rejected: List[Window] = []
    by_chrom: Dict[str, List[Window]] = {}
    for window in windows:
        by_chrom.setdefault(window.chrom, []).append(window)
    for chrom in sorted(by_chrom):
        ordered = sorted(
            by_chrom[chrom],
            key=lambda window: (
                full_interval(window, lengths, context)[1],
                full_interval(window, lengths, context)[0],
                window.line_number,
            ),
        )
        previous_end = None
        for window in ordered:
            start, end = full_interval(window, lengths, context)
            if previous_end is None or start >= previous_end:
                retained.add(window.line_number)
                previous_end = end
            else:
                rejected.append(window)
    return retained, rejected


def write_bed(path: Path, windows: Iterable[Window]) -> None:
    with path.open("x") as handle:
        for window in windows:
            handle.write("\t".join(window.fields) + "\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sequences", required=True, type=Path)
    parser.add_argument("--fasta", required=True, type=Path)
    parser.add_argument("--outdir", required=True, type=Path)
    parser.add_argument("--context", default=40960, type=int)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.context < 0:
        raise ValueError("--context must be non-negative")
    args.outdir.mkdir(parents=True, exist_ok=True)

    lengths = fasta_lengths(args.fasta)
    windows = read_windows(args.sequences, lengths)
    by_split = {split: [w for w in windows if w.split == split] for split in SPLITS}

    train_valid = overlap_pairs(
        by_split["train"], by_split["valid"], lengths, args.context
    )
    train_test = overlap_pairs(
        by_split["train"], by_split["test"], lengths, args.context
    )
    valid_test = overlap_pairs(
        by_split["valid"], by_split["test"], lengths, args.context
    )
    remove_train: Set[int] = {
        a.line_number for a, _ in train_valid + train_test
    }
    remove_valid: Set[int] = {a.line_number for a, _ in valid_test}
    cross_filtered = [
        w
        for w in windows
        if w.line_number not in remove_train
        and w.line_number not in remove_valid
    ]
    removed_train_cross = [w for w in windows if w.line_number in remove_train]
    removed_valid_cross = [w for w in windows if w.line_number in remove_valid]

    within_retained: Set[int] = set()
    within_rejected: Dict[str, List[Window]] = {}
    for split in SPLITS:
        retained_lines, rejected = maximum_nonoverlapping_set(
            (w for w in cross_filtered if w.split == split), lengths, args.context
        )
        within_retained.update(retained_lines)
        within_rejected[split] = rejected
    if within_rejected["test"]:
        rejected_lines = ", ".join(
            str(window.line_number) for window in within_rejected["test"]
        )
        raise RuntimeError(
            "within-test full-input overlap detected; refusing to remove test "
            f"source line(s): {rejected_lines}"
        )
    filtered = [
        w for w in cross_filtered if w.line_number in within_retained
    ]

    output_paths = (
        args.outdir / "sequences.bed",
        args.outdir / "removed_train_cross_split_windows.bed",
        args.outdir / "removed_valid_cross_split_windows.bed",
        args.outdir / "removed_train_within_split_windows.bed",
        args.outdir / "removed_valid_within_split_windows.bed",
    )
    for path in output_paths:
        if path.exists():
            raise FileExistsError(f"refusing to overwrite existing output: {path}")

    original_counts = Counter(w.split for w in windows)
    final_counts = Counter(w.split for w in filtered)
    print("Original split counts:")
    for split in SPLITS:
        print(f"  {split}: {original_counts[split]}")
    print("Original cross-split full-input overlap pairs:")
    print(f"  train-valid: {len(train_valid)}")
    print(f"  train-test: {len(train_test)}")
    print(f"  valid-test: {len(valid_test)}")
    print("Removed cross-split windows:")
    print(f"  train: {len(removed_train_cross)}")
    print(f"  valid: {len(removed_valid_cross)}")
    print("Removed within-split windows:")
    print(f"  train: {len(within_rejected['train'])}")
    print(f"  valid: {len(within_rejected['valid'])}")
    print(f"  test: {len(within_rejected['test'])}")
    print("Final split counts:")
    for split in SPLITS:
        print(f"  {split}: {final_counts[split]}")

    checks = {}
    for first, second in PAIR_NAMES:
        checks[f"{first}-{second}"] = overlap_count(
            filtered, first, second, lengths, args.context
        )
    for split in SPLITS:
        checks[f"{split}-{split}"] = overlap_count(
            filtered, split, split, lengths, args.context
        )
    print("Final full-input overlap pairs:")
    for name, count in checks.items():
        print(f"  {name}: {count}")
    if any(checks.values()):
        raise RuntimeError(
            "filtered manifest still contains full-input overlaps; no outputs written"
        )
    if final_counts["test"] != original_counts["test"]:
        raise RuntimeError("test priority violated: test count changed")
    write_bed(output_paths[0], filtered)
    write_bed(output_paths[1], removed_train_cross)
    write_bed(output_paths[2], removed_valid_cross)
    write_bed(output_paths[3], within_rejected["train"])
    write_bed(output_paths[4], within_rejected["valid"])


if __name__ == "__main__":
    main()

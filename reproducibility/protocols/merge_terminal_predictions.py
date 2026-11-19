#!/usr/bin/env python3
"""Replace terminal intervals for the canonical Enformer prediction geometry.

Inputs use 196608bp contexts, 896 output bins of 128bp, and 896-bin stride.
The default 14 scaffolds / 5840 new bins describe the frozen A. lyrata manuscript
run, not general model geometry. Explicit count overrides retain this geometry.
Historical run-bound source remains in private provenance; this hardened version
validates input/output safety and does not modify existing scientific artifacts.

Files are staged on the destination filesystem and linked without replacement.
The completion manifest is published last. INCOMPLETE.json or FAILED.json means
the run must not be consumed. Publication is atomic per file, not a single
directory transaction. Failed staging is retained; successful staging is removed.
The filesystem must support hard links (as does the validated HPC environment).
"""

import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import tempfile

import pyBigWig

BIN_BP = 128
INPUT_BP = 196608
OUTPUT_BP = 114688
FLANK_BP = 40960


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_manifest(path):
    with open(path, newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        required = {"index", "genome", "identifier", "file", "sum_stat", "description"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError(f"Unexpected prediction manifest columns in {path}")
        rows = list(reader)
    if not rows:
        raise ValueError(f"Empty prediction manifest: {path}")
    if [int(row["index"]) for row in rows] != list(range(len(rows))):
        raise ValueError(f"Prediction manifest indices are not contiguous: {path}")
    if len({row["identifier"] for row in rows}) != len(rows):
        raise ValueError(f"Duplicate identifiers in {path}")
    return rows


def fresh_output_path(path):
    requested = Path(path)
    if os.path.lexists(requested):
        raise FileExistsError(f"Output directory already exists; use a distinct new path: {requested}")
    resolved = requested.resolve()
    if os.path.lexists(resolved):
        raise FileExistsError(f"Resolved output directory already exists: {resolved}")
    return resolved


def expected_terminal_bounds(chrom_len):
    """Expected half-open replacement region under the fixed manuscript geometry."""
    if chrom_len < INPUT_BP:
        raise ValueError("Terminal overlay requires a complete 196608bp input context")
    last_input = chrom_len - INPUT_BP
    regular_start = (last_input // OUTPUT_BP) * OUTPUT_BP
    aligned_start = (last_input // BIN_BP) * BIN_BP
    if aligned_start == regular_start:
        raise ValueError("No novel terminal bins exist for this chromosome")
    return (regular_start + FLANK_BP + OUTPUT_BP,
            aligned_start + FLANK_BP + OUTPUT_BP)


def merge_chromosome(chrom, chrom_len, old_intervals, terminal):
    """Validate the complete terminal plan and preserve every unaffected interval."""
    old_intervals = [(int(s), int(e), float(v)) for s, e, v in old_intervals]
    if any(not math.isfinite(v) for _, _, v in old_intervals):
        raise ValueError(f"Nonfinite source prediction value on {chrom}")
    if not terminal:
        return old_intervals, []
    terminal = [(int(s), int(e), float(v)) for s, e, v in terminal]
    if any(not math.isfinite(v) for _, _, v in terminal):
        raise ValueError(f"Nonfinite overlay prediction value on {chrom}")
    cutoff, end = expected_terminal_bounds(chrom_len)
    expected = [(s, s + BIN_BP) for s in range(cutoff, end, BIN_BP)]
    coords = [(s, e) for s, e, _ in terminal]
    if coords != expected:
        raise ValueError(f"Overlay is not the complete canonical terminal region on {chrom}: "
                         f"expected [{cutoff}, {end}) on the 128bp grid")
    prefix = []
    old_tail = []
    for start, stop, value in old_intervals:
        if stop <= cutoff:
            prefix.append((start, stop, value))
        elif start < cutoff:
            raise ValueError(f"Source bin crosses terminal seam on {chrom}: {start}-{stop}")
        else:
            old_tail.append((start, stop))
    if not prefix or prefix[-1][1] != cutoff:
        raise ValueError(f"Historical coverage does not meet terminal overlay on {chrom}")
    # An original end-aligned tail is shifted by <128bp. An already aligned tail
    # is also safe to replace. Anything else could discard an unaffected suffix.
    remainder = (chrom_len - INPUT_BP) % BIN_BP
    legacy = [(s + remainder, e + remainder) for s, e in expected]
    if old_tail != expected and old_tail != legacy:
        raise ValueError(f"Source suffix does not match the historical/aligned terminal plan on {chrom}; "
                         "refusing to discard unaffected bins")
    return prefix + terminal, coords


def inspect_track(source, overlay, expected_bins):
    with pyBigWig.open(str(source)) as old_bw, pyBigWig.open(str(overlay)) as overlay_bw:
        header = old_bw.chroms()
        overlay_header = overlay_bw.chroms()
        if not header or not overlay_header:
            raise ValueError("Empty BigWig chromosome header")
        for chrom, length in overlay_header.items():
            if chrom not in header or header[chrom] != length:
                raise ValueError(f"Overlay chromosome header mismatch: {chrom}")
        per_chrom, track_coords = [], {}
        for chrom, length in header.items():
            old = list(old_bw.intervals(chrom) or ())
            tail = list(overlay_bw.intervals(chrom) or ()) if chrom in overlay_header else []
            combined, coords = merge_chromosome(chrom, length, old, tail)
            if any(s < 0 or e <= s or e > length for s, e, _ in combined):
                raise ValueError(f"Invalid merged interval bounds on {chrom}")
            if any(a[1] > b[0] for a, b in zip(combined, combined[1:])):
                raise ValueError(f"Merged intervals overlap or are unsorted on {chrom}")
            per_chrom.append((chrom, combined))
            if coords:
                track_coords[chrom] = coords
        count = sum(len(coords) for coords in track_coords.values())
        if count != expected_bins:
            raise ValueError(f"{source}: expected {expected_bins} terminal bins, observed {count}")
        return header, per_chrom, track_coords


def write_track(path, header, per_chrom):
    with pyBigWig.open(str(path), "w") as output:
        output.addHeader(list(header.items()))
        for chrom, intervals in per_chrom:
            for offset in range(0, len(intervals), 100000):
                block = intervals[offset:offset + 100000]
                output.addEntries([chrom] * len(block), [x[0] for x in block],
                                  ends=[x[1] for x in block], values=[x[2] for x in block])
    with pyBigWig.open(str(path)) as output:
        if output.chroms() != header:
            raise ValueError(f"Written BigWig header differs: {path}")
        for chrom, intervals in per_chrom:
            if list(output.intervals(chrom) or ()) != intervals:
                raise ValueError(f"Written BigWig values/coordinates differ on {chrom}: {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-list", required=True)
    parser.add_argument("--overlay-list", required=True)
    parser.add_argument("--outdir", required=True, help="Distinct new output directory; existing paths are rejected")
    parser.add_argument("--expected-total-bins", type=int, default=5840,
                        help="New bins per track; 5840 is the frozen A. lyrata manuscript expectation")
    parser.add_argument("--expected-chromosomes", type=int, default=14,
                        help="Replaced scaffolds; 14 is manuscript-specific. Geometry remains fixed.")
    args = parser.parse_args()
    if args.expected_total_bins <= 0 or args.expected_chromosomes <= 0:
        raise ValueError("Expected bin and chromosome counts must be positive")
    outdir = fresh_output_path(args.outdir)
    source_list = Path(args.source_list).resolve(strict=True)
    overlay_list = Path(args.overlay_list).resolve(strict=True)
    if source_list == overlay_list:
        raise ValueError("Source and overlay manifests must be distinct")
    manifest_hashes = (sha256(source_list), sha256(overlay_list))
    source_rows, overlay_rows = read_manifest(source_list), read_manifest(overlay_list)
    if len(source_rows) != len(overlay_rows):
        raise ValueError("Source and terminal overlay target counts differ")
    names = [Path(row["file"]).name for row in source_rows]
    if len(set(names)) != len(names):
        raise ValueError("Duplicate input basenames would collide in the output; no files were written")
    inputs = [source_list, overlay_list]
    pairs = []
    for old, overlay in zip(source_rows, overlay_rows):
        for field in ("index", "genome", "identifier", "sum_stat", "description"):
            if old[field] != overlay[field]:
                raise ValueError(f"Target mismatch at index {old['index']}: {field}")
        paths = [Path(row["file"]).resolve(strict=True) for row in (old, overlay)]
        if any(not p.is_file() for p in paths):
            raise ValueError("Both prediction inputs must be regular readable files")
        pairs.append(paths)
        inputs.extend(paths)
    if any(path == outdir or path.is_relative_to(outdir) for path in inputs):
        raise ValueError("Output directory aliases or contains an input path")

    # Preflight every track before creating even a staging directory. Retain only
    # identities/coordinates between passes; do not cache a whole genome per track.
    reference_header = reference_coords = None
    identities = []
    for source, overlay in pairs:
        header, per_chrom, coords = inspect_track(source, overlay, args.expected_total_bins)
        if reference_header is None:
            reference_header, reference_coords = header, coords
        elif header != reference_header or coords != reference_coords:
            raise ValueError("Assembly headers or terminal coordinates differ across tracks")
        identities.append((sha256(source), sha256(overlay)))
        del per_chrom
    if len(reference_coords) != args.expected_chromosomes:
        raise ValueError(f"Expected {args.expected_chromosomes} corrected chromosomes; found {len(reference_coords)}")
    if (sha256(source_list), sha256(overlay_list)) != manifest_hashes:
        raise ValueError("Input manifest changed during preflight")
    report = {"source_list_sha256": manifest_hashes[0], "overlay_list_sha256": manifest_hashes[1],
              "expected_terminal_bins_per_track": args.expected_total_bins, "tracks": [],
              "corrected_chromosomes": sorted(reference_coords),
              "coordinates_per_chromosome": {c: {"first_start": xs[0][0], "last_end": xs[-1][1], "bins": len(xs)}
                                             for c, xs in reference_coords.items()}}
    # Recheck after potentially lengthy preflight. All stages are sibling paths on
    # the same filesystem so hard-link publication is atomic and never overwrites.
    fresh_output_path(outdir)
    outdir.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=f".{outdir.name}.incomplete-", dir=outdir.parent))
    (staging / "predictions").mkdir()
    (staging / "INCOMPLETE.json").write_text(json.dumps({"status": "INCOMPLETE", "destination": str(outdir)}) + "\n")
    reserved = False
    try:
        outputs = []
        for row, (source, overlay), hashes, name in zip(source_rows, pairs, identities, names):
            header, per_chrom, coords = inspect_track(source, overlay, args.expected_total_bins)
            if header != reference_header or coords != reference_coords:
                raise ValueError("Prediction geometry changed after preflight")
            stage_path = staging / "predictions" / name
            write_track(stage_path, header, per_chrom)
            del per_chrom
            if (sha256(source), sha256(overlay)) != hashes:
                raise ValueError("Prediction input bytes changed during merge")
            report["tracks"].append({"index": int(row["index"]), "identifier": row["identifier"],
                                     "source_sha256": hashes[0], "overlay_sha256": hashes[1],
                                     "merged_sha256": sha256(stage_path), "terminal_bins": args.expected_total_bins})
            outputs.append({**row, "file": str(outdir / "predictions" / name)})
        if sha256(source_list) != report["source_list_sha256"] or sha256(overlay_list) != report["overlay_list_sha256"]:
            raise ValueError("Input manifest changed during merge")
        with (staging / "preds_list.tsv").open("x", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(source_rows[0]), delimiter="\t")
            writer.writeheader()
            writer.writerows(outputs)
        with (staging / "merge_report.json").open("x") as handle:
            json.dump(report, handle, indent=2, sort_keys=True, allow_nan=False)
            handle.write("\n")
        # Reserve without replacement. Completion manifest is linked LAST, only
        # after all verified BigWigs/report exist. Failed publication keeps an
        # explicit INCOMPLETE/FAILED marker; never replace any existing entry.
        outdir.mkdir(exist_ok=False)
        reserved = True
        os.link(staging / "INCOMPLETE.json", outdir / "INCOMPLETE.json")
        (outdir / "predictions").mkdir()
        for name in names:
            os.link(staging / "predictions" / name, outdir / "predictions" / name)
        os.link(staging / "merge_report.json", outdir / "merge_report.json")
        os.link(staging / "preds_list.tsv", outdir / "preds_list.tsv")
        (outdir / "INCOMPLETE.json").unlink()
    except Exception as exc:
        failure = json.dumps({"status": "FAILED", "error": str(exc), "staging": str(staging)}) + "\n"
        (staging / "FAILED.json").write_text(failure)
        if reserved:
            with (outdir / "FAILED.json").open("x") as handle:
                handle.write(failure)
        raise
    else:
        shutil.rmtree(staging)  # Only this successful run's transient hard-link staging.


if __name__ == "__main__":
    main()

#!/usr/bin/env python3

import csv
import argparse
import os
import re
import glob
import sys

# === Constants ===
TYPE_PARAMS = {
    # Clip values are provisional and must be recalibrated on this sum x1
    # representation before a generated manifest is used for training.
    "atac-seq":  ("64",  "1", "sum"),
    "cage-seq":  ("384", "1", "sum"),
    "chip-seq":  ("32",  "1", "sum"),
}

# --- Validators ---
def nonneg_int(s):
    try:
        v = int(s)
    except ValueError:
        raise argparse.ArgumentTypeError(f"Must be an integer, got: {s}")
    if v < 0:
        raise argparse.ArgumentTypeError("Must be >= 0")
    return v

# === Args ===
parser = argparse.ArgumentParser(
    description="Generate tair10_targets.txt for basenji_data.py"
)
parser.add_argument(
    "--tsv", required=True,
    help="Input metadata TSV (must include Run, LibraryStrategy, GEO_Title, Track_Label)"
)
parser.add_argument(
    "--out", default="tair10_targets.txt",
    help="Output targets file name"
)

# Legacy options (kept for backward compatibility)
parser.add_argument(
    "--srr_dir", default=".",
    help="[LEGACY] Directory containing SRR subfolders with bigWig files"
)
parser.add_argument(
    "--use_raw_paths", action="store_true",
    help="[LEGACY] Use SRR/<srr>.dedup.bw paths directly (default: srr_dir/<srr>/<srr>.dedup.bw)"
)

# New options (preferred)
parser.add_argument(
    "--bw_dir", default="./averaged_bws",
    help="Directory containing bigWig files (default: ./averaged_bws)"
)
parser.add_argument(
    "--bw_pattern", default="{srr}*.dedup.bw",
    help="Filename pattern in --bw_dir (supports wildcards). Default: '{srr}*.dedup.bw' "
         "→ matches both '{srr}.dedup.bw' and '{srr}_avg*.dedup.bw'."
)

parser.add_argument(
    "--genome-index", type=nonneg_int, default=2,
    help="Genome index integer to write in the 'genome' column (default: 2)"
)
args = parser.parse_args()

# === Helpers ===
AVG_RE = re.compile(r"_avg(\d+)\.dedup\.bw$", re.IGNORECASE)

def clean_title(title):
    return re.sub(r'\b(chip|atac|rep(?:licate)?)\b', '', title, flags=re.IGNORECASE).strip()

def _score_match(path, srr):
    """Higher score = better. Prefer *_avgN.dedup.bw (larger N), else plain, then newer mtime."""
    base = os.path.basename(path)
    m = AVG_RE.search(base)
    if m:
        is_avg = 1
        avg_n = int(m.group(1))
    else:
        # exact plain file gets slight preference over other weird matches
        is_avg = 0
        avg_n = 1 if base == f"{srr}.dedup.bw" else 0
    mtime = os.path.getmtime(path) if os.path.exists(path) else 0
    return (is_avg, avg_n, mtime)

def resolve_bw_path(srr):
    """
    Preferred: search in --bw_dir using --bw_pattern (supports wildcards).
    Fallback (legacy): --use_raw_paths or --srr_dir/<srr>/<srr>.dedup.bw
    Returns absolute realpath or None if not found.
    """
    pattern = args.bw_pattern.format(srr=srr)
    search_glob = os.path.join(args.bw_dir, pattern)
    matches = glob.glob(search_glob)

    if matches:
        # pick best according to avg>plain, highest avgN, newest mtime
        best = max(matches, key=lambda p: _score_match(p, srr))
        if len(matches) > 1:
            # brief note about which one won
            chosen = os.path.basename(best)
            others = ", ".join(sorted(os.path.basename(m) for m in matches if m != best)[:3])
            if others:
                print(f"⚠️  {srr}: multiple matches; using {chosen} (others: {others}{'...' if len(matches) > 4 else ''})",
                      file=sys.stderr)
        return os.path.realpath(best)

    # Legacy fallback
    if args.use_raw_paths:
        candidate = os.path.join(srr, f"{srr}.dedup.bw")
    else:
        candidate = os.path.join(args.srr_dir, srr, f"{srr}.dedup.bw")
    return os.path.realpath(candidate) if os.path.exists(candidate) else None

# === Process ===
rows = []
missing = 0
with open(args.tsv) as f:
    reader = csv.DictReader(f, delimiter="\t")
    for row in reader:
        srr = (row.get("Run") or "").strip()
        if not srr:
            print("⚠️  Skipping row with empty 'Run'", file=sys.stderr)
            continue

        strategy = (row.get("LibraryStrategy") or "").strip().lower()
        if strategy not in TYPE_PARAMS:
            print(f"⚠️  Skipping {srr} with unsupported strategy: {strategy}", file=sys.stderr)
            continue

        bw_path = resolve_bw_path(srr)
        if not bw_path:
            print(
                f"❗ Skipping {srr}: bigWig not found in '{args.bw_dir}' with pattern '{args.bw_pattern}', "
                f"nor in legacy paths.",
                file=sys.stderr
            )
            missing += 1
            continue

        clip, scale, sum_stat = TYPE_PARAMS[strategy]
        cleaned_title = clean_title(row.get("GEO_Title", "unknown"))
        track_label = row.get("Track_Label", "unknown")
        description = f"{strategy.split('-')[0].upper()}:{cleaned_title} {track_label}".strip()

        rows.append({
            "index": len(rows),
            "genome": args.genome_index,
            "identifier": srr,
            "file": bw_path,
            "clip": clip,
            "scale": scale,
            "sum_stat": sum_stat,
            "description": description,
        })

# === Write output ===
with open(args.out, "w", newline="") as out_f:
    writer = csv.DictWriter(out_f, delimiter="\t", fieldnames=[
        "index", "genome", "identifier", "file", "clip", "scale", "sum_stat", "description"
    ])
    writer.writeheader()
    writer.writerows(rows)

print(
    f"✅ Wrote {len(rows)} rows to {args.out} "
    f"(genome_index={args.genome_index}; missing={missing})"
)
print(f"   Searched in --bw_dir={args.bw_dir} with --bw_pattern='{args.bw_pattern}'.")

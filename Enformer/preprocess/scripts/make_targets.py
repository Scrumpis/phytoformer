#!/usr/bin/env python3

import csv
import argparse
import os
import re

# === Constants ===
GENOME_INDEX = 2
TYPE_PARAMS = {
    "atac-seq":  ("64",  "1", "sum"),
    "cage-seq":  ("384", "1", "sum"),
    "chip-seq":  ("32",  "2", "mean"),
}

# === Args ===
parser = argparse.ArgumentParser(description="Generate tair10_targets.txt for basenji_data.py")
parser.add_argument("--tsv", required=True, help="Input metadata TSV (must include Run, LibraryStrategy, GEO_Title, Track_Label)")
parser.add_argument("--out", default="tair10_targets.txt", help="Output targets file name")
parser.add_argument("--srr_dir", default=".", help="Directory containing SRR folders with bigWig files")
parser.add_argument("--use_raw_paths", action="store_true", help="Use SRR/<srr>.dedup.bw paths directly (default is to use srr_dir/<srr>/<srr>.dedup.bw)")
args = parser.parse_args()

# === Clean GEO_Title for description ===
def clean_title(title):
    return re.sub(r'\b(chip|atac|rep(licate)?)\b', '', title, flags=re.IGNORECASE).strip()

# === Process ===
rows = []
with open(args.tsv) as f:
    reader = csv.DictReader(f, delimiter="\t")
    for row in reader:
        srr = row.get("Run")
        strategy = row.get("LibraryStrategy", "").strip().lower()

        if strategy not in TYPE_PARAMS:
            print(f"⚠️ Skipping {srr} with unsupported strategy: {strategy}")
            continue

        clip, scale, sum_stat = TYPE_PARAMS[strategy]

        cleaned_title = clean_title(row.get("GEO_Title", "unknown"))
        track_label = row.get("Track_Label", "unknown")
        description = f"{strategy.split('-')[0].upper()}:{cleaned_title} {track_label}".strip()

        if args.use_raw_paths:
            bw_path = f"{srr}/{srr}.dedup.bw"
        else:
            bw_path = os.path.join(args.srr_dir, srr, f"{srr}.dedup.bw")

        rows.append({
            "index": len(rows),
            "genome": GENOME_INDEX,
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

print(f"✅ Wrote {len(rows)} rows to {args.out}")

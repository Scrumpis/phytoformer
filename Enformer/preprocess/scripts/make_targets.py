#!/usr/bin/env python3

import csv
import argparse

# python3 make_targets.py --tsv filtered_metadata_trim.tsv

# === Constants ===
GENOME_INDEX = 2
TYPE_PARAMS = {
    "atac-seq":  ("64",  "1", "sum"),
    "cage-seq":  ("384", "1", "sum"),
    "chip-seq":  ("32",  "2", "mean"),
}

# === Args ===
parser = argparse.ArgumentParser(description="Generate tair10_targets.txt for basenji_data.py")
parser.add_argument("--tsv", required=True, help="Input metadata TSV (must include Run and LibraryStrategy columns)")
parser.add_argument("--out", default="tair10_targets.txt", help="Output targets file name")
args = parser.parse_args()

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
        description = f"{strategy.split('-')[0].upper()}:{row.get('GEO_Title', 'unknown')[:30]}"

        rows.append({
            "index": len(rows),
            "genome": GENOME_INDEX,
            "identifier": srr,
            "file": f"{srr}/{srr}.dedup.bw",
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

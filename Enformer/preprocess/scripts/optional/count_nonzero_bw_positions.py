#!/usr/bin/env python3

# singularity exec ../../singularity/basenji-preprocess.sif python3 ../../scripts/count_nonzero_bw_positions.py --bw SRR31357441_avg2.dedup.bw
# Can use tsv input too like other scripts

import pyBigWig
import os
import argparse
import pandas as pd
import sys

def count_nonzero_vals(bw_path):
    count = 0
    with pyBigWig.open(bw_path) as bw:
        for chrom in bw.chroms().keys():
            try:
                values = bw.values(chrom, 0, bw.chroms()[chrom])
                count += sum(1 for v in values if v is not None and v > 0)
            except RuntimeError:
                print(f"[WARNING] Skipping {chrom} in {bw_path} due to fetch error.")
    return count

def process_tsv(tsv, bw_dir):
    df = pd.read_csv(tsv, sep="\t")
    srr_ids = df['Run'].unique()

    results = {}
    for srr in srr_ids:
        bw_path = os.path.join(bw_dir, srr, f"{srr}.dedup.bw")
        if not os.path.isfile(bw_path):
            print(f"[WARNING] Missing: {bw_path}")
            continue
        try:
            count = count_nonzero_vals(bw_path)
            results[srr] = count
        except Exception as e:
            print(f"[ERROR] Failed to read {bw_path}: {e}")
    return results

def process_single_bw(bw_path):
    if not os.path.isfile(bw_path):
        print(f"[ERROR] File not found: {bw_path}")
        return {}
    try:
        count = count_nonzero_vals(bw_path)
        name = os.path.basename(bw_path)
        return {name: count}
    except Exception as e:
        print(f"[ERROR] Failed to read {bw_path}: {e}")
        return {}

def output_results(results, out_file):
    if out_file:
        with open(out_file, "w") as out:
            for name, count in sorted(results.items()):
                out.write(f"{name}\t{count}\n")
        print(f"[INFO] Output written to: {out_file}")
    else:
        for name, count in sorted(results.items()):
            print(f"{name}: {count:,} non-zero positions")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Count non-zero positions in bigWig files.")

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--tsv", help="TSV file with a 'Run' column of SRR IDs")
    group.add_argument("--bw", help="Path to a single .bw or .dedup.bw file")

    parser.add_argument("--dir", help="Base directory with SRR subdirectories (required with --tsv)")
    parser.add_argument("--out", help="Optional output file to save the non-zero count per SRR")

    args = parser.parse_args()

    if args.tsv:
        if not args.dir:
            print("[ERROR] --dir must be provided when using --tsv")
            sys.exit(1)
        results = process_tsv(args.tsv, args.dir)
    else:
        results = process_single_bw(args.bw)

    output_results(results, args.out)

#!/usr/bin/env python3

# singularity exec ../../singularity/basenji-preprocess.sif python3 ../../scripts/check_bw_chrs_v2.py --bw SRR31357441_avg2.dedup.bw
# singularity exec ../singularity/basenji-preprocess.sif python3 ../scripts/check_bw_chrs.py --tsv replicate_groups_to_curate_strats.tsv --dir ../preprocess/ --out chroms_per_bw.tsv

import pyBigWig
import os
import argparse
import pandas as pd
import sys

def list_chroms(bw_path):
    with pyBigWig.open(bw_path) as bw:
        return list(bw.chroms().keys())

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
            chroms = list_chroms(bw_path)
            results[srr] = chroms
        except Exception as e:
            print(f"[ERROR] Failed to read {bw_path}: {e}")
    return results

def process_single_bw(bw_path):
    if not os.path.isfile(bw_path):
        print(f"[ERROR] File not found: {bw_path}")
        return {}
    try:
        chroms = list_chroms(bw_path)
        name = os.path.basename(bw_path)
        return {name: chroms}
    except Exception as e:
        print(f"[ERROR] Failed to read {bw_path}: {e}")
        return {}

def output_results(results, out_file):
    if out_file:
        with open(out_file, "w") as out:
            for name, chroms in sorted(results.items()):
                out.write(f"{name}\t{','.join(chroms)}\n")
        print(f"[INFO] Output written to: {out_file}")
    else:
        for name, chroms in sorted(results.items()):
            print(f"{name}: {', '.join(chroms)}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="List chromosomes in bigWig files.")

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--tsv", help="TSV file with a 'Run' column of SRR IDs")
    group.add_argument("--bw", help="Path to a single .bw or .dedup.bw file")

    parser.add_argument("--dir", help="Base directory with SRR subdirectories (required with --tsv)")
    parser.add_argument("--out", help="Optional output file to save the chromosome list")

    args = parser.parse_args()

    if args.tsv:
        if not args.dir:
            print("[ERROR] --dir must be provided when using --tsv")
            sys.exit(1)
        results = process_tsv(args.tsv, args.dir)
    else:
        results = process_single_bw(args.bw)

    output_results(results, args.out)

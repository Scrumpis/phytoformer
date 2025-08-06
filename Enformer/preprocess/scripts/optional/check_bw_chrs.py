#!/usr/bin/env python3

# Check to see which chrs are present in each bw using an input tsv.
# Usage: singularity exec ../singularity/basenji-preprocess.sif python3 ../scripts/check_bw_chrs.py --tsv replicate_groups_to_curate_strats.tsv --dir ../preprocess/ --out chroms_per_bw.tsv

import pyBigWig
import os
import argparse
import pandas as pd

def list_chroms(bw_path):
    with pyBigWig.open(bw_path) as bw:
        return list(bw.chroms().keys())

def main(tsv, bw_dir, out_file=None):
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

    # Output
    if out_file:
        with open(out_file, "w") as out:
            for srr, chroms in sorted(results.items()):
                out.write(f"{srr}\t{','.join(chroms)}\n")
        print(f"[INFO] Output written to: {out_file}")
    else:
        for srr, chroms in sorted(results.items()):
            print(f"{srr}: {', '.join(chroms)}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="List chromosomes in .dedup.bw files for SRRs in a TSV.")
    parser.add_argument("--tsv", required=True, help="TSV file with a 'Run' column of SRR IDs")
    parser.add_argument("--dir", required=True, help="Directory containing SRR subdirs with .dedup.bw files")
    parser.add_argument("--out", help="Optional output file to save the chromosome list per SRR")
    args = parser.parse_args()

    main(args.tsv, args.dir, args.out)

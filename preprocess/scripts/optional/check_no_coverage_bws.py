#!/usr/bin/env python3

# Prints to a file chrs with no coverage in each SRR in the given tsv input
# Usage: singularity exec ../singularity/basenji-preprocess.sif python3 ../scripts/check_no_coverage_bws.py --tsv replicate_groups_to_curate_strats.tsv --dir ../preprocess/ --out zero_cov_chrs.tsv

import pyBigWig
import os
import argparse
import pandas as pd

def get_zero_cov_chroms(bw_path):
    zero_cov = []
    with pyBigWig.open(bw_path) as bw:
        for chrom in bw.chroms().keys():
            total = bw.stats(chrom, type='sum')[0]  # returns a list with one value
            if total is None or total == 0:
                zero_cov.append(chrom)
    return zero_cov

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
            zero_cov = get_zero_cov_chroms(bw_path)
            if zero_cov:
                results[srr] = zero_cov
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
    parser = argparse.ArgumentParser(description="List chromosomes with zero total coverage per SRR in a .dedup.bw file.")
    parser.add_argument("--tsv", required=True, help="TSV file with a 'Run' column of SRR IDs")
    parser.add_argument("--dir", required=True, help="Directory containing SRR subdirs with .dedup.bw files")
    parser.add_argument("--out", help="Optional output file to save results")
    args = parser.parse_args()

    main(args.tsv, args.dir, args.out)

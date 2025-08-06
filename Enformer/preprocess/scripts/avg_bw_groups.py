#!/usr/bin/env python3

import os
import sys
import pandas as pd
import numpy as np
import subprocess
from pathlib import Path
import argparse
import pyBigWig

def average_bigwigs(group_df, group_id, srr_dir, output_dir):
    srr_ids = group_df['Run'].tolist()
    first_srr = srr_ids[0]
    bw_paths = [os.path.join(srr_dir, srr, f"{srr}.dedup.bw") for srr in srr_ids]

    # Open all bigWigs
    bws = [pyBigWig.open(p) for p in bw_paths]

    # Get header from first
    header = bws[0].chroms()
    chroms = list(header.keys())

    out_path = os.path.join(output_dir, f"{first_srr}.dedup.avg{len(bws)}.bw")
    bw_out = pyBigWig.open(out_path, "w")
    bw_out.addHeader(list(header.items()))

    # Process each chromosome
    for chrom in chroms:
        chrom_len = header[chrom]
        # Use a step size (e.g., 256 or 512) to avoid memory bloat
        step = 1024
        for start in range(0, chrom_len, step):
            end = min(start + step, chrom_len)


            values = []
            skip_block = False

            for bw in bws:
                vals = bw.values(chrom, start, end, np=True, missing=0.0)
                values.append(vals)

            avg = sum(values) / len(values)

            # Find non-zero entries to avoid writing empty blocks
            nonzero = (avg > 0)
            if nonzero.any():
                starts = start + nonzero.nonzero()[0]
                ends = starts + 1  # single-base resolution
                scores = avg[nonzero]

                bw_out.addEntries(
                    [chrom]*len(starts),
                    starts.tolist(),
                    ends=ends.tolist(),
                    values=scores.tolist()
                )

    bw_out.close()
    for bw in bws:
        bw.close()

    return f"{first_srr}_avg{len(srr_ids)}", out_path


def main(tsv_path, srr_dir):
    df = pd.read_csv(tsv_path, sep="\t")
    output_dir = os.path.join(srr_dir, "averaged_bws")
    os.makedirs(output_dir, exist_ok=True)

    grouped = df.groupby("Group_ID")
    rows = []

    for group_id, group_df in grouped:
        new_run, out_bw = average_bigwigs(group_df, group_id, srr_dir, output_dir)
        first_row = group_df.iloc[0].copy()
        first_row["Run"] = new_run
        rows.append(first_row)

    out_df = pd.DataFrame(rows)
    output_tsv = os.path.join(output_dir, "averaged_metadata.tsv")
    out_df.to_csv(output_tsv, sep="\t", index=False)
    print(f"Averaged bigWigs written to: {output_dir}")
    print(f"Updated metadata TSV written to: {output_tsv}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Average .bw files by replicate group.")
    parser.add_argument("-t", "--tsv", required=True, help="Input TSV with Group_ID and Run")
    parser.add_argument("-d", "--dir", required=True, help="Directory containing SRR subdirs")

    args = parser.parse_args()
    main(args.tsv, args.dir)

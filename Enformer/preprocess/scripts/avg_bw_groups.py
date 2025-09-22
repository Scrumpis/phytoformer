#!/usr/bin/env python3

import os
import sys
import pandas as pd
import pyBigWig
from collections import defaultdict
import argparse

def average_bigwigs(group_df, srr_dir, output_dir):
    group_id = group_df['Group_ID'].iloc[0]
    srr_ids = group_df['Run'].tolist()
    if len(srr_ids) < 2:
        print(f"[SKIP] Group {group_id} has <2 files.")
        return None, None

    first_srr = srr_ids[0]
    bw_paths = [os.path.join(srr_dir, srr, f"{srr}.dedup.bw") for srr in srr_ids]
    avg_name = f"{first_srr}_avg{len(srr_ids)}.dedup.bw"
    out_path = os.path.join(output_dir, avg_name)

    if os.path.exists(out_path):
        print(f"[SKIP] {out_path} already exists.")
        return avg_name, group_df.iloc[0]

    # Open all bigWigs and check consistency
    bws = [pyBigWig.open(bw) for bw in bw_paths]
    chroms = bws[0].chroms()
    for bw in bws[1:]:
        if bw.chroms() != chroms:
            print(f"[ERROR] Mismatched chroms in group {group_id}")
            for b in bws: b.close()
            return None, None

    # Write averaged signal
    out_bw = pyBigWig.open(out_path, "w")
    out_bw.addHeader(list(chroms.items()))

    for chrom, length in chroms.items():
        values = []
        for bw in bws:
            v = bw.values(chrom, 0, length, numpy=True)
            values.append(v)
        import numpy as np
        avg = np.nanmean(values, axis=0)  # handles missing data with NaN
        starts = np.arange(length)
        ends = starts + 1
        out_bw.addEntries([chrom]*length, starts.tolist(), ends=ends.tolist(), values=avg.tolist())

    out_bw.close()
    for b in bws:
        b.close()

    print(f"[DONE] Wrote {out_path}")
    return avg_name, group_df.iloc[0]

def main(tsv_path, srr_dir):
    df = pd.read_csv(tsv_path, sep='\t')
    output_dir = os.path.join(srr_dir, "averaged_bws")
    os.makedirs(output_dir, exist_ok=True)

    out_rows = []
    for group_id, group_df in df.groupby("Group_ID"):
        avg_name, meta_row = average_bigwigs(group_df, srr_dir, output_dir)
        if avg_name:
            meta_row = meta_row.copy()
            meta_row['Run'] = avg_name.replace(".dedup.bw", "")
            out_rows.append(meta_row)

    if out_rows:
        out_df = pd.DataFrame(out_rows)
        out_tsv = os.path.join(output_dir, "averaged_metadata.tsv")
        out_df.to_csv(out_tsv, sep='\t', index=False)
        print(f"[DONE] Wrote: {out_tsv}")
    else:
        print("[INFO] No files were averaged.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--tsv", required=True, help="Input TSV with Group_ID and Run columns")
    parser.add_argument("--dir", required=True, help="Directory with SRR_ID subdirectories")
    args = parser.parse_args()
    main(args.tsv, args.dir)

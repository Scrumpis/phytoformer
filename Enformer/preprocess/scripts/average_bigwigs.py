#!/usr/bin/env python3
import pyBigWig
import argparse
import os

# Example usage:
#singularity exec basenji-preprocess.sif python3 average_bigwigs.py \
#  --output merged_bw/ATAC_root_12DAG.avg.bw \
#  SRR1/SRR1.dedup.bw SRR2/SRR2.dedup.bw SRR3/SRR3.dedup.bw



def load_chrom_sizes(bw_path):
    with pyBigWig.open(bw_path) as bw:
        return bw.chroms()

def average_bigwigs(bw_paths, out_path):
    print(f"🔍 Averaging {len(bw_paths)} bigWigs")
    chrom_sizes = load_chrom_sizes(bw_paths[0])

    # Open all bigWigs
    bws = [pyBigWig.open(p) for p in bw_paths]

    with pyBigWig.open(out_path, "w") as out_bw:
        out_bw.addHeader(list(chrom_sizes.items()))

        for chrom in chrom_sizes:
            chrom_len = chrom_sizes[chrom]
            # Fetch values from all bw files
            values_list = [bw.values(chrom, 0, chrom_len) for bw in bws]
            # Zip and average
            avg_values = [
                sum(vals) / len(vals)
                for vals in zip(*values_list)
            ]
            out_bw.addEntries([chrom]*chrom_len, list(range(chrom_len)), values=avg_values)

    for bw in bws:
        bw.close()

    print(f"✅ Wrote averaged bigWig to: {out_path}")

# === CLI ===
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Average multiple bigWig files using pyBigWig")
    parser.add_argument("--output", "-o", required=True, help="Output averaged .bw path")
    parser.add_argument("bigwigs", nargs="+", help="List of input .bw files to average")
    args = parser.parse_args()

    for bw in args.bigwigs:
        if not os.path.isfile(bw):
            raise FileNotFoundError(f"Missing input bigWig: {bw}")

    average_bigwigs(args.bigwigs, args.output)

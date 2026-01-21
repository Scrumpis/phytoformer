import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os
import argparse


# Usage:
# python plot_tss_tracks.py \
#  --bed tss.bed \
#  --real_cage real_cage.npy \
#  --tensor_dir ./enformer_tensors/ \
#  --tss_index 0 \
#  --outdir ./plots/


def bin_signal(signal_array, bin_size, n_bins):
    """Aggregate signal array into bins of bin_size."""
    binned = np.zeros(n_bins)
    for i in range(n_bins):
        start = i * bin_size
        end = start + bin_size
        binned[i] = signal_array[start:end].sum()
    return binned

def plot_tracks(tss_index, bed, real_cage_full, tensor_dir, outdir, cage_track_index=4675):
    enformer_window = 196608
    n_bins = 896
    bin_size = enformer_window // n_bins

    coords = bed.iloc[tss_index]
    chrom, start, end, strand = coords.chrom, coords.start, coords.end, coords.strand
    tss_pos = start

    genomic_start = tss_pos - enformer_window // 2
    genomic_end = tss_pos + enformer_window // 2

    real_cage_window = real_cage_full[genomic_start:genomic_end]
    real_cage_binned = bin_signal(real_cage_window, bin_size, n_bins)

    tensor_path = os.path.join(tensor_dir, f"tensor_{tss_index}.npy")
    if not os.path.exists(tensor_path):
        raise FileNotFoundError(f"Tensor file not found: {tensor_path}")
    tensor = np.load(tensor_path)
    enformer_cage = tensor[:, cage_track_index]

    x_coords = np.linspace(genomic_start, genomic_end, n_bins)

    plt.figure(figsize=(12, 6))
    offset = max(real_cage_binned.max(), enformer_cage.max()) * 1.2

    plt.fill_between(x_coords, real_cage_binned, label='Real CAGE', color='black', step='mid', alpha=0.7)
    plt.fill_between(x_coords, enformer_cage + offset, offset, label='Enformer', color='red', step='mid', alpha=0.7)

    plt.text(x_coords[10], offset * 0.5, 'Real CAGE', verticalalignment='center')
    plt.text(x_coords[10], offset * 1.5, 'Enformer', verticalalignment='center')

    plt.xlabel(f"Genomic position on {chrom}")
    plt.ylabel("Signal (stacked)")
    plt.title(f"TSS {tss_index} ({chrom}:{start}, {strand})")
    plt.yticks([])
    plt.tight_layout()

    os.makedirs(outdir, exist_ok=True)
    out_path = os.path.join(outdir, f"tss_{tss_index}_{chrom}_{start}.png")
    plt.savefig(out_path, dpi=300)
    print(f"Saved: {out_path}")
    plt.close()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--bed', required=True, help="Path to TSS BED file")
    parser.add_argument('--real_cage', required=True, help="Numpy file of real CAGE signal for whole genome")
    parser.add_argument('--tensor_dir', required=True, help="Directory of Enformer tensor .npy files")
    parser.add_argument('--tss_index', type=int, required=True, help="TSS index to plot (line number in BED)")
    parser.add_argument('--cage_track_index', type=int, default=4675, help="CAGE track index in Enformer tensor")
    parser.add_argument('--outdir', default='track_plots', help="Output directory for PNGs")
    args = parser.parse_args()

    bed = pd.read_csv(args.bed, sep='\t', header=None,
                      names=['chrom', 'start', 'end', 'name', 'score', 'strand'])
    real_cage_full = np.load(args.real_cage)

    plot_tracks(args.tss_index, bed, real_cage_full, args.tensor_dir, args.outdir, args.cage_track_index)

    # Load BED and real CAGE data
    bed = pd.read_csv(args.bed, sep='\t', header=None,
                      names=['chrom', 'start', 'end', 'name', 'score', 'strand'])
    real_cage_full = np.load(args.real_cage)

    # Plot
    plot_tracks(args.tss_index, bed, real_cage_full, args.tensor_dir, args.cage_track_index)

if __name__ == "__main__":
    main()

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import linregress, pearsonr
from pathlib import Path
import csv

def bin_signal_fixed_width(signal, num_bins=896):
    trimmed_len = num_bins * (len(signal) // num_bins)
    signal = signal[:trimmed_len]
    reshaped = np.reshape(signal, (num_bins, -1))
    return np.nanmean(reshaped, axis=1)

def get_correlations_for_gene(tensor_path, cage_chr_array, start, end, track_start, track_end):
    tss_center = (start + end) // 2
    window_size = 196_608
    region_start = tss_center - window_size // 2
    region_end = tss_center + window_size // 2

    if region_start < 0 or region_end > len(cage_chr_array):
        return None

    cage_signal = cage_chr_array[region_start:region_end]
    if len(cage_signal) != window_size:
        return None

    cage_binned = bin_signal_fixed_width(cage_signal)
    if np.all(np.isnan(cage_binned)):
        return None

    try:
        pred_tensor = np.load(tensor_path)
    except Exception:
        return None

    correlations = []
    for track in range(track_start, track_end + 1):
        try:
            pred_signal = pred_tensor[:, track]
            if len(pred_signal) != len(cage_binned):
                correlations.append(np.nan)
            else:
                r, _ = pearsonr(cage_binned, pred_signal)
                correlations.append(r)
        except Exception:
            correlations.append(np.nan)

    return correlations

def main(
    bed_path="test1_At_tss_from_gff_Chr4.bed",
    tensor_dir="tensors/",
    cage_npy_path="cage_chr4.npy",
    output_csv="correlations_chr4.csv",
    track_start=4675,
    track_end=5313  # change to actual final track
):
    bed = pd.read_csv(bed_path, sep="\t", header=None, names=["chr", "start", "end", "name"])
    cage_chr4 = np.load(cage_npy_path)
    tensor_files = sorted(Path(tensor_dir).glob("tensor_*.npy"))

    track_labels = [f"c{t}" for t in range(track_start, track_end + 1)]
    header = ["name", "start", "end"] + track_labels

    with open(output_csv, "w", newline="") as f_out:
        writer = csv.writer(f_out)
        writer.writerow(header)

        for tensor_file, row in zip(tensor_files, bed.itertuples(index=False)):
            if row.chr != "Chr4":
                continue
            corrs = get_correlations_for_gene(
                str(tensor_file),
                cage_chr4,
                int(row.start),
                int(row.end),
                track_start,
                track_end
            )
            if corrs is not None:
                writer.writerow([row.name, row.start, row.end] + corrs)
                print(f"✅ {row.name} written")

    print("\n✅ All gene correlations written. Analyzing best track...")

    # Load back the written CSV
    df = pd.read_csv(output_csv)
    corr_cols = df.columns[3:]

    # Compute median correlations per track
    medians = df[corr_cols].median()
    best_track = medians.idxmax()
    best_track_num = int(best_track[1:])  # remove 'c'

    print(f"⭐ Best track: {best_track} (median correlation = {medians.max():.3f})")

    # Plot
    df = df.dropna(subset=[best_track])
    df["index"] = range(len(df))
    slope, intercept, r_value, _, _ = linregress(df["index"], df[best_track])
    regression_line = intercept + slope * df["index"]

    plt.figure(figsize=(10, 6))
    sns.scatterplot(x="index", y=best_track, data=df, s=25, alpha=0.6, label="Genes")
    plt.plot(df["index"], regression_line, color="red", label=f"Linear fit (r={r_value:.2f})")
    plt.axhline(0, color="gray", linestyle="--", linewidth=1)
    plt.title(f"CAGE vs Enformer Correlation (Chr4, Best Track: {best_track})")
    plt.xlabel("Gene index")
    plt.ylabel("Pearson correlation")
    plt.legend()
    plt.tight_layout()
    plt.savefig("correlation_scatter_best_track.png", dpi=300)

    print("📊 Scatterplot saved as: correlation_scatter_best_track.png")

if __name__ == "__main__":
    main()

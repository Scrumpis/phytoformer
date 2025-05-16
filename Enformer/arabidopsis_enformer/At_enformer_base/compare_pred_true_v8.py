import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import pearsonr
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed

def bin_signal_fixed_width(signal, num_bins=896):
    """Bin signal into exactly `num_bins` equal-sized bins using mean."""
    trimmed_len = num_bins * (len(signal) // num_bins)
    signal = signal[:trimmed_len]
    reshaped = np.reshape(signal, (num_bins, -1))
    return np.nanmean(reshaped, axis=1)

def compare_tensor_job(args):
    tensor_path, chrom, start, end, name, cage_chr_array, track_index = args
    tss_center = (start + end) // 2
    window_size = 196_608
    region_start = tss_center - window_size // 2
    region_end = tss_center + window_size // 2

    if region_start < 0 or region_end > len(cage_chr_array):
        return name, None, "Out of bounds"

    try:
        pred_tensor = np.load(tensor_path)
        pred_signal = pred_tensor[:, track_index]  # shape (896,)
    except Exception as e:
        return name, None, f"Failed to load tensor: {e}"

    cage_signal = cage_chr_array[region_start:region_end]
    if len(cage_signal) != 196_608:
        return name, None, f"CAGE region wrong size: {len(cage_signal)}"

    cage_binned = bin_signal_fixed_width(cage_signal, num_bins=896)

    if len(cage_binned) != len(pred_signal):
        return name, None, f"Length mismatch after binning: CAGE={len(cage_binned)} vs pred={len(pred_signal)}"

    if np.all(np.isnan(cage_binned)):
        return name, None, "All NaNs in CAGE"

    corr, _ = pearsonr(cage_binned, pred_signal)
    result = {
        "name": name,
        "start": region_start,
        "end": region_end,
        "correlation": corr,
        "tensor_path": str(tensor_path)
    }
    return name, result, None

def main(
    bed_path="test1_At_tss_from_gff_Chr4.bed",
    tensor_dir="tensors/",
    cage_npy_path="cage_chr4.npy",
    output_csv="correlations_chr4.csv",
    track_index=4675,
    max_examples_to_plot=3,
    num_workers=4
):
    bed = pd.read_csv(bed_path, sep="\t", header=None, names=["chr", "start", "end", "name"])
    tensor_files = sorted(Path(tensor_dir).glob("tensor_*.npy"))
    cage_chr4 = np.load(cage_npy_path)

    # Pre-filter for valid windows only
    valid_rows = []
    for row in bed.itertuples(index=False):
        if row.chr != "Chr4":
            continue
        tss_center = (row.start + row.end) // 2
        region_start = tss_center - 98_304
        region_end = tss_center + 98_304
        if region_start >= 0 and region_end <= len(cage_chr4):
            valid_rows.append(row)

    inputs = []
    for tensor_file, row in zip(tensor_files, valid_rows):
        inputs.append((
            str(tensor_file),
            row.chr,
            int(row.start),
            int(row.end),
            str(row.name),
            cage_chr4,
            track_index
        ))

    results = []
    print(f"Processing {len(inputs)} tensor files with {num_workers} workers...")
    with ProcessPoolExecutor(max_workers=num_workers) as executor:
        futures = {executor.submit(compare_tensor_job, inp): inp[4] for inp in inputs}
        for i, future in enumerate(as_completed(futures)):
            gene = futures[future]
            try:
                name, result, error = future.result()
                if result:
                    results.append(result)
                    print(f"✅ Processed {result['tensor_path']}")
                    # Plot a few examples
                    if len(results) <= max_examples_to_plot:
                        pred_signal = np.load(result["tensor_path"])[:, track_index]
                        cage_signal = cage_chr4[result["start"]:result["end"]]
                        cage_binned = bin_signal_fixed_width(cage_signal)

                        plt.figure(figsize=(10, 4))
                        plt.plot(cage_binned, label="CAGE (real)", alpha=0.7)
                        plt.plot(pred_signal, label="Enformer (pred)", alpha=0.7)
                        plt.title(f"{name} (Chr4:{result['start']}-{result['end']})\nPearson r = {result['correlation']:.3f}")
                        plt.xlabel("Bin")
                        plt.ylabel("Signal")
                        plt.legend()
                        plt.tight_layout()
                        plt.show()

                elif error:
                    print(f"💥 Exception in gene-{gene}: {error}")

            except Exception as e:
                print(f"💥 Unexpected failure in gene-{gene}: {e}")

    df = pd.DataFrame(results)
    df.to_csv(output_csv, index=False)
    print(f"\n✅ Finished. Results written to: {output_csv}")

if __name__ == "__main__":
    main()

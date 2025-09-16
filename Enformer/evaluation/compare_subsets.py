#!/usr/bin/env python3
import os, re, json, math
import argparse
import numpy as np
import matplotlib.pyplot as plt
from collections import defaultdict

def load_summary(path):
    with open(path) as f:
        return json.load(f)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subsets-root", default="/mnt/gs21/scratch/john7932/enformer/athaliana/evaluation/subsets")
    ap.add_argument("--baselines", nargs="+", default=["linear_probe","finetuned"],
                    help="Order controls legend order.")
    ap.add_argument("--outfile", default="overall_compare_subsets.png")
    ap.add_argument("--outdir", default="overall_compare")
    ap.add_argument("--track-multiplier", type=int, default=2,
                    help="Multiply units in folder name to get actual track count (e.g., ATAC+ChIP=2).")
    ap.add_argument("--eval-split", default="", choices=["", "train","valid","test"],
                    help="If set, only include summaries with this eval_split value.")
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    pat = re.compile(r"^tair10_targets_(\d+)_rep(\d+)$")

    # Collect mean Pearson per baseline per *effective* track count across reps
    # data[baseline][tracks] = list of mean_pearson values over reps
    data = {b: defaultdict(list) for b in args.baselines}

    for name in os.listdir(args.subsets_root):
        m = pat.match(name)
        if not m:
            continue
        units = int(m.group(1))  # pairs/units encoded in the dir name
        rep = int(m.group(2))
        tracks = units * args.track_multiplier
        subset_dir = os.path.join(args.subsets_root, name)

        for b in args.baselines:
            subdir = "eval_probe" if b == "linear_probe" else "eval_finetuned"
            summ_path = os.path.join(subset_dir, subdir, "summary.json")
            if os.path.isfile(summ_path) and os.path.getsize(summ_path) > 0:
                try:
                    summ = load_summary(summ_path)
                    # Optional filter by eval_split (only present in v6 summaries)
                    if args.eval_split and summ.get("eval_split", "") != args.eval_split:
                        continue
                    mean_r = float(summ["mean_pearson"])
                    if np.isfinite(mean_r):
                        data[b][tracks].append(mean_r)
                except Exception:
                    # swallow and keep going if a summary is malformed
                    pass

    # Prepare arrays (sorted by track count)
    all_track_counts = sorted(set().union(*[set(d.keys()) for d in data.values()]))
    if not all_track_counts:
        raise SystemExit("No summaries found. Did evaluations finish (and eval_split filter match)?")

    # Save table CSV
    csv_path = os.path.join(args.outdir, "overall_compare_subsets.csv")
    with open(csv_path, "w") as f:
        header = ["tracks","baseline","mean_r","se","n_reps"]
        if args.eval_split:
            header.append("eval_split")
        f.write(",".join(header)+"\n")
        for b in args.baselines:
            for T in all_track_counts:
                vals = np.array(data[b].get(T, []), dtype=float)
                if vals.size == 0:
                    continue
                mean = float(vals.mean())
                se = float(vals.std(ddof=1) / math.sqrt(vals.size)) if vals.size > 1 else 0.0
                row = [str(T), b, f"{mean}", f"{se}", str(vals.size)]
                if args.eval_split:
                    row.append(args.eval_split)
                f.write(",".join(row)+"\n")

    # Plot
    plt.figure(figsize=(7,5))
    for b in args.baselines:
        xs = []
        means = []
        ses = []
        for T in all_track_counts:
            vals = np.array(data[b].get(T, []), dtype=float)
            if vals.size == 0:
                continue
            xs.append(T)
            means.append(vals.mean())
            ses.append(vals.std(ddof=1) / math.sqrt(vals.size) if vals.size > 1 else 0.0)
        if xs:
            plt.errorbar(xs, means, yerr=ses, marker='o', linewidth=2, capsize=3, label=b)

    # Use log2 x-scale if the points are powers of two; otherwise keep linear
    def is_pow2_sequence(seq):
        return all(x > 0 and (x & (x - 1)) == 0 for x in seq)
    if is_pow2_sequence(all_track_counts):
        try:
            plt.xscale("log", base=2)
        except TypeError:
            plt.xscale("log", basex=2)  # older Matplotlib fallback
        plt.xticks(all_track_counts, [str(x) for x in all_track_counts])
    else:
        plt.xticks(all_track_counts, [str(x) for x in all_track_counts], rotation=0)

    xlabel_suffix = f" (multiplier={args.track_multiplier})" if args.track_multiplier != 1 else ""
    plt.xlabel("Track count" + xlabel_suffix)
    plt.ylabel("Mean Pearson r (± SE across reps)")
    title = "Linear probe vs. Fine-tuned across subset sizes"
    if args.eval_split:
        title += f" [{args.eval_split}]"
    plt.title(title)
    plt.legend()
    plt.tight_layout()
    png = os.path.join(args.outdir, args.outfile)
    plt.savefig(png, dpi=300)
    plt.savefig(png.replace(".png",".pdf"))
    print(f"Wrote {png} and CSV -> {csv_path}")

if __name__ == "__main__":
    main()

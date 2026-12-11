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
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    pat = re.compile(r"^tair10_targets_(\d+)_rep(\d+)$")

    data = {b: defaultdict(list) for b in args.baselines}
    seen = 0
    included = 0
    skipped_msgs = []

    for name in os.listdir(args.subsets_root):
        m = pat.match(name)
        if not m:
            continue
        units = int(m.group(1))
        rep = int(m.group(2))
        subset_dir = os.path.join(args.subsets_root, name)

        for b in args.baselines:
            subdir = "eval_probe" if b == "linear_probe" else "eval_finetuned"
            summ_path = os.path.join(subset_dir, subdir, "summary.json")
            seen += 1
            if not (os.path.isfile(summ_path) and os.path.getsize(summ_path) > 0):
                skipped_msgs.append(f"[MISS] {name}/{subdir} summary.json not found or empty")
                continue
            try:
                summ = load_summary(summ_path)
            except Exception as e:
                skipped_msgs.append(f"[ERR ] {name}/{subdir}: JSON load failed: {e}")
                continue

            # Eval split filter (only if user asked)
            if args.eval_split and summ.get("eval_split", "") != args.eval_split:
                skipped_msgs.append(f"[SPLIT] {name}/{subdir}: eval_split={summ.get('eval_split')} != {args.eval_split}")
                continue

            # Prefer num_tracks from summary; fallback to folder * multiplier
            tracks = summ.get("num_tracks")
            if not isinstance(tracks, int):
                tracks = units * args.track_multiplier

            mean_r = summ.get("mean_pearson", float("nan"))
            try:
                mean_r = float(mean_r)
            except Exception:
                skipped_msgs.append(f"[VAL ] {name}/{subdir}: mean_pearson not a float ({mean_r})")
                continue

            if not np.isfinite(mean_r):
                skipped_msgs.append(f"[NaN ] {name}/{subdir}: mean_pearson is non-finite")
                continue

            data[b][tracks].append(mean_r)
            included += 1
            if args.verbose:
                print(f"[OK  ] {name}/{subdir}: tracks={tracks} mean_r={mean_r:.4f}")

    # Build x-axis from anything we actually collected
    all_track_counts = sorted(set().union(*[set(d.keys()) for d in data.values()]))
    if not all_track_counts:
        print("\n".join(skipped_msgs[-50:]))  # last 50 reasons, if any
        raise SystemExit("No summaries collected. Check --eval-split / --track-multiplier / paths.")

    # Save table CSV
    import math as _math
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
                se = float(vals.std(ddof=1) / _math.sqrt(vals.size)) if vals.size > 1 else 0.0
                row = [str(T), b, f"{mean}", f"{se}", str(vals.size)]
                if args.eval_split:
                    row.append(args.eval_split)
                f.write(",".join(row)+"\n")

    # Plot
    plt.figure(figsize=(7,5))
    for b in args.baselines:
        xs, means, ses = [], [], []
        for T in all_track_counts:
            vals = np.array(data[b].get(T, []), dtype=float)
            if vals.size == 0:
                continue
            xs.append(T)
            means.append(vals.mean())
            ses.append(vals.std(ddof=1) / math.sqrt(vals.size) if vals.size > 1 else 0.0)
        if xs:
            plt.errorbar(xs, means, yerr=ses, marker='o', linewidth=2, capsize=3, label=b)

    def is_pow2_sequence(seq):
        return all(x > 0 and (x & (x - 1)) == 0 for x in seq)
    if all_track_counts and is_pow2_sequence(all_track_counts):
        try: plt.xscale("log", base=2)
        except TypeError: plt.xscale("log", basex=2)
        plt.xticks(all_track_counts, [str(x) for x in all_track_counts])
    else:
        plt.xticks(all_track_counts, [str(x) for x in all_track_counts])

    xlabel_suffix = f" (multiplier={args.track_multiplier})" if args.track_multiplier != 1 else ""
    plt.xlabel("Track count" + xlabel_suffix)
    plt.ylabel("Mean Pearson $r$ (± SE across reps)")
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
    if args.verbose:
        print(f"Seen: {seen}  Included: {included}")
        if skipped_msgs and not args.eval_split:
            print("Examples of skips:\n" + "\n".join(skipped_msgs[:10]))

if __name__ == "__main__":
    main()

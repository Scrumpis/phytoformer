#!/usr/bin/env python3
# eval_zero_shot.py — zero-shot bigWig↔bigWig eval with per-target ranked reports + plots
#
# What you get:
#   outdir/
#     pairwise_metrics.csv                         # all pred×targ pairs (+ pred_/targ_ metadata at end)
#     summary_best_per_target.tsv                  # best pred per target (sorted)
#     summary_one_to_one.tsv                       # same-index pairs (if any)
#     summary.json                                 # stats over BEST-per-target set
#     best_per_target_bar.png/.pdf                 # one bar per target (its best r_raw)
#     per_target/
#       idx{t}__{identifier}/
#         rankings.tsv                             # ALL preds ranked vs this target (best first)
#         pearson_hist.png/.pdf                    # histogram of r_raw across preds for this target
#         scatter_global.png/.pdf                  # best pred vs this target (sampled pairs)
#         calibration.png/.pdf                     # best pred vs this target (binned means)
#         residual_hist.png/.pdf                   # residuals (target - pred) for best pair
#         plot_pairs.npz                           # pairs used for plots (best pair)
#
import os, csv, json, argparse, re
from typing import List, Tuple, Dict, Any
import numpy as np

try:
    import pyBigWig
except Exception as e:
    raise SystemExit("pyBigWig is required. pip install pyBigWig") from e

try:
    import pandas as pd
except Exception:
    pd = None

# ---------------------------- Helpers ----------------------------

def sanitize_name(s: str, maxlen: int = 80) -> str:
    s = re.sub(r"[^\w\.\-]+", "_", str(s).strip())
    if not s: s = "unnamed"
    return s[:maxlen]

class TrackEntry:
    def __init__(self, idx: int, path: str, desc: str, sum_stat: str, meta: Dict[str, Any]):
        self.idx = int(idx)
        self.path = path
        self.desc = desc
        self.sum_stat = sum_stat
        self.meta = meta  # full row (original column names)

def open_bw(path: str):
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    return pyBigWig.open(path)

def load_bed(bed_path: str) -> List[Tuple[str,int,int]]:
    regs = []
    with open(bed_path) as f:
        for ln in f:
            if not ln.strip() or ln.startswith("#"): continue
            c,s,e = ln.split()[:3]
            regs.append((c, int(s), int(e)))
    return regs

def read_list_with_meta(path: str, use_sumstat: bool, default_sumstat: str = "mean"):
    if pd is None:
        raise SystemExit("pandas is required. pip install pandas")
    df = pd.read_csv(path, sep=None, engine="python")
    # Try to find key columns (case-insensitive)
    cols = {c.lower(): c for c in df.columns}
    c_index = cols.get("index", df.columns[0])
    c_file  = cols.get("file", None) or next((c for c in df.columns if str(c).lower() in {"bw","bigwig","path"}), None)
    if c_file is None:
        raise SystemExit(f"[ERR] Could not find a 'file' column in {path}")
    c_sum   = cols.get("sum_stat", None)
    c_desc  = cols.get("description", None)
    c_ident = cols.get("identifier", None)

    entries: List[TrackEntry] = []
    meta_cols = list(df.columns)  # preserve original order
    for _, row in df.iterrows():
        idx = int(row[c_index])
        pth = str(row[c_file])
        ss = default_sumstat
        if use_sumstat and (c_sum is not None) and (not pd.isna(row[c_sum])):
            v = str(row[c_sum]).strip().lower()
            if v in ("mean","sum"): ss = v
        desc = ""
        if c_desc is not None and not pd.isna(row[c_desc]):
            desc = str(row[c_desc]).strip().replace("\n"," ")
        # full meta (stringify so we can write cleanly)
        meta = {str(k): ("" if pd.isna(row[k]) else row[k]) for k in df.columns}
        # ensure identifier exists in meta for folder naming
        if c_ident is None:
            meta["identifier"] = meta.get(c_desc, f"idx{idx}")
        entries.append(TrackEntry(idx=idx, path=pth, desc=desc, sum_stat=ss, meta=meta))
    return entries, meta_cols

def pearson_raw(x: np.ndarray, y: np.ndarray) -> float:
    m = np.isfinite(x) & np.isfinite(y)
    if not m.any(): return np.nan
    xc = x[m] - x[m].mean()
    yc = y[m] - y[m].mean()
    den = np.sqrt((xc*xc).sum() * (yc*yc).sum()) + 1e-12
    return float((xc*yc).sum()/den)

def metrics_all(x: np.ndarray, y: np.ndarray):
    m = np.isfinite(x) & np.isfinite(y)
    if not m.any(): return (np.nan, np.nan, np.nan, np.nan, np.nan)
    x = x[m]; y = y[m]
    xc = x - x.mean(); yc = y - y.mean()
    den = np.sqrt((xc*xc).sum() * (yc*yc).sum()) + 1e-12
    r = float((xc*yc).sum()/den)
    d = x - y
    mse = float(np.mean(d*d))
    mae = float(np.mean(np.abs(d)))
    ev  = float(1.0 - np.var(y - x)/(np.var(y)+1e-12))
    r2  = float(1.0 - np.sum((y - x)**2)/ (np.sum((y - y.mean())**2)+1e-12))
    return (r, mse, mae, ev, r2)

def bw_binned_vector(bw: pyBigWig.pyBigWig, regions, bin_bp: int, stat: str="mean") -> np.ndarray:
    out = []
    chroms = bw.chroms()
    stat = "mean" if stat not in ("mean","sum") else stat
    for chrom, s, e in regions:
        if chrom not in chroms: continue
        if e <= s: continue
        n_bins = int(np.ceil((e - s) / bin_bp))
        vals = bw.stats(chrom, s, e, nBins=n_bins, type=stat)
        arr = np.array([np.nan if v is None else float(v) for v in vals], dtype=np.float64)
        out.append(arr)
    return np.concatenate(out) if out else np.array([], dtype=np.float64)

def derive_common_regions(pred_bws: Dict[int, pyBigWig.pyBigWig],
                          targ_bws: Dict[int, pyBigWig.pyBigWig]):
    chrom_sets = []
    size_maps = []
    for d in (pred_bws, targ_bws):
        for bw in d.values():
            cs = bw.chroms()
            chrom_sets.append(set(cs.keys()))
            size_maps.append(cs)
    common = set.intersection(*chrom_sets) if chrom_sets else set()
    if not common:
        raise SystemExit("[ERR] No common chromosomes across all bigWigs.")
    regs = []
    for chrom in sorted(common):
        size = min(m[chrom] for m in size_maps)
        if size > 0:
            regs.append((chrom, 0, size))
    return regs

# ---------- plotting (matplotlib only; PNG+PDF) ----------
def _mpl():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt

def save_hist(data: np.ndarray, title: str, xlabel: str, out_png: str, bins: int = 50):
    plt = _mpl()
    arr = data[np.isfinite(data)]
    if arr.size == 0: return
    plt.figure(figsize=(6,4))
    plt.hist(arr, bins=bins)
    plt.xlabel(xlabel); plt.ylabel("Count"); plt.title(title)
    plt.tight_layout(); plt.savefig(out_png, dpi=300); plt.savefig(out_png.replace(".png",".pdf")); plt.close()

def save_bar(vals: List[float], labels: List[str], title: str, out_png: str):
    plt = _mpl()
    if len(vals) == 0: return
    x = np.arange(len(vals))
    plt.figure(figsize=(max(6, 0.2*len(vals)+3), 4))
    plt.bar(x, vals)
    plt.xticks(x, labels, rotation=90)
    plt.ylabel("Best Pearson (raw)"); plt.title(title)
    plt.tight_layout(); plt.savefig(out_png, dpi=300); plt.savefig(out_png.replace(".png",".pdf")); plt.close()

def save_scatter_with_fit(x: np.ndarray, y: np.ndarray, title: str, out_png: str, sample: int = 200000):
    plt = _mpl()
    n = x.shape[0]
    if n == 0: return
    idx = np.random.choice(n, size=min(sample, n), replace=False)
    xs = x[idx]; ys = y[idx]
    A = np.vstack([xs, np.ones_like(xs)]).T
    slope, intercept = np.linalg.lstsq(A, ys, rcond=None)[0]
    corr = np.corrcoef(xs, ys)[0, 1]
    plt.figure(figsize=(6,6))
    plt.scatter(xs, ys, s=1, alpha=0.25)
    xline = np.linspace(xs.min(), xs.max(), 200)
    plt.plot(xline, slope * xline + intercept, linewidth=2)
    plt.xlabel("Predicted (raw)"); plt.ylabel("Observed (target)")
    plt.title(f"{title}\nr={corr:.3f}, slope={slope:.3f}, intercept={intercept:.3f}")
    plt.tight_layout(); plt.savefig(out_png, dpi=300); plt.savefig(out_png.replace(".png",".pdf")); plt.close()

def save_calibration_curve(pred: np.ndarray, target: np.ndarray, out_png: str, bins: int = 50):
    plt = _mpl()
    if pred.size == 0: return
    order = np.argsort(pred)
    pred_sorted = pred[order]; targ_sorted = target[order]
    splits = np.array_split(np.arange(pred_sorted.shape[0]), bins)
    xp, yp = [], []
    for ix in splits:
        if ix.size == 0: continue
        xp.append(pred_sorted[ix].mean()); yp.append(targ_sorted[ix].mean())
    xp = np.array(xp); yp = np.array(yp)
    A = np.vstack([xp, np.ones_like(xp)]).T
    slope, intercept = np.linalg.lstsq(A, yp, rcond=None)[0]
    plt.figure(figsize=(6,6))
    plt.plot(xp, yp, marker='o', linewidth=1)
    xline = np.linspace(xp.min(), xp.max(), 200)
    plt.plot(xline, slope * xline + intercept, linewidth=2)
    plt.xlabel("Binned mean prediction (raw)"); plt.ylabel("Binned mean target")
    plt.title(f"Calibration\nslope={slope:.3f}, intercept={intercept:.3f}")
    plt.tight_layout(); plt.savefig(out_png, dpi=300); plt.savefig(out_png.replace(".png",".pdf")); plt.close()

# ----------------------------- Main ------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pred-list", required=True, help="TSV/CSV: index,file[,sum_stat,identifier,description,…]")
    ap.add_argument("--targ-list", required=True, help="TSV/CSV: index,file[,sum_stat,identifier,description,clip,scale,…]")
    ap.add_argument("--use-target-sumstat-from-list", action="store_true",
                    help="Use each target track's sum_stat; else mean.")
    ap.add_argument("--eval-bed", default="", help="Optional BED of regions; omit to use whole-genome common extent.")
    ap.add_argument("--whole-genome", action="store_true", help="Force whole-genome (ignore --eval-bed)")
    ap.add_argument("--bin", type=int, default=128)
    ap.add_argument("--calibrate-linear", action="store_true")
    ap.add_argument("--calib-bins", type=int, default=200000)
    ap.add_argument("--plot-sample", type=int, default=200000)
    ap.add_argument("--hist-bins", type=int, default=50)
    ap.add_argument("--collect-pairs", type=int, default=2_000_000, help="Per-target best-pair pairs cap")
    ap.add_argument("--outdir", default="eval_zero_shot_out")
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    rng = np.random.default_rng(123)

    # Read lists (with full metadata)
    preds, pred_meta_cols = read_list_with_meta(args.pred_list, use_sumstat=True,  default_sumstat="mean")
    targs, targ_meta_cols = read_list_with_meta(args.targ_list, use_sumstat=args.use_target_sumstat_from_list, default_sumstat="mean")

    # Open BWs
    def _open_all(entries: List[TrackEntry]):
        out = {}
        for e in entries:
            try:
                out[e.idx] = open_bw(e.path)
            except FileNotFoundError:
                print(f"[WARN] Missing BW: idx={e.idx} path={e.path}")
        return out

    pred_bws = _open_all(preds)
    targ_bws = _open_all(targs)
    if not pred_bws or not targ_bws:
        raise SystemExit("[ERR] No bigWigs opened (preds or targets).")
    pred_map = {e.idx: e for e in preds if e.idx in pred_bws}
    targ_map = {e.idx: e for e in targs if e.idx in targ_bws}

    # Regions
    if args.whole_genome or not args.eval_bed:
        regions = derive_common_regions(pred_bws, targ_bws)
        print(f"[INFO] Using whole-genome common regions across {len(pred_bws)} preds and {len(targ_bws)} targets.")
    else:
        regions = load_bed(args.eval_bed)
        if not regions:
            raise SystemExit(f"[ERR] No regions loaded from {args.eval_bed}")

    # Containers
    pair_rows = []     # global pairwise table (with metadata later)
    best_list = []     # best per target
    one_to_one = {}    # same-index pairs

    # Evaluate all pairs, and emit per-target dirs as we go
    per_target_root = os.path.join(args.outdir, "per_target")
    os.makedirs(per_target_root, exist_ok=True)

    for ti, te in targ_map.items():
        tbw = targ_bws[ti]
        t_vec = bw_binned_vector(tbw, regions, args.bin, stat=te.sum_stat if args.use_target_sumstat_from_list else "mean")
        if t_vec.size == 0:
            print(f"[WARN] No target data after binning for targ idx={ti}")
            continue

        # Per-target accumulators
        per_rows = []   # for rankings.tsv
        best_entry = None
        pairs_x = []; pairs_y = []; collected = 0  # for best pair plots

        for pi, pe in pred_map.items():
            pbw = pred_bws[pi]
            p_vec = bw_binned_vector(pbw, regions, args.bin, stat=pe.sum_stat)
            if p_vec.size == 0:
                continue

            n = min(len(p_vec), len(t_vec))
            if n == 0: continue
            pv = p_vec[:n]; tv = t_vec[:n]

            r_raw = pearson_raw(pv, tv)

            a, b = 1.0, 0.0
            if args.calibrate_linear and n > 0:
                m = min(args.calib_bins, n)
                idx = rng.choice(n, size=m, replace=False)
                X = np.vstack([pv[idx], np.ones(m)]).T
                try:
                    a, b = np.linalg.lstsq(X, tv[idx], rcond=None)[0]
                except Exception:
                    a, b = 1.0, 0.0
            pv_cal = a * pv + b
            r, mse, mae, ev, r2 = metrics_all(pv_cal, tv)

            # Row for global table
            base_cols = [
                ti, te.path, te.desc, te.sum_stat if args.use_target_sumstat_from_list else "mean",
                pi, pe.path, pe.desc, pe.sum_stat,
                r_raw, r, mse, mae, ev, r2, a, b
            ]
            # Append metadata: pred_*, then targ_*
            pred_meta_vals = [pe.meta.get(c, "") for c in pred_meta_cols]
            targ_meta_vals = [te.meta.get(c, "") for c in targ_meta_cols]
            pair_rows.append(base_cols + pred_meta_vals + targ_meta_vals)

            # Row for per-target rankings
            per_rows.append({
                "targ_idx": ti, "pred_idx": pi,
                "pearson_raw": r_raw, "pearson": r, "mse": mse, "mae": mae, "ev": ev, "r2": r2, "a": a, "b": b,
                "pred_entry": pe, "targ_entry": te,
                "_pv": pv, "_tv": tv
            })

            if (best_entry is None) or (np.isfinite(r_raw) and r_raw > best_entry["pearson_raw"]):
                best_entry = per_rows[-1]

            if pi == ti:
                one_to_one[ti] = per_rows[-1]

        if best_entry is None:
            continue
        best_list.append({
            "targ_idx": ti, "pred_idx": best_entry["pred_idx"],
            "r_raw": best_entry["pearson_raw"],
            "r": best_entry["pearson"], "mse": best_entry["mse"], "mae": best_entry["mae"],
            "ev": best_entry["ev"], "r2": best_entry["r2"],
            "a": best_entry["a"], "b": best_entry["b"],
            "_pv": best_entry["_pv"], "_tv": best_entry["_tv"],
            "targ_entry": best_entry["targ_entry"], "pred_entry": best_entry["pred_entry"]
        })

        # ----- Per-target output dir -----
        targ_ident = str(te.meta.get("identifier", f"idx{ti}"))
        targ_dir = os.path.join(per_target_root, f"idx{ti}__{sanitize_name(targ_ident)}")
        os.makedirs(targ_dir, exist_ok=True)

        # rankings.tsv (sorted best-first)
        per_rows_sorted = sorted(per_rows, key=lambda d: (-(d["pearson_raw"] if np.isfinite(d["pearson_raw"]) else -np.inf)))
        rank_path = os.path.join(targ_dir, "rankings.tsv")
        with open(rank_path, "w", newline="") as f:
            w = csv.writer(f, delimiter="\t")
            # header: core metrics + pred_/targ_ metadata
            hdr = ["rank","targ_idx","pred_idx","pearson_raw","pearson","mse","mae","ev","r2","calib_a","calib_b"]
            hdr += [f"pred_{c}" for c in pred_meta_cols] + [f"targ_{c}" for c in targ_meta_cols]
            w.writerow(hdr)
            for rk, d in enumerate(per_rows_sorted, start=1):
                pe = d["pred_entry"]; te2 = d["targ_entry"]
                pred_meta_vals = [pe.meta.get(c, "") for c in pred_meta_cols]
                targ_meta_vals = [te2.meta.get(c, "") for c in targ_meta_cols]
                w.writerow([
                    rk, d["targ_idx"], d["pred_idx"],
                    d["pearson_raw"], d["pearson"], d["mse"], d["mae"], d["ev"], d["r2"], d["a"], d["b"]
                ] + pred_meta_vals + targ_meta_vals)

        # plots for THIS target: histogram over r_raw across preds
        rvals_target = np.array([d["pearson_raw"] for d in per_rows], dtype=float)
        save_hist(rvals_target, f"Correlations vs target: {targ_ident}", "Pearson (raw)",
                  os.path.join(targ_dir, "pearson_hist.png"))

        # best-pair plots (scatter/calibration/residuals)
        pv = best_entry["_pv"].astype(np.float64)
        tv = best_entry["_tv"].astype(np.float64)
        # sample pairs (cap)
        n = min(pv.size, tv.size)
        take = min(n, max(0, args.collect_pairs))
        if take > 0:
            idx = np.arange(n) if take == n else np.random.default_rng(123).choice(n, size=take, replace=False)
            X = pv[idx]; Y = tv[idx]
        else:
            X = np.array([]); Y = np.array([])
        if X.size > 0:
            np.savez_compressed(os.path.join(targ_dir, "plot_pairs.npz"), pred=X, target=Y)
            save_scatter_with_fit(X, Y, f"Best match: pred idx {best_entry['pred_idx']} vs {targ_ident}",
                                  os.path.join(targ_dir, "scatter_global.png"), sample=args.plot_sample)
            save_calibration_curve(X, Y, os.path.join(targ_dir, "calibration.png"))
            # residual hist
            plt = _mpl()
            plt.figure(figsize=(6,4))
            plt.hist((Y - X)[np.isfinite(Y - X)], bins=args.hist_bins)
            plt.xlabel("Residual (target - pred)"); plt.ylabel("Count")
            plt.title(f"Residuals — best match for {targ_ident}")
            out_png = os.path.join(targ_dir, "residual_hist.png")
            plt.tight_layout(); plt.savefig(out_png, dpi=300); plt.savefig(out_png.replace(".png",".pdf")); plt.close()

    # ----- Global artifacts -----

    # pairwise_metrics.csv (with metadata appended at end; NOT sorted to keep stable)
    pairwise_csv = os.path.join(args.outdir, "pairwise_metrics.csv")
    with open(pairwise_csv, "w", newline="") as f:
        w = csv.writer(f)
        hdr = [
            "targ_idx","targ_path","targ_desc","targ_sum_stat",
            "pred_idx","pred_path","pred_desc","pred_sum_stat",
            "pearson_raw","pearson","mse","mae","explained_variance","r2","calib_a","calib_b"
        ] + [f"pred_{c}" for c in pred_meta_cols] + [f"targ_{c}" for c in targ_meta_cols]
        w.writerow(hdr)
        for row in pair_rows:
            w.writerow(row)
    print(f"[INFO] pairwise metrics -> {pairwise_csv} (rows={len(pair_rows)})")

    # summary tables (best per target sorted; one_to_one if any)
    best_list.sort(key=lambda d: (-(d["r_raw"] if np.isfinite(d["r_raw"]) else -np.inf)))
    def _write_summary(path, dlist):
        with open(path, "w", newline="") as f:
            w = csv.writer(f, delimiter="\t")
            w.writerow(["targ_idx","pred_idx","pearson_raw","pearson","mse","mae","ev","r2","a","b",
                        "pred_identifier","targ_identifier"])
            for d in dlist:
                pe = d["pred_entry"] if "pred_entry" in d else None
                te = d["targ_entry"] if "targ_entry" in d else None
                pid = "" if pe is None else str(pe.meta.get("identifier",""))
                tid = "" if te is None else str(te.meta.get("identifier",""))
                w.writerow([d["targ_idx"], d["pred_idx"], d["r_raw"], d["r"], d["mse"], d["mae"], d["ev"], d["r2"], d["a"], d["b"], pid, tid])

    _write_summary(os.path.join(args.outdir, "summary_best_per_target.tsv"), best_list)
    if one_to_one:
        oto = []
        for k in sorted(one_to_one.keys()):
            d = one_to_one[k]
            oto.append({
                "targ_idx": d["targ_idx"], "pred_idx": d["pred_idx"],
                "r_raw": d["pearson_raw"], "r": d["pearson"], "mse": d["mse"], "mae": d["mae"],
                "ev": d["ev"], "r2": d["r2"], "a": d["a"], "b": d["b"],
                "pred_entry": d["pred_entry"], "targ_entry": d["targ_entry"]
            })
        _write_summary(os.path.join(args.outdir, "summary_one_to_one.tsv"), oto)

    # Global bar plot: one bar per target = best r_raw
    best_vals = [d["r_raw"] for d in best_list]
    best_labels = []
    for d in best_list:
        te = d["targ_entry"]
        best_labels.append(str(te.meta.get("identifier", f"idx{te.idx}")))
    save_bar(best_vals, best_labels, "Best correlation per target", os.path.join(args.outdir, "best_per_target_bar.png"))

    # Also save a classical histogram of those best r's (useful when T is large)
    save_hist(np.array(best_vals, dtype=float), "Best-per-target correlations", "Pearson (raw)",
              os.path.join(args.outdir, "best_per_target_hist.png"))

    # summary.json over BEST-per-target set
    rvals = np.array(best_vals, dtype=float)
    rvals = rvals[np.isfinite(rvals)]
    def bootstrap_mean(arr: np.ndarray, B: int = 2000, seed: int = 123):
        rng2 = np.random.default_rng(seed)
        if arr.size == 0: return float('nan'), float('nan')
        vals = np.array([rng2.choice(arr, size=arr.size, replace=True).mean() for _ in range(B)])
        lo, hi = np.percentile(vals, [2.5, 97.5])
        return float(lo), float(hi)

    mean_r = float(np.nanmean(rvals)) if rvals.size else float("nan")
    median_r = float(np.nanmedian(rvals)) if rvals.size else float("nan")
    p10 = float(np.nanpercentile(rvals, 10)) if rvals.size else float("nan")
    p90 = float(np.nanpercentile(rvals, 90)) if rvals.size else float("nan")
    ci_lo, ci_hi = bootstrap_mean(rvals)

    # means of error metrics across best set
    mse_vals = np.array([d["mse"] for d in best_list], dtype=float)
    mae_vals = np.array([d["mae"] for d in best_list], dtype=float)
    ev_vals  = np.array([d["ev"]  for d in best_list], dtype=float)
    r2_vals  = np.array([d["r2"]  for d in best_list], dtype=float)

    summary = {
        "set": "best_per_target",
        "n_targets": len(best_list),
        "mean_pearson": mean_r,
        "median_pearson": median_r,
        "pearson_p10": p10,
        "pearson_p90": p90,
        "pearson_mean_ci95": [ci_lo, ci_hi],
        "mean_mse": float(np.nanmean(mse_vals)) if mse_vals.size else float("nan"),
        "mean_mae": float(np.nanmean(mae_vals)) if mae_vals.size else float("nan"),
        "mean_explained_variance": float(np.nanmean(ev_vals)) if ev_vals.size else float("nan"),
        "mean_r2": float(np.nanmean(r2_vals)) if r2_vals.size else float("nan"),
        "bin": int(args.bin),
        "used_eval_bed": bool(args.eval_bed and not args.whole_genome)
    }
    with open(os.path.join(args.outdir, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print(f"[INFO] Summary -> {os.path.join(args.outdir, 'summary.json')}")
    print(f"[INFO] Per-target reports -> {per_target_root}")

if __name__ == "__main__":
    main()

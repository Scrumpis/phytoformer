#!/usr/bin/env python3
# eval_zero_shot.py — zero-shot bigWig↔bigWig eval with dtype-aware per-target ranking + plots
#
# Outputs:
#   outdir/
#     pairwise_metrics.csv                         # all pred×targ pairs (+ pred_/targ_ metadata, pred/targ dtype)
#     summary_best_per_target_prioritized.tsv      # BEST per target by dtype-prioritized ranking (matches first)
#     summary_best_per_target_numeric.tsv          # BEST per target by raw numeric correlation (ignores dtype)
#     summary_one_to_one.tsv                       # same-index pairs (if any; optional)
#     summary.json                                 # stats over PRIORITIZED-best set
#     best_per_target_bar.png/.pdf                 # one bar per target (PRIORITIZED best r_raw) [global plot]
#     best_per_target_hist.png/.pdf                # histogram of PRIORITIZED best r_raw        [global plot]
#     per_target/
#       idx{t}__{identifier}/
#         rankings.tsv                             # ALL preds ranked (dtype matches first; within-group by r_raw)
#         pearson_hist.png/.pdf                    # histogram of r_raw across preds for this target   [per-target]
#         scatter_global.png/.pdf                  # PRIORITIZED best pred vs this target (sampled)     [per-target]
#         calibration.png/.pdf                     # PRIORITIZED best pred vs this target (binned means)[per-target]
#         residual_hist.png/.pdf                   # residuals (target - pred) for best pair            [per-target]
#         plot_pairs.npz                           # pairs used for plots (PRIORITIZED best pair)
#
import os, csv, json, argparse, re, time, math, hashlib, multiprocessing as mp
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
        meta = {str(k): ("" if pd.isna(row[k]) else row[k]) for k in df.columns}
        if c_ident is None:
            meta["identifier"] = meta.get(c_desc, f"idx{idx}")
        entries.append(TrackEntry(idx=idx, path=pth, desc=desc, sum_stat=ss, meta=meta))
    return entries, meta_cols

def parse_dtype_from_desc(desc: str) -> str:
    """
    Extract coarse data type from the start of description: 'CHIP:...' -> 'CHIP', 'ATAC:...' -> 'ATAC'.
    Falls back to the token before ':'; normalized upper-case.
    """
    if not desc:
        return ""
    head = str(desc).split(":", 1)[0].strip()
    up = head.upper()
    if "ATAC" in up:
        return "ATAC"
    if "CHIP" in up:
        return "CHIP"
    return up

def entry_dtype(entry: TrackEntry) -> str:
    desc = str(entry.meta.get("description", entry.desc or ""))
    return parse_dtype_from_desc(desc)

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

# ----------------------- New infra helpers -----------------------

def _progress_print(s: str, enabled: bool=True):
    if enabled:
        print(s, flush=True)

def _set_intra_threads(n: int):
    if n and n > 0:
        os.environ["MKL_NUM_THREADS"] = str(n)
        os.environ["OPENBLAS_NUM_THREADS"] = str(n)
        os.environ["OMP_NUM_THREADS"] = str(n)
        try:
            import mkl  # type: ignore
            mkl.set_num_threads(n)
        except Exception:
            pass

def _regions_sig(regions, bin_bp):
    # compact signature of regions + bin
    h = hashlib.md5()
    h.update(str(bin_bp).encode())
    h.update(str(len(regions)).encode())
    if regions:
        h.update(str(regions[0]).encode())
        h.update(str(regions[-1]).encode())
    return h.hexdigest()

def get_binned_vector_cached(bw_path, bw, regions, bin_bp, stat, cache_dir):
    if not cache_dir:
        return bw_binned_vector(bw, regions, bin_bp, stat)
    os.makedirs(cache_dir, exist_ok=True)
    try:
        mtime = int(os.path.getmtime(bw_path))
    except Exception:
        mtime = 0
    sig = _regions_sig(regions, bin_bp)
    key = hashlib.md5(f"{bw_path}|{mtime}|{bin_bp}|{stat}|{sig}".encode()).hexdigest()
    npz = os.path.join(cache_dir, f"{key}.npz")
    if os.path.exists(npz):
        try:
            return np.load(npz)["v"]
        except Exception:
            pass  # fall through to recompute
    v = bw_binned_vector(bw, regions, bin_bp, stat)
    try:
        np.savez_compressed(npz, v=v)
    except Exception:
        pass
    return v

def _dtype_prioritized_sort(per_rows, targ_dtype):
    def _rkey(d):
        v = d["pearson_raw"]
        return -(v if (v is not None and np.isfinite(v)) else -1e18)
    if not per_rows:
        return []
    if targ_dtype:
        matches = [d for d in per_rows if d.get("pred_dtype","") == targ_dtype and d.get("pred_dtype","")]
        nonmatches = [d for d in per_rows if d.get("pred_dtype","") != targ_dtype]
        return sorted(matches, key=_rkey) + sorted(nonmatches, key=_rkey)
    return sorted(per_rows, key=_rkey)

def _write_sorted_rankings(rank_path, per_rows, pred_meta_cols, targ_meta_cols, targ_dtype=None):
    rows_sorted = _dtype_prioritized_sort(per_rows, targ_dtype)
    with open(rank_path, "w", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        hdr = ["rank","targ_idx","pred_idx","targ_dtype","pred_dtype",
               "pearson_raw","pearson","mse","mae","ev","r2","calib_a","calib_b"]
        hdr += [f"pred_{c}" for c in pred_meta_cols] + [f"targ_{c}" for c in targ_meta_cols]
        w.writerow(hdr)
        for rk, d in enumerate(rows_sorted, start=1):
            pe = d["pred_meta"]; te2 = d["targ_meta"]
            pred_meta_vals = [pe.get(c, "") for c in pred_meta_cols]
            targ_meta_vals = [te2.get(c, "") for c in targ_meta_cols]
            w.writerow([
                rk, d["targ_idx"], d["pred_idx"], d.get("targ_dtype",""), d.get("pred_dtype",""),
                d["pearson_raw"], d["pearson"], d["mse"], d["mae"], d["ev"], d["r2"], d["a"], d["b"]
            ] + pred_meta_vals + targ_meta_vals)

# --------------------- Per-target worker ------------------------

def _eval_one_target(payload):
    (ti, te_meta, targ_dtype, targ_path, use_targ_stat, regions, bin_bp, plot_sample,
     hist_bins, pairs_cap, pred_items, pred_meta_cols, targ_meta_cols,
     outdir, cache_dir, progress, flush_every, calibrate_linear, calib_bins,
     intra_threads, seed, do_per_target_plots) = payload

    _set_intra_threads(intra_threads)

    rng = np.random.default_rng(seed + ti)
    targ_dir_root = os.path.join(outdir, "per_target")
    os.makedirs(targ_dir_root, exist_ok=True)

    targ_ident = str(te_meta.get("identifier", f"idx{ti}"))
    targ_dir = os.path.join(targ_dir_root, f"idx{ti}__{sanitize_name(targ_ident)}")
    os.makedirs(targ_dir, exist_ok=True)

    # Open tbw here (avoid sharing pyBigWig handles across processes)
    tbw = open_bw(targ_path)
    t_vec = get_binned_vector_cached(
        targ_path, tbw, regions, bin_bp,
        te_meta.get("sum_stat","mean") if use_targ_stat else "mean",
        cache_dir
    )
    tbw.close()
    if t_vec.size == 0:
        _progress_print(f"[WARN] No target data after binning for targ idx={ti}", progress)
        return (ti, None, None, None, targ_dir, [])

    # Prepare rankings file (header)
    rank_path = os.path.join(targ_dir, "rankings.tsv")
    with open(rank_path, "w", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        hdr = ["rank","targ_idx","pred_idx","targ_dtype","pred_dtype",
               "pearson_raw","pearson","mse","mae","ev","r2","calib_a","calib_b"]
        hdr += [f"pred_{c}" for c in pred_meta_cols] + [f"targ_{c}" for c in targ_meta_cols]
        w.writerow(hdr)

    per_rows = []
    best_numeric = None
    t0 = time.time()
    N = len(pred_items)
    _progress_print(f"[INFO] Target idx={ti} ident={targ_ident}  preds={N}", progress)

    for j,(pi, pe_meta, pred_path) in enumerate(pred_items, start=1):
        pbw = open_bw(pred_path)
        p_vec = get_binned_vector_cached(
            pred_path, pbw, regions, bin_bp,
            pe_meta.get("sum_stat","mean"),
            cache_dir
        )
        pbw.close()
        if p_vec.size == 0:
            continue
        n = min(len(p_vec), len(t_vec))
        if n == 0:
            continue
        pv = p_vec[:n].astype(np.float64, copy=False)
        tv = t_vec[:n].astype(np.float64, copy=False)

        r_raw = pearson_raw(pv, tv)

        a, b = 1.0, 0.0
        if calibrate_linear and n > 0:
            m = min(calib_bins, n)
            idx = rng.choice(n, size=m, replace=False)
            X = np.vstack([pv[idx], np.ones(m)]).T
            try:
                a, b = np.linalg.lstsq(X, tv[idx], rcond=None)[0]
            except Exception:
                a, b = 1.0, 0.0
        pv_cal = a * pv + b
        r, mse, mae, ev, r2 = metrics_all(pv_cal, tv)

        pred_dtype = parse_dtype_from_desc(str(pe_meta.get("description","")))
        row = {
            "targ_idx": ti, "pred_idx": pi,
            "pearson_raw": r_raw, "pearson": r, "mse": mse, "mae": mae, "ev": ev, "r2": r2, "a": a, "b": b,
            "pred_meta": pe_meta, "targ_meta": te_meta,
            "pred_dtype": pred_dtype, "targ_dtype": targ_dtype,
            "_pv": pv if pairs_cap else None,
            "_tv": tv if pairs_cap else None
        }
        per_rows.append(row)
        if (best_numeric is None) or (np.isfinite(r_raw) and r_raw > best_numeric["pearson_raw"]):
            best_numeric = row

        # progress & intermittent flush
        if progress and (j == 1 or j % 8 == 0 or j == N):
            elapsed = time.time() - t0
            rate = j / max(elapsed,1e-6)
            eta = (N - j)/max(rate,1e-6)
            _progress_print(f"  [target idx={ti}] {j}/{N} preds  {rate:.2f}/s  ETA {eta/60:.1f}m", progress)

        if flush_every and (j % flush_every == 0 or j == N):
            _write_sorted_rankings(rank_path, per_rows, pred_meta_cols, targ_meta_cols, targ_dtype=targ_dtype)

    # final sort + write (ensures consistent order)
    _write_sorted_rankings(rank_path, per_rows, pred_meta_cols, targ_meta_cols, targ_dtype=targ_dtype)

    # choose bests (prioritized vs numeric)
    per_rows_sorted = _dtype_prioritized_sort(per_rows, targ_dtype)
    top_prioritized = per_rows_sorted[0] if per_rows_sorted else None

    # per-target plots here if requested
    if do_per_target_plots and per_rows:
        # histogram of r_raw across preds
        rvals_target = np.array([d["pearson_raw"] for d in per_rows], dtype=float)
        save_hist(rvals_target, f"Correlations vs target: {targ_ident}", "Pearson (raw)",
                  os.path.join(targ_dir, "pearson_hist.png"))

    if do_per_target_plots and top_prioritized and pairs_cap:
        pv = top_prioritized.get("_pv"); tv = top_prioritized.get("_tv")
        if pv is not None and tv is not None:
            n = min(pv.size, tv.size)
            take = min(n, pairs_cap) if pairs_cap else 0
            if take > 0:
                idx = np.arange(n) if take == n else np.random.default_rng(123).choice(n, size=take, replace=False)
                X = pv[idx]; Y = tv[idx]
                np.savez_compressed(os.path.join(targ_dir, "plot_pairs.npz"), pred=X, target=Y)
                pred_idx = top_prioritized["pred_idx"]
                save_scatter_with_fit(X, Y, f"Best (dtype-prioritized): pred idx {pred_idx} vs {targ_ident}",
                                      os.path.join(targ_dir, "scatter_global.png"), sample=plot_sample)
                save_calibration_curve(X, Y, os.path.join(targ_dir, "calibration.png"))
                plt = _mpl()
                plt.figure(figsize=(6,4))
                plt.hist((Y - X)[np.isfinite(Y - X)], bins=50)
                plt.xlabel("Residual (target - pred)"); plt.ylabel("Count")
                plt.title(f"Residuals — best (dtype-prioritized) for {targ_ident}")
                out_png = os.path.join(targ_dir, "residual_hist.png")
                plt.tight_layout(); plt.savefig(out_png, dpi=300); plt.savefig(out_png.replace(".png",".pdf")); plt.close()

    return (ti, top_prioritized, best_numeric, per_rows, targ_dir, per_rows_sorted)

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
    ap.add_argument("--collect-pairs", type=int, default=2_000_000, help="(Deprecated) Per-target best-pair pairs cap")
    ap.add_argument("--outdir", default="eval_zero_shot_out")

    # New controls
    ap.add_argument("--progress", action="store_true", help="Show per-target and per-pred progress with ETA")
    ap.add_argument("--limit-targets", type=int, default=0, help="Evaluate only first N targets (debug)")
    ap.add_argument("--no-plots", action="store_true", help="Skip all plots (both per-target and global)")
    ap.add_argument("--skip-per-target-plots", action="store_true", help="Skip per-target plots only")
    ap.add_argument("--skip-global-plots", action="store_true", help="Skip global plots only")
    ap.add_argument("--cache-dir", default="", help="Directory for on-disk bin cache (.npz per BW/stat/bin/regions)")
    ap.add_argument("--jobs", type=int, default=1, help="Targets in parallel (multiprocessing)")
    ap.add_argument("--intra-threads", type=int, default=0, help="Threads per worker for BLAS/OpenMP")
    ap.add_argument("--flush-every", type=int, default=8, help="Write partial rankings every K preds")
    ap.add_argument("--pairs-cap", type=int, default=None, help="Cap saved pairs for plots (replaces --collect-pairs)")

    args = ap.parse_args()

    # Back-compat + plot flag logic
    if args.pairs_cap is None:
        args.pairs_cap = args.collect_pairs

    # If --no-plots is set, it implies skipping both kinds unless user explicitly overrode
    if args.no_plots:
        if not args.skip_per_target_plots and not args.skip_global_plots:
            args.skip_per_target_plots = True
            args.skip_global_plots = True

    os.makedirs(args.outdir, exist_ok=True)

    _set_intra_threads(args.intra_threads)

    # Read lists (with full metadata)
    preds, pred_meta_cols = read_list_with_meta(args.pred_list, use_sumstat=True,  default_sumstat="mean")
    targs, targ_meta_cols = read_list_with_meta(args.targ_list, use_sumstat=args.use_target_sumstat_from_list, default_sumstat="mean")

    # Open BWs (once, just to compute common regions)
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
        _progress_print(f"[INFO] Using whole-genome common regions across {len(pred_bws)} preds and {len(targ_bws)} targets.", args.progress)
    else:
        regions = load_bed(args.eval_bed)
        if not regions:
            raise SystemExit(f"[ERR] No regions loaded from {args.eval_bed}")

    # Close the initially-opened BWs (workers will reopen per-process)
    for bw in list(pred_bws.values()) + list(targ_bws.values()):
        try:
            bw.close()
        except Exception:
            pass

    total_bp = sum(e - s for (_, s, e) in regions)
    est_bins = math.ceil(total_bp / args.bin)
    _progress_print(f"[INFO] Regions: {len(regions)} chunks, ~{est_bins:,} bins per track.", args.progress)

    # Build payloads
    pred_items = [(pi, e.meta, e.path) for pi,e in sorted(pred_map.items())]
    payloads = []
    tkeys = sorted(targ_map.keys())
    if args.limit_targets > 0:
        tkeys = tkeys[:args.limit_targets]

    for ti in tkeys:
        te = targ_map[ti]
        payloads.append((
            ti, te.meta, entry_dtype(te), te.path,
            args.use_target_sumstat_from_list,
            regions, args.bin, args.plot_sample, args.hist_bins,
            args.pairs_cap,
            pred_items, pred_meta_cols, targ_meta_cols, args.outdir,
            args.cache_dir, args.progress, args.flush_every,
            args.calibrate_linear, args.calib_bins, args.intra_threads, 123,
            (not args.skip_per_target_plots)
        ))
    _progress_print(f"[INFO] Launching {len(payloads)} targets with jobs={args.jobs}", args.progress)

    # Run workers
    results = []
    if args.jobs > 1:
        try:
            ctx = mp.get_context("fork")
        except ValueError:
            ctx = mp.get_context("spawn")
        with ctx.Pool(processes=args.jobs) as pool:
            for r in pool.imap_unordered(_eval_one_target, payloads):
                results.append(r)
    else:
        for p in payloads:
            results.append(_eval_one_target(p))

    # Collect results
    prioritized_best = []
    numeric_best = []
    pair_rows = []

    for (ti, top_prioritized, best_numeric, per_rows, targ_dir, per_rows_sorted) in results:
        if per_rows:
            for d in per_rows:
                pe = d["pred_meta"]; te = d["targ_meta"]
                base_cols = [
                    d["targ_idx"], te.get("file",""), te.get("description",""), te.get("sum_stat",""),
                    d["pred_idx"], pe.get("file",""), pe.get("description",""), pe.get("sum_stat",""),
                    d["pearson_raw"], d["pearson"], d["mse"], d["mae"], d["ev"], d["r2"], d["a"], d["b"],
                    d.get("pred_dtype",""), d.get("targ_dtype","")
                ]
                pred_meta_vals = [pe.get(c, "") for c in pred_meta_cols]
                targ_meta_vals = [te.get(c, "") for c in targ_meta_cols]
                pair_rows.append(base_cols + pred_meta_vals + targ_meta_vals)

        if top_prioritized: prioritized_best.append(top_prioritized)
        if best_numeric:    numeric_best.append(best_numeric)

    # ----- Global artifacts -----

    # pairwise_metrics.csv (with dtype + metadata; stable order)
    pairwise_csv = os.path.join(args.outdir, "pairwise_metrics.csv")
    with open(pairwise_csv, "w", newline="") as f:
        w = csv.writer(f)
        hdr = [
            "targ_idx","targ_path","targ_desc","targ_sum_stat",
            "pred_idx","pred_path","pred_desc","pred_sum_stat",
            "pearson_raw","pearson","mse","mae","explained_variance","r2","calib_a","calib_b",
            "pred_dtype","targ_dtype"
        ] + [f"pred_{c}" for c in pred_meta_cols] + [f"targ_{c}" for c in targ_meta_cols]
        w.writerow(hdr)
        for row in pair_rows:
            w.writerow(row)
    print(f"[INFO] pairwise metrics -> {pairwise_csv} (rows={len(pair_rows)})")

    # summaries (PRIORITIZED best and NUMERIC best)
    def _write_summary(path, dlist):
        with open(path, "w", newline="") as f:
            w = csv.writer(f, delimiter="\t")
            w.writerow(["targ_idx","pred_idx","targ_dtype","pred_dtype",
                        "pearson_raw","pearson","mse","mae","ev","r2","a","b",
                        "pred_identifier","targ_identifier"])
            for d in dlist:
                pe = d["pred_meta"]; te = d["targ_meta"]
                pid = str(pe.get("identifier",""))
                tid = str(te.get("identifier",""))
                w.writerow([d["targ_idx"], d["pred_idx"], d.get("targ_dtype",""), d.get("pred_dtype",""),
                            d["pearson_raw"], d["pearson"], d["mse"], d["mae"], d["ev"], d["r2"], d["a"], d["b"],
                            pid, tid])

    prioritized_best_sorted = sorted([d for d in prioritized_best if d is not None],
                                     key=lambda d: (-(d["pearson_raw"] if np.isfinite(d["pearson_raw"]) else -np.inf)))
    _write_summary(os.path.join(args.outdir, "summary_best_per_target_prioritized.tsv"), prioritized_best_sorted)

    if numeric_best:
        numeric_best_sorted = sorted([d for d in numeric_best if d is not None],
                                     key=lambda d: (-(d["pearson_raw"] if np.isfinite(d["pearson_raw"]) else -np.inf)))
        _write_summary(os.path.join(args.outdir, "summary_best_per_target_numeric.tsv"), numeric_best_sorted)

    # ----- Global plots (respect flags) -----
    if not args.skip_global_plots:
        best_vals = [d["pearson_raw"] for d in prioritized_best_sorted]
        best_labels = [str(d["targ_meta"].get("identifier", f"idx{d['targ_idx']}")) for d in prioritized_best_sorted]
        save_bar(best_vals, best_labels, "Best (dtype-prioritized) correlation per target",
                 os.path.join(args.outdir, "best_per_target_bar.png"))
        save_hist(np.array(best_vals, dtype=float), "Best (dtype-prioritized) per-target correlations", "Pearson (raw)",
                  os.path.join(args.outdir, "best_per_target_hist.png"))

    # summary.json over PRIORITIZED-best
    rvals = np.array([d["pearson_raw"] for d in prioritized_best_sorted], dtype=float)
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

    # means of error metrics across PRIORITIZED-best set
    mse_vals = np.array([d["mse"] for d in prioritized_best_sorted], dtype=float)
    mae_vals = np.array([d["mae"] for d in prioritized_best_sorted], dtype=float)
    ev_vals  = np.array([d["ev"]  for d in prioritized_best_sorted], dtype=float)
    r2_vals  = np.array([d["r2"]  for d in prioritized_best_sorted], dtype=float)

    summary = {
        "set": "best_per_target_dtype_prioritized",
        "n_targets": len(prioritized_best_sorted),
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
    print(f"[INFO] Per-target reports -> {os.path.join(args.outdir, 'per_target')}")

if __name__ == "__main__":
    main()

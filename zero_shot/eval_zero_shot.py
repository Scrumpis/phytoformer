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
from typing import List, Tuple, Dict, Any, Optional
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
    if m.sum() < 2: return np.nan
    xc = x[m] - x[m].mean()
    yc = y[m] - y[m].mean()
    den = np.sqrt((xc*xc).sum() * (yc*yc).sum())
    if not np.isfinite(den) or den <= 0:
        return np.nan
    return float((xc*yc).sum()/den)

def metrics_all(x: np.ndarray, y: np.ndarray):
    m = np.isfinite(x) & np.isfinite(y)
    if m.sum() < 2: return (np.nan, np.nan, np.nan, np.nan, np.nan)
    x = x[m]; y = y[m]
    xc = x - x.mean(); yc = y - y.mean()
    den = np.sqrt((xc*xc).sum() * (yc*yc).sum())
    r = float((xc*yc).sum()/den) if np.isfinite(den) and den > 0 else np.nan
    d = x - y
    mse = float(np.mean(d*d))
    mae = float(np.mean(np.abs(d)))
    ev  = float(1.0 - np.var(y - x)/(np.var(y)+1e-12))
    r2  = float(1.0 - np.sum((y - x)**2)/ (np.sum((y - y.mean())**2)+1e-12))
    return (r, mse, mae, ev, r2)

# ---------------- Region-aware normalization core ----------------

_REGION_RE = re.compile(r"^(?P<base>[^:]+)(?::(?P<start>\d+)[-\.]{1,2}(?P<end>\d+))?$")

def _parse_region_name(raw_name: str) -> Tuple[str, int, Optional[int]]:
    """
    Returns (base_name, offset, end) where:
      - base_name: 'Chr4' for 'Chr4:9292529-18585056' (or raw_name if no range)
      - offset: integer to ADD to raw intervals to map to absolute coords
      - end: parsed end coordinate if present, else None
    """
    m = _REGION_RE.match(raw_name)
    if not m:
        return raw_name, 0, None
    base = m.group("base"); s = m.group("start"); e = m.group("end")
    if s is None:
        return base, 0, None
    return base, int(s) - 1, int(e)

def _build_maps(bw: pyBigWig.pyBigWig):
    """
    raw2info: raw chrom -> (base, offset, end, raw_len)
    base2segs: base -> list of segments as (abs_start, abs_end)
    """
    raw2info: Dict[str, Tuple[str,int,Optional[int],int]] = {}
    base2segs: Dict[str, List[Tuple[int,int]]] = {}
    chroms = bw.chroms()
    for raw, raw_len in chroms.items():
        base, off, end = _parse_region_name(raw)
        raw2info[raw] = (base, off, end, int(raw_len))
        base2segs.setdefault(base, []).append((off, off + int(raw_len)))
    # normalize segments per base (union)
    for base in list(base2segs.keys()):
        base2segs[base] = _union_intervals(base2segs[base])
    return raw2info, base2segs

def _union_intervals(iv: List[Tuple[int,int]]) -> List[Tuple[int,int]]:
    if not iv: return []
    iv = sorted(iv)
    out = [iv[0]]
    for s,e in iv[1:]:
        ps,pe = out[-1]
        if s <= pe:
            out[-1] = (ps, max(pe,e))
        else:
            out.append((s,e))
    return out

def _intersect_interval_sets(a: List[Tuple[int,int]], b: List[Tuple[int,int]]) -> List[Tuple[int,int]]:
    i, j, out = 0, 0, []
    while i < len(a) and j < len(b):
        s = max(a[i][0], b[j][0]); e = min(a[i][1], b[j][1])
        if s < e:
            out.append((s,e))
        if a[i][1] < b[j][1]:
            i += 1
        else:
            j += 1
    return out

def _collect_intervals_abs(bw: pyBigWig.pyBigWig, raw2info, base: str, s_abs: int, e_abs: int) -> List[Tuple[int,int,float]]:
    """
    Gather all intervals from any raw segment of this bigWig that contributes to [s_abs,e_abs) on base,
    returning shifted absolute intervals (s,e,val).
    """
    out = []
    chroms = bw.chroms()
    for raw, (b, off, _end, raw_len) in raw2info.items():
        if b != base: continue
        # Project to local coords
        ls = s_abs - off; le = e_abs - off
        if le <= 0 or ls >= raw_len:  # no overlap
            continue
        q_s = max(0, ls); q_e = min(raw_len, le)
        if q_s >= q_e: continue
        iv = bw.intervals(raw, q_s, q_e) or []
        for s0,e0,v in iv:
            out.append((s0 + off, e0 + off, float(v)))
    return out

def _rasterize_bins(intervals_abs: List[Tuple[int,int,float]], start: int, end: int, bin_bp: int, stat: str) -> np.ndarray:
    """
    Convert absolute intervals -> fixed bins. stat in {"mean","sum"}.
    Missing coverage is treated as 0. (This matches many practical uses when comparing tracks.)
    """
    n_bins = int(np.ceil((end - start)/bin_bp))
    if n_bins <= 0:
        return np.array([], dtype=np.float64)
    acc = np.zeros(n_bins, dtype=np.float64)
    cov = np.zeros(n_bins, dtype=np.float64)  # coverage length per bin (for mean)

    if not intervals_abs:
        # all zeros
        return acc

    for s,e,v in intervals_abs:
        s = max(s, start); e = min(e, end)
        if s >= e: continue
        b0 = (s - start) // bin_bp
        b1 = (e - start - 1) // bin_bp
        for b in range(int(b0), int(b1) + 1):
            bs = start + b*bin_bp
            be = min(bs + bin_bp, end)
            ov_s = max(s, bs)
            ov_e = min(e, be)
            w = max(0, ov_e - ov_s)
            if w <= 0: continue
            if stat == "sum":
                acc[b] += v * w
            else:  # mean
                acc[b] += v * w
                cov[b] += w

    if stat == "sum":
        return acc
    # mean: divide by bin width (not just covered) → treat gaps as 0
    # (consistent with many bigWig usages when comparing signals)
    binw = float(bin_bp)
    # last bin may be shorter
    for i in range(n_bins):
        w = binw
        if start + (i+1)*bin_bp > end:
            w = end - (start + i*bin_bp)
        if w <= 0: w = binw
        acc[i] = acc[i] / w
    return acc

def bw_binned_vector_abs(bw: pyBigWig.pyBigWig, raw2info, regions_abs: List[Tuple[str,int,int]], bin_bp: int, stat: str="mean") -> np.ndarray:
    out = []
    stat = "mean" if stat not in ("mean","sum") else stat
    for base, s, e in regions_abs:
        if e <= s: continue
        iv = _collect_intervals_abs(bw, raw2info, base, s, e)
        arr = _rasterize_bins(iv, s, e, bin_bp, stat)
        out.append(arr)
    return np.concatenate(out) if out else np.array([], dtype=np.float64)

def derive_common_regions_abs(pred_entries: Dict[int, str],
                              targ_entries: Dict[int, str],
                              use_eval_bed: Optional[List[Tuple[str,int,int]]] = None):
    """
    If eval_bed is provided: treat as absolute regions directly.
    Else: build per-base coverage unions from both sides and intersect them to produce
    absolute regions that both sides can answer.
    """
    if use_eval_bed is not None:
        return use_eval_bed

    def _coverage_union(paths: Dict[int, str]):
        cov: Dict[str, List[Tuple[int,int]]] = {}
        for p in paths.values():
            bw = open_bw(p); raw2info, base2 = _build_maps(bw); bw.close()
            for base, segs in base2.items():
                cov.setdefault(base, []).extend(segs)
        # union per base
        for base in list(cov.keys()):
            cov[base] = _union_intervals(cov[base])
        return cov

    pred_cov = _coverage_union(pred_entries)
    targ_cov = _coverage_union(targ_entries)
    common_bases = sorted(set(pred_cov.keys()) & set(targ_cov.keys()))
    if not common_bases:
        raise SystemExit("[ERR] No common base chromosomes after normalization.")
    regions: List[Tuple[str,int,int]] = []
    for base in common_bases:
        inter = _intersect_interval_sets(pred_cov[base], targ_cov[base])
        for s,e in inter:
            if e > s:
                regions.append((base, s, e))
    if not regions:
        raise SystemExit("[ERR] No overlapping absolute regions after normalization.")
    return regions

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
    plt.title(f"{title}\n$r$={corr:.3f}, slope={slope:.3f}, intercept={intercept:.3f}")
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
    """Content identity for every ordered evaluation interval and bin size."""
    h = hashlib.md5()
    h.update(f"bin={int(bin_bp)}\n".encode())
    for chrom, start, end in regions:
        h.update(f"{chrom}\t{int(start)}\t{int(end)}\n".encode())
    return h.hexdigest()

def get_binned_vector_abs_cached(bw_path, regions_abs, bin_bp, stat, cache_dir):
    if not cache_dir:
        bw = open_bw(bw_path); raw2info, _ = _build_maps(bw)
        v = bw_binned_vector_abs(bw, raw2info, regions_abs, bin_bp, stat)
        bw.close()
        return v
    os.makedirs(cache_dir, exist_ok=True)
    try:
        st = os.stat(bw_path)
        file_identity = f"{st.st_size}|{st.st_mtime_ns}"
    except Exception:
        file_identity = "unavailable"
    sig = _regions_sig(regions_abs, bin_bp)
    key = hashlib.md5(f"ABS|{bw_path}|{file_identity}|{bin_bp}|{stat}|{sig}".encode()).hexdigest()
    npz = os.path.join(cache_dir, f"{key}.npz")
    if os.path.exists(npz):
        try:
            return np.load(npz)["v"]
        except Exception:
            pass
    bw = open_bw(bw_path); raw2info, _ = _build_maps(bw)
    v = bw_binned_vector_abs(bw, raw2info, regions_abs, bin_bp, stat)
    bw.close()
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
    (ti, te_meta, targ_dtype, targ_path, use_targ_stat, regions_abs, bin_bp, plot_sample,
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

    # Target vector (ABS-aware)
    t_vec = get_binned_vector_abs_cached(
        targ_path, regions_abs, bin_bp,
        te_meta.get("sum_stat","mean") if use_targ_stat else "mean",
        cache_dir
    )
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
        p_vec = get_binned_vector_abs_cached(
            pred_path, regions_abs, bin_bp,
            pe_meta.get("sum_stat","mean"),
            cache_dir
        )
        if p_vec.size == 0:
            continue
        if len(p_vec) != len(t_vec):
            raise RuntimeError(
                f"Binned-vector length mismatch for target {ti} and prediction {pi}: "
                f"target={len(t_vec)}, prediction={len(p_vec)}"
            )
        n = len(t_vec)
        if n == 0:
            continue
        pv = p_vec.astype(np.float64, copy=False)
        tv = t_vec.astype(np.float64, copy=False)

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

        if progress and (j == 1 or j % 8 == 0 or j == N):
            elapsed = time.time() - t0
            rate = j / max(elapsed,1e-6)
            eta = (N - j)/max(rate,1e-6)
            _progress_print(f"  [target idx={ti}] {j}/{N} preds  {rate:.2f}/s  ETA {eta/60:.1f}m", progress)

        if flush_every and (j % flush_every == 0 or j == N):
            _write_sorted_rankings(rank_path, per_rows, pred_meta_cols, targ_meta_cols, targ_dtype=targ_dtype)

    _write_sorted_rankings(rank_path, per_rows, pred_meta_cols, targ_meta_cols, targ_dtype=targ_dtype)

    per_rows_sorted = _dtype_prioritized_sort(per_rows, targ_dtype)
    top_prioritized = per_rows_sorted[0] if per_rows_sorted else None

    if (not do_per_target_plots) or (not per_rows):
        return (ti, top_prioritized, best_numeric, per_rows, targ_dir, per_rows_sorted)

    rvals_target = np.array([d["pearson_raw"] for d in per_rows], dtype=float)
    save_hist(rvals_target, f"Correlations vs target: {targ_ident}", "Pearson (raw)",
              os.path.join(targ_dir, "pearson_hist.png"))

    if top_prioritized and pairs_cap:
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
    ap.add_argument("--eval-bed", default="", help="Optional BED of regions (absolute coords). Omit to use covered-overlap.")
    ap.add_argument("--whole-genome", action="store_true", help="Alias for: ignore --eval-bed and use covered-overlap.")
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

    if args.pairs_cap is None:
        args.pairs_cap = args.collect_pairs

    if args.no_plots:
        if not args.skip_per_target_plots and not args.skip_global_plots:
            args.skip_per_target_plots = True
            args.skip_global_plots = True

    os.makedirs(args.outdir, exist_ok=True)

    _set_intra_threads(args.intra_threads)

    # Read lists (with full metadata)
    preds, pred_meta_cols = read_list_with_meta(args.pred_list, use_sumstat=True,  default_sumstat="mean")
    targs, targ_meta_cols = read_list_with_meta(args.targ_list, use_sumstat=args.use_target_sumstat_from_list, default_sumstat="mean")

    pred_map = {e.idx: e for e in preds}
    targ_map = {e.idx: e for e in targs}
    if not pred_map or not targ_map:
        raise SystemExit("[ERR] No entries in pred/targ lists.")

    # Regions (absolute)
    regions_abs: List[Tuple[str,int,int]]
    if args.whole_genome or not args.eval_bed:
        regions_abs = derive_common_regions_abs(
            {i: e.path for i,e in pred_map.items()},
            {i: e.path for i,e in targ_map.items()},
            use_eval_bed=None
        )
        _progress_print(
            f"[INFO] Using covered-overlap absolute regions across {len(pred_map)} preds "
            f"and {len(targ_map)} targets (chunks={len(regions_abs)}).",
            args.progress,
        )
    else:
        regions_abs = load_bed(args.eval_bed)
        if not regions_abs:
            raise SystemExit(f"[ERR] No regions loaded from {args.eval_bed}")
        _progress_print(f"[INFO] Using eval BED with {len(regions_abs)} regions (absolute coords).", args.progress)

    total_bp = sum(e - s for (_, s, e) in regions_abs)
    est_bins = math.ceil(total_bp / args.bin)
    _progress_print(f"[INFO] Regions: {len(regions_abs)} chunks, ~{est_bins:,} bins per track (bin={args.bin}).", args.progress)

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
            regions_abs, args.bin, args.plot_sample, args.hist_bins,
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

    if not args.skip_global_plots:
        best_vals = [d["pearson_raw"] for d in prioritized_best_sorted]
        best_labels = [str(d["targ_meta"].get("identifier", f"idx{d['targ_idx']}")) for d in prioritized_best_sorted]
        save_bar(best_vals, best_labels, "Best (dtype-prioritized) correlation per target",
                 os.path.join(args.outdir, "best_per_target_bar.png"))
        save_hist(np.array(best_vals, dtype=float), "Best (dtype-prioritized) per-target correlations", "Pearson (raw)",
                  os.path.join(args.outdir, "best_per_target_hist.png"))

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

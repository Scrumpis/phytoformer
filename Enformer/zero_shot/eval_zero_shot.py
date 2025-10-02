#!/usr/bin/env python3
# eval_zero_shot.py
#
# Pairwise eval of zero-shot predicted bigWigs vs target bigWigs on a fixed bin grid (default 128 bp).
# - Supports pattern inputs or TSV/CSV lists (lists take precedence).
# - Bins each BW with pyBigWig.stats using per-track sum_stat when available ('mean' default; also supports 'sum').
# - Pearson is computed on RAW values (no calibration).
# - Optional linear calibration y ≈ a*x + b applied to predictions ONLY for MSE/MAE/EV/R2.
# - Outputs: long-form CSV of all pred×targ pairs; prints Top-20 targets by best-matching pred.
#
# Example (lists):
#   python eval_zero_shot.py \
#     --pred-list preds_list.tsv \
#     --targ-list targets_list.tsv \
#     --eval-bed regions.bed \
#     --bin 128 \
#     --use-target-sumstat-from-list \
#     --calibrate-linear --calib-bins 200000 \
#     --outdir eval_zs
#
# Example (patterns):
#   python eval_zero_shot.py \
#     --pred-pattern "preds/track_{idx}.bw" \
#     --targ-pattern "targets/track_{idx}.bw" \
#     --num-tracks 176 \
#     --eval-bed regions.bed \
#     --bin 128 \
#     --outdir eval_zs

import os, csv, argparse
from typing import List, Tuple, Optional, Dict, Any
import numpy as np

try:
    import pyBigWig
except Exception as e:
    raise SystemExit("pyBigWig is required. pip install pyBigWig") from e

try:
    import pandas as pd
except Exception:
    pd = None  # graceful degradation for list parsing / pretty printing


# ---------------------------- Data types ----------------------------

class TrackEntry:
    def __init__(self, idx: int, path: str, desc: str = "", sum_stat: str = "mean"):
        self.idx = int(idx)
        self.path = path
        self.desc = desc
        self.sum_stat = sum_stat  # 'mean' (default) or 'sum'


# ---------------------------- IO helpers ---------------------------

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

def read_list_tsv(path: str, use_sumstat: bool, default_sumstat: str = "mean") -> List[TrackEntry]:
    """
    Expect a table with at least:
      index <tab> ... <tab> file <tab> ... [sum_stat] [description]
    Robust to extra/missing columns; detects by header names when present.

    Recognized column name variants (case-insensitive):
      - index
      - file (fallbacks: bw, bigwig, path)
      - sum_stat  (optional; if missing or NaN -> default_sumstat)
      - description (optional; fallbacks: identifier, name, track, assay)
    """
    if pd is None:
        raise SystemExit("pandas is required to use --pred-list/--targ-list. pip install pandas")
    df = pd.read_csv(path, sep=None, engine="python")
    cols = {str(c).lower(): c for c in df.columns}

    col_index = cols.get("index", df.columns[0])
    col_file = cols.get("file", None)
    if col_file is None:
        for c in df.columns:
            if str(c).lower() in {"bw","bigwig","path"}:
                col_file = c
                break
    if col_file is None:
        raise SystemExit(f"[ERR] Could not find a 'file' column in {path}")

    col_sum  = cols.get("sum_stat", None)
    col_desc = cols.get("description", None)
    if col_desc is None:
        for guess in ["identifier","name","track","assay"]:
            if guess in cols:
                col_desc = cols[guess]
                break

    entries: List[TrackEntry] = []
    for _, row in df.iterrows():
        idx = int(row[col_index])
        pth = str(row[col_file])

        ss = default_sumstat
        if use_sumstat and (col_sum is not None):
            val = row[col_sum]
            if not (pd.isna(val) if pd is not None else (val is None)):
                v = str(val).strip().lower()
                if v in ("mean","sum"):
                    ss = v

        desc = ""
        if col_desc is not None and not pd.isna(row[col_desc]):
            desc = str(row[col_desc]).strip().replace("\n"," ")

        entries.append(TrackEntry(idx=idx, path=pth, desc=desc, sum_stat=ss))
    return entries


# --------------------------- Metric helpers ------------------------

def pearson_raw(x: np.ndarray, y: np.ndarray) -> float:
    m = np.isfinite(x) & np.isfinite(y)
    if not m.any(): return np.nan
    xc = x[m] - x[m].mean()
    yc = y[m] - y[m].mean()
    den = np.sqrt((xc*xc).sum() * (yc*yc).sum()) + 1e-12
    return float((xc*yc).sum()/den)

def metrics_all(x: np.ndarray, y: np.ndarray) -> Tuple[float,float,float,float,float]:
    """Returns (pearson, mse, mae, ev, r2) for pred x vs target y."""
    m = np.isfinite(x) & np.isfinite(y)
    if not m.any(): return (np.nan, np.nan, np.nan, np.nan, np.nan)
    x = x[m]; y = y[m]
    # Pearson
    xc = x - x.mean(); yc = y - y.mean()
    den = np.sqrt((xc*xc).sum() * (yc*yc).sum()) + 1e-12
    r = float((xc*yc).sum()/den)
    # Errors
    d = x - y
    mse = float(np.mean(d*d))
    mae = float(np.mean(np.abs(d)))
    ev  = float(1.0 - np.var(y - x)/(np.var(y)+1e-12))
    r2  = float(1.0 - np.sum((y - x)**2)/ (np.sum((y - y.mean())**2)+1e-12))
    return (r, mse, mae, ev, r2)


# -------------------------- Binning helper -------------------------

def bw_binned_vector(bw: pyBigWig.pyBigWig, regions: List[Tuple[str,int,int]], bin_bp: int, stat: str="mean") -> np.ndarray:
    """Concatenate pyBigWig.stats values over regions using given stat ('mean' or 'sum')."""
    out = []
    chroms = set(bw.chroms().keys())
    stat = "mean" if stat not in ("mean","sum") else stat
    for chrom, s, e in regions:
        if chrom not in chroms:
            continue
        L = e - s
        if L <= 0:
            continue
        n_bins = int(np.ceil(L / bin_bp))
        vals = bw.stats(chrom, s, e, nBins=n_bins, type=stat)
        arr = np.array([np.nan if v is None else float(v) for v in vals], dtype=np.float64)
        out.append(arr)
    return np.concatenate(out) if out else np.array([], dtype=np.float64)


# ------------------------------- Main ------------------------------

def main():
    ap = argparse.ArgumentParser()
    # Patterns (used only if lists are not provided)
    ap.add_argument("--pred-pattern", default="", help="Pattern with {idx} for predicted BWs, e.g. preds/track_{idx}.bw")
    ap.add_argument("--targ-pattern", default="", help="Pattern with {idx} for target BWs, e.g. targets/track_{idx}.bw")
    ap.add_argument("--indices", default="", help="Comma list of 0-based indices (used with patterns).")
    ap.add_argument("--num-tracks", type=int, default=176, help="Total tracks if --indices not provided (patterns mode).")

    # Lists (take precedence if provided)
    ap.add_argument("--pred-list", default="", help="TSV/CSV listing predicted tracks (index,file[,sum_stat,description,...])")
    ap.add_argument("--targ-list", default="", help="TSV/CSV listing target tracks (index,file[,sum_stat,description,...])")
    ap.add_argument("--use-target-sumstat-from-list", action="store_true",
                    help="If set, use each target's sum_stat column ('mean' or 'sum'); else use mean.")

    # Eval regions & binning
    ap.add_argument("--eval-bed", required=True, help="BED of regions to evaluate")
    ap.add_argument("--bin", type=int, default=128, help="Bin size in bp (default 128)")

    # Calibration (optional)
    ap.add_argument("--calibrate-linear", action="store_true",
                    help="Fit y ≈ a*x + b on a subset per pair; apply to preds for MSE/MAE/EV/R2 (Pearson stays raw).")
    ap.add_argument("--calib-bins", type=int, default=200000, help="Num bins to sample for calibration fit.")

    # Output
    ap.add_argument("--outdir", default="eval_zero_shot_out", help="Output directory")

    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    rng = np.random.default_rng(123)

    # Regions
    regions = load_bed(args.eval_bed)
    if not regions:
        raise SystemExit(f"[ERR] No regions loaded from {args.eval_bed}")

    # Resolve track lists
    preds: List[TrackEntry] = []
    targs: List[TrackEntry] = []

    if args.pred_list and args.targ_list:
        # NEW: read pred sum_stat from list (default=mean)
        preds = read_list_tsv(args.pred_list, use_sumstat=True, default_sumstat="mean")
        # target side optional
        targs = read_list_tsv(args.targ_list, use_sumstat=args.use_target_sumstat_from_list, default_sumstat="mean")
    else:
        # patterns mode
        if not args.pred_pattern or not args.targ_pattern:
            raise SystemExit("[ERR] Provide either --pred-list/--targ-list OR both --pred-pattern and --targ-pattern.")
        if args.indices.strip():
            idxs = [int(x) for x in args.indices.split(",") if x.strip()]
        else:
            idxs = list(range(args.num_tracks))
        preds = [TrackEntry(idx=i, path=args.pred_pattern.format(idx=i), desc=f"pred_{i}", sum_stat="mean") for i in idxs]
        targs = [TrackEntry(idx=i, path=args.targ_pattern.format(idx=i), desc=f"targ_{i}", sum_stat="mean") for i in idxs]

    # Pre-open all bigWigs (close on exit)
    def _open_all(entries: List[TrackEntry]) -> Dict[int, pyBigWig.pyBigWig]:
        out = {}
        for e in entries:
            try:
                out[e.idx] = open_bw(e.path)
            except FileNotFoundError:
                print(f"[WARN] Missing BW: idx={e.idx} path={e.path}")
        return out

    pred_bws = _open_all(preds)
    targ_bws = _open_all(targs)

    pred_map = {e.idx: e for e in preds if e.idx in pred_bws}
    targ_map = {e.idx: e for e in targs if e.idx in targ_bws}

    # Long-form results
    rows: List[List[Any]] = []

    # For Top-20: keep best pred per target by RAW Pearson
    best_for_target: Dict[int, Dict[str, Any]] = {}

    # Evaluate all pairs
    for ti, te in targ_map.items():
        tbw = targ_bws[ti]
        t_vec = bw_binned_vector(
            tbw, regions, args.bin,
            stat=(te.sum_stat if args.use_target_sumstat_from_list else "mean")
        )
        if t_vec.size == 0:
            print(f"[WARN] No target data after binning for targ idx={ti}")
            continue

        best_entry = None

        for pi, pe in pred_map.items():
            pbw = pred_bws[pi]
            # NEW: use the pred's sum_stat (parsed from pred-list) for binning
            p_vec = bw_binned_vector(pbw, regions, args.bin, stat=pe.sum_stat)

            if p_vec.size == 0:
                continue

            # Ensure same length
            n = min(len(p_vec), len(t_vec))
            if n == 0:
                continue
            pv = p_vec[:n]
            tv = t_vec[:n]

            r_raw = pearson_raw(pv, tv)

            # Optional calibration per pair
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

            rows.append([
                ti, te.path, te.desc, (te.sum_stat if args.use_target_sumstat_from_list else "mean"),
                pi, pe.path, pe.desc, pe.sum_stat,
                r_raw, r, mse, mae, ev, r2, a, b
            ])

            if (best_entry is None) or (np.isfinite(r_raw) and r_raw > best_entry["r_raw"]):
                best_entry = {
                    "targ_idx": ti, "targ_desc": te.desc, "targ_path": te.path,
                    "pred_idx": pi, "pred_desc": pe.desc, "pred_path": pe.path,
                    "r_raw": r_raw, "r": r, "mse": mse, "mae": mae, "ev": ev, "r2": r2, "a": a, "b": b
                }

        if best_entry is not None:
            best_for_target[ti] = best_entry

    # Write long-form CSV (all pairs)
    os.makedirs(args.outdir, exist_ok=True)
    csv_path = os.path.join(args.outdir, "pairwise_metrics.csv")
    with open(csv_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "targ_idx","targ_path","targ_desc","targ_sum_stat",
            "pred_idx","pred_path","pred_desc","pred_sum_stat",
            "pearson_raw","pearson","mse","mae","explained_variance","r2","calib_a","calib_b"
        ])
        for row in rows:
            w.writerow(row)
    print(f"[INFO] pairwise metrics -> {csv_path} (rows={len(rows)})")

    # Print Top-20 targets by best raw Pearson
    best_list = list(best_for_target.values())
    best_list.sort(key=lambda d: (-(d["r_raw"] if np.isfinite(d["r_raw"]) else -np.inf)))
    top20 = best_list[:20]

    print("\nTop-20 targets by best RAW Pearson (targ_idx | targ_col0 | targ_last_col | pred_desc | r_raw | r | MSE | MAE | EV | R2 | a | b)")
    if (args.targ_list and pd is not None and os.path.exists(args.targ_list)):
        try:
            df_targ = pd.read_csv(args.targ_list, sep=None, engine="python", header=0)
            last_col_idx = df_targ.shape[1] - 1
            for d in top20:
                ti = d["targ_idx"]
                row = df_targ[df_targ.iloc[:,0] == ti]
                if not row.empty:
                    c0 = str(row.iloc[0,0])
                    cl = str(row.iloc[0,last_col_idx])
                else:
                    c0 = str(ti); cl = ""
                print(f'{ti:4d} | {c0} | {cl} | {d["pred_desc"]} | {d["r_raw"]:.4f} | {d["r"]:.4f} | {d["mse"]:.4g} | {d["mae"]:.4g} | {d["ev"]:.4f} | {d["r2"]:.
4f} | {d["a"]:.4g} | {d["b"]:.4g}')
        except Exception:
            for d in top20:
                ti = d["targ_idx"]
                print(f'{ti:4d} | {ti} |  | {d["pred_desc"]} | {d["r_raw"]:.4f} | {d["r"]:.4f} | {d["mse"]:.4g} | {d["mae"]:.4g} | {d["ev"]:.4f} | {d["r2"]:.4f} 
| {d["a"]:.4g} | {d["b"]:.4g}')
    else:
        for d in top20:
            ti = d["targ_idx"]
            print(f'{ti:4d} | {ti} |  | {d["pred_desc"]} | {d["r_raw"]:.4f} | {d["r"]:.4f} | {d["mse"]:.4g} | {d["mae"]:.4g} | {d["ev"]:.4f} | {d["r2"]:.4f} | {d
["a"]:.4g} | {d["b"]:.4g}')


if __name__ == "__main__":
    main()

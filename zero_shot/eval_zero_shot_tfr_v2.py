#!/usr/bin/env python3
"""
eval_zero_shot_tfr_v2.py

Apples-to-apples zero-shot evaluation using TFRecords (TEST split only), matching your finetune/eval conventions:

- Load Ath base checkpoint (trunk + Ath head).
- Choose ONE Ath head channel to evaluate (by index or metadata filter).
- Choose ONE target channel from species TFRecords (by index or metadata filter).
- Run Enformer on TEST TFRecords only, compare pred(track_idx) vs target(targ_track_idx).
- Mask all other tracks; mask invalid target bins (non-finite or negative).
- Report: Pearson, MSE, MAE, EV, R2, mean Poisson NLL; plus plots (scatter/calibration/residual/hist).

Notes:
- This assumes TFRecords store:
  - ex["sequence"]: uint8 codes length L, one-hot into 5 then take first 4 (A,C,G,T)
  - ex["target"]: float16/float32 packed, reshaped to (bins, targ_num_tracks)
- This assumes HeadAdapterWrapper output is (B, bins, num_tracks), as in your finetune script.

"""

import argparse
import glob
import json
import os
import random
import re
from contextlib import nullcontext
from typing import Optional, Tuple, List, Dict

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, IterableDataset
from torch.amp import autocast

from enformer_pytorch import from_pretrained
from enformer_pytorch.finetune import HeadAdapterWrapper
from tfrecord.torch.dataset import TFRecordDataset as TFRecordTorchDataset

# matplotlib only (no seaborn)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# ---------------------------- utils ----------------------------

def seed_all(seed: int):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)


def must_glob(pattern: str) -> List[str]:
    paths = sorted(glob.glob(pattern))
    if not paths:
        raise SystemExit(f"[ERR] Glob matched no files: {pattern}")
    return paths


def _read_tsv(path: str) -> List[Dict[str, str]]:
    rows = []
    with open(path, "r") as f:
        header = None
        for ln in f:
            ln = ln.rstrip("\n")
            if not ln:
                continue
            parts = ln.split("\t")
            if header is None:
                header = parts
                continue
            row = {header[i]: (parts[i] if i < len(parts) else "") for i in range(len(header))}
            rows.append(row)
    return rows


def _pick_index_from_meta(meta_tsv: str, pattern: str, index_col: str = "index") -> int:
    """
    Pick a track index from a metadata TSV using a regex (case-insensitive) against the joined row text.
    If multiple matches, chooses the first but prints all matches (so you can tighten the pattern).
    """
    rows = _read_tsv(meta_tsv)
    if not rows:
        raise SystemExit(f"[ERR] No rows in metadata TSV: {meta_tsv}")

    rx = re.compile(pattern, flags=re.IGNORECASE)
    hits = []
    for r in rows:
        blob = " | ".join([f"{k}={v}" for k, v in r.items()])
        if rx.search(blob):
            if index_col not in r:
                raise SystemExit(f"[ERR] index_col='{index_col}' not found in {meta_tsv} header.")
            try:
                idx = int(str(r[index_col]).strip())
            except Exception:
                continue
            hits.append((idx, blob))

    if not hits:
        raise SystemExit(f"[ERR] No metadata rows matched pattern: {pattern}")

    print(f"[META] Matches for pattern={pattern!r}: {len(hits)}")
    for i, (idx, blob) in enumerate(hits[:10], start=1):
        print(f"  {i:>2}. idx={idx}  {blob[:180]}{'...' if len(blob) > 180 else ''}")
    if len(hits) > 10:
        print(f"  ... ({len(hits) - 10} more)")

    chosen = hits[0][0]
    if len(hits) > 1:
        print(f"[META][WARN] Multiple matches; using FIRST idx={chosen}. Consider tightening your regex.")
    else:
        print(f"[META] Selected idx={chosen}.")
    return chosen


def pool_bins_1d(x: torch.Tensor, factor: int, mode: str = "mean") -> torch.Tensor:
    """
    Pool along bin dimension.
    x: (B, bins)
    factor: integer pooling factor
    mode: mean | sum | max
    """
    if factor == 1:
        return x
    B, L = x.shape
    if L % factor != 0:
        raise ValueError(f"Cannot pool bins: bins={L} not divisible by factor={factor}")
    x = x.view(B, L // factor, factor)
    if mode == "mean":
        return x.mean(dim=2)
    if mode == "sum":
        return x.sum(dim=2)
    if mode == "max":
        return x.max(dim=2).values
    raise ValueError(f"Unknown pool mode: {mode}")


def align_pred_target_bins(pred: torch.Tensor, target: torch.Tensor, mode: str = "mean") -> Tuple[torch.Tensor, torch.Tensor]:
    """
    Align prediction and target bin counts by pooling the higher-resolution tensor down
    to the lower-resolution tensor when evenly divisible.

    pred:   (B, pred_bins)
    target: (B, targ_bins)

    returns:
      pred_aligned, target_aligned with matching bin dimension
    """
    pred_bins = pred.shape[1]
    targ_bins = target.shape[1]

    if pred_bins == targ_bins:
        return pred, target

    if pred_bins % targ_bins == 0:
        factor = pred_bins // targ_bins
        print(f"[BINALIGN] Pooling prediction bins {pred_bins} -> {targ_bins} (factor={factor}, mode={mode})")
        pred = pool_bins_1d(pred, factor=factor, mode=mode)
        return pred, target

    if targ_bins % pred_bins == 0:
        factor = targ_bins // pred_bins
        print(f"[BINALIGN] Pooling target bins {targ_bins} -> {pred_bins} (factor={factor}, mode={mode})")
        target = pool_bins_1d(target, factor=factor, mode=mode)
        return pred, target

    raise ValueError(f"Prediction bins ({pred_bins}) and target bins ({targ_bins}) are not compatible.")


# ---------------------------- TFRecord dataset ----------------------------

class EnformerTFRecordDataset(IterableDataset):
    def __init__(self, tfrecord_paths: List[str], num_tracks: int):
        self.paths = tfrecord_paths
        self.num_tracks = int(num_tracks)
        self.desc = {"sequence": "byte", "target": "byte"}

    def __iter__(self):
        for p in self.paths:
            ds = TFRecordTorchDataset(p, index_path=None, description=self.desc, compression_type="gzip")
            for ex in ds:
                # sequence: uint8 codes -> one-hot (A,C,G,T,N) -> take first 4
                seq_codes = np.frombuffer(ex["sequence"], dtype=np.uint8)
                seq = torch.from_numpy(seq_codes.astype(np.int64))
                seq_oh = F.one_hot(seq, num_classes=5).float()[:, :4]  # (L,4)

                # target: float16 or float32 -> (bins, num_tracks)
                buf = ex["target"]
                nbytes = len(buf)
                nt = self.num_tracks
                if nbytes % (2 * nt) == 0:
                    bins = nbytes // (2 * nt)
                    tgt = np.frombuffer(buf, dtype=np.float16).astype(np.float32, copy=False)
                elif nbytes % (4 * nt) == 0:
                    bins = nbytes // (4 * nt)
                    tgt = np.frombuffer(buf, dtype=np.float32)
                else:
                    raise ValueError(f"Bad target buffer size {nbytes} for num_tracks={nt}")

                target = torch.from_numpy(tgt.reshape(bins, nt))  # (bins, nt)

                # guard against NaN/Inf in sequence/targets
                if torch.isnan(seq_oh).any() or torch.isinf(seq_oh).any():
                    continue
                if torch.isnan(target).any() or torch.isinf(target).any():
                    continue

                yield seq_oh, target


# ---------------------------- model wrapper + ckpt loader ----------------------------
# Fix option A: Build HeadAdapterWrapper directly (no extra head/trunk nesting)

def load_base_ckpt_compat(model: nn.Module, ckpt_path: str):
    """
    Compatible loader matching your finetune script style.
    Expects checkpoint may store trunk/head under various prefixes.
    """
    print(f"[CKPT] Loading base checkpoint: {ckpt_path}")
    sd_raw = torch.load(ckpt_path, map_location="cpu")

    # handle common nesting patterns
    sd = sd_raw
    if isinstance(sd_raw, dict):
        for key in ("state_dict", "model", "model_state_dict"):
            if key in sd_raw and isinstance(sd_raw[key], dict):
                sd = sd_raw[key]
                break

    if not isinstance(sd, dict):
        raise ValueError(f"Unexpected checkpoint format: {ckpt_path}")

    # strip DistributedDataParallel prefix if present
    src = {(k[7:] if k.startswith("module.") else k): v
           for k, v in sd.items() if isinstance(v, torch.Tensor)}

    # We want to load into a HeadAdapterWrapper whose keys are:
    #   enformer.* and to_tracks.*
    # Accept checkpoints that may have:
    #   enformer.*, to_tracks.*
    #   head.enformer.*, head.to_tracks.*
    #   trunk.* / head.* variants (older wrappers)
    remapped = {}
    target_sd = model.state_dict()

    for tk in target_sd.keys():
        # Direct match
        if tk in src:
            remapped[tk] = src[tk]
            continue

        # Allow head.* prefix around everything
        hk = f"head.{tk}"
        if hk in src:
            remapped[tk] = src[hk]
            continue

        # Allow trunk/head wrappers
        if tk.startswith("enformer."):
            suf = tk[len("enformer."):]
            cand = [
                f"trunk.{suf}",
                f"head.enformer.{suf}",
                f"head.trunk.{suf}",
            ]
            for ck in cand:
                if ck in src:
                    remapped[tk] = src[ck]
                    break
            continue

        if tk.startswith("to_tracks."):
            suf = tk[len("to_tracks."):]
            cand = [
                f"head.to_tracks.{suf}",
                f"head.head.to_tracks.{suf}",
            ]
            for ck in cand:
                if ck in src:
                    remapped[tk] = src[ck]
                    break
            continue

    incompatible = model.load_state_dict(remapped, strict=False)
    print("[CKPT] missing:", incompatible.missing_keys if incompatible.missing_keys else "(none)")
    print("[CKPT] unexpected:", incompatible.unexpected_keys if incompatible.unexpected_keys else "(none)")


# ---------------------------- TTA helpers ----------------------------

def rc_onehot(x: torch.Tensor) -> torch.Tensor:
    # x: (B,L,4)
    return x.flip(1)[:, :, [3, 2, 1, 0]]

def rc_align_bins(y: torch.Tensor) -> torch.Tensor:
    # y: (B,bins,...) -> reverse bins
    return y.flip(1)

def shift_along_len(x: torch.Tensor, shift: int) -> torch.Tensor:
    # x: (B,L,C) or (B,bins,C)
    if shift == 0:
        return x
    B, L = x.shape[0], x.shape[1]
    if shift > 0:
        pad = torch.zeros((B, shift) + x.shape[2:], device=x.device, dtype=x.dtype)
        out = torch.cat([x[:, shift:, ...], pad], dim=1)
    else:
        k = -shift
        pad = torch.zeros((B, k) + x.shape[2:], device=x.device, dtype=x.dtype)
        out = torch.cat([pad, x[:, :L-k, ...]], dim=1)
    return out

@torch.no_grad()
def predict_with_tta(model, seq, amp_ctx, rc_tta: bool, shift_tta: int):
    preds = []
    with amp_ctx:
        p0 = model(seq)
        preds.append(p0)

        if shift_tta > 0:
            for s in range(-shift_tta, shift_tta + 1):
                if s == 0:
                    continue
                seq_s = shift_along_len(seq, s)
                ps = model(seq_s)
                ps = shift_along_len(ps, -s)
                preds.append(ps)

        if rc_tta:
            seq_rc = rc_onehot(seq)
            prc = model(seq_rc)
            prc = rc_align_bins(prc)
            preds.append(prc)

            if shift_tta > 0:
                for s in range(-shift_tta, shift_tta + 1):
                    if s == 0:
                        continue
                    seq_rc_s = shift_along_len(seq_rc, s)
                    prcs = model(seq_rc_s)
                    prcs = rc_align_bins(prcs)
                    prcs = shift_along_len(prcs, -s)
                    preds.append(prcs)

    return torch.stack(preds, dim=0).mean(dim=0)


# ---------------------------- streaming metrics (single track) ----------------------------

class StreamingPairStats:
    """
    Streaming stats for one (pred, target) scalar per bin:
      - Pearson (via sufficient stats)
      - MSE, MAE
      - EV, R2 (streaming approximations using running means/SS)
      - Mean Poisson NLL (masked)
    Mask is applied per element.
    """
    def __init__(self):
        self.n = 0  # number of valid elements
        self.sum_x = 0.0
        self.sum_y = 0.0
        self.sum_x2 = 0.0
        self.sum_y2 = 0.0
        self.sum_xy = 0.0

        self.sse = 0.0  # sum (y-x)^2
        self.sae = 0.0  # sum |y-x|

        # For R2: we need SST about mean(y). We'll keep running mean and M2 (Welford).
        self.y_mean = 0.0
        self.y_M2 = 0.0

        # Poisson NLL
        self.poiss_sum = 0.0
        self.poiss_n = 0

    def update(self, x: np.ndarray, y: np.ndarray, poiss_nll: Optional[np.ndarray] = None):
        # x,y 1D numpy arrays already masked (valid only)
        if x.size == 0:
            return

        x = x.astype(np.float64, copy=False)
        y = y.astype(np.float64, copy=False)

        self.sum_x += float(x.sum())
        self.sum_y += float(y.sum())
        self.sum_x2 += float((x * x).sum())
        self.sum_y2 += float((y * y).sum())
        self.sum_xy += float((x * y).sum())

        d = y - x
        self.sse += float((d * d).sum())
        self.sae += float(np.abs(d).sum())

        # Welford update for y variance
        for yi in y:
            self.n += 1
            delta = yi - self.y_mean
            self.y_mean += delta / self.n
            delta2 = yi - self.y_mean
            self.y_M2 += delta * delta2

        # Poisson NLL accumulation (already masked)
        if poiss_nll is not None and poiss_nll.size == x.size:
            self.poiss_sum += float(np.sum(poiss_nll.astype(np.float64, copy=False)))
            self.poiss_n += int(poiss_nll.size)

    def pearson(self, eps=1e-12) -> float:
        n = float(self.n)
        if n <= 1:
            return float("nan")
        num = self.sum_xy - (self.sum_x * self.sum_y) / n
        den_x = self.sum_x2 - (self.sum_x * self.sum_x) / n
        den_y = self.sum_y2 - (self.sum_y * self.sum_y) / n
        den = (max(0.0, den_x) * max(0.0, den_y)) ** 0.5 + eps
        r = num / den
        return float(max(-1.0, min(1.0, r)))

    def mse(self) -> float:
        return float(self.sse / max(1, self.n))

    def mae(self) -> float:
        return float(self.sae / max(1, self.n))

    def explained_variance(self) -> float:
        # EV = 1 - Var(y-x)/Var(y)
        if self.n <= 1:
            return float("nan")
        var_y = self.y_M2 / max(1, self.n)
        var_err = self.sse / max(1, self.n)
        return float(1.0 - (var_err / (var_y + 1e-12)))

    def r2(self) -> float:
        # R2 = 1 - SSE/SST, with SST = sum (y - mean(y))^2
        if self.n <= 1:
            return float("nan")
        sst = self.y_M2
        return float(1.0 - (self.sse / (sst + 1e-12)))

    def mean_poisson_nll(self) -> float:
        return float(self.poiss_sum / max(1, self.poiss_n))

    def as_dict(self) -> Dict[str, float]:
        return {
            "n_valid": int(self.n),
            "pearson": self.pearson(),
            "mse": self.mse(),
            "mae": self.mae(),
            "explained_variance": self.explained_variance(),
            "r2": self.r2(),
            "mean_poisson_nll": self.mean_poisson_nll(),
        }


# ---------------------------- plots ----------------------------

def save_scatter_with_fit(x: np.ndarray, y: np.ndarray, title: str, out_png: str, sample: int = 200000):
    if x.size == 0:
        return
    n = x.size
    take = min(sample, n)
    idx = np.random.default_rng(123).choice(n, size=take, replace=False)
    xs, ys = x[idx], y[idx]
    A = np.vstack([xs, np.ones_like(xs)]).T
    slope, intercept = np.linalg.lstsq(A, ys, rcond=None)[0]
    corr = np.corrcoef(xs, ys)[0, 1]
    plt.figure(figsize=(6, 6))
    plt.scatter(xs, ys, s=1, alpha=0.25)
    xline = np.linspace(xs.min(), xs.max(), 200)
    plt.plot(xline, slope * xline + intercept, linewidth=2)
    plt.xlabel("Predicted (softplus)")
    plt.ylabel("Observed target")
    plt.title(f"{title}\nr={corr:.3f}, slope={slope:.3f}, intercept={intercept:.3f}")
    plt.tight_layout()
    plt.savefig(out_png, dpi=300)
    plt.savefig(out_png.replace(".png", ".pdf"))
    plt.close()

def save_calibration_curve(pred: np.ndarray, target: np.ndarray, out_png: str, bins: int = 50):
    if pred.size == 0:
        return
    order = np.argsort(pred)
    pred_sorted = pred[order]
    targ_sorted = target[order]
    splits = np.array_split(np.arange(pred_sorted.shape[0]), bins)
    xp, yp = [], []
    for ix in splits:
        if ix.size == 0:
            continue
        xp.append(pred_sorted[ix].mean())
        yp.append(targ_sorted[ix].mean())
    xp = np.array(xp)
    yp = np.array(yp)
    A = np.vstack([xp, np.ones_like(xp)]).T
    slope, intercept = np.linalg.lstsq(A, yp, rcond=None)[0]
    plt.figure(figsize=(6, 6))
    plt.plot(xp, yp, marker="o", linewidth=1)
    xline = np.linspace(xp.min(), xp.max(), 200)
    plt.plot(xline, slope * xline + intercept, linewidth=2)
    plt.xlabel("Binned mean prediction (softplus)")
    plt.ylabel("Binned mean target")
    plt.title(f"Calibration\nslope={slope:.3f}, intercept={intercept:.3f}")
    plt.tight_layout()
    plt.savefig(out_png, dpi=300)
    plt.savefig(out_png.replace(".png", ".pdf"))
    plt.close()

def save_hist(arr: np.ndarray, title: str, xlabel: str, out_png: str, bins: int = 50):
    if arr.size == 0:
        return
    plt.figure(figsize=(6, 4))
    plt.hist(arr, bins=bins)
    plt.xlabel(xlabel)
    plt.ylabel("Count")
    plt.title(title)
    plt.tight_layout()
    plt.savefig(out_png, dpi=300)
    plt.savefig(out_png.replace(".png", ".pdf"))
    plt.close()


# ---------------------------- main ----------------------------

def main():
    ap = argparse.ArgumentParser(description="Zero-shot TFRecord eval for ONE Ath track vs ONE target track (TEST split only).")

    # model/ckpt
    ap.add_argument("--base_ckpt", required=True, help="Athaliana base checkpoint (trunk + Ath head).")
    ap.add_argument("--num_tracks", type=int, default=176, help="Number of Ath head channels (default 176).")

    # select Ath track
    ap.add_argument("--ath_track_idx", type=int, default=-1, help="Athaliana head channel index to use.")
    ap.add_argument("--ath_meta_tsv", default="", help="Optional Ath metadata TSV containing at least an 'index' column.")
    ap.add_argument("--ath_select", default="", help="Regex (case-insensitive) to pick Ath track from metadata TSV.")
    ap.add_argument("--ath_index_col", default="index", help="Column name in ath_meta_tsv holding the track index.")

    # TFRecords (TEST only)
    ap.add_argument("--test_glob", required=True, help="Glob for TEST TFRecords of the target species (e.g., test-*.tfr.gz).")
    ap.add_argument("--targ_num_tracks", type=int, required=True, help="Number of target channels encoded in these TFRecords.")

    # select target track
    ap.add_argument("--targ_track_idx", type=int, default=-1, help="Target TFRecord channel index to compare against.")
    ap.add_argument("--targ_meta_tsv", default="", help="Optional target species metadata TSV with an 'index' column.")
    ap.add_argument("--targ_select", default="", help="Regex (case-insensitive) to pick target track from metadata TSV.")
    ap.add_argument("--targ_index_col", default="index", help="Column name in targ_meta_tsv holding the track index.")

    # eval controls
    ap.add_argument("--batch_size", type=int, default=2)
    ap.add_argument("--rc_tta", action="store_true", help="Reverse-complement TTA.")
    ap.add_argument("--shift_tta", type=int, default=0, help="Shift TTA: average shifts -K..K.")
    ap.add_argument("--seed", type=int, default=42)

    # masking / numerical conventions
    ap.add_argument("--mask_negative_targets", action="store_true", default=True,
                    help="Mask target bins < 0 (default True).")
    ap.add_argument("--min_rate", type=float, default=1e-8, help="Min added to softplus rate for Poisson stability.")
    ap.add_argument("--full_poisson", action="store_true", default=False,
                    help="Use full=True PoissonNLLLoss (includes Stirling term).")

    # outputs
    ap.add_argument("--outdir", default="zero_shot_pair_eval_out")
    ap.add_argument("--collect_pairs", type=int, default=2_000_000,
                    help="Max number of (pred,target) pairs to store for plots.")
    ap.add_argument("--scatter_sample", type=int, default=200000)

    args = ap.parse_args()

    seed_all(args.seed)
    os.makedirs(args.outdir, exist_ok=True)

    # pick Ath track idx
    if args.ath_track_idx < 0:
        if not (args.ath_meta_tsv and args.ath_select):
            raise SystemExit("[ERR] Provide --ath_track_idx OR (--ath_meta_tsv AND --ath_select).")
        args.ath_track_idx = _pick_index_from_meta(args.ath_meta_tsv, args.ath_select, index_col=args.ath_index_col)

    if not (0 <= args.ath_track_idx < args.num_tracks):
        raise SystemExit(f"[ERR] Ath track idx {args.ath_track_idx} out of range [0,{args.num_tracks-1}]")

    # pick target track idx
    if args.targ_track_idx < 0:
        if not (args.targ_meta_tsv and args.targ_select):
            raise SystemExit("[ERR] Provide --targ_track_idx OR (--targ_meta_tsv AND --targ_select).")
        args.targ_track_idx = _pick_index_from_meta(args.targ_meta_tsv, args.targ_select, index_col=args.targ_index_col)

    if not (0 <= args.targ_track_idx < args.targ_num_tracks):
        raise SystemExit(f"[ERR] Target track idx {args.targ_track_idx} out of range [0,{args.targ_num_tracks-1}]")

    # resolve test TFRecords
    test_paths = must_glob(args.test_glob)
    print(f"[INFO] Using TEST TFRecords: {len(test_paths)} files")
    print(f"[INFO] Ath track idx: {args.ath_track_idx}")
    print(f"[INFO] Targ track idx: {args.targ_track_idx} (targ_num_tracks={args.targ_num_tracks})")

    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if dev.type != "cuda":
        raise SystemExit("[ERR] CUDA is not available (this eval expects GPU).")
    print("[INFO] CUDA:", torch.cuda.get_device_name(0))

    # build model (Fix option A)
    print("[INFO] Loading Enformer trunk…")
    enformer_core = from_pretrained("EleutherAI/enformer-official-rough")
    model = HeadAdapterWrapper(enformer=enformer_core, num_tracks=args.num_tracks,
                               post_transformer_embed=False,
                               output_activation=nn.Softplus()).to(dev)
    load_base_ckpt_compat(model, args.base_ckpt)
    model.eval()

    # dataset/loader
    dataset = EnformerTFRecordDataset(test_paths, num_tracks=args.targ_num_tracks)
    loader = DataLoader(dataset, batch_size=args.batch_size, pin_memory=True)

    # losses
    poisson = nn.PoissonNLLLoss(
        log_input=False,
        full=bool(args.full_poisson),
        eps=1e-8,
        reduction="none",  # we mask manually
    )

    stats = StreamingPairStats()

    # pairs for plots
    cap = int(args.collect_pairs)
    pred_buf = []
    targ_buf = []
    collected = 0
    rng = np.random.default_rng(123)

    amp_ctx = autocast(device_type="cuda") if dev.type == "cuda" else nullcontext()

    with torch.no_grad():
        for bi, (seq, target_all) in enumerate(loader, start=1):
            seq = seq.to(dev, non_blocking=True).float()          # (B,L,4)
            target_all = target_all.to(dev, non_blocking=True).float()  # (B,bins,targ_num_tracks)

            # select target channel (bins only)
            target = target_all[..., args.targ_track_idx]  # (B,bins)

            # predict with optional TTA
            pred_all = predict_with_tta(model, seq, amp_ctx, rc_tta=args.rc_tta, shift_tta=args.shift_tta)  # (B,bins,C)
            if pred_all.ndim != 3 or pred_all.shape[-1] != args.num_tracks:
                raise SystemExit(f"[ERR] Unexpected model output shape: {tuple(pred_all.shape)} (expected (B,bins,{args.num_tracks}))")

            rate = pred_all[..., args.ath_track_idx].float()        # wrapper-activated (B,bins)

            # --- align target binning to prediction binning (handles 3584 vs 896, etc.) ---
            rate, target = align_pred_target_bins(rate, target, mode="mean")

            # mask invalid targets (after bin alignment!)
            mask = torch.isfinite(target) & torch.isfinite(rate)
            if args.mask_negative_targets:
                mask = mask & (target >= 0)

            # Poisson NLL per element, masked
            # NOTE: target is "k" (count/coverage-like); rate is "lambda"
            nll = poisson(rate, target)  # (B,bins)
            nll_m = nll[mask].detach().cpu().numpy()

            # flatten masked values to numpy
            x = rate[mask].detach().cpu().numpy()
            y = target[mask].detach().cpu().numpy()

            stats.update(x, y, poiss_nll=nll_m)

            # collect plot pairs up to cap
            if collected < cap:
                remaining = cap - collected
                take = min(remaining, x.size)
                if take > 0 and x.size > 0:
                    idx = np.arange(x.size) if take == x.size else rng.choice(x.size, size=take, replace=False)
                    pred_buf.append(x[idx].astype(np.float32, copy=False))
                    targ_buf.append(y[idx].astype(np.float32, copy=False))
                    collected += int(take)

            if bi % 50 == 0:
                d = stats.as_dict()
                print(f"[INFO] batch {bi} | n_valid={d['n_valid']:,} | pearson={d['pearson']:.4f} | poissonNLL={d['mean_poisson_nll']:.4f}")

    # finalize
    summary = stats.as_dict()
    summary.update({
        "ath_track_idx": int(args.ath_track_idx),
        "targ_track_idx": int(args.targ_track_idx),
        "targ_num_tracks": int(args.targ_num_tracks),
        "num_test_files": int(len(test_paths)),
        "batch_size": int(args.batch_size),
        "rc_tta": bool(args.rc_tta),
        "shift_tta": int(args.shift_tta),
        "mask_negative_targets": bool(args.mask_negative_targets),
        "full_poisson": bool(args.full_poisson),
        "min_rate": float(args.min_rate),
    })

    # write summary json
    out_json = os.path.join(args.outdir, "summary_pair.json")
    with open(out_json, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"[INFO] Summary -> {out_json}")

    # write a small TSV for convenience
    out_tsv = os.path.join(args.outdir, "pair_metrics.tsv")
    with open(out_tsv, "w") as f:
        for k in ["ath_track_idx", "targ_track_idx", "n_valid", "pearson", "mse", "mae", "explained_variance", "r2", "mean_poisson_nll"]:
            f.write(f"{k}\t{summary.get(k)}\n")
    print(f"[INFO] Pair metrics -> {out_tsv}")

    # plots
    if pred_buf:
        X = np.concatenate(pred_buf, axis=0)
        Y = np.concatenate(targ_buf, axis=0)
    else:
        X = np.array([], dtype=np.float32)
        Y = np.array([], dtype=np.float32)

    np.savez_compressed(os.path.join(args.outdir, "plot_pairs.npz"), pred=X, target=Y)

    if X.size > 0:
        save_scatter_with_fit(
            X, Y,
            title=f"Zero-shot Ath[{args.ath_track_idx}] vs Targ[{args.targ_track_idx}] (TEST)",
            out_png=os.path.join(args.outdir, "scatter.png"),
            sample=int(args.scatter_sample),
        )
        save_calibration_curve(X, Y, os.path.join(args.outdir, "calibration.png"))
        save_hist((Y - X).astype(np.float32, copy=False), "Residuals (target - pred)", "residual",
                  os.path.join(args.outdir, "residual_hist.png"))
        # histogram of values (optional sanity)
        save_hist(X.astype(np.float32, copy=False), "Predicted values (softplus)", "pred",
                  os.path.join(args.outdir, "pred_hist.png"))
        save_hist(Y.astype(np.float32, copy=False), "Target values", "target",
                  os.path.join(args.outdir, "target_hist.png"))

    print("[INFO] Done. Outputs in:", os.path.abspath(args.outdir))


if __name__ == "__main__":
    main()

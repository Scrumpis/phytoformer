#!/usr/bin/env python3
# eval_enformer_v6_masked.py
# WORK IN PROGRESS
# Evaluate Enformer on TFRecords with:
#   - baseline finetuned (loads --ckpt)
#   - baseline linear_probe (freeze trunk, train head only, robust numerics)
#   - baseline zero_shot_adapter (random head; sanity floor)
#
# Outputs:
#   - per-track metrics CSV (Pearson/MSE/MAE/EV/R2 and optional Spearman)
#   - summary.json (means, percentiles, CI)
#   - plots: pearson_hist.png/pdf, scatter_global.png/pdf, calibration.png/pdf, residual_hist.png/pdf
#
# Notes:
# - Uses softplus for λ>0 both in probe training and eval (consistent Poisson).
# - Masks invalid targets during eval and probe training:
#       valid = isfinite(target) & (target >= 0)
# - --num-tracks must match the channel count inside the TFRecords you point to.
#   For your single-track A. lyrata heads, this should usually be --num-tracks 1.
#
# Example:
# python eval_enformer_v6_masked.py \
#   --baseline finetuned \
#   --ckpt /path/to/fine_tuned_enformer_aly_singlehead.pth \
#   --num-tracks 1 \
#   --train-glob "/path/to/tfrecords/train-*.tfr" \
#   --valid-glob "/path/to/tfrecords/valid-*.tfr" \
#   --test-glob  "/path/to/tfrecords/test-*.tfr" \
#   --eval-split test \
#   --batch-size 1 \
#   --rc-tta \
#   --compute-spearman --spearman-batches 5 --spearman-subset-bins 512 \
#   --outdir eval_out_finetuned_alyrata_track0

import argparse
import glob
import itertools
import json
import os
import random
from contextlib import nullcontext
from typing import List, Tuple

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.amp import autocast
from torch.utils.data import DataLoader, IterableDataset

# Model deps
from enformer_pytorch import from_pretrained
from enformer_pytorch.finetune import HeadAdapterWrapper
from tfrecord.torch.dataset import TFRecordDataset as TFRecordTorchDataset
from sequence_filter import read_sequence_bed, resolve_selection

# Matplotlib
import matplotlib
matplotlib.rcParams["font.sans-serif"] = ["DejaVu Sans", "Liberation Sans", "Arial"]
matplotlib.rcParams["pdf.fonttype"] = 42
matplotlib.rcParams["ps.fonttype"] = 42
import matplotlib.pyplot as plt

torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True


# ---------------- Dataset ----------------

def make_datasets(split_paths: List[str], num_tracks: int, sequence_plan=None) -> IterableDataset:
    desc = {"sequence": "byte", "target": "byte"}

    class TFR(IterableDataset):
        def __init__(self, paths):
            self.paths = paths

        def __iter__(self):
            seen = 0
            expected_ids = sequence_plan["all_ids"] if sequence_plan else None
            included_ids = set(sequence_plan["included_ids"]) if sequence_plan else None
            for p in self.paths:
                ds = TFRecordTorchDataset(
                    p,
                    index_path=None,
                    description=desc,
                    compression_type="gzip"
                )
                for ex in ds:
                    if expected_ids is not None:
                        if seen >= len(expected_ids):
                            raise RuntimeError("TFRecord contains more examples than the selected sequences.bed split")
                        sequence_id = expected_ids[seen]
                        seen += 1
                        if sequence_id not in included_ids:
                            continue
                    # sequence -> one-hot (A,C,G,T,N) -> slice to A,C,G,T
                    seq_codes = np.frombuffer(ex["sequence"], dtype=np.uint8)
                    seq = torch.from_numpy(seq_codes.astype(np.int64))
                    seq_oh = torch.nn.functional.one_hot(seq, num_classes=5).float()[:, :4]

                    # targets: float16 or float32
                    buf = ex["target"]
                    nbytes = len(buf)
                    if nbytes % (2 * num_tracks) == 0:
                        bins = nbytes // (2 * num_tracks)
                        tgt = np.frombuffer(buf, dtype=np.float16).astype(np.float32, copy=False)
                    elif nbytes % (4 * num_tracks) == 0:
                        bins = nbytes // (4 * num_tracks)
                        tgt = np.frombuffer(buf, dtype=np.float32)
                    else:
                        raise ValueError(f"Bad target buffer size {nbytes} for {num_tracks} tracks in file {p}")

                    target = torch.from_numpy(tgt.reshape(bins, num_tracks))
                    yield seq_oh, target
            if expected_ids is not None and seen != len(expected_ids):
                raise RuntimeError(
                    f"TFRecord/BED count mismatch: observed {seen} records, expected {len(expected_ids)}"
                )

    return TFR(split_paths)


# ---------------- Metrics ----------------

class StreamingCorr:
    """Track-wise streaming Pearson correlation using sufficient statistics, with masking."""
    def __init__(self, num_tracks: int):
        device = torch.device("cpu")
        self.n = torch.zeros(num_tracks, dtype=torch.float64, device=device)
        self.sum_x = torch.zeros(num_tracks, dtype=torch.float64, device=device)
        self.sum_y = torch.zeros(num_tracks, dtype=torch.float64, device=device)
        self.sum_x2 = torch.zeros(num_tracks, dtype=torch.float64, device=device)
        self.sum_y2 = torch.zeros(num_tracks, dtype=torch.float64, device=device)
        self.sum_xy = torch.zeros(num_tracks, dtype=torch.float64, device=device)

    @torch.no_grad()
    def update(self, x: torch.Tensor, y: torch.Tensor, mask: torch.Tensor):
        # x,y,mask: [B, L, T]
        xf = x.double().cpu()
        yf = y.double().cpu()
        mf = mask.double().cpu()

        self.n += mf.sum(dim=(0, 1))
        self.sum_x += (xf * mf).sum(dim=(0, 1))
        self.sum_y += (yf * mf).sum(dim=(0, 1))
        self.sum_x2 += ((xf * xf) * mf).sum(dim=(0, 1))
        self.sum_y2 += ((yf * yf) * mf).sum(dim=(0, 1))
        self.sum_xy += ((xf * yf) * mf).sum(dim=(0, 1))

    @torch.no_grad()
    def compute(self, eps: float = 1e-12) -> torch.Tensor:
        n = self.n.clone()
        valid = n > 1

        r = torch.full_like(n, float("nan"), dtype=torch.float64)

        num = self.sum_xy - (self.sum_x * self.sum_y) / torch.clamp(n, min=1.0)
        den_x = self.sum_x2 - (self.sum_x * self.sum_x) / torch.clamp(n, min=1.0)
        den_y = self.sum_y2 - (self.sum_y * self.sum_y) / torch.clamp(n, min=1.0)

        denom = torch.sqrt(torch.clamp(den_x, min=0.0) * torch.clamp(den_y, min=0.0)) + eps
        r[valid] = (num[valid] / denom[valid]).clamp(-1.0, 1.0)
        return r

if args.init_trunk_from_ckpt:
    if not os.path.exists(args.init_trunk_from_ckpt):
        raise SystemExit(f"[ERR] --init-trunk-from-ckpt not found: {args.init_trunk_from_ckpt}")

    raw_state = torch.load(args.init_trunk_from_ckpt, map_location="cpu")
    new_state = {}

    for k, v in raw_state.items():
        new_k = k
        if k.startswith("trunk."):
            new_k = k.replace("trunk.", "enformer.", 1)
        elif k.startswith("head.trunk."):
            new_k = k.replace("head.trunk.", "enformer.", 1)
        elif k.startswith("head.enformer."):
            new_k = k.replace("head.enformer.", "enformer.", 1)
        elif k.startswith("head.to_tracks."):
            new_k = k.replace("head.to_tracks.", "to_tracks.", 1)
        new_state[new_k] = v

    trunk_state = {k: v for k, v in new_state.items() if k.startswith("enformer.")}
    incompatible = model.load_state_dict(trunk_state, strict=False)

    print(f"[INFO] Initialized trunk from {args.init_trunk_from_ckpt}")
    if incompatible.missing_keys:
        print("[WARN] Missing keys after trunk init:")
        for mk in incompatible.missing_keys:
            print("   ", mk)
    if incompatible.unexpected_keys:
        print("[WARN] Unexpected keys during trunk init:")
        for uk in incompatible.unexpected_keys[:20]:
            print("   ", uk)
          
# ---------------- TTA helpers ----------------

def rc_onehot(x: torch.Tensor) -> torch.Tensor:
    return x.flip(1)[:, :, [3, 2, 1, 0]]


def rc_align_output(y: torch.Tensor) -> torch.Tensor:
    return y.flip(1)


def shift_along_length(x: torch.Tensor, shift: int) -> torch.Tensor:
    if shift == 0:
        return x

    B, L = x.shape[0], x.shape[1]
    if shift > 0:
        x_pad = F.pad(x, (0, 0, shift, 0))
        return x_pad[:, :L, ...]
    else:
        k = -shift
        x_pad = F.pad(x, (0, 0, 0, k))
        return x_pad[:, k:k + L, ...]


def apply_tta(model, seq, amp_ctx, rc=False, shift_K=0):
    preds = []
    with amp_ctx:
        pred0 = model(seq)
        preds.append(pred0)

        if shift_K > 0:
            for s in range(-shift_K, shift_K + 1):
                if s == 0:
                    continue
                seq_s = shift_along_length(seq, s)
                pred_s = model(seq_s)
                pred_s = shift_along_length(pred_s, -s)
                preds.append(pred_s)

        if rc:
            seq_rc = rc_onehot(seq)
            pred_rc = model(seq_rc)
            pred_rc = rc_align_output(pred_rc)
            preds.append(pred_rc)

            if shift_K > 0:
                for s in range(-shift_K, shift_K + 1):
                    if s == 0:
                        continue
                    seq_rc_s = shift_along_length(seq_rc, s)
                    pred_rc_s = model(seq_rc_s)
                    pred_rc_s = rc_align_output(pred_rc_s)
                    pred_rc_s = shift_along_length(pred_rc_s, -s)
                    preds.append(pred_rc_s)

    return torch.stack(preds, dim=0).mean(dim=0)


# ---------------- Plot helpers ----------------

def save_scatter_with_fit(x: np.ndarray, y: np.ndarray, title: str, out_png: str, sample: int = 200000):
    n = x.shape[0]
    if n == 0:
        return

    idx = np.random.choice(n, size=min(sample, n), replace=False)
    xs = x[idx]
    ys = y[idx]

    A = np.vstack([xs, np.ones_like(xs)]).T
    slope, intercept = np.linalg.lstsq(A, ys, rcond=None)[0]
    corr = np.corrcoef(xs, ys)[0, 1]

    plt.figure(figsize=(6, 6))
    plt.scatter(xs, ys, s=1, alpha=0.3)
    xline = np.linspace(xs.min(), xs.max(), 200)
    plt.plot(xline, slope * xline + intercept, linewidth=2)
    plt.xlabel("Predicted")
    plt.ylabel("Observed (targets)")
    plt.title(f"{title}\nPearson r={corr:.3f}, slope={slope:.3f}, intercept={intercept:.3f}")
    plt.tight_layout()
    plt.savefig(out_png, dpi=300)
    plt.savefig(out_png.replace(".png", ".pdf"))
    plt.close()


def save_hist(data: np.ndarray, title: str, xlabel: str, out_png: str, bins: int = 50):
    good = data[~np.isnan(data)]
    if good.size == 0:
        return

    plt.figure(figsize=(6, 4))
    plt.hist(good, bins=bins)
    plt.xlabel(xlabel)
    plt.ylabel("Count")
    plt.title(title)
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

    xp = []
    yp = []
    for idx in splits:
        if idx.size == 0:
            continue
        xp.append(pred_sorted[idx].mean())
        yp.append(targ_sorted[idx].mean())

    xp = np.array(xp)
    yp = np.array(yp)
    if xp.size == 0:
        return

    A = np.vstack([xp, np.ones_like(xp)]).T
    slope, intercept = np.linalg.lstsq(A, yp, rcond=None)[0]

    plt.figure(figsize=(6, 6))
    plt.plot(xp, yp, marker="o", linewidth=1)
    xline = np.linspace(xp.min(), xp.max(), 200)
    plt.plot(xline, slope * xline + intercept, linewidth=2)
    plt.xlabel("Binned mean prediction")
    plt.ylabel("Binned mean target")
    plt.title(f"Calibration (bin means)\nslope={slope:.3f}, intercept={intercept:.3f}")
    plt.tight_layout()
    plt.savefig(out_png, dpi=300)
    plt.savefig(out_png.replace(".png", ".pdf"))
    plt.close()


# ---------------- Probe helpers ----------------

def freeze_trunk(adapter_model):
    for p in adapter_model.enformer.parameters():
        p.requires_grad = False
    try:
        adapter_model.enformer.eval()
    except AttributeError:
        pass

    trainable = sum(p.numel() for p in adapter_model.parameters() if p.requires_grad)
    print(f"[INFO] Frozen trunk. Trainable params (head only): {trainable:,}")


def train_linear_probe(model, loader, steps, lr, wd, dev):
    model.train()
    freeze_trunk(model)

    opt = torch.optim.AdamW(
        (p for p in model.parameters() if p.requires_grad),
        lr=lr,
        weight_decay=wd
    )
    loss_fn = nn.PoissonNLLLoss(log_input=False, full=True, eps=1e-8, reduction="none")
    data_iter = itertools.cycle(loader)
    ema = None

    for step in range(1, steps + 1):
        seq, target = next(data_iter)
        seq = seq.to(dev, non_blocking=True).float()
        target = target.to(dev, non_blocking=True).float()

        mask = torch.isfinite(target) & (target >= 0)
        valid_frac = mask.float().mean().item()
        if valid_frac <= 0:
            raise RuntimeError("All targets invalid in this batch.")

        opt.zero_grad(set_to_none=True)

        rate = model(seq)  # HeadAdapterWrapper applies the single Softplus.

        loss_el = loss_fn(rate, target)
        loss = loss_el[mask].mean()

        loss.backward()
        torch.nn.utils.clip_grad_norm_((p for p in model.parameters() if p.requires_grad), 1.0)
        opt.step()

        with torch.no_grad():
            v = float(loss.detach().item())
            ema = v if ema is None else 0.98 * ema + 0.02 * v

        if step % 200 == 0 or step == 1:
            print(f"[probe] step {step:>6}/{steps} | PoissonNLL ~ {ema:.4f} | valid_frac={valid_frac:.3f}")

    model.eval()


# ---------------- Spearman helper ----------------

def _spearman_rho(x: torch.Tensor, y: torch.Tensor, mask: torch.Tensor, subset_bins: int = 0) -> torch.Tensor:
    # x,y,mask: [B, L, T]
    B, L, T = x.shape

    if subset_bins and subset_bins < L:
        idx = torch.randperm(L)[:subset_bins]
        xf = x[:, idx, :]
        yf = y[:, idx, :]
        mf = mask[:, idx, :]
    else:
        xf = x
        yf = y
        mf = mask

    out = []
    for t in range(T):
        mt = mf[:, :, t]
        xt = xf[:, :, t][mt]
        yt = yf[:, :, t][mt]

        if xt.numel() < 2:
            out.append(torch.tensor(float("nan"), dtype=torch.float32))
            continue

        xr = torch.argsort(torch.argsort(xt)).to(torch.float32)
        yr = torch.argsort(torch.argsort(yt)).to(torch.float32)

        xc = xr - xr.mean()
        yc = yr - yr.mean()

        num = (xc * yc).sum()
        den = torch.sqrt((xc.pow(2).sum()) * (yc.pow(2).sum()) + 1e-8)
        out.append(num / den)

    return torch.stack(out).cpu()


# ---------------- Main ----------------

def main():
    ap = argparse.ArgumentParser()

    # Baseline control
    ap.add_argument(
        "--baseline",
        type=str,
        default="finetuned",
        choices=["finetuned", "linear_probe", "zero_shot_adapter"],
        help="Evaluate fine-tuned ckpt, train a linear probe (frozen trunk), or random head."
    )
    ap.add_argument(
        "--ckpt",
        type=str,
        default="fine_tuned_enformer.pth",
        help="Checkpoint for finetuned mode."
    )

    # Core
    ap.add_argument("--num-tracks", type=int, default=176)
    ap.add_argument("--batch-size", type=int, default=2)

    # Required dataset globs
    ap.add_argument("--train-glob", type=str, required=True, help="Glob for training TFRecords.")
    ap.add_argument("--valid-glob", type=str, required=True, help="Glob for validation TFRecords.")
    ap.add_argument("--test-glob", type=str, required=True, help="Glob for test TFRecords.")
    ap.add_argument("--sequences-bed", type=str, default="",
                    help="Global sequences.bed used to resolve coordinate-derived sequence IDs.")
    selection = ap.add_mutually_exclusive_group()
    selection.add_argument("--include-sequence-ids", type=str, default="",
                           help="TSV/text sequence IDs to include in the evaluated split.")
    selection.add_argument("--exclude-sequence-ids", type=str, default="",
                           help="TSV/text sequence IDs to exclude from the evaluated split.")

    # Which split to evaluate
    ap.add_argument(
        "--eval-split",
        type=str,
        default="test",
        choices=["train", "valid", "test"],
        help="Which split to evaluate on."
    )

    ap.add_argument("--outdir", type=str, default="eval_out")
    ap.add_argument("--out-csv", type=str, default="per_track_metrics.csv")
    ap.add_argument("--summary-json", type=str, default="summary.json")

    # TTA
    ap.add_argument("--rc-tta", action="store_true", help="Reverse-complement TTA")
    ap.add_argument("--shift-tta", type=int, default=0, help="Average over integer shifts -K..K")

    # Spearman controls
    ap.add_argument("--compute-spearman", action="store_true")
    ap.add_argument("--spearman-batches", type=int, default=10, help="How many batches to use (-1 = all)")
    ap.add_argument(
        "--spearman-subset-bins",
        type=int,
        default=0,
        help="If >0, subsample this many length bins per batch before ranking"
    )

    # Probe hyperparams
    ap.add_argument("--probe-steps", type=int, default=5000)
    ap.add_argument("--probe-lr", type=float, default=3e-4)
    ap.add_argument("--probe-weight-decay", type=float, default=1e-4)
    ap.add_argument("--save-probe-ckpt", type=str, default="")

    # Plot/collection controls
    ap.add_argument("--sample-scatter", type=int, default=200000, help="Points to sample for global scatter")
    ap.add_argument("--topk", type=int, default=6, help="Reserved")
    ap.add_argument("--collect-pairs", type=int, default=2000000, help="Max valid flattened pairs to store for plots")

    # Repro
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--deterministic", action="store_true", help="Force deterministic ops (slower)")

    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)

    # Seeding
    torch.manual_seed(args.seed)
    np.random.seed(args.seed)
    random.seed(args.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(args.seed)

    if args.deterministic:
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False
        try:
            torch.use_deterministic_algorithms(True)
        except Exception:
            pass

    # Resolve dataset paths
    def must_glob(pattern: str) -> List[str]:
        paths = sorted(glob.glob(pattern))
        if not paths:
            raise SystemExit(f"[ERR] Glob matched no files: {pattern}")
        return paths

    train_paths = must_glob(args.train_glob)
    valid_paths = must_glob(args.valid_glob)
    test_paths = must_glob(args.test_glob)

    if args.eval_split == "train":
        paths = train_paths
    elif args.eval_split == "valid":
        paths = valid_paths
    else:
        paths = test_paths

    sequence_plan = None
    if args.include_sequence_ids or args.exclude_sequence_ids:
        if not args.sequences_bed:
            raise SystemExit("[ERR] --sequences-bed is required with sequence inclusion/exclusion")
        try:
            sequence_plan = resolve_selection(
                read_sequence_bed(args.sequences_bed), args.eval_split,
                include_path=args.include_sequence_ids or None,
                exclude_path=args.exclude_sequence_ids or None,
            )
        except ValueError as exc:
            raise SystemExit(f"[ERR] {exc}") from exc
    else:
        sequence_plan = {
            "split": args.eval_split, "all_ids": [], "included_ids": [], "excluded_ids": [],
            "include_path": None, "exclude_path": None, "list_sha256": None,
        }

    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[INFO] Device: {dev}")
    print(f"[INFO] Eval split: {args.eval_split} | files={len(paths)}")
    print(f"[INFO] num_tracks={args.num_tracks}")

    # Model + baseline
    print("[INFO] Loading Enformer + head...")
    enformer = from_pretrained("EleutherAI/enformer-official-rough")
    model = HeadAdapterWrapper(
        enformer=enformer,
        num_tracks=args.num_tracks,
        post_transformer_embed=False,
        output_activation=nn.Softplus(),
    ).to(dev)
    model.eval()

    if args.baseline == "finetuned":
        if not os.path.exists(args.ckpt):
            raise SystemExit(f"[ERR] --ckpt not found: {args.ckpt}")

        raw_state = torch.load(args.ckpt, map_location="cpu")
        new_state = {}

        for k, v in raw_state.items():
            new_k = k

            if k.startswith("trunk."):
                new_k = k.replace("trunk.", "enformer.", 1)
            elif k.startswith("head.trunk."):
                new_k = k.replace("head.trunk.", "enformer.", 1)
            elif k.startswith("head.enformer."):
                new_k = k.replace("head.enformer.", "enformer.", 1)
            elif k.startswith("head.to_tracks."):
                new_k = k.replace("head.to_tracks.", "to_tracks.", 1)

            new_state[new_k] = v

        incompatible = model.load_state_dict(new_state, strict=False)
        print(f"[INFO] Loaded weights from {args.ckpt}")

        if incompatible.missing_keys:
            print("[WARN] Missing keys in ckpt (not loaded into model):")
            for mk in incompatible.missing_keys:
                print("   ", mk)

        if incompatible.unexpected_keys:
            print("[WARN] Unexpected keys in ckpt (ignored):")
            for uk in list(incompatible.unexpected_keys)[:20]:
                print("   ", uk)
            if len(incompatible.unexpected_keys) > 20:
                print(f"   ... ({len(incompatible.unexpected_keys) - 20} more)")

    elif args.baseline == "linear_probe":
        print("[INFO] Baseline = linear_probe (frozen trunk, train head only)")
        train_ds = make_datasets(train_paths, args.num_tracks)
        train_loader = DataLoader(train_ds, batch_size=args.batch_size, pin_memory=True)
        train_linear_probe(model, train_loader, args.probe_steps, args.probe_lr, args.probe_weight_decay, dev)

        if args.save_probe_ckpt:
            torch.save(model.state_dict(), args.save_probe_ckpt)
            print(f"[INFO] Saved probe checkpoint to {args.save_probe_ckpt}")

    elif args.baseline == "zero_shot_adapter":
        print("[INFO] Baseline = zero_shot_adapter (random head; no training).")

    # Losses & accumulators
    poisson = nn.PoissonNLLLoss(log_input=False, full=True, eps=1e-8, reduction="none")
    corr = StreamingCorr(args.num_tracks)

    mse_sum = torch.zeros(args.num_tracks, dtype=torch.float64)
    mae_sum = torch.zeros(args.num_tracks, dtype=torch.float64)
    count_bins = torch.zeros(args.num_tracks, dtype=torch.float64)

    total_loss = 0.0
    total_valid_batches = 0

    ev_num_sum = torch.zeros(args.num_tracks, dtype=torch.float64)
    ev_den_sum = torch.zeros(args.num_tracks, dtype=torch.float64)
    r2_num_sum = torch.zeros(args.num_tracks, dtype=torch.float64)
    r2_den_sum = torch.zeros(args.num_tracks, dtype=torch.float64)

    valid_frac_sum = 0.0
    valid_frac_n = 0

    # For plots
    pair_x = []
    pair_y = []
    rng_np = np.random.default_rng(args.seed)

    amp_ctx = autocast(device_type="cuda") if dev.type == "cuda" else nullcontext()

    # Dataset/loader for eval
    filtered_plan = sequence_plan if (args.include_sequence_ids or args.exclude_sequence_ids) else None
    dataset = make_datasets(paths, args.num_tracks, sequence_plan=filtered_plan)
    loader = DataLoader(dataset, batch_size=args.batch_size, pin_memory=True)

    with torch.no_grad():
        collected_rows = 0

        for seq, target in loader:
            seq = seq.to(dev, non_blocking=True).float()
            target = target.to(dev, non_blocking=True).float()

            pred = apply_tta(model, seq, amp_ctx, rc=args.rc_tta, shift_K=args.shift_tta)

            if pred.shape[-1] != args.num_tracks:
                raise SystemExit(
                    f"[ERR] Output channels {pred.shape[-1]} != --num-tracks {args.num_tracks}. "
                    f"Ensure you're using the adapter head sized for your targets."
                )

            pred = pred.float()

            mask = torch.isfinite(target) & (target >= 0)
            batch_valid_frac = mask.float().mean().item()
            valid_frac_sum += batch_valid_frac
            valid_frac_n += 1

            if not mask.any():
                continue

            # Poisson only on valid entries
            loss_el = poisson(pred, target)
            loss = loss_el[mask].mean().item()
            total_loss += loss
            total_valid_batches += 1

            # Pearson only on valid entries
            corr.update(pred, target, mask)

            # MSE / MAE only on valid entries
            diff = (pred - target).double().cpu()
            mask_cpu = mask.cpu()

            mse_sum += ((diff * diff) * mask_cpu).sum(dim=(0, 1))
            mae_sum += (diff.abs() * mask_cpu).sum(dim=(0, 1))
            count_bins += mask_cpu.double().sum(dim=(0, 1))

            # EV / R2 only on valid entries, per track
            y = target.cpu().double()
            yhat = pred.cpu().double()

            for t in range(args.num_tracks):
                mt = mask_cpu[:, :, t]
                if mt.sum() < 2:
                    continue

                yt = y[:, :, t][mt]
                yht = yhat[:, :, t][mt]

                sse = ((yt - yht) ** 2).sum()
                sst = ((yt - yt.mean()) ** 2).sum() + 1e-12

                ev_num_sum[t] += sse
                ev_den_sum[t] += sst

                r2_num_sum[t] += sse
                r2_den_sum[t] += sst

            # Collect valid pred/target pairs for plots
            xf = yhat.numpy().reshape(-1, args.num_tracks)
            yf = y.numpy().reshape(-1, args.num_tracks)
            mf = mask_cpu.numpy().reshape(-1, args.num_tracks).astype(bool)

            valid_pred = xf[mf]
            valid_targ = yf[mf]
            m = valid_pred.shape[0]

            remaining = max(0, args.collect_pairs - collected_rows)
            if m > 0 and remaining > 0:
                take = min(m, remaining)
                idx = rng_np.choice(m, size=take, replace=False)
                pair_x.append(valid_pred[idx])
                pair_y.append(valid_targ[idx])
                collected_rows += take

    pearson = corr.compute().numpy()
    mse = mse_sum.numpy() / np.maximum(count_bins.numpy(), 1.0)
    mae = mae_sum.numpy() / np.maximum(count_bins.numpy(), 1.0)
    mean_poisson = total_loss / max(1, total_valid_batches)

    ev = 1.0 - (ev_num_sum.numpy() / np.maximum(ev_den_sum.numpy(), 1e-12))
    r2 = 1.0 - (r2_num_sum.numpy() / np.maximum(r2_den_sum.numpy(), 1e-12))

    mean_pearson = float(np.nanmean(pearson))
    median_pearson = float(np.nanmedian(pearson))
    p10 = float(np.nanpercentile(pearson, 10))
    p90 = float(np.nanpercentile(pearson, 90))
    mean_mse = float(np.nanmean(mse))
    mean_mae = float(np.nanmean(mae))
    mean_ev = float(np.nanmean(ev))
    mean_r2 = float(np.nanmean(r2))

    # Spearman
    spearman = None
    mean_spearman = None

    if args.compute_spearman:
        print(
            f"[INFO] Computing Spearman (batches={'all' if args.spearman_batches == -1 else args.spearman_batches}, "
            f"subset_bins={args.spearman_subset_bins or 'none'})..."
        )
        loader2 = DataLoader(make_datasets(paths, args.num_tracks, sequence_plan=filtered_plan), batch_size=args.batch_size, pin_memory=True)

        seen = 0
        running = None

        with torch.no_grad():
            for seq, target in loader2:
                seq = seq.to(dev, non_blocking=True).float()
                target = target.to(dev, non_blocking=True).float()

                pred = apply_tta(model, seq, amp_ctx, rc=args.rc_tta, shift_K=args.shift_tta)
                pred = pred.float()

                mask = torch.isfinite(target) & (target >= 0)
                if not mask.any():
                    continue

                rho = _spearman_rho(
                    pred.float().cpu(),
                    target.float().cpu(),
                    mask.cpu(),
                    subset_bins=args.spearman_subset_bins
                )

                running = rho.double() if running is None else (running + rho.double())
                seen += 1

                if args.spearman_batches != -1 and seen >= args.spearman_batches:
                    break

        if running is not None:
            spearman = (running / max(1, seen)).float().numpy()
            mean_spearman = float(np.nanmean(spearman))

    # Write per-track CSV
    per_csv = os.path.join(args.outdir, args.out_csv)
    with open(per_csv, "w") as f:
        hdr = ["track", "pearson_r", "mse", "mae", "explained_variance", "r2", "valid_bins"]
        if spearman is not None:
            hdr.append("spearman_rho")
        f.write(",".join(hdr) + "\n")

        for t in range(args.num_tracks):
            row = [
                t,
                pearson[t],
                mse[t],
                mae[t],
                ev[t],
                r2[t],
                int(count_bins[t].item())
            ]
            if spearman is not None:
                row.append(float(spearman[t]))
            f.write(",".join(map(str, row)) + "\n")

    print(f"[INFO] Per-track metrics -> {per_csv}")

    # Bootstrapped CI for mean Pearson
    def bootstrap_mean(arr: np.ndarray, B: int = 2000, seed: int = 123) -> Tuple[float, float]:
        rng = np.random.default_rng(seed)
        arr = arr[~np.isnan(arr)]
        if arr.size == 0:
            return float("nan"), float("nan")

        vals = np.array([
            rng.choice(arr, size=arr.size, replace=True).mean()
            for _ in range(B)
        ])
        lo, hi = np.percentile(vals, [2.5, 97.5])
        return float(lo), float(hi)

    ci_lo, ci_hi = bootstrap_mean(pearson, B=2000, seed=args.seed)

    summary = {
        "files": len(paths),
        "batches_seen": valid_frac_n,
        "batches_used_for_loss": total_valid_batches,
        "mean_valid_fraction": valid_frac_sum / max(1, valid_frac_n),
        "mean_pearson": mean_pearson,
        "median_pearson": median_pearson,
        "pearson_p10": p10,
        "pearson_p90": p90,
        "pearson_mean_ci95": [ci_lo, ci_hi],
        "mean_mse": mean_mse,
        "mean_mae": mean_mae,
        "mean_poisson_nll": mean_poisson,
        "mean_explained_variance": mean_ev,
        "mean_r2": mean_r2,
        "mean_spearman": mean_spearman,
        "eval_split": args.eval_split,
        "rc_tta": bool(args.rc_tta),
        "shift_tta": int(args.shift_tta),
        "num_tracks": int(args.num_tracks),
        "batch_size": int(args.batch_size),
        "baseline": args.baseline
    }
    if filtered_plan:
        summary["sequence_counts"] = {
            "total": len(filtered_plan["all_ids"]),
            "included": len(filtered_plan["included_ids"]),
            "excluded": len(filtered_plan["excluded_ids"]),
        }

    summary_path = os.path.join(args.outdir, args.summary_json)
    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=2)

    print(f"[INFO] Summary -> {summary_path}")

    selection_manifest = {
        "default_unfiltered_behavior": filtered_plan is None,
        "sequences_bed": os.path.abspath(args.sequences_bed) if args.sequences_bed else None,
        "evaluated_split": args.eval_split,
        "include_sequence_ids": os.path.abspath(args.include_sequence_ids) if args.include_sequence_ids else None,
        "exclude_sequence_ids": os.path.abspath(args.exclude_sequence_ids) if args.exclude_sequence_ids else None,
        "selection_list_sha256": sequence_plan["list_sha256"],
        "total_sequences": len(sequence_plan["all_ids"]) if filtered_plan else None,
        "included_sequences": len(sequence_plan["included_ids"]) if filtered_plan else None,
        "excluded_sequences": len(sequence_plan["excluded_ids"]) if filtered_plan else None,
        "included_ids": sequence_plan["included_ids"] if filtered_plan else None,
        "excluded_ids": sequence_plan["excluded_ids"] if filtered_plan else None,
    }
    with open(os.path.join(args.outdir, "sequence_selection.json"), "w") as handle:
        json.dump(selection_manifest, handle, indent=2)

    # Save plot pairs
    if len(pair_x) > 0:
        X = np.concatenate(pair_x, axis=0)
        Y = np.concatenate(pair_y, axis=0)
    else:
        X = np.array([])
        Y = np.array([])

    pairs_npz = os.path.join(args.outdir, "plot_pairs.npz")
    np.savez_compressed(pairs_npz, pred=X, target=Y)
    print(f"[INFO] Plot pairs saved -> {pairs_npz} (size={X.size})")

    # Plots
    save_hist(pearson, "Per-track Pearson r", "r", os.path.join(args.outdir, "pearson_hist.png"))

    if X.size > 0:
        save_scatter_with_fit(
            X,
            Y,
            f"Pred vs Target (flattened, split={args.eval_split}, baseline={args.baseline})",
            os.path.join(args.outdir, "scatter_global.png"),
            sample=args.sample_scatter
        )
        save_calibration_curve(X, Y, os.path.join(args.outdir, "calibration.png"))
        save_hist(
            Y - X,
            "Residuals (Target - Pred)",
            "Residual",
            os.path.join(args.outdir, "residual_hist.png")
        )

    print("[INFO] Done. Plots & metrics are in:", os.path.abspath(args.outdir))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
import argparse
import glob
from contextlib import nullcontext

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, IterableDataset
from torch.amp import autocast
from enformer_pytorch import from_pretrained
from enformer_pytorch.finetune import HeadAdapterWrapper
from tfrecord.torch.dataset import TFRecordDataset as TFRecordTorchDataset

torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True


# python eval_enformer_v3.py --split test --ckpt fine_tuned_enformer.pth --rc-tta --compute-spearman --spearman-batches -1 --out-csv eval_test_rcs1.csv


# ---------- Dataset ----------

def make_datasets(split_paths, num_tracks, reverse_complement=False):
    desc = {"sequence": "byte", "target": "byte"}

    class TFR(IterableDataset):
        def __init__(self, paths):
            self.paths = paths

        def __iter__(self):
            for p in self.paths:
                ds = TFRecordTorchDataset(p, index_path=None, description=desc, compression_type="gzip")
                for ex in ds:
                    seq_codes = np.frombuffer(ex["sequence"], dtype=np.uint8)
                    seq = torch.from_numpy(seq_codes.astype(np.int64))
                    seq_oh = torch.nn.functional.one_hot(seq, num_classes=5).float()[:, :4]

                    buf = ex["target"]
                    nbytes = len(buf)
                    if nbytes % (2 * num_tracks) == 0:
                        bins = nbytes // (2 * num_tracks)
                        tgt = np.frombuffer(buf, dtype=np.float16).astype(np.float32, copy=False)
                    elif nbytes % (4 * num_tracks) == 0:
                        bins = nbytes // (4 * num_tracks)
                        tgt = np.frombuffer(buf, dtype=np.float32)
                    else:
                        raise ValueError(f"Bad target buffer size {nbytes} for {num_tracks} tracks")
                    target = torch.from_numpy(tgt.reshape(bins, num_tracks))

                    # no RC at dataset time; TTA is done at model time
                    yield seq_oh, target

    return TFR(split_paths)

# ---------- Metrics (streaming) ----------

class StreamingCorr:
    """
    Track-wise streaming Pearson correlation using sufficient statistics.
    Works on flattened bins+examples without storing predictions.
    """
    def __init__(self, num_tracks):
        device = torch.device("cpu")
        self.n = 0
        self.sum_x = torch.zeros(num_tracks, dtype=torch.float64, device=device)
        self.sum_y = torch.zeros(num_tracks, dtype=torch.float64, device=device)
        self.sum_x2 = torch.zeros(num_tracks, dtype=torch.float64, device=device)
        self.sum_y2 = torch.zeros(num_tracks, dtype=torch.float64, device=device)
        self.sum_xy = torch.zeros(num_tracks, dtype=torch.float64, device=device)

    @torch.no_grad()
    def update(self, x, y):
        # x,y: [B, L, T]; flatten B*L
        B, L, T = x.shape
        xf = x.reshape(B * L, T).double().cpu()
        yf = y.reshape(B * L, T).double().cpu()
        self.n += xf.shape[0]
        self.sum_x += xf.sum(0)
        self.sum_y += yf.sum(0)
        self.sum_x2 += (xf * xf).sum(0)
        self.sum_y2 += (yf * yf).sum(0)
        self.sum_xy += (xf * yf).sum(0)

    @torch.no_grad()
    def compute(self, eps=1e-12):
        n = float(self.n)
        num = self.sum_xy - (self.sum_x * self.sum_y) / max(1.0, n)
        den_x = self.sum_x2 - (self.sum_x * self.sum_x) / max(1.0, n)
        den_y = self.sum_y2 - (self.sum_y * self.sum_y) / max(1.0, n)
        denom = torch.sqrt(torch.clamp(den_x, min=0.0) * torch.clamp(den_y, min=0.0)) + eps
        r = (num / denom).clamp(-1.0, 1.0)
        return r  # per-track Pearson

def spearman_rho(x, y):
    # x,y: [B,L,T] torch float32; returns per-track rho (CPU)
    # Note: O(N log N). Use sparingly or on subsamples if huge.
    B, L, T = x.shape
    xf = x.reshape(B * L, T)
    yf = y.reshape(B * L, T)
    # rank via argsort twice (stable)
    x_rank = torch.argsort(torch.argsort(xf, dim=0), dim=0).to(torch.float32)
    y_rank = torch.argsort(torch.argsort(yf, dim=0), dim=0).to(torch.float32)
    xc = x_rank - x_rank.mean(dim=0, keepdim=True)
    yc = y_rank - y_rank.mean(dim=0, keepdim=True)
    num = (xc * yc).sum(dim=0)
    den = torch.sqrt((xc.pow(2).sum(dim=0)) * (yc.pow(2).sum(dim=0)) + 1e-8)
    return (num / den).cpu()

# ---------- TTA helpers ----------

def rc_onehot(x):
    # x: [B, L, 4] (A,C,G,T)
    # reverse positions, complement channels
    return x.flip(1)[:, :, [3, 2, 1, 0]]

def rc_align_output(y):
    # y: [B, L, T] -> reverse positions to align back to original orientation
    return y.flip(1)

def shift_along_length(x, shift):
    """
    Shift tensor along length dimension (dim=1) with zero padding.
    x: [B, L, C or T]
    shift > 0: content moves to the right (zeros on the left)
    shift < 0: content moves to the left (zeros on the right)
    """
    if shift == 0:
        return x
    B, L = x.shape[0], x.shape[1]
    if shift > 0:
        # left-pad `shift`, then trim to L
        x_pad = F.pad(x, (0, 0, shift, 0))
        return x_pad[:, :L, ...]
    else:
        k = -shift
        # right-pad `k`, then drop first k
        x_pad = F.pad(x, (0, 0, 0, k))
        return x_pad[:, k:k + L, ...]

def apply_tta(model, seq, amp_ctx, rc=False, shift_K=0):
    """
    Returns averaged prediction over:
      - base orientation (and RC if rc=True)
      - integer shifts -K..K (excluding 0 handled by base path)
    All outputs are aligned back to the original frame before averaging.
    """
    preds = []

    with amp_ctx:
        # base
        pred0 = model(seq)
        preds.append(pred0)

        # shifts on base
        if shift_K > 0:
            for s in range(-shift_K, shift_K + 1):
                if s == 0:
                    continue
                seq_s = shift_along_length(seq, s)
                pred_s = model(seq_s)
                pred_s = shift_along_length(pred_s, -s)  # align back
                preds.append(pred_s)

        if rc:
            # RC base
            seq_rc = rc_onehot(seq)
            pred_rc = model(seq_rc)
            pred_rc = rc_align_output(pred_rc)
            preds.append(pred_rc)

            # RC shifts
            if shift_K > 0:
                for s in range(-shift_K, shift_K + 1):
                    if s == 0:
                        continue
                    seq_rc_s = shift_along_length(seq_rc, s)
                    pred_rc_s = model(seq_rc_s)
                    pred_rc_s = rc_align_output(pred_rc_s)
                    pred_rc_s = shift_along_length(pred_rc_s, -s)  # align back
                    preds.append(pred_rc_s)

    # average
    return torch.stack(preds, dim=0).mean(dim=0)

# ---------- Eval ----------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", type=str, default="fine_tuned_enformer.pth")
    ap.add_argument("--num-tracks", type=int, default=176)
    ap.add_argument("--batch-size", type=int, default=2)
    ap.add_argument("--split", type=str, default="valid",
                    choices=["train", "valid", "test", "custom"])
    ap.add_argument("--custom-glob", type=str, default="")
    ap.add_argument("--out-csv", type=str, default="eval_metrics.csv")
    ap.add_argument("--compute-spearman", action="store_true")
    ap.add_argument("--spearman-batches", type=int, default=10,
                    help="How many batches to use for Spearman (-1 for all)")
    ap.add_argument("--rc-tta", action="store_true",
                    help="Average predictions with reverse-complement test-time augmentation")
    ap.add_argument("--shift-tta", type=int, default=0,
                    help="Average predictions over integer shifts -K..K (K=0 disables shift-TTA)")
    args = ap.parse_args()

    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[INFO] Device: {dev}")

    # Model
    print("[INFO] Loading Enformer + head…")
    enformer = from_pretrained("EleutherAI/enformer-official-rough")
    model = HeadAdapterWrapper(enformer=enformer, num_tracks=args.num_tracks, post_transformer_embed=False).to(dev)
    model.eval()
    state = torch.load(args.ckpt, map_location=dev)
    model.load_state_dict(state)
    print(f"[INFO] Loaded weights from {args.ckpt}")
    if args.rc_tta:
        print("[INFO] RC-TTA enabled")
    if args.shift_tta > 0:
        print(f"[INFO] Shift-TTA enabled: shifts = {-args.shift_tta}..{args.shift_tta}")

    # Data split
    if args.split == "valid":
        paths = ["/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets/tfrecords/valid-0.tfr"]
    elif args.split == "train":
        paths = sorted(glob.glob("/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets/tfrecords/train-*.tfr"))
    elif args.split == "test":
        paths = sorted(glob.glob("/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets/tfrecords/test-*.tfr"))
        if not paths:
            print("[WARN] No test files found; falling back to valid split.")
            paths = ["/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets/tfrecords/valid-0.tfr"]
    else:
        paths = sorted(glob.glob(args.custom_glob))
        if not paths:
            raise SystemExit(f"No files matched custom glob: {args.custom_glob}")

    dataset = make_datasets(paths, args.num_tracks, reverse_complement=False)
    loader = DataLoader(dataset, batch_size=args.batch_size, pin_memory=True)

    poisson = nn.PoissonNLLLoss(log_input=False, full=True, eps=1e-8)

    corr = StreamingCorr(args.num_tracks)
    mse_sum = torch.zeros(args.num_tracks, dtype=torch.float64)
    count_bins = 0
    total_loss = 0.0
    total_batches = 0

    amp_ctx = autocast(device_type="cuda") if dev.type == "cuda" else nullcontext()

    with torch.no_grad():
        for seq, target in loader:
            seq = seq.to(dev, non_blocking=True)
            target = target.to(dev, non_blocking=True)

            pred = apply_tta(model, seq, amp_ctx, rc=args.rc_tta, shift_K=args.shift_tta)

            pred = pred.float().clamp_min(1e-8)
            target = target.float()

            # metrics
            loss = poisson(pred, target).item()
            total_loss += loss
            total_batches += 1

            corr.update(pred, target)

            # per-track MSE (streamed)
            diff = (pred - target).double().cpu()
            mse_sum += (diff * diff).sum(dim=(0, 1))
            count_bins += diff.shape[0] * diff.shape[1]

    pearson = corr.compute().numpy()  # [T]
    mse = (mse_sum / max(1, count_bins)).numpy()
    mean_pearson = float(np.nanmean(pearson))
    mean_mse = float(np.nanmean(mse))
    mean_poisson = total_loss / max(1, total_batches)

    # Extra summaries
    p = np.array(pearson, dtype=float)
    median_r = float(np.nanmedian(p))
    p10, p90 = float(np.nanpercentile(p, 10)), float(np.nanpercentile(p, 90))
    print(f"Median Pearson r:        {median_r:.4f}")
    print(f"Pearson r p10 / p90:     {p10:.4f} / {p90:.4f}")

    # Top/Bottom tracks by Pearson
    topk = np.argsort(-p)[:15]
    botk = np.argsort(p)[:15]
    print("Top-15 tracks by r:", topk.tolist())
    print("Bottom-15 tracks by r:", botk.tolist())

    print("\n=== Evaluation Summary ===")
    print(f"Files: {len(paths)} | Batches: {total_batches}")
    print(f"Mean Pearson r (tracks): {mean_pearson:.4f}")
    print(f"Mean MSE (tracks):       {mean_mse:.6f}")
    print(f"Mean PoissonNLL:         {mean_poisson:.4f}")

    # Optional Spearman
    if args.compute_spearman:
        limit = args.spearman_batches
        print(f"[INFO] Computing Spearman (batches={'all' if limit == -1 else limit})…")
        loader2 = DataLoader(dataset, batch_size=args.batch_size, pin_memory=True)
        seen = 0
        s_list = []
        with torch.no_grad():
            for seq, target in loader2:
                seq = seq.to(dev, non_blocking=True)
                target = target.to(dev, non_blocking=True)
                pred = apply_tta(model, seq, amp_ctx, rc=args.rc_tta, shift_K=args.shift_tta)
                rho = spearman_rho(pred.float().cpu(), target.float().cpu())
                s_list.append(rho)
                seen += 1
                if limit != -1 and seen >= limit:
                    break
        spearman = torch.stack(s_list, 0).mean(0).numpy()
        mean_spearman = float(np.nanmean(spearman))
        print(f"Mean Spearman ρ (tracks): {mean_spearman:.4f}")
    else:
        spearman = None

    # write CSV
    out = args.out_csv
    with open(out, "w") as f:
        hdr = ["track", "pearson_r", "mse"]
        if spearman is not None:
            hdr.append("spearman_rho")
        f.write(",".join(hdr) + "\n")
        for t in range(args.num_tracks):
            row = [t, pearson[t], mse[t]]
            if spearman is not None:
                row.append(float(spearman[t]))
            f.write(",".join(map(str, row)) + "\n")
    print(f"[INFO] Per-track metrics written to {out}")

if __name__ == "__main__":
    main()

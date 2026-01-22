#!/usr/bin/env python3
"""
eval_enformer_cross_tracks.py

Compute a cross-track Pearson correlation matrix between:
  - model outputs: [B, L, T_model]  (e.g. 176 A. thaliana tracks)
  - TFRecord targets: [B, L, T_tgt] (e.g. 1+ A. lyrata tracks)

Outputs:
  - cross_corr.csv:  rows = target tracks, cols = model tracks
  - cross_corr.npy:  float32 [T_tgt, T_model] matrix
"""

import argparse
import glob
import os
from contextlib import nullcontext

import numpy as np
import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader, IterableDataset
from torch.amp import autocast

from enformer_pytorch import from_pretrained
from enformer_pytorch.finetune import HeadAdapterWrapper
from tfrecord.torch.dataset import TFRecordDataset as TFRecordTorchDataset

torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True


# ---------------- Dataset ----------------

def make_datasets(split_paths, num_tracks_tgt):
    """
    Read TFRecords with a fixed number of target tracks (num_tracks_tgt).
    """
    desc = {"sequence": "byte", "target": "byte"}

    class TFR(IterableDataset):
        def __init__(self, paths):
            self.paths = paths

        def __iter__(self):
            for p in self.paths:
                ds = TFRecordTorchDataset(
                    p, index_path=None,
                    description=desc,
                    compression_type="gzip"
                )
                for ex in ds:
                    seq_codes = np.frombuffer(ex["sequence"], dtype=np.uint8)
                    seq = torch.from_numpy(seq_codes.astype(np.int64))
                    seq_oh = torch.nn.functional.one_hot(
                        seq, num_classes=5
                    ).float()[:, :4]  # [L, 4]

                    buf = ex["target"]
                    nbytes = len(buf)

                    if nbytes % (2 * num_tracks_tgt) == 0:
                        bins = nbytes // (2 * num_tracks_tgt)
                        tgt = np.frombuffer(buf, dtype=np.float16).astype(
                            np.float32, copy=False
                        )
                    elif nbytes % (4 * num_tracks_tgt) == 0:
                        bins = nbytes // (4 * num_tracks_tgt)
                        tgt = np.frombuffer(buf, dtype=np.float32)
                    else:
                        raise ValueError(
                            f"Bad target buffer size {nbytes} for "
                            f"{num_tracks_tgt} tracks"
                        )

                    target = torch.from_numpy(
                        tgt.reshape(bins, num_tracks_tgt)
                    )  # [L, T_tgt]
                    yield seq_oh, target

    return TFR(split_paths)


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
        return x_pad[:, k:k+L, ...]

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


# ---------------- Streaming cross-corr ----------------

class StreamingCrossCorr:
    """
    Streaming Pearson correlation between:
      - model tracks (T_model)
      - target tracks (T_tgt)

    Computes a [T_tgt, T_model] matrix.
    """

    def __init__(self, T_model: int, T_tgt: int):
        device = torch.device("cpu")
        self.n = 0.0  # total samples (flattened B * L)
        # model statistics
        self.sum_x = torch.zeros(T_model, dtype=torch.float64, device=device)
        self.sum_x2 = torch.zeros(T_model, dtype=torch.float64, device=device)
        # target statistics
        self.sum_y = torch.zeros(T_tgt, dtype=torch.float64, device=device)
        self.sum_y2 = torch.zeros(T_tgt, dtype=torch.float64, device=device)
        # cross-sums: [T_model, T_tgt]
        self.sum_xy = torch.zeros(
            T_model, T_tgt, dtype=torch.float64, device=device
        )

    @torch.no_grad()
    def update(self, pred: torch.Tensor, target: torch.Tensor):
        # pred: [B, L, T_model], target: [B, L, T_tgt]
        B, L, Tm = pred.shape
        _, _, Tt = target.shape
        assert Tm == self.sum_x.shape[0], "Tm mismatch"
        assert Tt == self.sum_y.shape[0], "Tt mismatch"

        X = pred.reshape(B * L, Tm).double().cpu()   # [N, Tm]
        Y = target.reshape(B * L, Tt).double().cpu() # [N, Tt]
        N = float(X.shape[0])

        self.n += N

        self.sum_x += X.sum(dim=0)         # [Tm]
        self.sum_x2 += (X * X).sum(dim=0)  # [Tm]
        self.sum_y += Y.sum(dim=0)         # [Tt]
        self.sum_y2 += (Y * Y).sum(dim=0)  # [Tt]

        # cross-term: [Tm, Tt]
        self.sum_xy += X.T @ Y

    @torch.no_grad()
    def compute(self, eps: float = 1e-12) -> np.ndarray:
        """
        Returns [T_tgt, T_model] numpy array of Pearson r.
        """
        n = max(self.n, 1.0)
        # means
        mean_x = self.sum_x / n          # [Tm]
        mean_y = self.sum_y / n          # [Tt]

        # variances
        var_x = self.sum_x2 - self.sum_x * mean_x  # [Tm]
        var_y = self.sum_y2 - self.sum_y * mean_y  # [Tt]

        var_x = torch.clamp(var_x, min=0.0)
        var_y = torch.clamp(var_y, min=0.0)

        # covariance matrix: [Tm, Tt]
        cov = self.sum_xy - torch.outer(self.sum_x, self.sum_y) / n

        # denom: sqrt(var_x * var_y) for each (Tm, Tt)
        denom = torch.sqrt(
            var_x.unsqueeze(1) * var_y.unsqueeze(0) + eps
        )  # [Tm, Tt]

        r = (cov / denom).T   # [Tt, Tm] (targets x model)
        return r.cpu().numpy()


# ---------------- Main ----------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", type=str, required=True,
                    help="Fine-tuned Enformer checkpoint with full model head (e.g. 176 tracks).")
    ap.add_argument("--model-num-tracks", type=int, default=176,
                    help="Number of tracks in the model head (e.g. 176).")

    ap.add_argument("--tgt-num-tracks", type=int, required=True,
                    help="Number of tracks encoded in the TFRecord targets (e.g. 1 for a single Aly track).")

    ap.add_argument("--glob", type=str, required=True,
                    help="Glob for TFRecords (train/valid/test, doesn't matter for this script).")

    ap.add_argument("--batch-size", type=int, default=2)
    ap.add_argument("--rc-tta", action="store_true")
    ap.add_argument("--shift-tta", type=int, default=0)

    ap.add_argument("--outdir", type=str, default="cross_eval_out")
    ap.add_argument("--device", type=str, default="cuda")

    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)

    dev = torch.device(args.device if torch.cuda.is_available() else "cpu")
    print(f"[INFO] Device: {dev}")

    # Resolve TFRecord paths
    paths = sorted(glob.glob(args.glob))
    if not paths:
        raise SystemExit(f"[ERR] Glob matched no files: {args.glob}")
    print(f"[INFO] TFRecords: {len(paths)} file(s)")

    # Model
    print("[INFO] Loading Enformer + adapter head…")
    enformer = from_pretrained("EleutherAI/enformer-official-rough")
    model = HeadAdapterWrapper(
        enformer=enformer,
        num_tracks=args.model_num_tracks,
        post_transformer_embed=False
    ).to(dev)
    model.eval()

    # Load checkpoint (with key remapping for older wrappers)
    raw_state = torch.load(args.ckpt, map_location="cpu")
    new_state = {}
    for k, v in raw_state.items():
        new_k = k

        # Older naming patterns
        if k.startswith("trunk."):
            new_k = k.replace("trunk.", "enformer.", 1)
        elif k.startswith("head.trunk."):
            new_k = k.replace("head.trunk.", "enformer.", 1)
        elif k.startswith("head.enformer."):
            new_k = k.replace("head.enformer.", "enformer.", 1)
        elif k.startswith("head.to_tracks."):
            new_k = k.replace("head.to_tracks.", "to_tracks.", 1)

        # Newer/other pattern you’re actually seeing
        elif k.startswith("base.enformer."):
            new_k = k.replace("base.enformer.", "enformer.", 1)
        elif k.startswith("base.to_tracks."):
            new_k = k.replace("base.to_tracks.", "to_tracks.", 1)

        # Old checkpoints that stored to_tracks as a single Linear
        elif k == "to_tracks.weight":
            new_state["to_tracks.0.weight"] = v
            continue
        elif k == "to_tracks.bias":
            new_state["to_tracks.0.bias"] = v
            continue

        new_state[new_k] = v

    incompatible = model.load_state_dict(new_state, strict=False)
    print(f"[INFO] Loaded weights from {args.ckpt}")
    if incompatible.missing_keys:
        print("[WARN] Missing keys:", incompatible.missing_keys)
    if incompatible.unexpected_keys:
        print("[WARN] Unexpected keys (ignored):",
              list(incompatible.unexpected_keys)[:10],
              "..." if len(incompatible.unexpected_keys) > 10 else "")

    # Dataset + loader
    dataset = make_datasets(paths, num_tracks_tgt=args.tgt_num_tracks)
    loader = DataLoader(dataset, batch_size=args.batch_size, pin_memory=True)

    amp_ctx = autocast(device_type="cuda") if dev.type == "cuda" else nullcontext()

    # Streaming cross-corr accumulator
    cross_corr = StreamingCrossCorr(
        T_model=args.model_num_tracks,
        T_tgt=args.tgt_num_tracks
    )

    print("[INFO] Streaming over dataset to accumulate correlations…")
    with torch.no_grad():
        for seq, target in loader:
            seq = seq.to(dev, non_blocking=True).float()
            target = target.to(dev, non_blocking=True).float()

            pred = apply_tta(model, seq, amp_ctx,
                             rc=args.rc_tta,
                             shift_K=args.shift_tta)
            # Ensure correct shapes
            if pred.shape[-1] != args.model_num_tracks:
                raise SystemExit(
                    f"[ERR] Model output channels {pred.shape[-1]} "
                    f"!= model_num_tracks {args.model_num_tracks}"
                )
            if target.shape[-1] != args.tgt_num_tracks:
                raise SystemExit(
                    f"[ERR] Target channels {target.shape[-1]} "
                    f"!= tgt_num_tracks {args.tgt_num_tracks}"
                )

            # Use raw outputs or softplus? For Pearson, raw vs λ doesn't change ranking,
            # but for consistency we use softplus.
            pred = F.softplus(pred).float() + 1e-8

            cross_corr.update(pred, target)

    R = cross_corr.compute()  # [T_tgt, T_model]
    print(f"[INFO] Cross-track Pearson matrix shape: {R.shape} (targets x model)")

    npy_path = os.path.join(args.outdir, "cross_corr.npy")
    np.save(npy_path, R.astype(np.float32))
    print(f"[INFO] Saved matrix -> {npy_path}")

    # Also save CSV for quick inspection
    csv_path = os.path.join(args.outdir, "cross_corr.csv")
    with open(csv_path, "w") as f:
        # header: model_0, model_1, ..., model_{T_model-1}
        header = ["target_idx"] + [f"model_{i}" for i in range(R.shape[1])]
        f.write(",".join(header) + "\n")
        for t in range(R.shape[0]):
            row = [str(t)] + [f"{v:.6f}" for v in R[t]]
            f.write(",".join(row) + "\n")
    print(f"[INFO] Saved CSV -> {csv_path}")

    # For convenience, print best-matching model track per target
    for t in range(R.shape[0]):
        best_idx = int(np.nanargmax(R[t]))
        best_r = float(R[t, best_idx])
        print(f"[INFO] Target {t}: best model track = {best_idx} (r = {best_r:.4f})")


if __name__ == "__main__":
    main()

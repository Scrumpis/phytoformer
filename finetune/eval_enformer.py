#!/usr/bin/env python3
# eval_enformer.py
#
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
# Example runs (REQUIRED globs):
# 1) Linear probe on subset (e.g., 8 tracks)
#    python eval_enformer.py \
#      --baseline linear_probe \
#      --num-tracks 8 \
#      --train-glob /path/to/subset8/tfrecords/train-*.tfr \
#      --valid-glob /path/to/subset8/tfrecords/valid-*.tfr \
#      --test-glob  /path/to/subset8/tfrecords/test-*.tfr \
#      --eval-split test \
#      --probe-steps 5000 --probe-lr 3e-4 --probe-weight-decay 1e-4 \
#      --rc-tta \
#      --compute-spearman --spearman-batches 5 --spearman-subset-bins 512 \
#      --outdir eval_out_probe_8
#
# 2) Fine-tuned checkpoint (head trained for 8 tracks)
#    python eval_enformer.py \
#      --baseline finetuned --ckpt /path/to/fine_tuned_enformer_8.pth \
#      --num-tracks 8 \
#      --train-glob /path/to/subset8/tfrecords/train-*.tfr \
#      --valid-glob /path/to/subset8/tfrecords/valid-*.tfr \
#      --test-glob  /path/to/subset8/tfrecords/test-*.tfr \
#      --eval-split test \
#      --rc-tta \
#      --compute-spearman --spearman-batches 5 --spearman-subset-bins 512 \
#      --outdir eval_out_finetuned_8
#
# Notes:
# - HeadAdapterWrapper applies the single Softplus activation. Callers must not
#   reactivate its already nonnegative output.
# - Spearman is heavy; control memory via --spearman-batches and --spearman-subset-bins.
# - --num-tracks must match the channel count inside the TFRecords you point to.

import argparse
import glob
import hashlib
import json
import os
import random
from contextlib import nullcontext
from typing import List, Tuple

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, IterableDataset
from torch.amp import autocast

# Model deps
from enformer_pytorch import from_pretrained
from enformer_pytorch.finetune import HeadAdapterWrapper
from tfrecord.torch.dataset import TFRecordDataset as TFRecordTorchDataset

# Matplotlib (no seaborn)
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Liberation Sans', 'Arial']
matplotlib.rcParams['pdf.fonttype'] = 42
matplotlib.rcParams['ps.fonttype'] = 42
import matplotlib.pyplot as plt

torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True

# ---------------- Dataset ----------------

def make_datasets(
    split_paths: List[str],
    num_tracks: int,
    input_num_tracks=None,
    target_indices=None,
    shuffle=False,
    seed=42,
    shuffle_buffer=128,
) -> IterableDataset:
    input_num_tracks = input_num_tracks or num_tracks
    if target_indices is not None and len(target_indices) != num_tracks:
        raise ValueError("target_indices count must equal num_tracks")
    desc = {"sequence": "byte", "target": "byte"}

    class TFR(IterableDataset):
        def __init__(self, paths):
            self.paths = list(paths)
            self.iteration = 0

        def __iter__(self):
            iteration = self.iteration
            self.iteration += 1
            rng = random.Random(seed + iteration)
            paths = list(self.paths)
            if shuffle:
                rng.shuffle(paths)
            buffer = []
            for p in paths:
                ds = TFRecordTorchDataset(p, index_path=None, description=desc, compression_type="gzip")
                for ex in ds:
                    # sequence -> one-hot (A,C,G,T,N) -> slice to A,C,G,T
                    seq_codes = np.frombuffer(ex["sequence"], dtype=np.uint8)
                    seq = torch.from_numpy(seq_codes.astype(np.int64))
                    seq_oh = torch.nn.functional.one_hot(seq, num_classes=5).float()[:, :4]

                    # targets: float16 or float32
                    buf = ex["target"]
                    nbytes = len(buf)
                    if nbytes % (2 * input_num_tracks) == 0:
                        bins = nbytes // (2 * input_num_tracks)
                        tgt = np.frombuffer(buf, dtype=np.float16).astype(np.float32, copy=False)
                    elif nbytes % (4 * input_num_tracks) == 0:
                        bins = nbytes // (4 * input_num_tracks)
                        tgt = np.frombuffer(buf, dtype=np.float32)
                    else:
                        raise ValueError(
                            f"Bad target buffer size {nbytes} for "
                            f"{input_num_tracks} source tracks"
                        )
                    target_array = tgt.reshape(bins, input_num_tracks)
                    if target_indices is not None:
                        target_array = target_array[:, target_indices]
                    target = torch.from_numpy(target_array.copy())
                    item = (seq_oh, target)
                    if not shuffle:
                        yield item
                        continue
                    buffer.append(item)
                    if len(buffer) >= shuffle_buffer:
                        yield buffer.pop(rng.randrange(len(buffer)))
            while buffer:
                yield buffer.pop(rng.randrange(len(buffer)))

    return TFR(split_paths)

# ---------------- Metrics ----------------

class StreamingCorr:
    """Track-wise streaming Pearson correlation using sufficient statistics."""
    def __init__(self, num_tracks: int):
        device = torch.device("cpu")
        self.n = 0
        self.sum_x = torch.zeros(num_tracks, dtype=torch.float64, device=device)
        self.sum_y = torch.zeros(num_tracks, dtype=torch.float64, device=device)
        self.sum_x2 = torch.zeros(num_tracks, dtype=torch.float64, device=device)
        self.sum_y2 = torch.zeros(num_tracks, dtype=torch.float64, device=device)
        self.sum_xy = torch.zeros(num_tracks, dtype=torch.float64, device=device)

    @torch.no_grad()
    def update(self, x: torch.Tensor, y: torch.Tensor):
        # x,y: [B, L, T]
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
    def compute(self, eps: float = 1e-12) -> torch.Tensor:
        n = float(self.n)
        num = self.sum_xy - (self.sum_x * self.sum_y) / max(1.0, n)
        den_x = self.sum_x2 - (self.sum_x * self.sum_x) / max(1.0, n)
        den_y = self.sum_y2 - (self.sum_y * self.sum_y) / max(1.0, n)
        denom = torch.sqrt(torch.clamp(den_x, min=0.0) * torch.clamp(den_y, min=0.0)) + eps
        r = (num / denom).clamp(-1.0, 1.0)
        return r  # per-track Pearson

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
    xs = x[idx]; ys = y[idx]
    A = np.vstack([xs, np.ones_like(xs)]).T
    slope, intercept = np.linalg.lstsq(A, ys, rcond=None)[0]
    corr = np.corrcoef(xs, ys)[0, 1]
    plt.figure(figsize=(6, 6))
    plt.scatter(xs, ys, s=1, alpha=0.3)
    xline = np.linspace(xs.min(), xs.max(), 200)
    plt.plot(xline, slope * xline + intercept, linewidth=2)
    plt.xlabel("Predicted")
    plt.ylabel("Observed (targets)")
    plt.title(f"{title}\nPearson $r$={corr:.3f}, slope={slope:.3f}, intercept={intercept:.3f}")
    plt.tight_layout()
    plt.savefig(out_png, dpi=300)
    plt.savefig(out_png.replace(".png", ".pdf"))
    plt.close()

def save_hist(data: np.ndarray, title: str, xlabel: str, out_png: str, bins: int = 50):
    plt.figure(figsize=(6, 4))
    plt.hist(data[~np.isnan(data)], bins=bins)
    plt.xlabel(xlabel); plt.ylabel("Count")
    plt.title(title)
    plt.tight_layout()
    plt.savefig(out_png, dpi=300)
    plt.savefig(out_png.replace(".png", ".pdf"))
    plt.close()

def save_calibration_curve(pred: np.ndarray, target: np.ndarray, out_png: str, bins: int = 50):
    if pred.size == 0:
        return
    order = np.argsort(pred)
    pred_sorted = pred[order]; targ_sorted = target[order]
    splits = np.array_split(np.arange(pred_sorted.shape[0]), bins)
    xp = []; yp = []
    for idx in splits:
        if idx.size == 0: continue
        xp.append(pred_sorted[idx].mean())
        yp.append(targ_sorted[idx].mean())
    xp = np.array(xp); yp = np.array(yp)
    A = np.vstack([xp, np.ones_like(xp)]).T
    slope, intercept = np.linalg.lstsq(A, yp, rcond=None)[0]
    plt.figure(figsize=(6, 6))
    plt.plot(xp, yp, marker='o', linewidth=1)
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
    # Freeze pretrained Enformer weights; keep trunk in eval
    for p in adapter_model.enformer.parameters():
        p.requires_grad = False
    try:
        adapter_model.enformer.eval()
    except AttributeError:
        pass
    trainable = sum(p.numel() for p in adapter_model.parameters() if p.requires_grad)
    print(f"[INFO] Frozen trunk. Trainable params (head only): {trainable:,}")


def restarting_batches(loader):
    """Restart an exhausted iterable loader without caching its examples."""
    while True:
        yielded = False
        for batch in loader:
            yielded = True
            yield batch
        if not yielded:
            raise RuntimeError("Probe training loader produced no batches")


def augment_probe_batch(sequence, target, generator, enabled):
    """Apply deterministic per-example RC augmentation to training only."""
    if not enabled:
        return sequence, target
    mask = torch.rand(sequence.shape[0], generator=generator) < 0.5
    if mask.any():
        sequence = sequence.clone()
        target = target.clone()
        sequence[mask] = rc_onehot(sequence[mask])
        target[mask] = target[mask].flip(1)
    return sequence, target


@torch.no_grad()
def validate_linear_probe(model, loader, dev):
    """Return mean element-wise validation Poisson NLL; fail closed."""
    model.eval()
    loss_sum = 0.0
    element_count = 0
    for batch_index, (seq, target) in enumerate(loader, start=1):
        seq = seq.to(dev, non_blocking=True).float()
        target = target.to(dev, non_blocking=True).float()
        if not torch.isfinite(seq).all():
            raise FloatingPointError(
                "Nonfinite value first detected in probe validation inputs "
                f"at batch {batch_index}"
            )
        if not torch.isfinite(target).all():
            raise FloatingPointError(
                "Nonfinite value first detected in probe validation targets "
                f"at batch {batch_index}"
            )
        if (target < 0).any():
            raise ValueError(
                f"Negative probe validation target at batch {batch_index}"
            )
        rate = model(seq)
        if not torch.isfinite(rate).all():
            raise FloatingPointError(
                "Nonfinite value first detected in probe validation outputs "
                f"at batch {batch_index}"
            )
        loss = F.poisson_nll_loss(
            rate, target, log_input=False, full=True, eps=1e-8,
            reduction="none",
        )
        if not torch.isfinite(loss).all():
            raise FloatingPointError(
                "Nonfinite value first detected in probe validation loss "
                f"at batch {batch_index}"
            )
        loss_sum += loss.double().sum().item()
        element_count += loss.numel()
    if element_count == 0:
        raise RuntimeError("Probe validation loader produced no values")
    validation_loss = loss_sum / element_count
    if not np.isfinite(validation_loss):
        raise FloatingPointError("Probe validation mean loss is nonfinite")
    return validation_loss


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_json_atomic(path, value):
    temporary = f"{path}.tmp.{os.getpid()}"
    with open(temporary, "w") as handle:
        json.dump(value, handle, indent=2, sort_keys=True, allow_nan=False)
        handle.write("\n")
    os.replace(temporary, path)


def save_probe_checkpoint(model, path):
    temporary = f"{path}.tmp.{os.getpid()}"
    torch.save(model.state_dict(), temporary)
    os.replace(temporary, path)
    state = torch.load(path, map_location="cpu", weights_only=True)
    nonfinite = [
        name for name, value in state.items()
        if value.is_floating_point() and not torch.isfinite(value).all()
    ]
    if nonfinite:
        raise FloatingPointError(
            f"Saved probe checkpoint has nonfinite tensors: {nonfinite}"
        )
    return sha256(path)


def train_linear_probe(
    model,
    train_loader,
    valid_loader,
    steps,
    lr,
    wd,
    dev,
    validation_interval,
    checkpoint_path,
    metadata_path,
    seed,
    reverse_complement,
    shuffle_buffer,
):
    # Numerically robust head-only training (FP32, fail-closed loss, grad clip).
    # The wrapper output is already a nonnegative Poisson rate.
    model.train()
    freeze_trunk(model)
    opt = torch.optim.AdamW((p for p in model.parameters() if p.requires_grad), lr=lr, weight_decay=wd)
    loss_fn = nn.PoissonNLLLoss(log_input=False, full=True, eps=1e-8, reduction='none')
    data_iter = restarting_batches(train_loader)
    augmentation_generator = torch.Generator().manual_seed(seed)
    ema = None
    best_validation_loss = float("inf")
    best_step = None
    validation_trace = []

    for step in range(1, steps + 1):
        seq, target = next(data_iter)
        seq, target = augment_probe_batch(
            seq, target, augmentation_generator, reverse_complement
        )
        seq = seq.to(dev, non_blocking=True).float()
        target = target.to(dev, non_blocking=True).float()

        if not torch.isfinite(seq).all():
            raise FloatingPointError(
                f"Nonfinite value first detected in probe inputs at step {step}"
            )
        if not torch.isfinite(target).all():
            raise FloatingPointError(
                f"Nonfinite value first detected in probe targets at step {step}"
            )
        if (target < 0).any():
            raise ValueError(f"Negative probe target at step {step}")
        valid_frac = 1.0

        opt.zero_grad(set_to_none=True)
        rate = model(seq)                # [B, L, T], activated by HeadAdapterWrapper
        if not torch.isfinite(rate).all():
            raise FloatingPointError(
                f"Nonfinite value first detected in probe model outputs at step {step}"
            )

        loss_el = loss_fn(rate, target)  # [B, L, T]
        loss = loss_el.mean()
        if not torch.isfinite(loss):
            raise FloatingPointError(
                f"Nonfinite value first detected in probe loss at step {step}"
            )

        loss.backward()
        grad_norm = torch.nn.utils.clip_grad_norm_(
            (p for p in model.parameters() if p.requires_grad),
            1.0,
            error_if_nonfinite=False,
        )
        if not torch.isfinite(grad_norm):
            opt.zero_grad(set_to_none=True)
            raise FloatingPointError(
                f"Nonfinite value first detected in probe gradients at step {step}"
            )
        opt.step()
        for name, parameter in model.named_parameters():
            if parameter.requires_grad and not torch.isfinite(parameter).all():
                raise FloatingPointError(
                    "Nonfinite value first detected in probe parameters after "
                    f"optimizer step {step}: {name}"
                )
        for parameter, state in opt.state.items():
            for state_name, value in state.items():
                if (torch.is_tensor(value) and value.is_floating_point()
                        and not torch.isfinite(value).all()):
                    raise FloatingPointError(
                        "Nonfinite value first detected in probe optimizer "
                        f"state after step {step}: {state_name} for parameter "
                        f"shape {tuple(parameter.shape)}"
                    )

        with torch.no_grad():
            v = float(loss.detach().item())
            ema = v if ema is None else 0.98 * ema + 0.02 * v

        if step % 200 == 0 or step == 1:
            print(f"[probe] step {step:>6}/{steps} | PoissonNLL ~ {ema:.4f} | valid_frac={valid_frac:.3f}")
        if step % validation_interval == 0 or step == steps:
            validation_loss = validate_linear_probe(model, valid_loader, dev)
            validation_trace.append({
                "optimizer_step": step,
                "validation_poisson_nll": validation_loss,
            })
            print(
                f"[probe-valid] step {step:>6}/{steps} | "
                f"PoissonNLL={validation_loss:.8f}"
            )
            if validation_loss < best_validation_loss:
                best_validation_loss = validation_loss
                best_step = step
                checkpoint_sha256 = save_probe_checkpoint(
                    model, checkpoint_path
                )
                metadata = {
                    "record_type": "validation_selected_linear_probe_checkpoint",
                    "selection_rule": (
                        "lowest finite validation Poisson NLL within the "
                        "standardized optimizer-step budget; test performance "
                        "is not used"
                    ),
                    "selected_optimizer_step": best_step,
                    "validation_poisson_nll": best_validation_loss,
                    "seed": seed,
                    "probe_steps_maximum": steps,
                    "probe_validation_interval": validation_interval,
                    "probe_learning_rate": lr,
                    "probe_weight_decay": wd,
                    "probe_reverse_complement": reverse_complement,
                    "probe_shuffle_buffer": shuffle_buffer,
                    "checkpoint": os.path.abspath(checkpoint_path),
                    "checkpoint_sha256": checkpoint_sha256,
                    "validation_trace": validation_trace,
                    "test_used_for_selection": False,
                }
                write_json_atomic(metadata_path, metadata)
            model.train()
            model.enformer.eval()

    if best_step is None:
        raise RuntimeError("No probe validation checkpoint was selected")
    state = torch.load(checkpoint_path, map_location="cpu", weights_only=True)
    model.load_state_dict(state, strict=True)
    model.eval()
    with open(metadata_path) as handle:
        metadata = json.load(handle)
    metadata["validation_trace"] = validation_trace
    write_json_atomic(metadata_path, metadata)
    if sha256(checkpoint_path) != metadata["checkpoint_sha256"]:
        raise ValueError("Probe checkpoint hash differs from probe metadata")
    print(
        f"[INFO] Restored validation-selected probe checkpoint: "
        f"step={best_step} validation_poisson_nll={best_validation_loss:.8f} "
        f"sha256={metadata['checkpoint_sha256']}"
    )
    return metadata

# ---------------- Main ----------------

def main():
    ap = argparse.ArgumentParser()
    # Baseline control
    ap.add_argument("--baseline", type=str, default="finetuned",
                    choices=["finetuned", "linear_probe", "zero_shot_adapter"],
                    help="Evaluate fine-tuned ckpt, train a linear probe (frozen trunk), or random head.")
    ap.add_argument("--ckpt", type=str, default="fine_tuned_enformer.pth",
                    help="Checkpoint for finetuned mode.")
    ap.add_argument(
        "--base-model",
        default="EleutherAI/enformer-official-rough",
        help="Pinned local base-model directory for publication workflows.",
    )

    # Core
    ap.add_argument("--num-tracks", type=int, default=176)
    ap.add_argument("--input-num-tracks", type=int, default=None)
    ap.add_argument("--target-indices", default="")
    ap.add_argument("--batch-size", type=int, default=2)

    # REQUIRED dataset globs (no defaults)
    ap.add_argument("--train-glob", type=str, required=True,
                    help="Glob for training TFRecords (required even if not used by baseline).")
    ap.add_argument("--valid-glob", type=str, required=True,
                    help="Glob for validation TFRecords (required).")
    ap.add_argument("--test-glob", type=str, required=True,
                    help="Glob for test TFRecords (required).")

    # Which split to EVALUATE
    ap.add_argument("--eval-split", type=str, default="test",
                    choices=["train", "valid", "test"],
                    help="Which split to evaluate on (files come from the corresponding required glob).")

    ap.add_argument("--outdir", type=str, default="eval_out")
    ap.add_argument("--out-csv", type=str, default="per_track_metrics.csv")
    ap.add_argument("--summary-json", type=str, default="summary.json")

    # TTA
    ap.add_argument("--rc-tta", action="store_true", help="Reverse-complement TTA")
    ap.add_argument("--shift-tta", type=int, default=0, help="Average over integer shifts -K..K")

    # Spearman controls
    ap.add_argument("--compute-spearman", action="store_true")
    ap.add_argument("--spearman-batches", type=int, default=10,
                    help="How many batches to use (-1 = all)")
    ap.add_argument("--spearman-subset-bins", type=int, default=0,
                    help="If >0, subsample this many length bins per batch before ranking")

    # Probe hyperparams
    ap.add_argument("--probe-steps", type=int, default=5000)
    ap.add_argument("--probe-lr", type=float, default=3e-4)
    ap.add_argument("--probe-weight-decay", type=float, default=1e-4)
    ap.add_argument(
        "--probe-validation-interval",
        type=int,
        default=200,
        help="Validate and consider checkpoint selection every N optimizer steps.",
    )
    ap.add_argument(
        "--probe-train-reverse-complement",
        action="store_true",
        help="Apply deterministic reverse-complement augmentation to training only.",
    )
    ap.add_argument(
        "--probe-shuffle-buffer",
        type=int,
        default=128,
        help="Bounded deterministic shuffle buffer for probe training examples.",
    )
    ap.add_argument("--save-probe-ckpt", type=str, default="")
    ap.add_argument(
        "--probe-metadata-path",
        type=str,
        default="",
        help="Machine-readable validation-selection metadata JSON.",
    )
    ap.add_argument(
        "--probe-only", action="store_true",
        help="Train and save a probe checkpoint without opening an evaluation loader.",
    )

    # Plot/collection controls
    ap.add_argument("--sample-scatter", type=int, default=200000, help="Points to sample for global scatter")
    ap.add_argument("--topk", type=int, default=6, help="(Reserved) top/bottom K tracks by Pearson")
    ap.add_argument("--collect-pairs", type=int, default=2000000, help="Max flattened pairs to store for plots")

    # Repro
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--deterministic", action="store_true", help="Force deterministic ops (slower)")

    args = ap.parse_args()
    if args.probe_steps < 1:
        raise ValueError("--probe-steps must be positive")
    if args.probe_validation_interval < 1:
        raise ValueError("--probe-validation-interval must be positive")
    if args.probe_shuffle_buffer < 1:
        raise ValueError("--probe-shuffle-buffer must be positive")
    target_indices = (
        [int(value) for value in args.target_indices.split(",") if value != ""]
        if args.target_indices else None
    )
    input_num_tracks = args.input_num_tracks or args.num_tracks
    if target_indices is not None:
        if len(target_indices) != args.num_tracks:
            raise ValueError("--target-indices count must equal --num-tracks")
        if len(set(target_indices)) != len(target_indices):
            raise ValueError("--target-indices contains duplicates")
        if min(target_indices) < 0 or max(target_indices) >= input_num_tracks:
            raise ValueError("--target-indices outside --input-num-tracks")
    elif input_num_tracks != args.num_tracks:
        raise ValueError("Different input/output widths require --target-indices")
    os.makedirs(args.outdir, exist_ok=True)

    # Seeding
    torch.manual_seed(args.seed); np.random.seed(args.seed); random.seed(args.seed)
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(args.seed)
    if args.deterministic:
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False
        try: torch.use_deterministic_algorithms(True)
        except Exception: pass

    # ---- Resolve dataset paths from REQUIRED globs ----
    def must_glob(pattern: str) -> List[str]:
        paths = sorted(glob.glob(pattern))
        if not paths:
            raise SystemExit(f"[ERR] Glob matched no files: {pattern}")
        return paths

    train_paths = must_glob(args.train_glob)
    valid_paths = must_glob(args.valid_glob)
    test_paths  = must_glob(args.test_glob)

    if args.eval_split == "train":
        paths = train_paths
    elif args.eval_split == "valid":
        paths = valid_paths
    else:
        paths = test_paths

    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[INFO] Device: {dev}")
    print(f"[INFO] Eval split: {args.eval_split}  |  files={len(paths)}")

    # Model + baseline
    print("[INFO] Loading Enformer + head…")
    enformer = from_pretrained(args.base_model)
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

            # Old style: trunk.* at top level
            if k.startswith("trunk."):
                new_k = k.replace("trunk.", "enformer.", 1)

            # Older wrapper: head.trunk.*  → enformer.*
            elif k.startswith("head.trunk."):
                new_k = k.replace("head.trunk.", "enformer.", 1)

            # Older wrapper: head.enformer.* → enformer.*
            elif k.startswith("head.enformer."):
                new_k = k.replace("head.enformer.", "enformer.", 1)

            # Adapter head: head.to_tracks.* → to_tracks.*
            elif k.startswith("head.to_tracks."):
                new_k = k.replace("head.to_tracks.", "to_tracks.", 1)

            # else: leave as-is
            new_state[new_k] = v

        # Publication evaluation fails closed if checkpoint identity is incomplete.
        incompatible = model.load_state_dict(new_state, strict=True)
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
        if not args.save_probe_ckpt:
            raise ValueError("linear_probe requires --save-probe-ckpt")
        probe_metadata_path = (
            args.probe_metadata_path
            or args.save_probe_ckpt + ".metadata.json"
        )
        train_ds = make_datasets(
            train_paths,
            args.num_tracks,
            input_num_tracks,
            target_indices,
            shuffle=True,
            seed=args.seed,
            shuffle_buffer=args.probe_shuffle_buffer,
        )
        valid_ds = make_datasets(
            valid_paths, args.num_tracks, input_num_tracks, target_indices
        )
        train_loader = DataLoader(
            train_ds,
            batch_size=args.batch_size,
            pin_memory=True,
            num_workers=0,
        )
        valid_loader = DataLoader(
            valid_ds,
            batch_size=args.batch_size,
            pin_memory=True,
            num_workers=0,
        )
        train_linear_probe(
            model=model,
            train_loader=train_loader,
            valid_loader=valid_loader,
            steps=args.probe_steps,
            lr=args.probe_lr,
            wd=args.probe_weight_decay,
            dev=dev,
            validation_interval=args.probe_validation_interval,
            checkpoint_path=args.save_probe_ckpt,
            metadata_path=probe_metadata_path,
            seed=args.seed,
            reverse_complement=args.probe_train_reverse_complement,
            shuffle_buffer=args.probe_shuffle_buffer,
        )
        if args.probe_only:
            return

    elif args.baseline == "zero_shot_adapter":
        print("[INFO] Baseline = zero_shot_adapter (random head; no training).")

    # Losses & accumulators
    poisson = nn.PoissonNLLLoss(log_input=False, full=True, eps=1e-8)
    corr = StreamingCorr(args.num_tracks)
    mse_sum = torch.zeros(args.num_tracks, dtype=torch.float64)
    mae_sum = torch.zeros(args.num_tracks, dtype=torch.float64)
    count_bins = 0
    total_loss = 0.0
    total_batches = 0

    # For plots: collect capped number of flattened pairs
    pair_x = []
    pair_y = []
    rng_np = np.random.default_rng(123)

    # EV/R2 accumulators
    ev_num_sum = torch.zeros(args.num_tracks, dtype=torch.float64)
    ev_den_sum = torch.zeros(args.num_tracks, dtype=torch.float64)
    r2_num_sum = torch.zeros(args.num_tracks, dtype=torch.float64)
    r2_den_sum = torch.zeros(args.num_tracks, dtype=torch.float64)

    amp_ctx = autocast(device_type="cuda") if dev.type == "cuda" else nullcontext()

    # Dataset/loader for EVAL
    dataset = make_datasets(
        paths, args.num_tracks, input_num_tracks, target_indices
    )
    loader = DataLoader(dataset, batch_size=args.batch_size, pin_memory=True)

    with torch.no_grad():
        for seq, target in loader:
            seq = seq.to(dev, non_blocking=True).float()
            target = target.to(dev, non_blocking=True).float()

            pred = apply_tta(model, seq, amp_ctx, rc=args.rc_tta, shift_K=args.shift_tta)

            # Guard: channels must match your targets
            if pred.shape[-1] != args.num_tracks:
                raise SystemExit(
                    f"[ERR] Output channels {pred.shape[-1]} != --num-tracks {args.num_tracks}. "
                    f"Ensure you're using the adapter head sized for your targets."
                )

            # HeadAdapterWrapper has already produced the nonnegative rate.
            pred = pred.float()

            # --- Streaming metrics ---
            loss = poisson(pred, target).item()
            total_loss += loss
            total_batches += 1
            corr.update(pred, target)

            diff = (pred - target).double().cpu()
            mse_sum += (diff * diff).sum(dim=(0, 1))
            mae_sum += diff.abs().sum(dim=(0, 1))
            count_bins += diff.shape[0] * diff.shape[1]

            # EV and R^2 accumulators (track-wise)
            y = target.cpu().double()
            yhat = pred.cpu().double()
            ev_num_sum += ((y - yhat) ** 2).sum(dim=(0, 1))
            ev_den_sum += (y.var(dim=(0, 1), unbiased=False) + 1e-12) * (y.shape[0] * y.shape[1])
            y_mean = y.mean(dim=(0, 1), keepdim=True)
            r2_num_sum += ((y - yhat) ** 2).sum(dim=(0, 1))
            r2_den_sum += ((y - y_mean) ** 2).sum(dim=(0, 1)) + 1e-12

            # Collect pairs for plots (cap by rows, then flatten)
            xf = yhat.numpy().reshape(-1, args.num_tracks)  # rows x T
            yf = y.numpy().reshape(-1, args.num_tracks)
            m = xf.shape[0]

            rows_cap = max(1, args.collect_pairs // args.num_tracks)
            if 'collected_rows' not in globals():
                globals()['collected_rows'] = 0

            remaining = rows_cap - globals()['collected_rows']
            if m > 0 and remaining > 0:
                take = min(m, remaining)
                idx = rng_np.choice(m, size=take, replace=False)
                pair_x.append(xf[idx].reshape(-1))  # (take * num_tracks,)
                pair_y.append(yf[idx].reshape(-1))
                globals()['collected_rows'] += take

    pearson = corr.compute().numpy()
    mse = (mse_sum / max(1, count_bins)).numpy()
    mae = (mae_sum / max(1, count_bins)).numpy()
    mean_poisson = total_loss / max(1, total_batches)

    ev = 1.0 - (ev_num_sum.numpy() / np.maximum(ev_den_sum.numpy(), 1e-12))
    r2 = 1.0 - (r2_num_sum.numpy() / np.maximum(r2_den_sum.numpy(), 1e-12))

    finite_pearson = np.isfinite(pearson)
    mean_pearson = float(np.nanmean(pearson))
    median_pearson = float(np.nanmedian(pearson))
    p10, p90 = float(np.nanpercentile(pearson, 10)), float(np.nanpercentile(pearson, 90))
    mean_mse = float(np.nanmean(mse))
    mean_mae = float(np.nanmean(mae))
    mean_ev = float(np.nanmean(ev))
    mean_r2 = float(np.nanmean(r2))

    # ---- Spearman (RAM-safe) ----
    def _spearman_rho(x, y, subset_bins=0):
        B, L, T = x.shape
        if subset_bins and subset_bins < L:
            idx = torch.randperm(L)[:subset_bins]
            xf = x[:, idx, :].reshape(-1, T)
            yf = y[:, idx, :].reshape(-1, T)
        else:
            xf = x.reshape(B * L, T)
            yf = y.reshape(B * L, T)
        xr = torch.argsort(torch.argsort(xf, dim=0), dim=0).to(torch.float32)
        yr = torch.argsort(torch.argsort(yf, dim=0), dim=0).to(torch.float32)
        xc = xr - xr.mean(dim=0, keepdim=True)
        yc = yr - yr.mean(dim=0, keepdim=True)
        num = (xc * yc).sum(dim=0)
        den = torch.sqrt((xc.pow(2).sum(dim=0)) * (yc.pow(2).sum(dim=0)) + 1e-8)
        return (num / den).cpu()

    spearman = None; mean_spearman = None; median_spearman = None
    if args.compute-spearman if False else args.compute_spearman:  # safe guard in case of shell typo
        pass
    if args.compute_spearman:
        print(f"[INFO] Computing Spearman (batches={'all' if args.spearman_batches==-1 else args.spearman_batches}, "
              f"subset_bins={args.spearman_subset_bins or 'none'})…")
        loader2 = DataLoader(
            make_datasets(
                paths, args.num_tracks, input_num_tracks, target_indices
            ),
            batch_size=args.batch_size,
            pin_memory=True,
        )
        seen = 0; running = None
        with torch.no_grad():
            for seq, target in loader2:
                seq = seq.to(dev, non_blocking=True).float()
                target = target.to(dev, non_blocking=True).float()
                pred = apply_tta(model, seq, amp_ctx, rc=args.rc_tta, shift_K=args.shift_tta)
                pred = pred.float()
                rho = _spearman_rho(pred.float().cpu(), target.float().cpu(),
                                    subset_bins=args.spearman_subset_bins)
                running = rho.double() if running is None else (running + rho.double())
                seen += 1
                if args.spearman_batches != -1 and seen >= args.spearman_batches:
                    break
        spearman = (running / max(1, seen)).float().numpy()
        mean_spearman = float(np.nanmean(spearman))
        median_spearman = float(np.nanmedian(spearman))

    # ---- Write per-track CSV ----
    per_csv = os.path.join(args.outdir, args.out_csv)
    with open(per_csv, "w") as f:
        hdr = ["track", "pearson_r", "mse", "mae", "explained_variance", "r2"]
        if spearman is not None:
            hdr.append("spearman_rho")
        f.write(",".join(hdr) + "\n")
        for t in range(args.num_tracks):
            row = [t, pearson[t], mse[t], mae[t], ev[t], r2[t]]
            if spearman is not None:
                row.append(float(spearman[t]))
            f.write(",".join(map(str, row)) + "\n")
    print(f"[INFO] Per-track metrics -> {per_csv}")

    # ---- Summary JSON (with bootstrapped CI for mean Pearson) ----
    def bootstrap_mean(arr: np.ndarray, B: int = 2000, seed: int = 123) -> Tuple[float, float]:
        rng = np.random.default_rng(seed)
        arr = arr[~np.isnan(arr)]
        if arr.size == 0:
            return float('nan'), float('nan')
        vals = np.array([rng.choice(arr, size=arr.size, replace=True).mean() for _ in range(B)])
        lo, hi = np.percentile(vals, [2.5, 97.5])
        return float(lo), float(hi)

    ci_lo, ci_hi = bootstrap_mean(pearson, B=2000)
    summary = {
        "files": len(paths),
        "batches": total_batches,
        "mean_pearson": mean_pearson,
        "median_pearson": median_pearson,
        "finite_pearson_tracks": int(finite_pearson.sum()),
        "undefined_pearson_tracks": int((~finite_pearson).sum()),
        "per_track_pearson_path": os.path.abspath(per_csv),
        "pearson_p10": p10,
        "pearson_p90": p90,
        "pearson_mean_ci95": [ci_lo, ci_hi],
        "mean_mse": mean_mse,
        "mean_mae": mean_mae,
        "mean_poisson_nll": mean_poisson,
        "mean_explained_variance": mean_ev,
        "mean_r2": mean_r2,
        "mean_spearman": mean_spearman,
        "median_spearman": median_spearman,
        "eval_split": args.eval_split,
        "rc_tta": bool(args.rc_tta),
        "shift_tta": int(args.shift_tta),
        "num_tracks": int(args.num_tracks),
        "batch_size": int(args.batch_size),
        "baseline": args.baseline
    }
    summary_path = os.path.join(args.outdir, args.summary_json)
    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"[INFO] Summary -> {summary_path}")

    # ---- Save pairs for plots ----
    if len(pair_x) > 0:
        X = np.concatenate(pair_x, axis=0)
        Y = np.concatenate(pair_y, axis=0)
    else:
        X = np.array([]); Y = np.array([])

    pairs_npz = os.path.join(args.outdir, "plot_pairs.npz")
    np.savez_compressed(pairs_npz, pred=X, target=Y)
    print(f"[INFO] Plot pairs saved -> {pairs_npz} (size={X.size})")

    # ---- Plots ----
    save_hist(pearson, "Per-track Pearson $r$", "$r$", os.path.join(args.outdir, "pearson_hist.png"))
    if X.size > 0:
        save_scatter_with_fit(X, Y, f"Pred vs Target (flattened, split={args.eval_split}, baseline={args.baseline})",
                              os.path.join(args.outdir, "scatter_global.png"),
                              sample=args.sample_scatter)
        save_calibration_curve(X, Y, os.path.join(args.outdir, "calibration.png"))
        save_hist(Y - X, "Residuals (Target - Pred)", "Residual",
                  os.path.join(args.outdir, "residual_hist.png"))

    print("[INFO] Done. Plots & metrics are in:", os.path.abspath(args.outdir))

if __name__ == "__main__":
    main()

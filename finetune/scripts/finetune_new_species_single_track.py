#!/usr/bin/env python3
"""
finetune_new_species_single_track.py

Train ONE checkpoint per target track from a multi-track species TFRecord set, with NO cross-track
supervision (other tracks never enter the loss).

Key behavior:
- Reads species TFRecords that contain (bins, targ_num_tracks) targets.
- Selects ONE target channel by index: --targ_track_idx
- Trains a model whose output head has exactly 1 channel (so nothing else can "leak" into the loss).
- Uses Enformer trunk from pretrained, optionally initialized from a checkpoint (trunk-only load).
- Optional light trunk finetune: unfreeze last N transformer blocks.
- Optional L2-SP anchoring on trainable trunk params.
- Uses PoissonNLLLoss on softplus(rate) outputs to match your eval conventions.

Outputs:
- Saves best model state_dict to --save_path

Notes:
- This uses enformer_pytorch HeadAdapterWrapper so outputs match your eval script conventions:
  pred shape is (B, bins, out_tracks), where out_tracks=1 here.
"""

import glob
import os
import random
import copy
from contextlib import nullcontext
import argparse

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
from torch.amp import autocast, GradScaler
from torch.utils.data import DataLoader, IterableDataset

from enformer_pytorch import from_pretrained
from enformer_pytorch.finetune import HeadAdapterWrapper
from tfrecord.torch.dataset import TFRecordDataset as TFRecordTorchDataset


# ---------------- CLI ----------------
def get_args():
    p = argparse.ArgumentParser(
        description="Fine-tune Enformer (new 1-track head) on ONE target channel from multi-track species TFRecords."
    )

    # TFRecords (NO DEFAULTS)
    p.add_argument("--train_glob", type=str, required=True, help="Train TFRecords glob, e.g. /path/train-*.tfr")
    p.add_argument("--valid_glob", type=str, required=True, help="Valid TFRecords glob, e.g. /path/valid-*.tfr")

    # TFRecord target layout (input)
    p.add_argument("--targ_num_tracks", type=int, required=True,
                   help="Number of channels encoded in the TFRecord target tensor.")
    p.add_argument("--targ_track_idx", type=int, required=True,
                   help="Which TFRecord target channel to train on (0-based).")

    # Model output layout
    p.add_argument("--out_tracks", type=int, default=1,
                   help="Number of output tracks for the NEW head. Keep at 1 for per-track checkpoints.")
    p.add_argument("--save_path", type=str, required=True, help="Where to save best model state_dict (.pth)")

    # Optional init from checkpoint (TRUNK ONLY)
    p.add_argument("--base_ckpt", type=str, default="",
                   help="Optional checkpoint path to initialize trunk weights. Empty disables.")

    # Training hyperparams
    p.add_argument("--batch_size", type=int, default=2)
    p.add_argument("--accum_steps", type=int, default=8)
    p.add_argument("--epochs", type=int, default=60)
    p.add_argument("--patience", type=int, default=8)
    p.add_argument("--min_delta", type=float, default=1e-3)
    p.add_argument("--warmup_steps", type=int, default=5000)

    # Augmentations
    p.add_argument("--reverse_complement", action="store_true", default=False,
                   help="Enable reverse-complement augmentation (off by default).")
    p.add_argument("--jitter_bp", type=int, default=3)

    # Light trunk finetune
    p.add_argument("--unfreeze_last_blocks", type=int, default=2,
                   help="Unfreeze last N transformer blocks in trunk. 0 = freeze trunk.")
    p.add_argument("--l2sp", type=float, default=0.0,
                   help="L2-SP strength on trainable trunk params (0 disables).")

    # LR controls
    p.add_argument("--base_lr", type=float, default=2e-4)
    p.add_argument("--trunk_lr_scale", type=float, default=0.25,
                   help="Trunk LR = base_lr * trunk_lr_scale.")
    p.add_argument("--head_lr_scale", type=float, default=1.0,
                   help="Head LR = base_lr * head_lr_scale.")

    # Misc
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--clip_grad", type=float, default=0.2)

    return p.parse_args()


args = get_args()


# ------------- reproducibility -------------
def seed_all(seed: int):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)
    # determinism (slower but reproducible)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False


def seed_worker(worker_id: int):
    s = args.seed + worker_id
    np.random.seed(s)
    random.seed(s)


seed_all(args.seed)

# perf toggles
torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True


def must_glob(pattern: str):
    paths = sorted(glob.glob(pattern))
    if not paths:
        raise SystemExit(f"[ERROR] Glob matched no files: {pattern}")
    return paths


# ---------- dataset ----------
class EnformerTFRecordDataset(IterableDataset):
    def __init__(self, tfrecord_paths, num_tracks, target_channel,
                 reverse_complement=False, jitter_bp=0):
        self.paths = tfrecord_paths if isinstance(tfrecord_paths, list) else [tfrecord_paths]
        self.num_tracks = int(num_tracks)
        self.target_channel = int(target_channel)
        self.reverse_complement = bool(reverse_complement)
        self.jitter_bp = int(jitter_bp) if jitter_bp is not None else 0
        self.desc = {"sequence": "byte", "target": "byte"}

        if not (0 <= self.target_channel < self.num_tracks):
            raise ValueError(f"target_channel {self.target_channel} out of range [0,{self.num_tracks-1}]")

    def __iter__(self):
        for p in self.paths:
            ds = TFRecordTorchDataset(p, index_path=None, description=self.desc, compression_type="gzip")
            for ex in ds:
                # sequence: uint8 codes -> one-hot (A,C,G,T,N) -> take first 4
                seq_codes = np.frombuffer(ex["sequence"], dtype=np.uint8)
                seq = torch.from_numpy(seq_codes.astype(np.int64))
                seq_oh = F.one_hot(seq, num_classes=5).float()[:, :4]  # (L,4)

                if torch.isnan(seq_oh).any() or torch.isinf(seq_oh).any():
                    continue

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

                target_all = torch.from_numpy(tgt.reshape(bins, nt))  # (bins, nt)

                if torch.isnan(target_all).any() or torch.isinf(target_all).any():
                    continue

                # select ONE channel only -> (bins,)
                target = target_all[:, self.target_channel]

                # augment (RC + jitter)
                if self.reverse_complement and random.random() < 0.5:
                    seq_oh = torch.flip(seq_oh, dims=[0])
                    seq_oh = seq_oh[:, [3, 2, 1, 0]]
                    target = torch.flip(target, dims=[0])

                if self.jitter_bp:
                    shift = random.randint(-self.jitter_bp, self.jitter_bp)
                    if shift != 0:
                        if shift > 0:
                            pad = torch.zeros_like(seq_oh[:shift])
                            seq_oh = torch.cat([seq_oh[shift:], pad], dim=0)
                        else:
                            s = -shift
                            pad = torch.zeros_like(seq_oh[:s])
                            seq_oh = torch.cat([pad, seq_oh[:-s]], dim=0)

                yield seq_oh, target


def set_requires_grad(module: nn.Module, requires: bool):
    for p in module.parameters():
        p.requires_grad = requires


def unfreeze_last_trunk_blocks(trunk: nn.Module, n_blocks: int) -> int:
    """
    Best-effort: unfreeze last N transformer blocks (if found), else unfreeze all trunk.
    Returns:
      0  -> trunk frozen
      N  -> last N blocks unfrozen
      -1 -> fallback (entire trunk unfrozen)
    """
    n_blocks = max(0, int(n_blocks))

    # start by freezing everything in trunk
    set_requires_grad(trunk, False)

    if n_blocks == 0:
        return 0

    if hasattr(trunk, "transformer") and hasattr(trunk.transformer, "blocks"):
        blocks = list(trunk.transformer.blocks)
        if not blocks:
            set_requires_grad(trunk, True)
            print("[WARN] trunk.transformer.blocks empty; unfroze entire trunk.")
            return -1
        n = min(n_blocks, len(blocks))
        for blk in blocks[-n:]:
            set_requires_grad(blk, True)
        return n

    set_requires_grad(trunk, True)
    print("[WARN] trunk has no transformer.blocks; unfroze entire trunk.")
    return -1


def load_trunk_only_ckpt(model: HeadAdapterWrapper, ckpt_path: str):
    """
    Load trunk weights only into HeadAdapterWrapper(enformer=..., to_tracks=...).

    Handles checkpoints that store trunk as:
      - enformer.*
      - head.enformer.*
      - trunk.*
      - head.trunk.*
      - module. prefix
    Ignores head/to_tracks weights (since new head has different shape).
    """
    print(f"[CKPT] Loading trunk-only init: {ckpt_path}")
    sd_raw = torch.load(ckpt_path, map_location="cpu")

    sd = sd_raw
    if isinstance(sd_raw, dict):
        for key in ("state_dict", "model", "model_state_dict"):
            if key in sd_raw and isinstance(sd_raw[key], dict):
                sd = sd_raw[key]
                break

    if not isinstance(sd, dict):
        raise ValueError(f"Unexpected checkpoint format: {ckpt_path}")

    # strip DDP prefix; keep tensors only
    src = {(k[7:] if k.startswith("module.") else k): v
           for k, v in sd.items() if isinstance(v, torch.Tensor)}

    target_sd = model.state_dict()
    remapped = {}

    for tk in target_sd.keys():
        if not tk.startswith("enformer."):
            continue
        suf = tk[len("enformer."):]
        candidates = [
            f"enformer.{suf}",
            f"head.enformer.{suf}",
            f"trunk.{suf}",
            f"head.trunk.{suf}",
            f"head.enformer.{suf}",
        ]
        for ck in candidates:
            if ck in src and src[ck].shape == target_sd[tk].shape:
                remapped[tk] = src[ck]
                break

    missing, unexpected = model.load_state_dict(remapped, strict=False)
    print(f"[CKPT] trunk-only loaded keys: {len(remapped)}")
    # Missing will include to_tracks.* (expected) and maybe others depending on checkpoint
    print("[CKPT] missing (first 15):", missing[:15], ("..." if len(missing) > 15 else ""))
    print("[CKPT] unexpected (first 15):", unexpected[:15], ("..." if len(unexpected) > 15 else ""))


# ---------- main ----------
def main():
    if args.out_tracks != 1:
        print(f"[WARN] out_tracks={args.out_tracks}. If you want one ckpt per track with no cross-track loss, keep out_tracks=1.")

    if not (0 <= args.targ_track_idx < args.targ_num_tracks):
        raise SystemExit(f"[ERROR] targ_track_idx {args.targ_track_idx} out of range [0,{args.targ_num_tracks-1}]")

    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if dev.type != "cuda":
        raise SystemExit("[ERROR] CUDA is not available.")
    print("[INFO] CUDA:", torch.cuda.get_device_name(0))

    train_paths = must_glob(args.train_glob)
    valid_paths = must_glob(args.valid_glob)
    print(f"[INFO] Train TFRecords: {len(train_paths)} files")
    print(f"[INFO] Valid TFRecords: {len(valid_paths)} files")
    print(f"[INFO] Training ONLY target channel idx={args.targ_track_idx} from targ_num_tracks={args.targ_num_tracks}")
    print(f"[INFO] Saving best -> {args.save_path}")

    # build model: shared trunk + NEW head with out_tracks (default 1)
    print("[INFO] Loading Enformer trunk…")
    enformer_core = from_pretrained("EleutherAI/enformer-official-rough")
    model = HeadAdapterWrapper(enformer=enformer_core, num_tracks=args.out_tracks, post_transformer_embed=False).to(dev)

    # optional trunk-only init
    if args.base_ckpt.strip():
        load_trunk_only_ckpt(model, args.base_ckpt.strip())
    else:
        print("[CKPT] base_ckpt empty; using pretrained trunk init.")

    # unfreeze trunk lightly
    n_unfrozen = unfreeze_last_trunk_blocks(model.enformer, args.unfreeze_last_blocks)
    print(f"[FINETUNE] trunk unfreeze result: {n_unfrozen} (0=frozen; -1=fallback all trunk)")

    # head always trainable
    set_requires_grad(model.to_tracks, True)

    # L2-SP anchor (trainable trunk params only)
    anchor_trunk = None
    if args.l2sp > 0:
        anchor_trunk = {name: p.detach().clone()
                        for name, p in model.enformer.named_parameters()}
        print(f"[L2-SP] Anchored {len(anchor_trunk)} trunk params.")
    else:
        print("[L2-SP] Disabled.")

    # data
    train_ds = EnformerTFRecordDataset(
        train_paths,
        num_tracks=args.targ_num_tracks,
        target_channel=args.targ_track_idx,
        reverse_complement=args.reverse_complement,
        jitter_bp=args.jitter_bp,
    )
    valid_ds = EnformerTFRecordDataset(
        valid_paths,
        num_tracks=args.targ_num_tracks,
        target_channel=args.targ_track_idx,
        reverse_complement=False,
        jitter_bp=0,
    )

    dl_gen = torch.Generator()
    dl_gen.manual_seed(args.seed)

    train_loader = DataLoader(
        train_ds,
        batch_size=args.batch_size,
        pin_memory=True,
        worker_init_fn=seed_worker,
        generator=dl_gen,
    )
    valid_loader = DataLoader(
        valid_ds,
        batch_size=args.batch_size,
        pin_memory=True,
        worker_init_fn=seed_worker,
        generator=dl_gen,
    )

    print(f"[INFO] Micro-batch {args.batch_size} × accum {args.accum_steps} = effective {args.batch_size * args.accum_steps}")

    # sanity forward
    seq0, tgt0 = next(iter(train_loader))
    seq0 = seq0.to(dev)
    tgt0 = tgt0.to(dev)
    with torch.no_grad():
        with autocast(device_type="cuda"):
            pred0 = model(seq0)  # (B, bins, 1)
    print("[DEBUG] seq:", tuple(seq0.shape), "tgt:", tuple(tgt0.shape), "pred:", tuple(pred0.shape))
    if pred0.shape[-1] != args.out_tracks:
        raise SystemExit(f"[ERROR] Unexpected pred channels: {pred0.shape[-1]} != out_tracks={args.out_tracks}")
    del seq0, tgt0, pred0
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()

    # loss
    poisson = nn.PoissonNLLLoss(log_input=False, full=False, eps=1e-8, reduction="mean")

    # optimizer param groups: trunk vs head
    trunk_params = [p for p in model.enformer.parameters() if p.requires_grad]
    head_params = [p for p in model.to_tracks.parameters() if p.requires_grad]

    pg = []
    if trunk_params:
        pg.append({"params": trunk_params, "lr": args.base_lr * args.trunk_lr_scale})
    if head_params:
        pg.append({"params": head_params, "lr": args.base_lr * args.head_lr_scale})
    if not pg:
        raise SystemExit("[ERROR] No trainable parameters (did you freeze everything?).")

    optimizer = optim.Adam(pg, betas=(0.9, 0.999), eps=1e-8)
    scaler = GradScaler(device="cuda")

    global_step = 0
    warmup = torch.optim.lr_scheduler.LambdaLR(
        optimizer, lr_lambda=lambda s: min(1.0, s / max(1, args.warmup_steps))
    )
    plateau = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode="min", factor=0.5, patience=2, min_lr=1e-6
    )

    # training loop
    print("[INFO] Starting training…")
    best_val = float("inf")
    patience_ctr = 0

    for epoch in range(args.epochs):
        model.train()
        optimizer.zero_grad(set_to_none=True)

        tr_loss, seen = 0.0, 0

        for step, (seq, target) in enumerate(train_loader, start=1):
            seq = seq.to(dev, non_blocking=True).float()         # (B,L,4)
            target = target.to(dev, non_blocking=True).float()   # (B,bins)

            with autocast(device_type="cuda"):
                pred = model(seq).float()                        # (B,bins,1)
                pred = pred.squeeze(-1)                          # (B,bins)

                # guards
                if torch.isnan(pred).any() or torch.isinf(pred).any():
                    optimizer.zero_grad(set_to_none=True)
                    continue

                # Poisson expects non-negative rate; softplus is consistent with your eval
                rate = F.softplus(pred) + 1e-8
                targ = target.clamp_min(0.0)

                loss_sup = poisson(rate, targ)

                # L2-SP on trainable trunk params
                loss_l2sp = torch.tensor(0.0, device=dev)
                if anchor_trunk is not None and trunk_params:
                    wsum = 0.0
                    for name, p in model.enformer.named_parameters():
                        if not p.requires_grad:
                            continue
                        if name not in anchor_trunk:
                            continue
                        loss_l2sp = loss_l2sp + torch.sum((p - anchor_trunk[name]) ** 2)
                        wsum += 1.0
                    if wsum > 0:
                        loss_l2sp = args.l2sp * loss_l2sp / wsum

                loss = loss_sup + loss_l2sp

            if torch.isnan(loss) or torch.isinf(loss):
                optimizer.zero_grad(set_to_none=True)
                continue

            scaler.scale(loss / args.accum_steps).backward()
            tr_loss += loss.item()
            seen += 1

            if step % args.accum_steps == 0:
                scaler.unscale_(optimizer)
                torch.nn.utils.clip_grad_norm_(
                    [p for g in optimizer.param_groups for p in g["params"] if p.requires_grad],
                    args.clip_grad
                )
                scaler.step(optimizer)
                scaler.update()
                optimizer.zero_grad(set_to_none=True)

                global_step += 1
                if global_step <= args.warmup_steps:
                    warmup.step()

            if seen % 10 == 0:
                print(f"[Train] epoch {epoch+1} step {seen} loss {tr_loss/seen:.4f}")

        avg_tr = tr_loss / max(1, seen)
        print(f"[Train] Epoch {epoch+1} avg: {avg_tr:.4f}")

        # validation
        model.eval()
        va_loss, vseen = 0.0, 0
        with torch.no_grad():
            for seq, target in valid_loader:
                seq = seq.to(dev, non_blocking=True).float()
                target = target.to(dev, non_blocking=True).float()

                with autocast(device_type="cuda"):
                    pred = model(seq).float().squeeze(-1)  # (B,bins)
                    if torch.isnan(pred).any() or torch.isinf(pred).any():
                        continue
                    rate = F.softplus(pred) + 1e-8
                    targ = target.clamp_min(0.0)
                    l = poisson(rate, targ)

                if torch.isnan(l) or torch.isinf(l):
                    continue
                va_loss += l.item()
                vseen += 1

        avg_va = va_loss / max(1, vseen)
        print(f"[Valid] Epoch {epoch+1} avg: {avg_va:.4f}")

        # LR plateau after warmup
        if global_step >= args.warmup_steps:
            prev = optimizer.param_groups[0]["lr"]
            plateau.step(avg_va)
            now = optimizer.param_groups[0]["lr"]
            if now < prev:
                print(f"[LR] plateau: {prev:g} -> {now:g} (val {avg_va:.6f})")

        # early stopping + save best
        if (best_val - avg_va) > args.min_delta:
            best_val = avg_va
            patience_ctr = 0
            print("[INFO] New best; saving…")
            torch.save(model.state_dict(), args.save_path)
        else:
            patience_ctr += 1
            print(f"[INFO] No significant improvement ({patience_ctr}/{args.patience})")
            if patience_ctr >= args.patience:
                print("[INFO] Early stopping.")
                break

    print("[INFO] Done. Best model saved to:", args.save_path)


if __name__ == "__main__":
    main()

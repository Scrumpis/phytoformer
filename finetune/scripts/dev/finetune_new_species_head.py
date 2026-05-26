#!/usr/bin/env python3
import glob
import os
import random
import copy
from contextlib import nullcontext
import argparse

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.amp import autocast, GradScaler
from torch.utils.data import DataLoader, IterableDataset

from enformer_pytorch import from_pretrained
from tfrecord.torch.dataset import TFRecordDataset as TFRecordTorchDataset


# ---------------- CLI ----------------
def get_args():
    p = argparse.ArgumentParser(
        description="Fine-tune Enformer trunk lightly and train a NEW head for a new species TFRecord target set."
    )

    # TFRecords (NO DEFAULTS)
    p.add_argument("--train_glob", type=str, required=True,
                   help="Train TFRecord(s), e.g. /path/train-*.tfr")
    p.add_argument("--valid_glob", type=str, required=True,
                   help="Valid TFRecord(s), e.g. /path/valid-*.tfr")

    # Target layout
    p.add_argument("--num_tracks", type=int, required=True,
                   help="Number of target channels in your species TFRecords")

    # Optional: initialize trunk from a checkpoint you trained before (e.g., Ath-finetuned trunk)
    # If not provided, starts from pretrained 'enformer-official-rough'
    p.add_argument("--base_ckpt", type=str, default="",
                   help="Optional checkpoint to initialize trunk (and optionally a head). Empty disables.")

    # Training config
    p.add_argument("--save_path", type=str, required=True,
                   help="Where to save best model state_dict (.pth)")
    p.add_argument("--batch_size", type=int, default=2)
    p.add_argument("--accum_steps", type=int, default=8)
    p.add_argument("--epochs", type=int, default=60)
    p.add_argument("--patience", type=int, default=8)
    p.add_argument("--min_delta", type=float, default=1e-3)
    p.add_argument("--warmup_steps", type=int, default=5000)

    # Augmentations
    p.add_argument("--reverse_complement", action="store_true", default=False,
                   help="Enable reverse-complement augmentation")
    p.add_argument("--jitter_bp", type=int, default=3)

    # Light trunk finetune
    p.add_argument("--unfreeze_last_blocks", type=int, default=2,
                   help="Unfreeze last N transformer blocks in trunk (0 = freeze trunk)")
    p.add_argument("--l2sp", type=float, default=0.0,
                   help="L2-SP strength on trainable trunk params to stay near base (0 disables)")

    # LR controls
    p.add_argument("--base_lr", type=float, default=2e-4)
    p.add_argument("--trunk_lr_scale", type=float, default=0.25)
    p.add_argument("--head_lr_scale", type=float, default=1.0)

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

dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
if dev.type != "cuda":
    raise SystemExit("[ERROR] CUDA is not available.")
print("[INFO] CUDA:", torch.cuda.get_device_name(0))


# ---------- dataset ----------
class EnformerTFRecordDataset(IterableDataset):
    def __init__(self, tfrecord_paths, description, num_tracks,
                 reverse_complement=False, jitter_bp=0):
        if isinstance(tfrecord_paths, str):
            tfrecord_paths = [tfrecord_paths]
        self.paths = tfrecord_paths
        self.description = description
        self.reverse_complement = reverse_complement
        self.jitter_bp = int(jitter_bp) if jitter_bp is not None else 0
        self.num_tracks = int(num_tracks)

    def __iter__(self):
        for path in self.paths:
            ds = TFRecordTorchDataset(
                path, index_path=None, description=self.description, compression_type="gzip"
            )
            for ex in ds:
                # sequence -> one-hot A,C,G,T (drop N)
                seq_codes = np.frombuffer(ex["sequence"], dtype=np.uint8)
                seq = torch.from_numpy(seq_codes.astype(np.int64))
                seq_onehot = torch.nn.functional.one_hot(seq, num_classes=5).float()[:, :4]

                if torch.isnan(seq_onehot).any() or torch.isinf(seq_onehot).any():
                    continue

                # targets -> (bins, num_tracks)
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
                    raise ValueError(f"Target buffer size {nbytes} not divisible by {nt} tracks")

                target = torch.from_numpy(tgt.reshape(bins, nt))

                if torch.isnan(target).any() or torch.isinf(target).any():
                    continue

                # augment
                if self.reverse_complement and random.random() < 0.5:
                    seq_onehot = torch.flip(seq_onehot, dims=[0])
                    seq_onehot = seq_onehot[:, [3, 2, 1, 0]]
                    target = torch.flip(target, dims=[0])

                if self.jitter_bp:
                    shift = random.randint(-self.jitter_bp, self.jitter_bp)
                    if shift != 0:
                        if shift > 0:
                            pad = torch.zeros_like(seq_onehot[:shift])
                            seq_onehot = torch.cat([seq_onehot[shift:], pad], dim=0)
                        else:
                            s = -shift
                            pad = torch.zeros_like(seq_onehot[:s])
                            seq_onehot = torch.cat([pad, seq_onehot[:-s]], dim=0)

                yield seq_onehot, target


# ---------- model ----------
class NewHeadEnformer(nn.Module):
    """
    Shared trunk + NEW head for num_tracks outputs.

    We avoid creating multiple HeadAdapterWrappers that may not share the trunk cleanly.
    Instead, we:
      - run trunk -> embeddings/time dimension
      - apply a simple learned projection to num_tracks

    This assumes enformer_pytorch trunk forward returns something we can project.
    """
    def __init__(self, trunk, num_tracks: int):
        super().__init__()
        self.trunk = trunk

        # Figure out embedding dim by a tiny dry run later, then initialize lazily
        self._head = None
        self.num_tracks = int(num_tracks)

    def _init_head(self, trunk_out: torch.Tensor):
        # Expect trunk_out shape (B, T, D) or (B, D, T) depending on implementation
        if trunk_out.ndim != 3:
            raise ValueError(f"Unexpected trunk output ndim={trunk_out.ndim}, shape={tuple(trunk_out.shape)}")

        # Normalize to (B, T, D)
        if trunk_out.shape[1] < trunk_out.shape[2]:
            # likely (B, T, D)
            B, T, D = trunk_out.shape
            out_is_btd = True
        else:
            # could be (B, D, T); treat as (B, D, T) if that seems plausible
            B, D, T = trunk_out.shape
            out_is_btd = False

        head = nn.Linear(D, self.num_tracks)

        self._head = head
        self._head_out_is_btd = out_is_btd
        self._D = D

    def forward(self, x):
        trunk_out = self.trunk(x)

        if self._head is None:
            self._init_head(trunk_out)

        if self._head_out_is_btd:
            # trunk_out: (B, T, D)
            y = self._head(trunk_out)  # (B, T, C)
            return y
        else:
            # trunk_out: (B, D, T) -> transpose to (B, T, D)
            trunk_out = trunk_out.transpose(1, 2)
            y = self._head(trunk_out)  # (B, T, C)
            return y


def set_requires_grad(module: nn.Module, requires: bool):
    for p in module.parameters():
        p.requires_grad = requires


def unfreeze_last_trunk_blocks(trunk: nn.Module, n_blocks: int) -> int:
    """
    Best-effort unfreeze last N transformer blocks. If we can't find them,
    and n_blocks>0, we unfreeze the whole trunk.
    """
    n_blocks = max(0, int(n_blocks))

    if n_blocks == 0:
        set_requires_grad(trunk, False)
        return 0

    # freeze all first
    set_requires_grad(trunk, False)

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

    # fallback
    set_requires_grad(trunk, True)
    print("[WARN] trunk has no transformer.blocks; unfroze entire trunk.")
    return -1


# ---------- checkpoint loading (optional) ----------
def load_ckpt_loose(model: nn.Module, ckpt_path: str):
    """
    Loose load:
    - Accepts either raw state_dict or dict containing 'state_dict'
    - Strips 'module.' prefix
    - Loads intersecting keys
    """
    print(f"[CKPT] Loading: {ckpt_path}")
    sd_raw = torch.load(ckpt_path, map_location="cpu")
    sd = sd_raw.get("state_dict", sd_raw) if isinstance(sd_raw, dict) else sd_raw
    if not isinstance(sd, dict):
        raise ValueError("Checkpoint does not contain a state_dict-like dict")

    src = {(k[7:] if k.startswith("module.") else k): v
           for k, v in sd.items() if isinstance(v, torch.Tensor)}

    tgt = model.state_dict()
    remap = {k: v for k, v in src.items() if k in tgt and v.shape == tgt[k].shape}

    missing, unexpected = model.load_state_dict(remap, strict=False)
    print("[CKPT] loaded keys:", len(remap))
    print("[CKPT] missing:", missing[:10], ("..." if len(missing) > 10 else ""))
    print("[CKPT] unexpected:", unexpected[:10], ("..." if len(unexpected) > 10 else ""))


# ---------- build ----------
print("[INFO] Loading Enformer trunk...")
trunk = from_pretrained("EleutherAI/enformer-official-rough")

model = NewHeadEnformer(trunk=trunk, num_tracks=args.num_tracks).to(dev)

if args.base_ckpt.strip():
    load_ckpt_loose(model, args.base_ckpt.strip())

# Freeze/unfreeze trunk lightly
n_unfrozen = unfreeze_last_trunk_blocks(model.trunk, args.unfreeze_last_blocks)
print(f"[FINETUNE] trunk unfreeze setting: {n_unfrozen} (0 means fully frozen; -1 means fallback whole trunk)")

# Always train head
# (head is lazily initialized; its params won't exist until first forward pass)

# ---------- L2-SP anchor (on trainable trunk params only) ----------
anchor_trunk = None
if args.l2sp > 0:
    anchor_trunk = {name: p.detach().clone()
                    for name, p in model.trunk.named_parameters()}
    print(f"[L2-SP] Anchored {len(anchor_trunk)} trunk params.")
else:
    print("[L2-SP] Disabled.")


# ---------- data ----------
desc = {"sequence": "byte", "target": "byte"}

train_paths = sorted(glob.glob(args.train_glob)) or [args.train_glob]
valid_paths = sorted(glob.glob(args.valid_glob)) or [args.valid_glob]
if not train_paths or not valid_paths:
    raise SystemExit("[ERROR] No TFRecords found for train/valid globs")

train_ds = EnformerTFRecordDataset(
    train_paths, desc, num_tracks=args.num_tracks,
    reverse_complement=args.reverse_complement, jitter_bp=args.jitter_bp
)
valid_ds = EnformerTFRecordDataset(
    valid_paths, desc, num_tracks=args.num_tracks,
    reverse_complement=False, jitter_bp=0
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


# ---------- sanity forward to init head ----------
seq0, tgt0 = next(iter(train_loader))
seq0 = seq0.to(dev)
with torch.no_grad():
    with (autocast(device_type="cuda") if dev.type == "cuda" else nullcontext()):
        pred0 = model(seq0)
print("[DEBUG] seq:", tuple(seq0.shape), "tgt:", tuple(tgt0.shape), "pred:", tuple(pred0.shape))
del seq0, tgt0, pred0
torch.cuda.empty_cache()
torch.cuda.reset_peak_memory_stats()

# Now head params exist, set them trainable
set_requires_grad(model._head, True)

# ---------- losses / optimizer ----------
poisson = nn.PoissonNLLLoss(log_input=False, full=False, eps=1e-8, reduction="mean")

# param groups: trunk vs head (with LR scaling)
pg = []
trunk_params = [p for p in model.trunk.parameters() if p.requires_grad]
head_params = [p for p in model._head.parameters() if p.requires_grad]

if trunk_params:
    pg.append({"params": trunk_params, "lr": args.base_lr * args.trunk_lr_scale})
if head_params:
    pg.append({"params": head_params, "lr": args.base_lr * args.head_lr_scale})

if not pg:
    raise SystemExit("[ERROR] No trainable params (did you set unfreeze_last_blocks=0 and somehow head not init?)")

optimizer = optim.Adam(pg, betas=(0.9, 0.999), eps=1e-8)
scaler = GradScaler(device="cuda")

global_step = 0
warmup = torch.optim.lr_scheduler.LambdaLR(
    optimizer, lr_lambda=lambda s: min(1.0, s / max(1, args.warmup_steps))
)
plateau = torch.optim.lr_scheduler.ReduceLROnPlateau(
    optimizer, mode="min", factor=0.5, patience=2, min_lr=1e-6
)


# ---------- training loop ----------
print("[INFO] Starting training...")
best_val = float("inf")
patience_ctr = 0

for epoch in range(args.epochs):
    model.train()
    optimizer.zero_grad(set_to_none=True)

    tr_loss, seen = 0.0, 0

    for step, (seq, target) in enumerate(train_loader, start=1):
        seq = seq.to(dev, non_blocking=True)
        target = target.to(dev, non_blocking=True).float()

        with (autocast(device_type="cuda") if dev.type == "cuda" else nullcontext()):
            pred = model(seq).float()  # (B, T, C)

            if torch.isnan(pred).any() or torch.isinf(pred).any():
                optimizer.zero_grad(set_to_none=True)
                continue

            # Poisson wants a non-negative rate
            rate = torch.nn.functional.softplus(pred) + 1e-8
            target_nn = target.clamp_min(0.0)

            loss_sup = poisson(rate, target_nn)

            # L2-SP on trainable trunk params
            loss_l2sp = torch.tensor(0.0, device=dev)
            if anchor_trunk is not None and trunk_params:
                wsum = 0.0
                for name, p in model.trunk.named_parameters():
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
            seq = seq.to(dev, non_blocking=True)
            target = target.to(dev, non_blocking=True).float()

            with (autocast(device_type="cuda") if dev.type == "cuda" else nullcontext()):
                pred = model(seq).float()
                if torch.isnan(pred).any() or torch.isinf(pred).any():
                    continue
                rate = torch.nn.functional.softplus(pred) + 1e-8
                target_nn = target.clamp_min(0.0)
                l = poisson(rate, target_nn)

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

    # early stopping / save
    if (best_val - avg_va) > args.min_delta:
        best_val = avg_va
        patience_ctr = 0
        print("[INFO] New best; saving...")
        torch.save(model.state_dict(), args.save_path)
    else:
        patience_ctr += 1
        print(f"[INFO] No significant improvement ({patience_ctr}/{args.patience})")
        if patience_ctr >= args.patience:
            print("[INFO] Early stopping.")
            break

print("[INFO] Done. Best model saved to:", args.save_path)

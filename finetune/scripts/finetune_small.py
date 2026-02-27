#!/usr/bin/env python3
import glob
import random
import copy
import math
import os
from contextlib import nullcontext
import argparse
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from enformer_pytorch import from_pretrained
from enformer_pytorch.finetune import HeadAdapterWrapper
from tfrecord.torch.dataset import TFRecordDataset as TFRecordTorchDataset
from torch.amp import autocast, GradScaler
from torch.utils.data import DataLoader, IterableDataset

# ---------------- CLI ----------------
def get_args():
    p = argparse.ArgumentParser(
        description="Fine-tune Enformer (Athaliana head only) on Aly track via aligned track_idx, "
                    "with optional L2-SP + Ath replay."
    )

    # Aly training/validation
    p.add_argument("--train_glob", type=str, required=True,
                   help="TFRecords for Aly train (targets usually 1ch for this track)")
    p.add_argument("--valid_glob", type=str, required=True,
                   help="TFRecords for Aly valid (same format as train)")

    # Base Ath checkpoint
    p.add_argument("--base_ckpt", type=str, required=True,
                   help="Path to base Ath checkpoint (trunk + 176ch head)")
    p.add_argument("--num_tracks", type=int, default=176,
                   help="Number of Ath head channels (default 176)")

    # Which Ath track this Aly TFRecord corresponds to
    p.add_argument("--track_idx", type=int, required=True,
                   help="Track index in the Ath head that corresponds to the Aly label "
                        "(e.g. 96 for ATAC 12d leaf 22C 16/8h)")

    # Aly TFRecord target layout
    p.add_argument("--aly_num_tracks", type=int, default=1,
                   help="Number of tracks in Aly targets. If >1, you can select with --aly_target_idx")
    p.add_argument("--aly_target_idx", type=int, default=0,
                   help="Index in Aly target tensor to use as label for this Ath track")

    # General training hyperparams
    p.add_argument("--save_path", type=str, default="fine_tuned_enformer_aly_singlehead.pth")
    p.add_argument("--batch_size", type=int, default=2)
    p.add_argument("--accum_steps", type=int, default=8)
    p.add_argument("--epochs", type=int, default=60)
    p.add_argument("--patience", type=int, default=8)
    p.add_argument("--min_delta", type=float, default=1e-3)
    p.add_argument("--warmup_steps", type=int, default=5000)
    p.add_argument("--reverse_complement", action="store_true", default=True)
    p.add_argument("--jitter_bp", type=int, default=3)

    # Trunk/head finetuning config
    p.add_argument("--unfreeze_last_blocks", type=int, default=2,
                   help="Number of last transformer blocks in trunk to unfreeze")
    p.add_argument("--unfreeze_head", action="store_true", default=True,
                   help="Unfreeze Ath head for finetuning")
    p.add_argument("--l2sp", type=float, default=5e-4,
                   help="L2-SP strength on trainable trunk params to stay near base (0 to disable)")

    # Ath replay (optional)
    p.add_argument("--ath_replay_glob", type=str, default="",
                   help="TFRecords for Ath replay (same layout as used in Ath finetune; optional)")
    p.add_argument("--ath_replay_every", type=int, default=4,
                   help="Do 1 Ath replay batch every N Aly steps (N=4 ~ 3:1 Aly:Ath). Only if ath_replay_glob set.")
    p.add_argument("--ath_channels", type=str, default="auto24",
                   help="Which Ath channels to distill on replay: 'autoN', 'comma-list', or '@file.txt' indices")
    p.add_argument("--distill_loss", type=str, default="mse", choices=["mse", "smoothl1"],
                   help="Loss for replay distillation")
    p.add_argument("--distill_ath_weight", type=float, default=0.5,
                   help="Weight for Ath replay distillation")

    # Optimizer control
    p.add_argument("--base_lr", type=float, default=2e-4)
    p.add_argument("--trunk_lr_scale", type=float, default=0.25,
                   help="Trunk LR = base_lr * this")
    p.add_argument("--head_lr_scale", type=float, default=1.0,
                   help="Head LR = base_lr * this")

    # Reproducibility
    p.add_argument("--seed", type=int, default=42,
                   help="Random seed for reproducibility")

    return p.parse_args()


args = get_args()

# ------------- seeding / reproducibility -------------
def seed_all(seed: int):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)
    # Max determinism (might be a bit slower, but reproducible)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False

seed_all(args.seed)

def seed_worker(worker_id: int):
    # Make dataloader workers deterministic
    worker_seed = args.seed + worker_id
    np.random.seed(worker_seed)
    random.seed(worker_seed)

# ------------- perf toggles -------------
torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True

dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
if not torch.cuda.is_available():
    raise SystemExit("[ERROR] CUDA is not available.")
print("[INFO] CUDA:", torch.cuda.get_device_name(0))


print("[INFO] Loading Enformer trunk…")
enformer_core = from_pretrained("EleutherAI/enformer-official-rough")

def set_requires_grad(module: nn.Module, requires: bool):
    for p in module.parameters():
        p.requires_grad = requires


# ---------- dataset ----------
class EnformerTFRecordDataset(IterableDataset):
    def __init__(self, tfrecord_paths, description, num_tracks,
                 reverse_complement=False, jitter_bp=0, target_channel=None):
        if isinstance(tfrecord_paths, str):
            tfrecord_paths = [tfrecord_paths]
        self.paths = tfrecord_paths
        self.description = description
        self.reverse_complement = reverse_complement
        self.jitter_bp = int(jitter_bp) if jitter_bp is not None else 0
        self.num_tracks = int(num_tracks)
        self.target_channel = target_channel  # for Aly: select which label channel to use

    def __iter__(self):
        for path in self.paths:
            ds = TFRecordTorchDataset(
                path, index_path=None, description=self.description, compression_type="gzip"
            )
            for ex in ds:
                # sequence -> one-hot A,C,G,T
                seq_codes = np.frombuffer(ex["sequence"], dtype=np.uint8)
                seq = torch.from_numpy(seq_codes.astype(np.int64))
                seq_onehot = torch.nn.functional.one_hot(seq, num_classes=5).float()[:, :4]

                # guard: sequence NaN/Inf
                if torch.isnan(seq_onehot).any() or torch.isinf(seq_onehot).any():
                    print(f"[WARN] Skipping example from {path} with NaN/Inf in sequence")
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
                target_all = torch.from_numpy(tgt.reshape(bins, nt))

                # guard: target NaN/Inf
                if torch.isnan(target_all).any() or torch.isinf(target_all).any():
                    print(f"[WARN] Skipping example from {path} with NaN/Inf in targets")
                    continue

                # if we only want a single target channel (e.g. Aly)
                if self.target_channel is not None:
                    target = target_all[:, self.target_channel]  # (bins,)
                else:
                    target = target_all  # (bins, C)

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
class EnformerWithHead(nn.Module):
    """Shared trunk + Ath head (num_tracks channels)."""
    def __init__(self, enformer_core, num_tracks: int):
        super().__init__()
        self.trunk = enformer_core
        self.head = HeadAdapterWrapper(
            enformer=self.trunk,
            num_tracks=num_tracks,
            post_transformer_embed=False
        )

    def forward(self, x):
        return self.head(x)  # (B, T, C)


# ---------- ckpt compat loader ----------
def load_base_ckpt_compat(model: nn.Module, ckpt_path: str):
    print(f"[CKPT] Loading base checkpoint: {ckpt_path}")
    sd_raw = torch.load(ckpt_path, map_location="cpu")
    sd = sd_raw.get("state_dict", sd_raw) if isinstance(sd_raw, dict) else sd_raw
    if not isinstance(sd, dict):
        raise ValueError(f"Unexpected checkpoint format at {ckpt_path}")

    # Strip module. and remap keys from former training setup
    src = {(k[7:] if k.startswith("module.") else k): v
           for k, v in sd.items()
           if isinstance(v, torch.Tensor)}

    src_trunk, src_head = {}, {}
    for k, v in src.items():
        # trunk variants
        if k.startswith("head.enformer."):
            src_trunk[k[len("head.enformer."):]] = v
            continue
        if k.startswith("enformer."):
            src_trunk[k[len("enformer."):]] = v
            continue

        # head variants
        if k.startswith("head.to_tracks."):
            src_head[k[len("head."):]] = v
            continue
        if k.startswith("to_tracks."):
            src_head[k] = v
            continue
        if k.startswith("head.head."):
            src_head[k[len("head."):]] = v
            continue
        if k.startswith("head.") and not k.startswith("head.enformer."):
            src_head[k[len("head."):]] = v
            continue

    target_sd = model.state_dict()
    remapped = {}

    for tk in target_sd.keys():
        # trunk.*
        if tk.startswith("trunk."):
            suf = tk[len("trunk."):]
            if suf in src_trunk:
                remapped[tk] = src_trunk[suf]
            continue

        # head.* (all subkeys)
        if tk.startswith("head."):
            suf = tk[len("head."):]
            if suf in src_head:
                remapped[tk] = src_head[suf]
                continue
            # sometimes there's an extra head. nesting
            if suf.startswith("head.") and suf[len("head."):] in src_head:
                remapped[tk] = src_head[suf[len("head."):]]
                continue

    missing, unexpected = model.load_state_dict(remapped, strict=False)
    print("[CKPT] missing:", missing if missing else "(none)")
    print("[CKPT] unexpected:", unexpected if unexpected else "(none)")


# ---------- build model ----------
model = EnformerWithHead(enformer_core, num_tracks=args.num_tracks).to(dev)
load_base_ckpt_compat(model, args.base_ckpt)

# Freeze everything
set_requires_grad(model, False)

# Unfreeze last N transformer blocks of trunk
def unfreeze_last_trunk_blocks(model, n_blocks: int):
    """
    Try to unfreeze the last N transformer blocks if the structure matches;
    otherwise fall back to unfreezing the entire trunk.
    """
    n_blocks = max(0, n_blocks)

    trunk = model.trunk

    # Case 1: trunk has a transformer.blocks attribute (some Enformer variants)
    if hasattr(trunk, "transformer") and hasattr(trunk.transformer, "blocks"):
        blocks = list(trunk.transformer.blocks)
        if n_blocks > len(blocks):
            n_blocks = len(blocks)
        if n_blocks == 0:
            return 0
        to_unfreeze = blocks[-n_blocks:]
        for blk in to_unfreeze:
            for p in blk.parameters():
                p.requires_grad = True
        return n_blocks

    # Case 2: trunk is a Sequential or something else → just unfreeze everything
    if n_blocks == 0:
        return 0

    for p in trunk.parameters():
        p.requires_grad = True

    print("[WARN] trunk has no transformer.blocks; unfroze entire trunk instead.")
    # Return -1 just as a signal that we used the fallback
    return -1

n_unfrozen = unfreeze_last_trunk_blocks(model, args.unfreeze_last_blocks)
print(f"[FINETUNE] Unfroze last {n_unfrozen} transformer blocks in trunk.")

# Unfreeze head if requested
if args.unfreeze_head:
    set_requires_grad(model.head, True)
    print("[FINETUNE] Head unfrozen.")
else:
    print("[FINETUNE] Head kept frozen.")

# ---------- teacher for replay (optional) ----------
use_replay = bool(args.ath_replay_glob.strip()) and args.distill_ath_weight > 0
teacher = None
if use_replay:
    teacher = copy.deepcopy(model).to(dev)
    set_requires_grad(teacher, False)
    teacher.eval()
    print("[INFO] Teacher snapshot created for Ath replay distillation.")
else:
    print("[INFO] Ath replay disabled (no glob or zero weight).")

# ---------- L2-SP anchor ----------
anchor_trunk = None
if args.l2sp > 0:
    anchor_trunk = {
        name: p.detach().clone()
        for name, p in model.trunk.named_parameters()
    }
    print(f"[L2-SP] Anchored {len(anchor_trunk)} trunk params.")
else:
    print("[L2-SP] Disabled (l2sp=0).")


# ---------- grad checkpointing (best effort) ----------
def enable_grad_checkpointing(module) -> int:
    count = 0
    for m in module.modules():
        if hasattr(m, "gradient_checkpointing"):
            try:
                m.gradient_checkpointing = True
                count += 1
            except Exception:
                pass
    return count

print(f"[INFO] Gradient checkpointing toggled on {enable_grad_checkpointing(model)} submodule(s).")


# ---------- data ----------
tfrecord_description = {"sequence": "byte", "target": "byte"}

print("[INFO] Loading Aly TFRecords…")
train_tfrecords_aly = sorted(glob.glob(args.train_glob)) or [args.train_glob]
valid_tfrecords_aly = sorted(glob.glob(args.valid_glob)) or [args.valid_glob]
if not train_tfrecords_aly or not valid_tfrecords_aly:
    raise SystemExit("[ERROR] Missing Aly TFRecords (train/valid)")

print("  Aly train:", train_tfrecords_aly[:3], "...")
print("  Aly valid:", valid_tfrecords_aly[:3], "...")

train_dataset_aly = EnformerTFRecordDataset(
    train_tfrecords_aly,
    tfrecord_description,
    num_tracks=args.aly_num_tracks,
    reverse_complement=args.reverse_complement,
    jitter_bp=args.jitter_bp,
    target_channel=args.aly_target_idx,
)

valid_dataset_aly = EnformerTFRecordDataset(
    valid_tfrecords_aly,
    tfrecord_description,
    num_tracks=args.aly_num_tracks,
    reverse_complement=False,
    jitter_bp=0,
    target_channel=args.aly_target_idx,
)

# Generator for deterministic sampling where possible
dl_generator = torch.Generator()
dl_generator.manual_seed(args.seed)

train_loader_aly = DataLoader(
    train_dataset_aly,
    batch_size=args.batch_size,
    pin_memory=True,
    worker_init_fn=seed_worker,
    generator=dl_generator,
)

valid_loader_aly = DataLoader(
    valid_dataset_aly,
    batch_size=args.batch_size,
    pin_memory=True,
    worker_init_fn=seed_worker,
    generator=dl_generator,
)

# Ath replay dataset (optional)
replay_loader_ath, replay_iter_ath = None, None

def parse_ath_channels(spec: str, C: int):
    if spec.startswith("auto"):
        try:
            N = int(spec[4:])
        except Exception:
            N = 24
        N = max(1, min(C, N))
        idx = np.linspace(0, C - 1, N, dtype=int).tolist()
        print(f"[CHAN] auto{N}: {idx[:8]}… (total {len(idx)})")
        return idx
    if spec.startswith("@"):
        path = spec[1:]
        arr = []
        with open(path) as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                arr.extend([int(x) for x in line.replace(",", " ").split()])
        arr = sorted(set([i for i in arr if 0 <= i < C]))
        print(f"[CHAN] file {path}: {len(arr)} indices")
        return arr
    arr = [int(x) for x in spec.replace(",", " ").split()]
    arr = sorted(set([i for i in arr if 0 <= i < C]))
    print(f"[CHAN] list: {len(arr)} indices")
    return arr

ath_chan_idx_t = None
if use_replay:
    replay_tfrecords_ath = sorted(glob.glob(args.ath_replay_glob)) or [args.ath_replay_glob]
    print("  Ath replay:", replay_tfrecords_ath[:3], "...")
    replay_dataset_ath = EnformerTFRecordDataset(
        replay_tfrecords_ath,
        tfrecord_description,
        num_tracks=args.num_tracks,
        reverse_complement=False,
        jitter_bp=0,
        target_channel=None,  # we want all channels
    )
    replay_loader_ath = DataLoader(
        replay_dataset_ath,
        batch_size=args.batch_size,
        pin_memory=True,
        worker_init_fn=seed_worker,
        generator=dl_generator,
    )
    replay_iter_ath = iter(replay_loader_ath)

    ath_chan_idx = parse_ath_channels(args.ath_channels, args.num_tracks)
    ath_chan_idx_t = torch.tensor(ath_chan_idx, device=dev, dtype=torch.long)


def select_channels(x, idx_t):
    # x: (B, T, C) -> (B, T, Csel)
    return torch.index_select(x, dim=2, index=idx_t)


print(f"[INFO] Micro-batch {args.batch_size} × accum {args.accum_steps} = effective {args.batch_size * args.accum_steps}")

# ---------- sanity forward ----------
seq0, tgt0 = next(iter(train_loader_aly))
print("[DEBUG] Aly batch shapes:", tuple(seq0.shape), tuple(tgt0.shape))
seq0 = seq0.to(dev); tgt0 = tgt0.to(dev)
amp_ctx = autocast(device_type="cuda") if dev.type == "cuda" else nullcontext()
with torch.no_grad():
    with amp_ctx:
        pred0 = model(seq0)  # (B, T, C)
print("[DEBUG] pred shape:", tuple(pred0.shape))
del pred0, seq0, tgt0
if dev.type == "cuda":
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()


# ---------- losses ----------
def distill_loss_fn():
    if args.distill_loss == "mse":
        return nn.MSELoss()
    else:
        return nn.SmoothL1Loss(beta=0.02)

dloss = distill_loss_fn()
poisson = nn.PoissonNLLLoss(
    log_input=False,
    full=False,          # no Stirling term, more numerically stable
    eps=1e-8,
    reduction="mean",
)


# ---------- optimizer/scheduler ----------
pg = []

# 1) Trunk group (lower LR)
trunk_params = [p for p in model.trunk.parameters() if p.requires_grad]
if trunk_params:
    pg.append({
        "params": trunk_params,
        "lr": args.base_lr * args.trunk_lr_scale
    })

# 2) Head group (higher LR), but exclude any params already in trunk
head_like = getattr(model, "head", None)
if head_like is None:
    head_like = getattr(model, "new", None)  # for dual-head version

if head_like is not None:
    head_params_all = [p for p in head_like.parameters() if p.requires_grad]
    trunk_ids = {id(p) for p in trunk_params}
    head_params = [p for p in head_params_all if id(p) not in trunk_ids]
    if head_params:
        pg.append({
            "params": head_params,
            "lr": args.base_lr * args.head_lr_scale
        })

if not pg:
    raise SystemExit("[ERROR] No trainable parameters. Did you freeze everything?")

# 3) Final safety: deduplicate across groups (just in case)
seen = set()
dedup_pg = []
for group in pg:
    new_params = []
    for p in group["params"]:
        pid = id(p)
        if pid in seen:
            continue
        seen.add(pid)
        new_params.append(p)
    if new_params:
        g = dict(group)
        g["params"] = new_params
        dedup_pg.append(g)

if not dedup_pg:
    raise SystemExit("[ERROR] No unique trainable parameters after deduplication.")

optimizer = optim.Adam(dedup_pg, betas=(0.9, 0.999), eps=1e-8)
scaler = GradScaler(device="cuda") if dev.type == "cuda" else None

global_step = 0
warmup = torch.optim.lr_scheduler.LambdaLR(
    optimizer, lr_lambda=lambda s: min(1.0, s / max(1, args.warmup_steps))
)
plateau = torch.optim.lr_scheduler.ReduceLROnPlateau(
    optimizer, mode="min", factor=0.5, patience=2, min_lr=1e-6
)

# ---------- training loop ----------
print("[INFO] Starting training (Aly supervised on Ath head + optional Ath replay)…")
best_val = float("inf")
patience_ctr = 0
aly_steps_since_replay = 0

track_idx = int(args.track_idx)
if not (0 <= track_idx < args.num_tracks):
    raise SystemExit(f"[ERROR] track_idx {track_idx} out of range [0, {args.num_tracks-1}]")

for epoch in range(args.epochs):
    model.train()
    tr_loss, seen_steps = 0.0, 0
    optimizer.zero_grad(set_to_none=True)

    for step, (seq, target) in enumerate(train_loader_aly, start=1):
        seq = seq.to(dev, non_blocking=True)          # (B, L, 4)
        target = target.to(dev, non_blocking=True)    # (B, T) Aly labels

        with (autocast(device_type="cuda") if dev.type == "cuda" else nullcontext()):
            pred_all = model(seq)                     # (B, T, C)

            # guard: model output NaN/Inf
            if torch.isnan(pred_all).any() or torch.isinf(pred_all).any():
                print(f"[WARN] NaN/Inf in model outputs at epoch {epoch+1}, train step {seen_steps+1}; skipping batch.")
                optimizer.zero_grad(set_to_none=True)
                continue

            pred_track = pred_all[..., track_idx]     # (B, T)

            # clamp preds/targets for Poisson stability
            #pred_clamped = pred_track.float().clamp(min=1e-4, max=1e4)
            #target_clamped = target.float().clamp(min=0.0, max=1e6)

            #loss_sup = poisson(pred_clamped, target_clamped)
            raw = pred_all[..., track_idx].float()
            rate = torch.nn.functional.softplus(raw) + 1e-8
            loss_sup = poisson(rate, target_clamped)

            # L2-SP on trainable trunk params
            loss_l2sp = torch.tensor(0.0, device=dev)
            if anchor_trunk is not None:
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

        # numerical safety: skip NaN/Inf loss
        if torch.isnan(loss) or torch.isinf(loss):
            print(f"[WARN] NaN/Inf loss at epoch {epoch+1}, train step {seen_steps+1}; "
                  f"loss_sup={float(loss_sup)}, loss_l2sp={float(loss_l2sp)}")
            print("       pred_clamped stats: min", float(torch.nanmin(pred_clamped)),
                  "max", float(torch.nanmax(pred_clamped)))
            print("       target_clamped stats: min", float(torch.nanmin(target_clamped)),
                  "max", float(torch.nanmax(target_clamped)))
            optimizer.zero_grad(set_to_none=True)
            continue

        # backprop (accum)
        if scaler:
            scaler.scale(loss / args.accum_steps).backward()
        else:
            (loss / args.accum_steps).backward()

        tr_loss += loss.item()
        seen_steps += 1
        aly_steps_since_replay += 1

        # ---- optional Ath replay distillation ----
        do_replay = use_replay and args.ath_replay_every > 0 and aly_steps_since_replay >= (args.ath_replay_every - 1)
        if do_replay:
            try:
                seq_r, _ = next(replay_iter_ath)
            except StopIteration:
                replay_iter_ath = iter(replay_loader_ath)
                seq_r, _ = next(replay_iter_ath)
            seq_r = seq_r.to(dev, non_blocking=True)

            with (autocast(device_type="cuda") if dev.type == "cuda" else nullcontext()):
                with torch.no_grad():
                    teach_r = teacher(seq_r)  # (B, T, C)
                stud_r = model(seq_r)         # (B, T, C)

                teach_r_sel = select_channels(teach_r, ath_chan_idx_t)
                stud_r_sel = select_channels(stud_r, ath_chan_idx_t)

                loss_replay = args.distill_ath_weight * dloss(stud_r_sel, teach_r_sel)

            # guard: NaN/Inf in replay loss
            if torch.isnan(loss_replay) or torch.isinf(loss_replay):
                print(f"[WARN] NaN/Inf replay loss at epoch {epoch+1}, train step {seen_steps+1}; skipping replay batch.")
            else:
                if scaler:
                    scaler.scale(loss_replay / args.accum_steps).backward()
                else:
                    (loss_replay / args.accum_steps).backward()
                tr_loss += loss_replay.item()
            aly_steps_since_replay = 0

        # ---- optimizer step on accum boundary ----
        if step % args.accum_steps == 0:
            if scaler:
                scaler.unscale_(optimizer)
            torch.nn.utils.clip_grad_norm_(
                [p for g in optimizer.param_groups for p in g["params"] if p.requires_grad],
                0.2,
            )
            if scaler:
                scaler.step(optimizer)
                scaler.update()
            else:
                optimizer.step()
            optimizer.zero_grad(set_to_none=True)
            global_step += 1
            if global_step <= args.warmup_steps:
                warmup.step()

        if seen_steps % 10 == 0:
            print(f"[Train] epoch {epoch+1} step {seen_steps} loss {tr_loss/seen_steps:.4f}")

    avg_tr = tr_loss / max(1, seen_steps)
    print(f"[Train] Epoch {epoch+1} avg: {avg_tr:.4f}")

    # ---------- validation on Aly (same track) ----------
    model.eval()
    va_loss, vseen = 0.0, 0
    with torch.no_grad():
        for seq, target in valid_loader_aly:
            seq = seq.to(dev, non_blocking=True)
            target = target.to(dev, non_blocking=True)
            with (autocast(device_type="cuda") if dev.type == "cuda" else nullcontext()):
                pred_all = model(seq)                   # (B, T, C)

                if torch.isnan(pred_all).any() or torch.isinf(pred_all).any():
                    print(f"[WARN] NaN/Inf in model outputs on validation; skipping batch.")
                    continue

                pred_track = pred_all[..., track_idx]   # (B, T)
                #pred_clamped = pred_track.float().clamp(min=1e-4, max=1e4)
                #target_clamped = target.float().clamp(min=0.0, max=1e6)

                #l = poisson(pred_clamped, target_clamped)
                raw = pred_all[..., track_idx].float()
                rate = torch.nn.functional.softplus(raw) + 1e-8
                l = poisson(rate, target_clamped)

            if torch.isnan(l) or torch.isinf(l):
                print("[WARN] NaN/Inf val loss; skipping batch.")
                continue
            va_loss += l.item()
            vseen += 1
    avg_va = va_loss / max(1, vseen)
    print(f"[Valid] Epoch {epoch+1} Aly-track avg loss: {avg_va:.4f}")

    # LR schedule on val loss
    if global_step >= args.warmup_steps:
        prev = optimizer.param_groups[0]["lr"]
        plateau.step(avg_va)
        now = optimizer.param_groups[0]["lr"]
        if now < prev:
            print(f"[LR] plateau: {prev:g} -> {now:g} (val {avg_va:.6f})")

    # Early stopping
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

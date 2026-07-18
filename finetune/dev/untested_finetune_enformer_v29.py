#!/usr/bin/env python3
import glob, random, copy, math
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
    p = argparse.ArgumentParser(description="Fine-tune Enformer on Aly with Ath-head distillation + Ath replay")

    # === original flags (kept) ===
    p.add_argument("--train_glob", type=str, required=True,
                   help="TFRecords for Aly train (targets matched to --num_tracks_new)")
    p.add_argument("--valid_glob", type=str, required=True,
                   help="TFRecords for Aly valid (targets matched to --num_tracks_new)")
    p.add_argument("--num_tracks", type=int, default=176,
                   help="(legacy single-head) ignored in dual-head")
    p.add_argument("--save_path", type=str, default="fine_tuned_enformer.pth")
    p.add_argument("--batch_size", type=int, default=2)
    p.add_argument("--accum_steps", type=int, default=8)
    p.add_argument("--epochs", type=int, default=60)
    p.add_argument("--patience", type=int, default=8)
    p.add_argument("--min_delta", type=float, default=1e-3)
    p.add_argument("--warmup_steps", type=int, default=5000)
    p.add_argument("--reverse_complement", action="store_true", default=True)
    p.add_argument("--jitter_bp", type=int, default=3)

    # === dual-head flags ===
    p.add_argument("--dual_head", action="store_true", default=True,
                   help="Enable dual-head mode")
    p.add_argument("--base_ckpt", type=str, required=True,
                   help="Path to base Ath checkpoint (trunk + 176ch head)")
    p.add_argument("--num_tracks_base", type=int, default=176,
                   help="Ath head channels")
    p.add_argument("--num_tracks_new", type=int, default=1,
                   help="Aly head channels (your single track)")
    p.add_argument("--active_head", type=str, default="new", choices=["base", "new"],
                   help="Which head’s targets are in Aly TFRecords (new = your 1ch)")
    p.add_argument("--freeze_base_head", action="store_true", default=True,
                   help="Freeze Ath head (recommended)")
    p.add_argument("--freeze_trunk", action="store_true", default=False,
                   help="Freeze trunk (not recommended here)")

    # === NEW: distillation + replay ===
    p.add_argument("--ath_replay_glob", type=str, required=True,
                   help="TFRecords for Ath replay windows (targets: 176 ch or same as --num_tracks_base)")
    p.add_argument("--ath_replay_every", type=int, default=4,
                   help="Do 1 Ath replay batch every N steps (N=4 ≈ 3:1 Aly:Ath)")
    p.add_argument("--ath_channels", type=str, default="auto24",
                   help="Which Ath channels to distill: 'autoN' or comma list or @file.txt with indices")
    p.add_argument("--distill_aly_weight", type=float, default=0.75,
                   help="λ for Aly-window distillation to Ath head")
    p.add_argument("--distill_ath_weight", type=float, default=0.5,
                   help="λ for Ath-replay distillation")
    p.add_argument("--distill_loss", type=str, default="mse", choices=["mse", "smoothl1"])
    p.add_argument("--l2sp", type=float, default=5e-4,
                   help="L2-SP strength on trunk params to stay near base (0 to disable)")

    # === NEW: optim control ===
    p.add_argument("--base_lr", type=float, default=2e-4)
    p.add_argument("--trunk_lr_scale", type=float, default=0.25,
                   help="Trunk LR = base_lr * this")
    p.add_argument("--head_lr_scale", type=float, default=1.0,
                   help="New Aly head LR = base_lr * this")

    return p.parse_args()

args = get_args()

# ------------- perf toggles -------------
torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True

dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
if not torch.cuda.is_available():
    raise SystemExit("[ERROR] CUDA is not available.")
print("[INFO] CUDA:", torch.cuda.get_device_name(0))

print("[INFO] Loading Enformer trunk…")
enformer = from_pretrained("EleutherAI/enformer-official-rough")

def set_requires_grad(module: nn.Module, requires: bool):
    for p in module.parameters():
        p.requires_grad = requires

# ---------- dataset ----------
class EnformerTFRecordDataset(IterableDataset):
    def __init__(self, tfrecord_paths, description, num_tracks, reverse_complement=False, jitter_bp=0):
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
                # sequence -> one-hot A,C,G,T
                seq_codes = np.frombuffer(ex["sequence"], dtype=np.uint8)
                seq = torch.from_numpy(seq_codes.astype(np.int64))
                seq_onehot = torch.nn.functional.one_hot(seq, num_classes=5).float()[:, :4]

                # targets -> (bins, num_tracks)
                buf = ex["target"]; nbytes = len(buf); nt = self.num_tracks
                if nbytes % (2 * nt) == 0:
                    bins = nbytes // (2 * nt)
                    tgt = np.frombuffer(buf, dtype=np.float16).astype(np.float32, copy=False)
                elif nbytes % (4 * nt) == 0:
                    bins = nbytes // (4 * nt)
                    tgt = np.frombuffer(buf, dtype=np.float32)
                else:
                    raise ValueError(f"Target buffer size {nbytes} not divisible by {nt} tracks")
                target = torch.from_numpy(tgt.reshape(bins, nt))

                # augment
                if self.reverse_complement and random.random() < 0.5:
                    seq_onehot = torch.flip(seq_onehot, dims=[0])
                    seq_onehot = seq_onehot[:, [3,2,1,0]]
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

# ---------- models ----------
class DualHeadModel(nn.Module):
    """Shared trunk + two heads (Ath base 176ch; Aly new 1ch)."""
    def __init__(self, enformer, num_tracks_base: int, num_tracks_new: int):
        super().__init__()
        self.trunk = enformer
        self.base = HeadAdapterWrapper(enformer=self.trunk, num_tracks=num_tracks_base, post_transformer_embed=False)
        self.new  = HeadAdapterWrapper(enformer=self.trunk, num_tracks=num_tracks_new,  post_transformer_embed=False)

    def forward(self, x, head: str = "new"):
        if head == "base":
            return self.base(x)
        else:
            return self.new(x)

# ---------- ckpt compat loader ----------
def load_base_ckpt_compat(model: nn.Module, ckpt_path: str):
    sd_raw = torch.load(ckpt_path, map_location="cpu")
    sd = sd_raw.get("state_dict", sd_raw) if isinstance(sd_raw, dict) else sd_raw
    if not isinstance(sd, dict):
        raise ValueError(f"Unexpected checkpoint format at {ckpt_path}")

    src = {(k[7:] if k.startswith("module.") else k): v for k, v in sd.items() if isinstance(v, torch.Tensor)}
    src_trunk, src_head = {}, {}
    for k, v in src.items():
        if k.startswith("head.enformer."): src_trunk[k[len("head.enformer."):]] = v; continue
        if k.startswith("enformer."):       src_trunk[k[len("enformer."):]] = v; continue
        if k.startswith("head.to_tracks."): src_head[k[len("head."):]] = v; continue
        if k.startswith("to_tracks."):      src_head[k] = v; continue
        if k.startswith("head.head."):      src_head[k[len("head."):]] = v; continue
        if k.startswith("head.") and not k.startswith("head.enformer."):
            src_head[k[len("head."):]] = v; continue

    target_keys = list(model.state_dict().keys())
    remapped = {}
    for tk in target_keys:
        if tk.startswith("trunk."):
            suf = tk[len("trunk."):]
            if suf in src_trunk: remapped[tk] = src_trunk[suf]
            continue
        if tk.startswith("base.enformer."):
            suf = tk[len("base.enformer."):]
            if suf in src_trunk: remapped[tk] = src_trunk[suf]
            continue
        if tk.startswith("new.enformer."):
            suf = tk[len("new.enformer."):]
            if suf in src_trunk: remapped[tk] = src_trunk[suf]
            continue
        if tk.startswith("base."):
            suf = tk[len("base."):]
            if suf in src_head: remapped[tk] = src_head[suf]; continue
            if suf.startswith("head.") and suf[len("head."):] in src_head:
                remapped[tk] = src_head[suf[len("head."):]]
                continue

    missing, unexpected = model.load_state_dict(remapped, strict=False)
    print("[CKPT] missing:", missing if missing else "(none)")
    print("[CKPT] unexpected:", unexpected if unexpected else "(none)")

# ---------- build model ----------
model = DualHeadModel(enformer, args.num_tracks_base, args.num_tracks_new).to(dev)
print(f"[MODE] Dual-head. Active head for Aly targets: {args.active_head}")

print(f"[CKPT] Loading base checkpoint: {args.base_ckpt}")
load_base_ckpt_compat(model, args.base_ckpt)

if args.freeze_base_head:
    set_requires_grad(model.base, False)
if args.freeze_trunk:
    set_requires_grad(model.trunk, False)

# ---------- make teacher BEFORE training (frozen) ----------
teacher = copy.deepcopy(model).to(dev)
set_requires_grad(teacher, False)
teacher.eval()
print("[INFO] Teacher snapshot created for distillation.")

# ---------- L2-SP anchor of trunk ----------
anchor_trunk = {k: v.detach().clone() for k, v in model.trunk.state_dict().items()} if args.l2sp > 0 else None

# grad checkpointing (best effort)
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
print("[INFO] Loading TFRecords…")
train_tfrecords_aly = sorted(glob.glob(args.train_glob))
valid_tfrecords_aly = sorted(glob.glob(args.valid_glob)) or [args.valid_glob]
replay_tfrecords_ath = sorted(glob.glob(args.ath_replay_glob))
if not train_tfrecords_aly or not valid_tfrecords_aly or not replay_tfrecords_ath:
    raise SystemExit("[ERROR] Missing TFRecords (Aly train/valid or Ath replay)")

save_path = args.save_path
if save_path == "fine_tuned_enformer.pth":
    subset_dir = Path(train_tfrecords_aly[0]).parent.parent
    save_path = str(subset_dir / f"{subset_dir.name}_finetuned_enformer_distill.pth")
print(f"[INFO] Checkpoint will be saved to: {save_path}")

train_dataset_aly = EnformerTFRecordDataset(
    train_tfrecords_aly, tfrecord_description, num_tracks=(args.num_tracks_new if args.active_head=="new" else args.num_tracks_base),
    reverse_complement=args.reverse_complement, jitter_bp=args.jitter_bp
)
valid_dataset_aly = EnformerTFRecordDataset(
    valid_tfrecords_aly, tfrecord_description, num_tracks=(args.num_tracks_new if args.active_head=="new" else args.num_tracks_base),
    reverse_complement=False, jitter_bp=0
)
# Ath replay dataset (we don't need labels, but read for shape; use num_tracks_base)
replay_dataset_ath = EnformerTFRecordDataset(
    replay_tfrecords_ath, tfrecord_description, num_tracks=args.num_tracks_base,
    reverse_complement=False, jitter_bp=0
)

train_loader_aly = DataLoader(train_dataset_aly, batch_size=args.batch_size, pin_memory=True)
valid_loader_aly = DataLoader(valid_dataset_aly, batch_size=args.batch_size, pin_memory=True)
replay_loader_ath = DataLoader(replay_dataset_ath, batch_size=args.batch_size, pin_memory=True)
replay_iter_ath = iter(replay_loader_ath)  # will refresh cyclically

print(f"[INFO] Micro-batch {args.batch_size} × accum {args.accum_steps} = effective {args.batch_size*args.accum_steps}")

# ---------- sanity forward ----------
seq0, tgt0 = next(iter(train_loader_aly))
print("[DEBUG] Aly batch shapes:", tuple(seq0.shape), tuple(tgt0.shape))
seq0 = seq0.to(dev); tgt0 = tgt0.to(dev)
amp_ctx = autocast(device_type="cuda") if dev.type == "cuda" else nullcontext()
with torch.no_grad():
    with amp_ctx:
        pred0_new = model(seq0, head="new")
        pred0_base = model(seq0, head="base")
print("[DEBUG] pred(new) shape:", tuple(pred0_new.shape), "pred(base) shape:", tuple(pred0_base.shape))
del pred0_new, pred0_base, seq0, tgt0
if dev.type == "cuda":
    torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats()

# ---------- helpers: channels & losses ----------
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
    if spec.startswith("@"):  # file
        path = spec[1:]
        arr = []
        with open(path) as fh:
            for line in fh:
                line = line.strip()
                if not line: continue
                arr.extend([int(x) for x in line.replace(",", " ").split()])
        arr = sorted(set([i for i in arr if 0 <= i < C]))
        print(f"[CHAN] file {path}: {len(arr)} indices")
        return arr
    # comma/space list
    arr = [int(x) for x in spec.replace(",", " ").split()]
    arr = sorted(set([i for i in arr if 0 <= i < C]))
    print(f"[CHAN] list: {len(arr)} indices")
    return arr

ath_chan_idx = parse_ath_channels(args.ath_channels, args.num_tracks_base)
ath_chan_idx_t = torch.tensor(ath_chan_idx, device=dev, dtype=torch.long)

def select_channels(x, idx_t):
    # x: (B, T, C) -> (B, T, Csel)
    return torch.index_select(x, dim=2, index=idx_t)

def distill_loss_fn():
    if args.distill_loss == "mse":
        return nn.MSELoss()
    else:
        return nn.SmoothL1Loss(beta=0.02)
dloss = distill_loss_fn()
poisson = nn.PoissonNLLLoss(log_input=False, full=True, eps=1e-8)

# ---------- opt/loss/sched ----------
# Parameter groups: smaller LR for trunk, normal for new head; base head frozen
pg = []
if any(p.requires_grad for p in model.trunk.parameters()):
    pg.append({"params": [p for p in model.trunk.parameters() if p.requires_grad],
               "lr": args.base_lr * args.trunk_lr_scale})
if any(p.requires_grad for p in model.new.parameters()):
    pg.append({"params": [p for p in model.new.parameters() if p.requires_grad],
               "lr": args.base_lr * args.head_lr_scale})

if not pg:
    raise SystemExit("[ERROR] No trainable parameters. Did you freeze trunk and base head and forget Aly head?")

optimizer = optim.Adam(pg, betas=(0.9, 0.999), eps=1e-8)
scaler = GradScaler(device="cuda") if dev.type == "cuda" else None

global_step = 0
warmup = torch.optim.lr_scheduler.LambdaLR(optimizer, lr_lambda=lambda s: min(1.0, s / max(1, args.warmup_steps)))
plateau = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode="min", factor=0.5, patience=2, min_lr=1e-6)

# ---------- training ----------
print("[INFO] Starting training (Aly supervised + Aly/Ath distill)…")
best_val = float("inf"); patience_ctr = 0
aly_steps_since_replay = 0

for epoch in range(args.epochs):
    model.train()
    if args.freeze_base_head:
        model.base.eval()  # stay frozen/stable

    tr_loss, seen = 0.0, 0
    optimizer.zero_grad(set_to_none=True)

    for step, (seq, target) in enumerate(train_loader_aly, start=1):
        seq = seq.to(dev, non_blocking=True)
        target = target.to(dev, non_blocking=True)

        # ---- Aly batch: supervised (new head) + distill (Ath head on same windows) ----
        with (autocast(device_type="cuda") if dev.type == "cuda" else nullcontext()):
            # Aly supervised (your single track)
            pred_new = model(seq, head="new")
            loss_sup = poisson(pred_new.float().clamp_min(1e-8), target.float())

            # Distill on Aly windows to keep Ath zero-shot stable
            with torch.no_grad():
                teach_base = teacher(seq, head="base")  # teacher logits (frozen)
            stud_base = model(seq, head="base")
            teach_sel = select_channels(teach_base, ath_chan_idx_t)
            stud_sel  = select_channels(stud_base,  ath_chan_idx_t)
            loss_distill_aly = dloss(stud_sel, teach_sel)

            # L2-SP on trunk to stay near base
            loss_l2sp = torch.tensor(0.0, device=dev)
            if anchor_trunk is not None:
                wsum = 0.0
                for k, w in model.trunk.state_dict().items():
                    if not w.requires_grad or k not in anchor_trunk: continue
                    loss_l2sp = loss_l2sp + torch.sum((w - anchor_trunk[k]) ** 2)
                    wsum += 1.0
                if wsum > 0:
                    loss_l2sp = args.l2sp * loss_l2sp / wsum

            loss = (loss_sup
                    + args.distill_aly_weight * loss_distill_aly
                    + loss_l2sp)

        # Backprop (accum)
        if scaler: scaler.scale(loss/args.accum_steps).backward()
        else:      (loss/args.accum_steps).backward()

        tr_loss += loss.item(); seen += 1
        aly_steps_since_replay += 1

        # ---- Occasionally insert an Ath replay distill-only microstep ----
        do_replay = (args.ath_replay_every > 0 and aly_steps_since_replay >= (args.ath_replay_every - 1))
        if do_replay:
            try:
                seq_r, tgt_r = next(replay_iter_ath)
            except StopIteration:
                replay_iter_ath = iter(replay_loader_ath)
                seq_r, tgt_r = next(replay_iter_ath)
            seq_r = seq_r.to(dev, non_blocking=True)

            with (autocast(device_type="cuda") if dev.type == "cuda" else nullcontext()):
                with torch.no_grad():
                    teach_r = teacher(seq_r, head="base")
                stud_r = model(seq_r, head="base")
                teach_r_sel = select_channels(teach_r, ath_chan_idx_t)
                stud_r_sel  = select_channels(stud_r, ath_chan_idx_t)
                loss_replay = args.distill_ath_weight * dloss(stud_r_sel, teach_r_sel)

            if scaler: scaler.scale(loss_replay/args.accum_steps).backward()
            else:      (loss_replay/args.accum_steps).backward()

            tr_loss += loss_replay.item()
            aly_steps_since_replay = 0  # reset

        # ---- Optim step on accum boundary ----
        if step % args.accum_steps == 0:
            if scaler: scaler.unscale_(optimizer)
            torch.nn.utils.clip_grad_norm_( [p for g in optimizer.param_groups for p in g["params"]], 0.2 )
            if scaler: scaler.step(optimizer); scaler.update()
            else:      optimizer.step()
            optimizer.zero_grad(set_to_none=True)
            global_step += 1
            if global_step <= args.warmup_steps: warmup.step()

        if seen % 10 == 0:
            print(f"[Train] epoch {epoch+1} step {seen} loss {tr_loss/seen:.4f}")

    avg_tr = tr_loss / max(1, seen)
    print(f"[Train] Epoch {epoch+1} avg: {avg_tr:.4f}")

    # ---------- validation on Aly (supervised head) ----------
    model.eval()
    va_loss, vseen = 0.0, 0
    with torch.no_grad():
        for seq, target in valid_loader_aly:
            seq = seq.to(dev, non_blocking=True)
            target = target.to(dev, non_blocking=True)
            with (autocast(device_type="cuda") if dev.type == "cuda" else nullcontext()):
                pred = model(seq, head="new")  # validate supervised Aly head
                l = poisson(pred.float().clamp_min(1e-8), target.float())
            if torch.isnan(l) or torch.isinf(l): continue
            va_loss += l.item(); vseen += 1
    avg_va = va_loss / max(1, vseen)
    print(f"[Valid] Epoch {epoch+1} Aly-head avg loss: {avg_va:.4f}")

    # LR schedule on val loss
    if global_step >= args.warmup_steps:
        prev = optimizer.param_groups[0]["lr"]
        plateau.step(avg_va)
        now = optimizer.param_groups[0]["lr"]
        if now < prev:
            print(f"[LR] plateau: {prev:g} -> {now:g} (val {avg_va:.6f})")

    # Early stop
    if (best_val - avg_va) > args.min_delta:
        best_val = avg_va; patience_ctr = 0
        print("[INFO] New best; saving…")
        torch.save(model.state_dict(), save_path)
    else:
        patience_ctr += 1
        print(f"[INFO] No significant improvement ({patience_ctr}/{args.patience})")
        if patience_ctr >= args.patience:
            print("[INFO] Early stopping.")
            break

print("[INFO] Done. Best saved to:", save_path)

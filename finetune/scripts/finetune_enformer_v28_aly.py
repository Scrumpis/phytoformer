#!/usr/bin/env python3
import glob, random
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
    p = argparse.ArgumentParser(description="Fine-tune Enformer on prebuilt per-subset TFRecords")

    # === original flags (unchanged defaults -> preserves old behavior) ===
    p.add_argument("--train_glob", type=str, required=False,
                   default="/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets/tfrecords/train-*.tfr")
    p.add_argument("--valid_glob", type=str, required=False,
                   default="/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets/tfrecords/valid-0.tfr")
    p.add_argument("--num_tracks", type=int, default=176,
                   help="(single-head mode) number of target channels in TFRecords")
    p.add_argument("--save_path", type=str, default="fine_tuned_enformer.pth")
    p.add_argument("--batch_size", type=int, default=2)
    p.add_argument("--accum_steps", type=int, default=8)
    p.add_argument("--epochs", type=int, default=60)
    p.add_argument("--patience", type=int, default=8)
    p.add_argument("--min_delta", type=float, default=1e-3)
    p.add_argument("--warmup_steps", type=int, default=5000)
    p.add_argument("--reverse_complement", action="store_true", default=True)
    p.add_argument("--jitter_bp", type=int, default=3)

    # === generic dual-head flags (optional) === # untested
    p.add_argument("--dual_head", action="store_true", default=False,
                   help="Enable dual-head mode with a shared trunk (base + new heads)")
    p.add_argument("--base_ckpt", type=str, default=None,
                   help="Path to base fine-tuned checkpoint (required if --dual_head)")
    p.add_argument("--num_tracks_base", type=int, default=176,
                   help="Output channels for the base head (matches base TFRecords)")
    p.add_argument("--num_tracks_new", type=int, default=1,
                   help="Output channels for the new head (matches new TFRecords)")
    p.add_argument("--active_head", type=str, default="new", choices=["base", "new"],
                   help="Which head to train/validate against (controls TFRecord target shape)")
    p.add_argument("--freeze_base_head", action="store_true", default=True,
                   help="Freeze the base head during training (recommended)")
    p.add_argument("--freeze_trunk", action="store_true", default=False,
                   help="Freeze the Enformer trunk (use if training only the new head/adapters)")
    p.add_argument("--init_trunk_from_ckpt", type=str, default=None,
                   help="Optional checkpoint to initialize ONLY the Enformer trunk from "
                       "(e.g. Ath-finetuned checkpoint). Head weights are ignored.")

    return p.parse_args()

args = get_args()

# ------------- perf toggles -------------
torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True

dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
if not torch.cuda.is_available():
    print("[ERROR] CUDA is not available.")
else:
    print("[INFO] CUDA available on", torch.cuda.get_device_name(0))

print("[INFO] Loading Enformer...")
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
                # sequence -> one-hot A,C,G,T (drop N)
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


# Load checkpoint (athaliana)

def load_trunk_only_from_ckpt(single_head_model: nn.Module, ckpt_path: str):
    """
    Load ONLY trunk weights from a prior checkpoint into a new single-head model.
    This is for: Ath-initialized trunk + brand-new Aly head.

    Supported source key styles:
      - enformer.*
      - head.enformer.*
      - trunk.*
      - base.enformer.*
      - new.enformer.*

    Target populated:
      - head.enformer.*   (inside SingleHeadModel -> HeadAdapterWrapper -> enformer)
    """
    print(f"[CKPT] Loading trunk-only init from: {ckpt_path}")

    sd_raw = torch.load(ckpt_path, map_location="cpu")
    sd = sd_raw.get("state_dict", sd_raw) if isinstance(sd_raw, dict) else sd_raw
    if not isinstance(sd, dict):
        raise ValueError(f"Unexpected checkpoint format at {ckpt_path}")

    # strip optional module. prefix
    src = {
        (k[7:] if k.startswith("module.") else k): v
        for k, v in sd.items()
        if isinstance(v, torch.Tensor)
    }

    src_trunk = {}

    for k, v in src.items():
        if k.startswith("head.enformer."):
            src_trunk[k[len("head.enformer."):]] = v
        elif k.startswith("enformer."):
            src_trunk[k[len("enformer."):]] = v
        elif k.startswith("trunk."):
            src_trunk[k[len("trunk."):]] = v
        elif k.startswith("base.enformer."):
            src_trunk[k[len("base.enformer."):]] = v
        elif k.startswith("new.enformer."):
            src_trunk[k[len("new.enformer."):]] = v

    if not src_trunk:
        raise ValueError(f"No trunk weights found in checkpoint: {ckpt_path}")

    target_sd = single_head_model.state_dict()
    remapped = {}

    # In SingleHeadModel, the trunk lives under: head.enformer.*
    filled = 0
    for tk in target_sd.keys():
        if tk.startswith("head.enformer."):
            suf = tk[len("head.enformer."):]
            if suf in src_trunk and target_sd[tk].shape == src_trunk[suf].shape:
                remapped[tk] = src_trunk[suf]
                filled += 1

    print(f"[CKPT] trunk-only remapped params: {filled}")

    missing, unexpected = single_head_model.load_state_dict(remapped, strict=False)
    print("[CKPT] missing:", missing if missing else "(none)")
    print("[CKPT] unexpected:", unexpected if unexpected else "(none)")


# ---------- models ----------
class SingleHeadModel(nn.Module):
    """Original behavior: one HeadAdapterWrapper with its own head."""
    def __init__(self, enformer, num_tracks):
        super().__init__()
        self.head = HeadAdapterWrapper(
            enformer=enformer,
            num_tracks=num_tracks,
            post_transformer_embed=False,
        )
    def forward(self, x):
        return self.head(x)

class DualHeadModel(nn.Module):
    """
    Dual-head with a shared Enformer trunk instance.
    Two HeadAdapterWrappers each attach an output head to the SAME trunk.
    NOTE: this relies on the underlying wrapper not re-registering the trunk as a new module.
    """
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
    """
    Load a single-head checkpoint into DualHeadModel by mapping to the model's actual target keys.

    Sources handled (with optional 'module.' prefix):
      - 'enformer.*'                     -> trunk
      - 'head.enformer.*'                -> trunk
      - 'head.*' (except 'head.enformer') -> base head
      - 'to_tracks.*' (top-level)        -> base head
      - 'head.to_tracks.*'               -> base head
      - 'head.head.*'                    -> base head

    Targets populated:
      - 'trunk.*' + aliases 'base.enformer.*' and 'new.enformer.*'
      - 'base.<suffix-from-head-or-to_tracks>'
    """
    sd_raw = torch.load(ckpt_path, map_location="cpu")
    sd = sd_raw.get("state_dict", sd_raw) if isinstance(sd_raw, dict) else sd_raw
    if not isinstance(sd, dict):
        raise ValueError(f"Unexpected checkpoint format at {ckpt_path}")

    # strip DP/Lightning prefix; keep tensors only
    src = { (k[7:] if k.startswith("module.") else k): v
            for k, v in sd.items() if isinstance(v, torch.Tensor) }

    # Build lookups by suffix
    src_trunk, src_head = {}, {}

    for k, v in src.items():
        # trunk
        if k.startswith("head.enformer."):
            src_trunk[k[len("head.enformer."):]] = v
            continue
        if k.startswith("enformer."):
            src_trunk[k[len("enformer."):]] = v
            continue

        # head (several styles)
        if k.startswith("head.enformer."):
            continue  # already handled as trunk
        if k.startswith("head.to_tracks."):
            src_head[k[len("head."):]] = v                      # suffix 'to_tracks.*'
            continue
        if k.startswith("to_tracks."):
            src_head[k] = v                                     # suffix 'to_tracks.*'
            continue
        if k.startswith("head.head."):
            src_head[k[len("head."):]] = v                      # suffix 'head.*'
            continue
        if k.startswith("head.") and not k.startswith("head.enformer."):
            src_head[k[len("head."):]] = v                      # generic head.*
            continue
        # ignore everything else

    # Walk model targets and populate from lookups
    target_keys = list(model.state_dict().keys())
    remapped = {}
    filled = {"trunk":0, "base.enf":0, "new.enf":0, "base.headlike":0}

    for tk in target_keys:
        if tk.startswith("trunk."):
            suf = tk[len("trunk."):]
            if suf in src_trunk:
                remapped[tk] = src_trunk[suf]; filled["trunk"] += 1
            continue
        if tk.startswith("base.enformer."):
            suf = tk[len("base.enformer."):]
            if suf in src_trunk:
                remapped[tk] = src_trunk[suf]; filled["base.enf"] += 1
            continue
        if tk.startswith("new.enformer."):
            suf = tk[len("new.enformer."):]
            if suf in src_trunk:
                remapped[tk] = src_trunk[suf]; filled["new.enf"] += 1
            continue
        if tk.startswith("base."):
            suf = tk[len("base."):]  # e.g. 'to_tracks.0.weight' or 'head.weight'
            wrote = False
            if suf in src_head:
                remapped[tk] = src_head[suf]; wrote = True
            elif suf.startswith("head.") and suf[len("head."):] in src_head:
                remapped[tk] = src_head[suf[len("head."):]]; wrote = True
            if wrote:
                filled["base.headlike"] += 1
            continue

    print(f"[CKPT] compat remap (target-driven): trunk={filled['trunk']}, base.enf={filled['base.enf']}, "
          f"new.enf={filled['new.enf']}, base.headlike={filled['base.headlike']}, total_out={len(remapped)}")

    missing, unexpected = model.load_state_dict(remapped, strict=False)
    print("[CKPT] missing:", missing if missing else "(none)")
    print("[CKPT] unexpected:", unexpected if unexpected else "(none)")

    # sanity: alias tensors share storage with trunk
    try:
        t = model.trunk.stem[0].weight
        b = model.base.enformer.stem[0].weight
        n = model.new.enformer.stem[0].weight
        print("[CKPT] alias ptrs equal:", t.data_ptr()==b.data_ptr(), t.data_ptr()==n.data_ptr())
    except Exception:
        pass

# ---------- build model ----------
dual_mode = bool(args.dual_head)

if not dual_mode:
    model = SingleHeadModel(enformer, num_tracks=args.num_tracks).to(dev)
    eff_tracks = args.num_tracks
    print("[MODE] Single-head (legacy-compatible)")

    if args.init_trunk_from_ckpt:
        load_trunk_only_from_ckpt(model, args.init_trunk_from_ckpt)
else:
    if not args.base_ckpt:
        raise SystemExit("--dual_head requires --base_ckpt (path to base checkpoint)")
    model = DualHeadModel(enformer, args.num_tracks_base, args.num_tracks_new).to(dev)
    eff_tracks = args.num_tracks_base if args.active_head == "base" else args.num_tracks_new
    print(f"[MODE] Dual-head (shared trunk). Active head: {args.active_head}")

    # Load base checkpoint (trunk + base head) with compatibility remap
    print(f"[CKPT] Loading base checkpoint: {args.base_ckpt}")
    load_base_ckpt_compat(model, args.base_ckpt)

    # Freeze base head if requested
    if args.freeze_base_head:
        set_requires_grad(model.base, False)
        set_requires_grad(model.trunk, True)  # keep trunk trainable unless frozen below

    # Optionally freeze trunk
    if args.freeze_trunk:
        set_requires_grad(model.trunk, False)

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
print("[INFO] Loading TFRecords...")
train_tfrecords = sorted(glob.glob(args.train_glob))
valid_tfrecords = sorted(glob.glob(args.valid_glob)) or [args.valid_glob]

save_path = args.save_path
if save_path == "fine_tuned_enformer.pth":
    subset_dir = Path(train_tfrecords[0]).parent.parent if train_tfrecords else Path(valid_tfrecords[0]).parent.parent
    save_path = str(subset_dir / f"{subset_dir.name}_finetuned_enformer.pth")
print(f"[INFO] Checkpoint will be saved to: {save_path}")

train_dataset = EnformerTFRecordDataset(
    train_tfrecords, tfrecord_description, num_tracks=eff_tracks,
    reverse_complement=args.reverse_complement, jitter_bp=args.jitter_bp
)
valid_dataset = EnformerTFRecordDataset(
    valid_tfrecords, tfrecord_description, num_tracks=eff_tracks,
    reverse_complement=False, jitter_bp=0
)

train_loader = DataLoader(train_dataset, batch_size=args.batch_size, pin_memory=True)
valid_loader = DataLoader(valid_dataset, batch_size=args.batch_size, pin_memory=True)
print(f"[INFO] Micro-batch {args.batch_size} × accum {args.accum_steps} = effective {args.batch_size*args.accum_steps}")

# ---------- sanity forward ----------
seq0, tgt0 = next(iter(train_loader))
print("[DEBUG] batch shapes:", tuple(seq0.shape), tuple(tgt0.shape))
seq0 = seq0.to(dev); tgt0 = tgt0.to(dev)
amp_ctx = autocast(device_type="cuda") if dev.type == "cuda" else nullcontext()
with torch.no_grad():
    with amp_ctx:
        pred0 = model(seq0) if not dual_mode else model(seq0, head=args.active_head)
print("[DEBUG] pred shape:", tuple(pred0.shape))
del pred0, seq0, tgt0
if dev.type == "cuda":
    torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats()

# ---------- opt/loss/sched ----------
base_lr = 2e-4
params = (p for p in model.parameters() if p.requires_grad) if dual_mode else model.parameters()
optimizer = optim.Adam(params, lr=base_lr, betas=(0.9, 0.999), eps=1e-8)
scaler = GradScaler(device="cuda") if dev.type == "cuda" else None
#poisson = nn.PoissonNLLLoss(log_input=False, full=True, eps=1e-8)
poisson = nn.PoissonNLLLoss(log_input=False, full=False, eps=1e-8)

global_step = 0
warmup = torch.optim.lr_scheduler.LambdaLR(optimizer, lr_lambda=lambda s: min(1.0, s / max(1, args.warmup_steps)))
plateau = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode="min", factor=0.5, patience=2, min_lr=1e-6)

# ---------- training ----------
print("[INFO] Starting training...")
best_val = float("inf"); patience_ctr = 0

for epoch in range(args.epochs):
    # train
    model.train()
    if dual_mode and args.freeze_base_head:
        model.base.eval()  # keep base head frozen/stable

    tr_loss, seen = 0.0, 0
    optimizer.zero_grad(set_to_none=True)

    for step, (seq, target) in enumerate(train_loader, start=1):
        seq = seq.to(dev, non_blocking=True)
        target = target.to(dev, non_blocking=True)
        try:
            with (autocast(device_type="cuda") if dev.type == "cuda" else nullcontext()):
                pred = model(seq) if not dual_mode else model(seq, head=args.active_head)
                #loss = poisson(pred.float().clamp_min(1e-8), target.float())
                raw = pred.float()
                rate = torch.nn.functional.softplus(raw) + 1e-8
                loss = poisson(rate, target.float())

            if torch.isnan(loss) or torch.isinf(loss):
                print("[WARN] NaN/Inf batch skipped"); continue

            if scaler: scaler.scale(loss/args.accum_steps).backward()
            else:      (loss/args.accum_steps).backward()

            if step % args.accum_steps == 0:
                if scaler: scaler.unscale_(optimizer)
                torch.nn.utils.clip_grad_norm_(model.parameters(), 0.2)
                if scaler: scaler.step(optimizer); scaler.update()
                else:      optimizer.step()
                optimizer.zero_grad(set_to_none=True)
                global_step += 1
                if global_step <= args.warmup_steps: warmup.step()

        except RuntimeError as e:
            if "CUDA out of memory" in str(e):
                print("[OOM] skipping batch")
                if dev.type == "cuda": torch.cuda.empty_cache()
                optimizer.zero_grad(set_to_none=True)
                continue
            raise

        tr_loss += loss.item(); seen += 1
        if seen % 10 == 0:
            print(f"[Train] epoch {epoch+1} step {seen} loss {loss.item():.4f}")

    avg_tr = tr_loss / max(1, seen)
    print(f"[Train] Epoch {epoch+1} avg: {avg_tr:.4f}")

    # valid
    model.eval()
    va_loss, vseen = 0.0, 0
    with torch.no_grad():
        for seq, target in valid_loader:
            seq = seq.to(dev, non_blocking=True)
            target = target.to(dev, non_blocking=True)
            with (autocast(device_type="cuda") if dev.type == "cuda" else nullcontext()):
                pred = model(seq) if not dual_mode else model(seq, head=args.active_head)
            #l = poisson(pred.float().clamp_min(1e-8), target.float())
            raw = pred.float()
            rate = torch.nn.functional.softplus(raw) + 1e-8
            l = poisson(rate, target.float())
            if torch.isnan(l) or torch.isinf(l): continue
            va_loss += l.item(); vseen += 1

    avg_va = va_loss / max(1, vseen)
    print(f"[Valid] Epoch {epoch+1} avg: {avg_va:.4f}")

    if global_step >= args.warmup_steps:
        prev = optimizer.param_groups[0]["lr"]
        plateau.step(avg_va)
        now = optimizer.param_groups[0]["lr"]
        if now < prev:
            print(f"[LR] plateau: {prev:g} -> {now:g} (val {avg_va:.6f})")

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

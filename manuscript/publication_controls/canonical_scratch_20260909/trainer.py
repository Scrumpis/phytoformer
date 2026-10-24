#!/usr/bin/env python3
import glob
import random
from contextlib import nullcontext
import argparse  # <-- added
from pathlib import Path  # <-- added

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from enformer_pytorch.finetune import HeadAdapterWrapper
from tfrecord.torch.dataset import TFRecordDataset as TFRecordTorchDataset
from torch.amp import autocast, GradScaler
from torch.utils.data import DataLoader, IterableDataset
from training_utils import AccumulationState, require_cuda, rescale_gradients
from control import (BASE, DATA, construct_base, initialization_proof,
                     prohibit_learned_loads, verify_sources, verify_data, write_json, require)
from diagnostics import Recorder, save_torch_atomic

# --- minimal CLI (extended) ---
def get_args(argv=None):
    p = argparse.ArgumentParser(description="Fine-tune Enformer on prebuilt per-subset TFRecords")
    p.add_argument("--train_glob", type=str, required=False,
                   default="/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets/tfrecords/train-*.tfr")
    p.add_argument("--valid_glob", type=str, required=False,
                   default="/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets/tfrecords/valid-0.tfr")
    p.add_argument("--num_tracks", type=int, default=176,
                   help="Number of target columns baked into these TFRecords")
    p.add_argument("--save_path", type=str, default="fine_tuned_enformer.pth")
    p.add_argument(
        "--base_model",
        type=str,
        default="EleutherAI/enformer-official-rough",
        help="Hugging Face model identifier or pinned local snapshot directory",
    )
    p.add_argument("--seed", type=int, default=42, help="Python/NumPy/PyTorch RNG seed")
    # ---- added knobs ----
    p.add_argument("--batch_size", type=int, default=2)
    p.add_argument("--accum_steps", type=int, default=8)
    p.add_argument("--epochs", type=int, default=60)
    p.add_argument("--patience", type=int, default=8)
    p.add_argument("--min_delta", type=float, default=1e-3)
    p.add_argument("--warmup_steps", type=int, default=5000)
    p.add_argument("--reverse_complement", action="store_true", default=True)
    p.add_argument("--jitter_bp", type=int, default=3)
    p.add_argument('--initialization', choices=('random', 'pretrained'), required=True)
    p.add_argument('--learning-rate', type=float, choices=(2e-4, 1e-4), required=True)
    p.add_argument('--run-dir', type=Path, required=True)
    return p.parse_args(argv)

args = get_args()
# ---------------------------
verify_sources()
require(args.base_model == str(BASE), 'Pinned local snapshot required')
require(args.train_glob == str(DATA/'tfrecords/train-*.tfr') and
        args.valid_glob == str(DATA/'tfrecords/valid-*.tfr'), 'Canonical train/validation paths required')
require((args.num_tracks,args.seed,args.batch_size,args.accum_steps,args.epochs,
         args.patience,args.min_delta,args.warmup_steps,args.jitter_bp) ==
        (176,42,2,8,150,8,.001,625,3), 'Frozen experiment configuration mismatch')
require(args.save_path == str(args.run_dir/'best_model.pth') and
        (args.run_dir/'config.json').is_file() and not Path(args.save_path).exists(),
        'Use isolated launcher; refuse checkpoint collision')
write_json(args.run_dir/'dataset_verification.json', verify_data())
load_guard = prohibit_learned_loads() if args.initialization == 'random' else nullcontext()
load_guard.__enter__()  # remains active for the entire random training process

random.seed(args.seed)
np.random.seed(args.seed)
torch.manual_seed(args.seed)
if torch.cuda.is_available():
    torch.cuda.manual_seed_all(args.seed)
print(f"[INFO] RNG seed: {args.seed}")
print(
    "[INFO] Deterministic algorithms are not forced; CUDA kernels and TF32 "
    "may remain nondeterministic."
)

# Mixed-precision + cuDNN/TF32 stability/perf toggles
torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True

# === Parameters ===
sequence_length = 196_608
target_length = 896
num_tracks = args.num_tracks  # <-- was 176

# Micro-batch and accumulation → effective batch = batch_size * accum_steps
batch_size = args.batch_size          # <-- from args
accum_steps = args.accum_steps        # <-- from args

epochs = args.epochs                  # <-- from args
patience = args.patience              # <-- from args
min_delta = args.min_delta            # <-- from args

reverse_complement_aug = args.reverse_complement  # <-- from args
JITTER_BP = args.jitter_bp                        # <-- from args
warmup_steps = args.warmup_steps                  # <-- from args
save_path = args.save_path

# === Device check ===
require_cuda(torch.cuda.is_available())
dev = torch.device("cuda")
print("[INFO] CUDA is available.")
print(f"[INFO] Using device: {dev}")
print(f"[INFO] Device count: {torch.cuda.device_count()}")
print(f"[INFO] Device name: {torch.cuda.get_device_name(0)}")
print(f"[INFO] Micro-batch size: {batch_size}, Accum steps: {accum_steps}, "
      f"Effective batch: {batch_size * accum_steps}")

# === Load Enformer ===
print("[INFO] Loading Enformer model...")
print(f"[INFO] Base model: {args.base_model}")
enformer = construct_base(args.initialization, args.base_model)

# --- Robust gradient checkpointing enable (best-effort) ---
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

# === Wrap for fine-tuning ===
model = HeadAdapterWrapper(
    enformer=enformer,
    num_tracks=num_tracks,
    post_transformer_embed=False,
    output_activation=nn.Softplus(),
)
proof = initialization_proof(model, args.initialization, args.seed)
if args.initialization == 'random':
    import json
    from control import ROOT
    expected = json.loads((ROOT/'preflight_results/results.json').read_text())['proofs'][0]
    require(proof['initial_model_state_sha256'] == expected['initial_model_state_sha256'],
            'Random initial state differs from passed seed42 CPU preflight')
write_json(args.run_dir/'initialization_proof.json', proof)
model = model.to(dev)

toggled = enable_grad_checkpointing(model)
if toggled > 0:
    print(f"[INFO] Gradient checkpointing enabled on {toggled} submodule(s).")
else:
    print("[INFO] No checkpointable submodules found (safe to ignore).")

# === Define feature description for tfrecord.torch ===
tfrecord_description = {
    "sequence": "byte",
    "target": "byte",
}

# === Custom PyTorch TFRecord Dataset ===
class EnformerTFRecordDataset(IterableDataset):
    def __init__(self, tfrecord_paths, description, reverse_complement=False, jitter_bp=0):
        if isinstance(tfrecord_paths, str):
            tfrecord_paths = [tfrecord_paths]
        self.paths = tfrecord_paths
        self.description = description
        self.reverse_complement = reverse_complement
        self.jitter_bp = int(jitter_bp) if jitter_bp is not None else 0

    def __iter__(self):
        for path in self.paths:
            ds = TFRecordTorchDataset(
                path,
                index_path=None,
                description=self.description,
                compression_type="gzip",
            )
            for ex in ds:
                # sequence -> one-hot (A,C,G,T; drop N)
                seq_codes = np.frombuffer(ex["sequence"], dtype=np.uint8)
                seq = torch.from_numpy(seq_codes.astype(np.int64))
                seq_onehot = torch.nn.functional.one_hot(seq, num_classes=5).float()[:, :4]

                buf = ex["target"]
                nbytes = len(buf)
                if nbytes % (2 * num_tracks) == 0:
                    bins = nbytes // (2 * num_tracks)
                    tgt = np.frombuffer(buf, dtype=np.float16).astype(np.float32, copy=False)
                elif nbytes % (4 * num_tracks) == 0:
                    bins = nbytes // (4 * num_tracks)
                    tgt = np.frombuffer(buf, dtype=np.float32)
                else:
                    raise ValueError(
                        f"Unrecognized target buffer size: {nbytes} bytes for {num_tracks} tracks"
                    )
                target = torch.from_numpy(tgt.reshape(bins, num_tracks))

                # reverse complement augmentation
                if self.reverse_complement and random.random() < 0.5:
                    seq_onehot = torch.flip(seq_onehot, dims=[0])   # reverse positions
                    seq_onehot = seq_onehot[:, [3, 2, 1, 0]]        # complement channels
                    target = torch.flip(target, dims=[0])

                # tiny positional jitter up to ±JITTER_BP bp (sequence only)
                if self.jitter_bp > 0:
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

# === Load Data ===
print("[INFO] Loading datasets...")
train_tfrecords = sorted(glob.glob(args.train_glob))
_vg = glob.glob(args.valid_glob)
valid_tfrecords = sorted(_vg) if _vg else [args.valid_glob]

# --- auto-derive save path from subset dir iff user didn't override (existing behavior) ---
if args.save_path == "fine_tuned_enformer.pth":
    subset_dir = None
    if len(train_tfrecords) > 0:
        subset_dir = Path(train_tfrecords[0]).parent.parent
    elif len(valid_tfrecords) > 0:
        subset_dir = Path(valid_tfrecords[0]).parent.parent
    else:
        subset_dir = Path(".")
    stem = subset_dir.name
    save_path = str(subset_dir / f"{stem}_finetuned_enformer.pth")
print(f"[INFO] Checkpoint will be saved to: {save_path}")
# ---------------------------------------------------------

train_dataset = EnformerTFRecordDataset(
    train_tfrecords, tfrecord_description, reverse_complement=reverse_complement_aug, jitter_bp=JITTER_BP
)
valid_dataset = EnformerTFRecordDataset(
    valid_tfrecords, tfrecord_description, reverse_complement=False, jitter_bp=0
)

train_loader = DataLoader(
    train_dataset,
    batch_size=batch_size,
    pin_memory=True,
    num_workers=0,
)

valid_loader = DataLoader(
    valid_dataset,
    batch_size=batch_size,
    pin_memory=True,
    num_workers=0,
)

# === Sanity check one batch; free tensors to avoid silent OOMs ===
seq0, tgt0 = next(iter(train_loader))
print("[DEBUG] batch shapes:", tuple(seq0.shape), tuple(tgt0.shape))
seq0 = seq0.to(dev); tgt0 = tgt0.to(dev)
amp_ctx = autocast(device_type="cuda") if dev.type == "cuda" else nullcontext()
with torch.no_grad():
    with amp_ctx:
        pred0 = model(seq0)
print("[DEBUG] pred shape:", tuple(pred0.shape))
del pred0, seq0, tgt0
if dev.type == "cuda":
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()

# === Optimizer, Schedulers, Loss ===
base_lr = args.learning_rate
optimizer = optim.Adam(model.parameters(), lr=base_lr, betas=(0.9, 0.999), eps=1e-8)
scaler = GradScaler(device="cuda") if dev.type == "cuda" else None
recorder = Recorder(args.run_dir, optimizer)
poisson = nn.PoissonNLLLoss(log_input=False, full=True, eps=1e-8)

# Warmup (optimizer-step based), then ReduceLROnPlateau on validation loss
global_step = 0
warmup = torch.optim.lr_scheduler.LambdaLR(
    optimizer, lr_lambda=lambda s: min(1.0, s / max(1, warmup_steps))
)
plateau = torch.optim.lr_scheduler.ReduceLROnPlateau(
    optimizer, mode="min", factor=0.5, patience=2, min_lr=1e-6
)

# === Training Loop ===
print("[INFO] Starting training loop...")
best_val_loss = float("inf")
early_stop_counter = 0

def perform_optimizer_update(accumulation):
    """Step once using the mean gradient of the successful accumulated batches."""
    if not accumulation.has_gradients:
        return
    if scaler is not None:
        scaler.unscale_(optimizer)
    correction = accumulation.gradient_scale_correction
    if correction != 1:
        rescale_gradients(model.parameters(), correction)
    torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=0.2)
    before = recorder.actual_steps
    scale_before = scaler.get_scale()
    if scaler is None:
        optimizer.step()
    else:
        scaler.step(optimizer)
        scaler.update()
    optimizer.zero_grad(set_to_none=True)
    accumulation.reset()
    recorder.boundary(before, scale_before, scaler.get_scale(),
                      optimizer.param_groups[0]['lr'], epoch+1)


for epoch in range(epochs):
    # -------- Train --------
    model.train()
    train_loss = 0.0
    step_count = 0
    accumulation = AccumulationState(args.accum_steps)

    optimizer.zero_grad(set_to_none=True)

    for seq, target in train_loader:
        seq = seq.to(dev, non_blocking=True)
        target = target.to(dev, non_blocking=True)

        try:
            with (autocast(device_type="cuda") if dev.type == "cuda" else nullcontext()):
                pred = model(seq)  # predictions, not loss

            # loss in fp32 for numerical stability
            loss = poisson(pred.float().clamp_min(1e-8), target.float())

            if torch.isnan(loss) or torch.isinf(loss):
                print("[WARN] Skipping NaN/Inf batch in training")
                recorder.nonfinite('train',epoch+1)
                continue
            recorder.consecutive_nonfinite = 0

            if scaler is None:
                (loss / args.accum_steps).backward()
            else:
                scaler.scale(loss / args.accum_steps).backward()

            # Count only batches that successfully contributed gradients.
            if accumulation.add(seq.shape[0]):
                perform_optimizer_update(accumulation)
                global_step += 1
                if global_step <= args.warmup_steps:
                    warmup.step()

        except RuntimeError as e:
            if "CUDA out of memory" in str(e):
                recorder.oom += 1
                recorder.event(event='oom',epoch=epoch+1)
                if recorder.oom >= 8:
                    raise RuntimeError('Repeated OOM: stopping after eight OOM batches') from e
                print("[OOM] Clearing cache, skipping batch")
                if dev.type == "cuda":
                    torch.cuda.empty_cache()
                optimizer.zero_grad(set_to_none=True)
                accumulation.reset()
                continue
            else:
                raise

        train_loss += loss.item()
        step_count += 1

        if step_count % 10 == 0:
            print(f"[Train] Epoch {epoch + 1}, Step {step_count}, Batch Loss: {loss.item():.4f}")

    # Do not discard a final partial group. Its gradients were accumulated as
    # loss/accum_steps, so perform_optimizer_update rescales them to their
    # actual mean using accum_steps/accumulated_batches before stepping.
    if accumulation.has_gradients:
        perform_optimizer_update(accumulation)
        global_step += 1
        if global_step <= args.warmup_steps:
            warmup.step()

    avg_train_loss = train_loss / max(1, step_count)
    print(f"[Train] Epoch {epoch + 1} - Avg Loss: {avg_train_loss:.4f}")

    # -------- Valid --------
    model.eval()
    val_loss = 0.0
    val_step = 0
    with torch.no_grad():
        for seq, target in valid_loader:
            seq = seq.to(dev, non_blocking=True)
            target = target.to(dev, non_blocking=True)
            with (autocast(device_type="cuda") if dev.type == "cuda" else nullcontext()):
                pred = model(seq)
            batch_loss = poisson(pred.float().clamp_min(1e-8), target.float())
            if torch.isnan(batch_loss) or torch.isinf(batch_loss):
                print("[WARN] Skipping NaN/Inf batch in validation")
                recorder.nonfinite('valid',epoch+1)
                continue
            val_loss += batch_loss.item()
            val_step += 1

    avg_val_loss = val_loss / max(1, val_step)
    print(f"[Valid] Epoch {epoch + 1} - Avg Loss: {avg_val_loss:.4f}")
    require(val_step == 23, 'Validation must contain all 46 windows')

    # Plateau LR after warmup
    if global_step >= args.warmup_steps:
        prev_lr = optimizer.param_groups[0]["lr"]
        plateau.step(avg_val_loss)
        new_lr = optimizer.param_groups[0]["lr"]
        if new_lr < prev_lr:
            print(f"[LR] ReduceLROnPlateau: {prev_lr:g} -> {new_lr:g} (val={avg_val_loss:.6f})")

    # Early stopping with min_delta
    improved = (best_val_loss - avg_val_loss) > args.min_delta
    if (best_val_loss - avg_val_loss) > args.min_delta:
        best_val_loss = avg_val_loss
        early_stop_counter = 0
        print("[INFO] New best model found. Saving...")
        save_torch_atomic(model.state_dict(), save_path)
    else:
        early_stop_counter += 1
        print(f"[INFO] No significant improvement. Early stop counter: {early_stop_counter}/{patience}")
    recorder.epoch(epoch+1,avg_train_loss,avg_val_loss,step_count,val_step,
                   best_val_loss,early_stop_counter,model,optimizer,scaler,warmup,plateau,
                   improved,args.initialization)
    if early_stop_counter >= patience:
        print("[INFO] Early stopping triggered.")
        break

print("[INFO] Training complete. Best model saved to:", save_path)
recorder.finish(epoch+1,best_val_loss,'early_stopping' if early_stop_counter >= patience else 'maximum_epochs')

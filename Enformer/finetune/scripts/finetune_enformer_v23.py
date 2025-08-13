#!/usr/bin/env python3
import argparse
import glob
import os
import random
from contextlib import nullcontext

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from enformer_pytorch import from_pretrained
from enformer_pytorch.finetune import HeadAdapterWrapper
from tfrecord.torch.dataset import TFRecordDataset as TFRecordTorchDataset
from torch.amp import autocast, GradScaler
from torch.utils.data import DataLoader, IterableDataset

# Mixed-precision + cuDNN/TF32 stability/perf toggles
torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True


# ---------------------------
# Data pipeline
# ---------------------------
def build_datasets(jitter_bp, reverse_complement_aug, num_tracks):
    tfrecord_description = {"sequence": "byte", "target": "byte"}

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

                    # tiny positional jitter up to ±jitter_bp bp (sequence only)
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

    # Hardcoded paths from your setup; adjust if needed or expose as flags
    train_tfrecords = sorted(
        glob.glob(
            "/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets/tfrecords/train-*.tfr"
        )
    )
    valid_tfrecords = [
        "/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets/tfrecords/valid-0.tfr"
    ]

    train_dataset = EnformerTFRecordDataset(
        train_tfrecords, tfrecord_description, reverse_complement=reverse_complement_aug, jitter_bp=jitter_bp
    )
    valid_dataset = EnformerTFRecordDataset(
        valid_tfrecords, tfrecord_description, reverse_complement=False, jitter_bp=0
    )
    return train_dataset, valid_dataset


def build_model(num_tracks, device):
    print("[INFO] Loading Enformer model...")
    enformer = from_pretrained("EleutherAI/enformer-official-rough")

    # Gradient checkpointing
    if hasattr(enformer, "enformer") and hasattr(enformer.enformer, "transformer"):
        for block in enformer.enformer.transformer.layers:
            block.gradient_checkpointing = True
        print("[INFO] Gradient checkpointing enabled.")
    else:
        print("[WARNING] Could not locate transformer block for checkpointing.")

    model = HeadAdapterWrapper(
        enformer=enformer,
        num_tracks=num_tracks,
        post_transformer_embed=False,
    ).to(device)
    return model


# ---------------------------
# Training utilities
# ---------------------------
def make_schedulers(optimizer, warmup_steps):
    def warmup_lambda(step):
        return min(1.0, step / max(1, warmup_steps))

    warmup_sched = optim.lr_scheduler.LambdaLR(optimizer, lr_lambda=warmup_lambda)
    plateau_sched = optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode="min", factor=0.5, patience=2, cooldown=0, min_lr=1e-6
    )
    return warmup_sched, plateau_sched


def train_one_run(
    model,
    train_loader,
    valid_loader,
    device,
    *,
    base_lr=2e-4,
    epochs=60,
    patience=8,
    min_delta=1e-3,
    warmup_steps=5000,
    accum_steps=8,
    save_path="fine_tuned_enformer.pth",
    verbose_prefix="",
):
    scaler = GradScaler(device="cuda") if device.type == "cuda" else None
    poisson = nn.PoissonNLLLoss(log_input=False, full=True, eps=1e-8)

    optimizer = optim.Adam(model.parameters(), lr=base_lr, betas=(0.9, 0.999), eps=1e-8)
    warmup_sched, plateau_sched = make_schedulers(optimizer, warmup_steps)
    global_step = 0

    amp_ctx = autocast(device_type="cuda") if device.type == "cuda" else nullcontext()

    print(f"{verbose_prefix}[INFO] Starting training: lr={base_lr:g}, epochs={epochs}, "
          f"accum_steps={accum_steps}, patience={patience}, min_delta={min_delta}")

    best_val_loss = float("inf")
    early_stop_counter = 0

    for epoch in range(epochs):
        # ---------------- Train ----------------
        model.train()
        train_loss = 0.0
        step_count = 0

        optimizer.zero_grad(set_to_none=True)

        for step, (seq, target) in enumerate(train_loader, start=1):
            seq = seq.to(device, non_blocking=True)
            target = target.to(device, non_blocking=True)

            try:
                with amp_ctx:
                    pred = model(seq)

                # loss in fp32 for numerical stability
                loss = poisson(pred.float().clamp_min(1e-8), target.float())

                if torch.isnan(loss) or torch.isinf(loss):
                    print(f"{verbose_prefix}[WARN] Skipping NaN/Inf batch in training")
                    continue

                if scaler is None:
                    (loss / accum_steps).backward()
                else:
                    scaler.scale(loss / accum_steps).backward()

                # update every accum_steps
                if step % accum_steps == 0:
                    if scaler is not None:
                        scaler.unscale_(optimizer)
                    torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=0.2)
                    if scaler is None:
                        optimizer.step()
                    else:
                        scaler.step(optimizer)
                        scaler.update()
                    optimizer.zero_grad(set_to_none=True)

                    # step warmup on each optimizer step
                    global_step += 1
                    if global_step <= warmup_steps:
                        warmup_sched.step()

            except RuntimeError as e:
                if "CUDA out of memory" in str(e):
                    print(f"{verbose_prefix}[OOM] Caught CUDA OOM — clearing cache, skipping batch")
                    if device.type == "cuda":
                        torch.cuda.empty_cache()
                    optimizer.zero_grad(set_to_none=True)
                    continue
                else:
                    raise

            train_loss += loss.item()
            step_count += 1

            if step_count % 10 == 0:
                print(f"{verbose_prefix}[Train] Epoch {epoch + 1}, Step {step_count}, "
                      f"Batch Loss: {loss.item():.4f}")

        avg_train_loss = train_loss / max(1, step_count)
        print(f"{verbose_prefix}[Train] Epoch {epoch + 1} - Avg Loss: {avg_train_loss:.4f}")

        # ---------------- Valid ----------------
        model.eval()
        val_loss = 0.0
        val_step = 0
        with torch.no_grad():
            for seq, target in valid_loader:
                seq = seq.to(device, non_blocking=True)
                target = target.to(device, non_blocking=True)
                with amp_ctx:
                    pred = model(seq)
                batch_loss = poisson(pred.float().clamp_min(1e-8), target.float())
                if torch.isnan(batch_loss) or torch.isinf(batch_loss):
                    print(f"{verbose_prefix}[WARN] Skipping NaN/Inf batch in validation")
                    continue
                val_loss += batch_loss.item()
                val_step += 1

        avg_val_loss = val_loss / max(1, val_step)
        print(f"{verbose_prefix}[Valid] Epoch {epoch + 1} - Avg Loss: {avg_val_loss:.4f}")

        # plateau LR after warmup, with explicit print on LR change
        if global_step >= warmup_steps:
            prev_lr = optimizer.param_groups[0]["lr"]
            plateau_sched.step(avg_val_loss)
            new_lr = optimizer.param_groups[0]["lr"]
            if new_lr < prev_lr:
                print(f"{verbose_prefix}[LR] ReduceLROnPlateau: {prev_lr:g} → {new_lr:g} (val={avg_val_loss:.6f})")

        # Early stopping with min_delta
        if (best_val_loss - avg_val_loss) > min_delta:
            best_val_loss = avg_val_loss
            early_stop_counter = 0
            print(f"{verbose_prefix}[INFO] New best model found. Saving → {save_path}")
            torch.save(model.state_dict(), save_path)
        else:
            early_stop_counter += 1
            print(f"{verbose_prefix}[INFO] No significant improvement. "
                  f"Early stop counter: {early_stop_counter}/{patience}")
            if early_stop_counter >= patience:
                print(f"{verbose_prefix}[INFO] Early stopping triggered.")
                break

    return best_val_loss


def main():
    p = argparse.ArgumentParser(description="Fine-tune Enformer with warmup+plateau and optional LR sweep")
    p.add_argument("--lr", type=float, default=2e-4, help="Base learning rate")
    p.add_argument("--lr-sweep", type=str, default=None,
                   help='Comma-separated LR list for sweep, e.g. "1e-4,2e-4,3e-4"')
    p.add_argument("--trial-epochs", type=int, default=2, help="Epochs per LR in sweep mode")
    p.add_argument("--epochs", type=int, default=60, help="Max epochs for the final/full run")
    p.add_argument("--patience", type=int, default=8, help="Early stopping patience (val loss)")
    p.add_argument("--min-delta", type=float, default=1e-3, help="Minimum val loss improvement to reset patience")
    p.add_argument("--batch-size", type=int, default=2, help="Micro-batch size")
    p.add_argument("--accum-steps", type=int, default=8, help="Gradient accumulation steps")
    p.add_argument("--warmup-steps", type=int, default=5000, help="Linear warmup steps")
    p.add_argument("--jitter-bp", type=int, default=3, help="±bp sequence jitter (0 disables)")
    p.add_argument("--save-path", type=str, default="fine_tuned_enformer.pth", help="Checkpoint path")
    p.add_argument("--num-tracks", type=int, default=176, help="Number of output tracks")
    args = p.parse_args()

    # Device info
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if not torch.cuda.is_available():
        print("[ERROR] CUDA is not available. Check GPU visibility and environment.")
    else:
        print("[INFO] CUDA is available.")
        print(f"[INFO] Using device: {dev}")
        print(f"[INFO] Device count: {torch.cuda.device_count()}")
        print(f"[INFO] Device name: {torch.cuda.get_device_name(0)}")
        print(f"[INFO] Micro-batch size: {args.batch_size}, Accum steps: {args.accum_steps}, "
              f"Effective batch: {args.batch_size * args.accum_steps}")

    # Build model and data
    model = build_model(num_tracks=args.num_tracks, device=dev)
    train_dataset, valid_dataset = build_datasets(
        jitter_bp=args.jitter_bp,
        reverse_complement_aug=True,
        num_tracks=args.num_tracks,
    )

    train_loader = DataLoader(train_dataset, batch_size=args.batch_size, pin_memory=True)
    valid_loader = DataLoader(valid_dataset, batch_size=args.batch_size, pin_memory=True)

    # Sanity check forward; free tensors to avoid silent OOM later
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

    # LR sweep mode
    if args.lr_sweep:
        lr_list = []
        for tok in args.lr_sweep.split(","):
            tok = tok.strip()
            if tok:
                lr_list.append(float(tok))
        print(f"[SWEEP] Trying LRs: {lr_list} for {args.trial_epochs} epoch(s) each")

        best_lr = None
        best_loss = float("inf")
        for i, lr in enumerate(lr_list, 1):
            # Fresh model weights per trial
            trial_model = build_model(num_tracks=args.num_tracks, device=dev)
            trial_save = f"{os.path.splitext(args.save_path)[0]}_trial_lr{lr:g}.pth"

            loss = train_one_run(
                trial_model,
                train_loader,
                valid_loader,
                dev,
                base_lr=lr,
                epochs=args.trial_epochs,
                patience=max(2, min(args.patience, 4)),  # shorter patience for quick trials
                min_delta=args.min_delta,
                warmup_steps=max(500, min(args.warmup_steps, 2000)),  # shorter warmup for trials
                accum_steps=args.accum_steps,
                save_path=trial_save,
                verbose_prefix=f"[SWEEP {i}/{len(lr_list)}] ",
            )
            print(f"[SWEEP] LR={lr:g} → val loss {loss:.6f}")
            if loss < best_loss:
                best_loss = loss
                best_lr = lr

        print(f"[SWEEP] Best LR = {best_lr:g} (val loss {best_loss:.6f})")
        # Continue full run from scratch with best LR
        model = build_model(num_tracks=args.num_tracks, device=dev)

        final_lr = best_lr
    else:
        final_lr = args.lr

    # Full run
    final_loss = train_one_run(
        model,
        train_loader,
        valid_loader,
        dev,
        base_lr=final_lr,
        epochs=args.epochs,
        patience=args.patience,
        min_delta=args.min_delta,
        warmup_steps=args.warmup_steps,
        accum_steps=args.accum_steps,
        save_path=args.save_path,
        verbose_prefix="",
    )
    print(f"[DONE] Final best val loss: {final_loss:.6f} | saved to {args.save_path}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
import glob
import hashlib
import json
import math
import os
import random
from datetime import datetime, timezone
from contextlib import nullcontext
import argparse  # <-- added
from pathlib import Path  # <-- added

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from enformer_pytorch import from_pretrained
from enformer_pytorch.finetune import HeadAdapterWrapper
from tfrecord.torch.dataset import TFRecordDataset as TFRecordTorchDataset
from torch.amp import autocast, GradScaler
from torch.utils.data import DataLoader, IterableDataset
from training_utils import (
    AccumulationState,
    AmpOverflowState,
    require_cuda,
    rescale_gradients,
)

# --- minimal CLI (extended) ---
def get_args(argv=None):
    p = argparse.ArgumentParser(description="Fine-tune Enformer on prebuilt per-subset TFRecords")
    p.add_argument("--train_glob", type=str, required=False,
                   default="/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets/tfrecords/train-*.tfr")
    p.add_argument("--valid_glob", type=str, required=False,
                   default="/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets/tfrecords/valid-0.tfr")
    p.add_argument("--num_tracks", type=int, default=176,
                   help="Number of target columns baked into these TFRecords")
    p.add_argument(
        "--input_num_tracks", type=int, default=None,
        help="Source TFRecord width; defaults to --num_tracks.",
    )
    p.add_argument(
        "--target_indices", default="",
        help="Ordered zero-based source columns to train; required when widths differ.",
    )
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
    p.add_argument("--epochs", type=int, default=100)
    p.add_argument("--patience", type=int, default=8)
    p.add_argument("--min_delta", type=float, default=1e-3)
    p.add_argument("--warmup_steps", type=int, default=5000)
    p.add_argument("--learning-rate", type=float, default=2e-4)
    p.add_argument("--gradient-clip-max-norm", type=float, default=0.2)
    p.add_argument("--reverse_complement", action="store_true", default=True)
    p.add_argument("--jitter_bp", type=int, default=3)
    p.add_argument(
        "--diagnostics_path",
        type=str,
        default="",
        help="Write JSONL numerical diagnostics; refuses to overwrite.",
    )
    p.add_argument(
        "--checkpoint_metadata_path",
        default="",
        help="JSON metadata for the validation-selected checkpoint.",
    )
    p.add_argument(
        "--training_summary_path",
        default="",
        help="Machine-readable terminal training status JSON.",
    )
    p.add_argument(
        "--nonfinite-policy",
        choices=("fail", "recover-last-good"),
        default="fail",
        help=(
            "fail: terminate without recovery; recover-last-good: verify and "
            "retain the most recent validation-selected pre-event checkpoint."
        ),
    )
    p.add_argument(
        "--amp-mode",
        choices=("fp16", "bf16", "off"),
        default="fp16",
        help="Numerical execution only; scientific model/loss settings are unchanged.",
    )
    p.add_argument("--amp-init-scale", type=float, default=65536.0)
    p.add_argument("--amp-growth-factor", type=float, default=2.0)
    p.add_argument("--amp-backoff-factor", type=float, default=0.5)
    p.add_argument("--amp-growth-interval", type=int, default=2000)
    p.add_argument(
        "--amp-min-scale",
        type=float,
        default=1.0,
        help="Fail if AMP overflow backoff reaches or crosses this scale.",
    )
    p.add_argument(
        "--amp-max-consecutive-overflows",
        type=int,
        default=8,
        help=(
            "Fail after this many consecutive overflowed accumulation "
            "boundaries; isolated overflows use normal GradScaler recovery."
        ),
    )
    p.add_argument(
        "--gradient-diagnostics",
        choices=("boundary", "every-microbatch"),
        default="boundary",
    )
    p.add_argument(
        "--training-log-every-n-batches",
        type=int,
        default=10,
        help=(
            "Print the current training batch loss after this many successful "
            "micro-batches; epoch summaries and numerical failure diagnostics "
            "are always retained."
        ),
    )
    p.add_argument(
        "--max-optimizer-steps",
        type=int,
        default=0,
        help="Diagnostic truncation; 0 runs the configured epochs.",
    )
    p.add_argument(
        "--train-order",
        choices=("sequential", "reverse-files"),
        default="sequential",
        help="Controlled diagnostic ordering; retains all records.",
    )
    return p.parse_args(argv)

args = get_args()
# ---------------------------
if args.amp_init_scale <= 0:
    raise ValueError("--amp-init-scale must be positive")
if args.amp_growth_factor <= 1:
    raise ValueError("--amp-growth-factor must exceed 1")
if not 0 < args.amp_backoff_factor < 1:
    raise ValueError("--amp-backoff-factor must be between 0 and 1")
if args.amp_growth_interval < 1:
    raise ValueError("--amp-growth-interval must be positive")
if args.amp_min_scale <= 0:
    raise ValueError("--amp-min-scale must be positive")
if args.amp_max_consecutive_overflows < 2:
    raise ValueError("--amp-max-consecutive-overflows must be at least 2")
if args.max_optimizer_steps < 0:
    raise ValueError("--max-optimizer-steps cannot be negative")
if args.learning_rate <= 0:
    raise ValueError("--learning-rate must be positive")
if args.training_log_every_n_batches <= 0:
    raise ValueError("--training-log-every-n-batches must be positive")
if args.gradient_clip_max_norm <= 0:
    raise ValueError("--gradient-clip-max-norm must be positive")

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
print(
    f"[INFO] AMP mode: {args.amp_mode}; initial scale: {args.amp_init_scale:g}; "
    f"gradient diagnostics: {args.gradient_diagnostics}; "
    f"train order: {args.train_order}"
)

# Mixed-precision + cuDNN/TF32 stability/perf toggles
torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True

# === Parameters ===
sequence_length = 196_608
target_length = 896
num_tracks = args.num_tracks  # <-- was 176
input_num_tracks = args.input_num_tracks or num_tracks
target_indices = (
    [int(value) for value in args.target_indices.split(",") if value != ""]
    if args.target_indices else None
)
if target_indices is not None:
    if len(target_indices) != num_tracks:
        raise ValueError("--target_indices count must equal --num_tracks")
    if len(set(target_indices)) != len(target_indices):
        raise ValueError("--target_indices contains duplicates")
    if min(target_indices) < 0 or max(target_indices) >= input_num_tracks:
        raise ValueError("--target_indices is outside --input_num_tracks")
elif input_num_tracks != num_tracks:
    raise ValueError("Different input/output widths require --target_indices")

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
diagnostics_path = Path(args.diagnostics_path) if args.diagnostics_path else None
checkpoint_metadata_path = (
    Path(args.checkpoint_metadata_path)
    if args.checkpoint_metadata_path
    else Path(str(save_path) + ".metadata.json")
)
training_summary_path = (
    Path(args.training_summary_path)
    if args.training_summary_path
    else Path(str(save_path) + ".training_summary.json")
)
if diagnostics_path is not None and diagnostics_path.exists():
    raise FileExistsError(f"Refusing to overwrite diagnostics: {diagnostics_path}")
for output_path in (checkpoint_metadata_path, training_summary_path):
    if output_path.exists():
        raise FileExistsError(f"Refusing to overwrite metadata: {output_path}")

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
enformer = from_pretrained(args.base_model)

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
).to(dev)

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
            for record_index, ex in enumerate(ds):
                # sequence -> one-hot (A,C,G,T; drop N)
                seq_codes = np.frombuffer(ex["sequence"], dtype=np.uint8)
                seq = torch.from_numpy(seq_codes.astype(np.int64))
                seq_onehot = torch.nn.functional.one_hot(seq, num_classes=5).float()[:, :4]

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
                        f"Unrecognized target buffer size: {nbytes} bytes for "
                        f"{input_num_tracks} source tracks"
                    )
                target_array = tgt.reshape(bins, input_num_tracks)
                if target_indices is not None:
                    target_array = target_array[:, target_indices]
                target = torch.from_numpy(target_array.copy())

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

                identity = {
                    "tfrecord": str(Path(path).resolve()),
                    "record_index_zero_based": record_index,
                    "sequence_sha256": hashlib.sha256(ex["sequence"]).hexdigest(),
                    "target_sha256": hashlib.sha256(ex["target"]).hexdigest(),
                }
                yield seq_onehot, target, identity

# === Load Data ===
print("[INFO] Loading datasets...")
train_tfrecords = sorted(glob.glob(args.train_glob))
if args.train_order == "reverse-files":
    train_tfrecords.reverse()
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
seq0, tgt0, _identity0 = next(iter(train_loader))
print("[DEBUG] batch shapes:", tuple(seq0.shape), tuple(tgt0.shape))
seq0 = seq0.to(dev); tgt0 = tgt0.to(dev)
def autocast_context():
    if args.amp_mode == "fp16":
        return autocast(device_type="cuda", dtype=torch.float16)
    if args.amp_mode == "bf16":
        return autocast(device_type="cuda", dtype=torch.bfloat16)
    return nullcontext()


amp_ctx = autocast_context()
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
scaler = (
    GradScaler(
        device="cuda",
        init_scale=args.amp_init_scale,
        growth_factor=args.amp_growth_factor,
        backoff_factor=args.amp_backoff_factor,
        growth_interval=args.amp_growth_interval,
    )
    if args.amp_mode == "fp16"
    else None
)
amp_overflow_state = AmpOverflowState(
    max_consecutive=args.amp_max_consecutive_overflows,
    minimum_scale=args.amp_min_scale,
)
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
best_checkpoint_val_loss = float("inf")
early_stopping_reference_loss = float("inf")
early_stop_counter = 0

def utc_now():
    return datetime.now(timezone.utc).isoformat()


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_json_atomic(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + f".tmp.{os.getpid()}")
    with temporary.open("w") as handle:
        json.dump(value, handle, indent=2, sort_keys=True, allow_nan=False)
        handle.write("\n")
    temporary.replace(path)


def tensor_summary(tensor):
    finite = torch.isfinite(tensor)
    summary = {
        "shape": list(tensor.shape),
        "dtype": str(tensor.dtype),
        "finite": bool(finite.all().item()),
        "nonfinite_count": int((~finite).sum().item()),
    }
    if finite.any():
        values = tensor[finite].float()
        quantiles = torch.quantile(
            values,
            torch.tensor(
                [0.0, 0.25, 0.5, 0.75, 0.9, 0.99, 1.0],
                device=values.device,
            ),
        )
        summary.update({
            "finite_min": float(values.min().item()),
            "finite_max": float(values.max().item()),
            "finite_mean": float(values.mean().item()),
            "finite_std_population": float(values.std(correction=0).item()),
            "finite_quantiles": {
                name: float(value.item())
                for name, value in zip(
                    ("q0", "q25", "q50", "q75", "q90", "q99", "q100"),
                    quantiles,
                )
            },
        })
    return summary


def scaler_summary():
    if scaler is None:
        return None
    state = scaler.state_dict()
    return {
        "scale": float(scaler.get_scale()),
        "growth_factor": state.get("growth_factor"),
        "backoff_factor": state.get("backoff_factor"),
        "growth_interval": state.get("growth_interval"),
        "growth_tracker": state.get("_growth_tracker"),
    }


def write_diagnostic(event):
    event = {"time_utc": utc_now(), **event}
    text = json.dumps(event, sort_keys=True, allow_nan=False)
    print(f"[DIAGNOSTIC] {text}", flush=True)
    if diagnostics_path is not None:
        diagnostics_path.parent.mkdir(parents=True, exist_ok=True)
        with diagnostics_path.open("a") as handle:
            handle.write(text + "\n")


def state_nonfinite_summary(state):
    floating_tensors = 0
    nonfinite = []
    for name, value in state.items():
        if torch.is_tensor(value) and value.is_floating_point():
            floating_tensors += 1
            if not torch.isfinite(value).all():
                nonfinite.append(name)
    return {
        "floating_tensor_count": floating_tensors,
        "nonfinite_tensor_count": len(nonfinite),
        "nonfinite_tensor_names": nonfinite[:100],
    }


def optimizer_nonfinite_summary():
    floating_tensors = 0
    nonfinite = []
    for parameter_index, state in enumerate(optimizer.state.values()):
        for name, value in state.items():
            if torch.is_tensor(value) and value.is_floating_point():
                floating_tensors += 1
                if not torch.isfinite(value).all():
                    nonfinite.append(f"parameter_{parameter_index}.{name}")
    return {
        "floating_tensor_count": floating_tensors,
        "nonfinite_tensor_count": len(nonfinite),
        "nonfinite_tensor_names": nonfinite[:100],
    }


def gradient_report(scaling_state, accumulated_microbatch):
    """Inspect gradients without modifying them."""
    affected = []
    finite_norm_squares = []
    gradient_tensors = 0
    for name, parameter in model.named_parameters():
        gradient = parameter.grad
        if gradient is None:
            continue
        gradient_tensors += 1
        detached = gradient.detach()
        nan_count = int(torch.isnan(detached).sum().item())
        positive_inf_count = int(torch.isposinf(detached).sum().item())
        negative_inf_count = int(torch.isneginf(detached).sum().item())
        finite = torch.isfinite(detached)
        finite_max_abs = (
            float(detached[finite].float().abs().max().item())
            if finite.any() else None
        )
        if nan_count or positive_inf_count or negative_inf_count:
            affected.append({
                "parameter": name,
                "shape": list(detached.shape),
                "dtype": str(detached.dtype),
                "nan_count": nan_count,
                "positive_inf_count": positive_inf_count,
                "negative_inf_count": negative_inf_count,
                "finite_max_abs": finite_max_abs,
                "scaling_state": scaling_state,
                "first_observed_accumulated_microbatch": accumulated_microbatch,
                "introduction_microbatch_determined": (
                    args.gradient_diagnostics == "every-microbatch"
                ),
            })
        else:
            parameter_norm = float(
                torch.linalg.vector_norm(detached.float()).item()
            )
            finite_norm_squares.append(parameter_norm * parameter_norm)
    return {
        "scaling_state": scaling_state,
        "accumulated_microbatch": accumulated_microbatch,
        "gradient_tensor_count": gradient_tensors,
        "affected_parameter_count": len(affected),
        "affected_parameters": affected,
        "finite_total_norm": (
            math.sqrt(math.fsum(finite_norm_squares))
            if not affected else None
        ),
    }


def amp_found_inf():
    """Return the overflow count recorded by GradScaler.unscale_."""
    if scaler is None:
        return 0.0
    optimizer_state = scaler._per_optimizer_states[id(optimizer)]
    found_inf = optimizer_state["found_inf_per_device"]
    if not found_inf:
        raise RuntimeError("GradScaler recorded no overflow check after unscale_")
    return float(sum(value.item() for value in found_inf.values()))


def record_first_gradient_observations(report, raw_batch, identities):
    for affected in report["affected_parameters"]:
        name = affected["parameter"]
        if name not in first_gradient_observations:
            first_gradient_observations[name] = {
                "first_observed_accumulated_microbatch": accumulation.batches,
                "first_observed_raw_batch_one_based": raw_batch,
                "examples": identities,
                "scaled_gradient": affected,
            }


def attach_first_gradient_observations(report):
    for affected in report["affected_parameters"]:
        first = first_gradient_observations.get(affected["parameter"])
        affected["introduction_microbatch_determined"] = first is not None
        if first is not None:
            affected["first_observed_accumulated_microbatch"] = first[
                "first_observed_accumulated_microbatch"
            ]
            affected["first_observed_raw_batch_one_based"] = first[
                "first_observed_raw_batch_one_based"
            ]
            affected["first_observed_examples"] = first["examples"]
    return report


def verify_checkpoint(path):
    state = torch.load(path, map_location="cpu", weights_only=True)
    finite = state_nonfinite_summary(state)
    if finite["nonfinite_tensor_count"]:
        raise ValueError(
            "Validation-selected checkpoint contains nonfinite tensors: "
            f"{finite['nonfinite_tensor_names']}"
        )
    model.load_state_dict(state, strict=True)
    return {
        "path": str(Path(path).resolve()),
        "sha256": sha256(path),
        "strict_load": {
            "succeeded": True,
            "missing_keys": [],
            "unexpected_keys": [],
        },
        "stored_state": finite,
    }


def save_best_checkpoint(epoch, validation_loss):
    destination = Path(save_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + f".tmp.{os.getpid()}")
    torch.save(model.state_dict(), temporary)
    temporary.replace(destination)
    metadata = {
        "record_type": "validation_selected_checkpoint",
        "checkpoint_epoch_one_based": epoch,
        "validation_poisson_nll": validation_loss,
        "selection_rule": (
            "lowest finite validation Poisson loss observed in this run; "
            "min_delta applies only to early stopping; test performance is "
            "not used"
        ),
        "selected_target_indices_zero_based": target_indices,
        "seed": args.seed,
        "amp_mode": args.amp_mode,
        "created_at_utc": utc_now(),
        "checkpoint": str(destination.resolve()),
        "checkpoint_sha256": sha256(destination),
    }
    write_json_atomic(checkpoint_metadata_path, metadata)
    return metadata


def terminate_nonfinite(event):
    optimizer.zero_grad(set_to_none=True)
    termination = {
        "record_type": "training_terminal_status",
        "status": "failure",
        "reason": "nonfinite_detected",
        "nonfinite_policy": args.nonfinite_policy,
        "amp": {"mode": args.amp_mode},
        "event": event,
        "checkpoint": None,
        "exit_status": 21,
        "completion_time_utc": utc_now(),
    }
    if args.nonfinite_policy == "recover-last-good":
        try:
            if not Path(save_path).is_file() or not checkpoint_metadata_path.is_file():
                raise FileNotFoundError(
                    "No validation-selected checkpoint exists before the event"
                )
            checkpoint_metadata = json.loads(
                checkpoint_metadata_path.read_text()
            )
            if checkpoint_metadata.get("amp_mode") != args.amp_mode:
                raise ValueError("Checkpoint AMP mode differs from current run")
            verified = verify_checkpoint(save_path)
            if verified["sha256"] != checkpoint_metadata["checkpoint_sha256"]:
                raise ValueError("Checkpoint hash differs from checkpoint metadata")
            termination.update({
                "status": "recovered_from_nonfinite",
                "checkpoint": {
                    **verified,
                    "checkpoint_epoch_one_based": checkpoint_metadata[
                        "checkpoint_epoch_one_based"
                    ],
                    "validation_poisson_nll": checkpoint_metadata[
                        "validation_poisson_nll"
                    ],
                    "selection_rule": checkpoint_metadata["selection_rule"],
                },
                "exit_status": 20,
            })
        except Exception as error:
            termination["recovery_error"] = repr(error)
            termination["exit_status"] = 22
    write_json_atomic(training_summary_path, termination)
    write_diagnostic({
        "event": "training_terminated",
        "status": termination["status"],
        "exit_status": termination["exit_status"],
        "checkpoint": termination["checkpoint"],
        "reason": termination.get("recovery_error", "nonfinite_detected"),
    })
    print(
        f"[TERMINAL] status={termination['status']} "
        f"exit_status={termination['exit_status']}",
        flush=True,
    )
    raise SystemExit(termination["exit_status"])


def terminate_diagnostic_success(epoch, raw_batch):
    summary = {
        "record_type": "training_terminal_status",
        "status": "diagnostic_complete",
        "reason": "requested_max_optimizer_steps_reached",
        "nonfinite_policy": args.nonfinite_policy,
        "amp": {
            "mode": args.amp_mode,
            "initial_scale": args.amp_init_scale,
            "scaler": scaler_summary(),
        },
        "gradient_diagnostics": args.gradient_diagnostics,
        "train_order": args.train_order,
        "epoch_one_based": epoch,
        "raw_batch_one_based": raw_batch,
        "global_optimizer_steps": global_step,
        "checkpoint": None,
        "exit_status": 0,
        "completion_time_utc": utc_now(),
    }
    write_json_atomic(training_summary_path, summary)
    write_diagnostic({
        "event": "training_terminated",
        "status": "diagnostic_complete",
        "exit_status": 0,
        "reason": summary["reason"],
    })
    raise SystemExit(0)


def batch_identities(collated):
    count = len(collated["tfrecord"])
    return [
        {
            "tfrecord": collated["tfrecord"][index],
            "record_index_zero_based": int(
                collated["record_index_zero_based"][index]
            ),
            "sequence_sha256": collated["sequence_sha256"][index],
            "target_sha256": collated["target_sha256"][index],
        }
        for index in range(count)
    ]


def fail_nonfinite(
    stage, epoch, raw_batch, identities, seq, target, pred=None, loss=None,
    extra=None,
):
    event = {
        "event": "nonfinite",
        "first_detected_stage": stage,
        "epoch_one_based": epoch,
        "raw_batch_one_based": raw_batch,
        "successful_batch_count_before_failure": step_count,
        "global_optimizer_step": global_step,
        "learning_rates": [group["lr"] for group in optimizer.param_groups],
        "amp_scaler": scaler_summary(),
        "accumulated_batches": accumulation.batches,
        "accumulated_examples": accumulation.examples,
        "examples": identities,
        "input": tensor_summary(seq),
        "target": tensor_summary(target),
    }
    if pred is not None:
        event["model_output"] = tensor_summary(pred)
    if loss is not None:
        event["loss"] = tensor_summary(loss)
    if extra:
        event.update(extra)
    if "model_outputs" in stage or "loss" in stage:
        event["model_parameters"] = state_nonfinite_summary(model.state_dict())
        event["optimizer_state"] = optimizer_nonfinite_summary()
    write_diagnostic(event)
    terminate_nonfinite(event)


def perform_optimizer_update(
    accumulation, epoch, raw_batch, identities, seq, target, pred, loss,
    accumulated_group,
):
    """Step once using the mean gradient of the successful accumulated batches."""
    if not accumulation.has_gradients:
        return False
    scale_before = None if scaler is None else float(scaler.get_scale())
    if scaler is not None:
        scaler.unscale_(optimizer)
    report = attach_first_gradient_observations(gradient_report(
        scaling_state="unscaled",
        accumulated_microbatch=accumulation.batches,
    ))
    found_inf = amp_found_inf() if scaler is not None else 0.0
    overflow = found_inf > 0
    write_diagnostic({
        "event": "gradient_boundary_before_clip",
        "epoch_one_based": epoch,
        "raw_batch_one_based": raw_batch,
        "gradient_report": report,
        "amp_found_inf": found_inf,
        "amp_overflow": overflow,
        "amp_scale_before": scale_before,
        "accumulated_group": accumulated_group,
    })
    if report["affected_parameter_count"]:
        if scaler is None:
            fail_nonfinite(
                "gradients_after_backward_without_amp",
                epoch, raw_batch, identities, seq, target, pred, loss,
                extra={
                    "gradient_report": report,
                    "accumulated_group": accumulated_group,
                },
            )
        if not overflow:
            fail_nonfinite(
                "unrecoverable_gradient_scaler_mismatch",
                epoch, raw_batch, identities, seq, target, pred, loss,
                extra={
                    "gradient_report": report,
                    "amp_found_inf": found_inf,
                    "accumulated_group": accumulated_group,
                },
            )
        write_diagnostic({
            "event": "amp_overflow_before_scaler_step",
            "epoch_one_based": epoch,
            "raw_batch_one_based": raw_batch,
            "gradient_report": report,
            "amp_found_inf": found_inf,
            "amp_scale_before": scale_before,
            "accumulated_group": accumulated_group,
            "optimizer_state": optimizer_nonfinite_summary(),
        })
        # unscale_ has recorded found_inf. Preserve the proven AMP sequence:
        # scaler.step formally skips Adam, and update backs off the scale.
        scaler.step(optimizer)
        scaler.update()
        scale_after = float(scaler.get_scale())
        failure_reason = amp_overflow_state.record(True, scale_after)
        optimizer.zero_grad(set_to_none=True)
        accumulation.reset()
        write_diagnostic({
            "event": "amp_overflow_recovered",
            "epoch_one_based": epoch,
            "raw_batch_one_based": raw_batch,
            "optimizer_update_performed": False,
            "amp_scale_before": scale_before,
            "amp_scale_after": scale_after,
            "amp_found_inf": found_inf,
            "consecutive_amp_overflows": amp_overflow_state.consecutive,
            "total_amp_overflows": amp_overflow_state.total,
            "failure_threshold_consecutive": (
                amp_overflow_state.max_consecutive
            ),
            "failure_minimum_scale": amp_overflow_state.minimum_scale,
            "accumulated_group": accumulated_group,
            "gradient_report": report,
        })
        if failure_reason is not None:
            fail_nonfinite(
                failure_reason,
                epoch, raw_batch, identities, seq, target, pred, loss,
                extra={
                    "gradient_report": report,
                    "amp_found_inf": found_inf,
                    "amp_scale_before": scale_before,
                    "amp_scale_after": scale_after,
                    "consecutive_amp_overflows": (
                        amp_overflow_state.consecutive
                    ),
                    "total_amp_overflows": amp_overflow_state.total,
                    "accumulated_group": accumulated_group,
                },
            )
        return False
    if overflow:
        fail_nonfinite(
            "unrecoverable_gradient_diagnostic_mismatch",
            epoch, raw_batch, identities, seq, target, pred, loss,
            extra={
                "gradient_report": report,
                "amp_found_inf": found_inf,
                "accumulated_group": accumulated_group,
            },
        )
    correction = accumulation.gradient_scale_correction
    if correction != 1:
        rescale_gradients(model.parameters(), correction)
    grad_norm = torch.nn.utils.clip_grad_norm_(
        model.parameters(),
        max_norm=args.gradient_clip_max_norm,
        error_if_nonfinite=True,
    )
    if scaler is None:
        optimizer.step()
    else:
        scaler.step(optimizer)
        scaler.update()
    scale_after = None if scaler is None else float(scaler.get_scale())
    amp_overflow_state.record(False)
    write_diagnostic({
        "event": "optimizer_update",
        "epoch_one_based": epoch,
        "raw_batch_one_based": raw_batch,
        "global_optimizer_step_before_update": global_step,
        "learning_rates": [group["lr"] for group in optimizer.param_groups],
        "gradient_norm_before_clip": float(grad_norm.item()),
        "gradient_clip_max_norm": args.gradient_clip_max_norm,
        "amp_scale_before": scale_before,
        "amp_scale_after": scale_after,
        "accumulated_batches": accumulation.batches,
        "accumulated_examples": accumulation.examples,
        "accumulated_group": accumulated_group,
        "optimizer_update_performed": True,
        "last_microbatch_model_output": tensor_summary(pred.detach()),
        "last_microbatch_target": tensor_summary(target.detach()),
        "last_microbatch_poisson_nll_by_track": [
            float(
                poisson(
                    pred[..., track].detach().float().clamp_min(1e-8),
                    target[..., track].detach().float(),
                ).item()
            )
            for track in range(num_tracks)
        ],
    })
    optimizer.zero_grad(set_to_none=True)
    accumulation.reset()
    return True


for epoch in range(epochs):
    # -------- Train --------
    model.train()
    train_loss = 0.0
    step_count = 0
    accumulation = AccumulationState(args.accum_steps)
    accumulated_group = []
    first_gradient_observations = {}

    optimizer.zero_grad(set_to_none=True)

    last_context = None
    for raw_batch, (seq, target, identity) in enumerate(train_loader, start=1):
        identities = batch_identities(identity)
        seq = seq.to(dev, non_blocking=True)
        target = target.to(dev, non_blocking=True)
        if not torch.isfinite(seq).all():
            fail_nonfinite(
                "inputs", epoch + 1, raw_batch, identities, seq, target
            )
        if not torch.isfinite(target).all():
            fail_nonfinite(
                "targets", epoch + 1, raw_batch, identities, seq, target
            )

        try:
            with autocast_context():
                pred = model(seq)  # predictions, not loss
            if not torch.isfinite(pred).all():
                fail_nonfinite(
                    "model_outputs", epoch + 1, raw_batch, identities,
                    seq, target, pred
                )

            # loss in fp32 for numerical stability
            loss = poisson(pred.float().clamp_min(1e-8), target.float())

            if not torch.isfinite(loss).all():
                fail_nonfinite(
                    "loss", epoch + 1, raw_batch, identities,
                    seq, target, pred, loss
                )

            if scaler is None:
                (loss / args.accum_steps).backward()
            else:
                scaler.scale(loss / args.accum_steps).backward()
            last_context = (raw_batch, identities, seq, target, pred, loss)

            # Count only batches that successfully contributed gradients.
            boundary = accumulation.add(seq.shape[0])
            accumulated_group.append({
                "accumulated_microbatch": accumulation.batches,
                "raw_batch_one_based": raw_batch,
                "examples": identities,
            })
            if args.gradient_diagnostics == "every-microbatch":
                scaling_state = "scaled" if scaler is not None else "unscaled"
                report = gradient_report(
                    scaling_state=scaling_state,
                    accumulated_microbatch=accumulation.batches,
                )
                write_diagnostic({
                    "event": "gradient_after_microbatch",
                    "epoch_one_based": epoch + 1,
                    "raw_batch_one_based": raw_batch,
                    "examples": identities,
                    "gradient_report": report,
                    "amp_scaler": scaler_summary(),
                })
                if report["affected_parameter_count"]:
                    record_first_gradient_observations(
                        report, raw_batch, identities
                    )
                    if scaler is None:
                        fail_nonfinite(
                            "gradients_after_backward_without_amp",
                            epoch + 1, raw_batch, identities,
                            seq, target, pred, loss,
                            extra={
                                "gradient_report": report,
                                "accumulated_group": accumulated_group,
                            },
                        )
            if boundary:
                perform_optimizer_update(
                    accumulation, epoch + 1, raw_batch, identities,
                    seq, target, pred, loss, accumulated_group
                )
                accumulated_group = []
                first_gradient_observations = {}
                global_step += 1
                if global_step <= args.warmup_steps:
                    warmup.step()
                if (
                    args.max_optimizer_steps
                    and global_step >= args.max_optimizer_steps
                ):
                    terminate_diagnostic_success(epoch + 1, raw_batch)

        except RuntimeError as e:
            if "CUDA out of memory" in str(e):
                print("[OOM] Clearing cache, skipping batch")
                if dev.type == "cuda":
                    torch.cuda.empty_cache()
                optimizer.zero_grad(set_to_none=True)
                accumulation.reset()
                accumulated_group = []
                first_gradient_observations = {}
                continue
            else:
                raise

        train_loss += loss.item()
        step_count += 1

        if step_count % args.training_log_every_n_batches == 0:
            print(f"[Train] Epoch {epoch + 1}, Step {step_count}, Batch Loss: {loss.item():.4f}")

    # Do not discard a final partial group. Its gradients were accumulated as
    # loss/accum_steps, so perform_optimizer_update rescales them to their
    # actual mean using accum_steps/accumulated_batches before stepping.
    if accumulation.has_gradients:
        raw_batch, identities, seq, target, pred, loss = last_context
        perform_optimizer_update(
            accumulation, epoch + 1, raw_batch, identities,
            seq, target, pred, loss, accumulated_group
        )
        global_step += 1
        if global_step <= args.warmup_steps:
            warmup.step()

    avg_train_loss = train_loss / max(1, step_count)
    print(f"[Train] Epoch {epoch + 1} - Avg Loss: {avg_train_loss:.4f}")
    write_diagnostic({
        "event": "epoch_training_metrics",
        "epoch_one_based": epoch + 1,
        "mean_poisson_nll": avg_train_loss,
        "successful_batches": step_count,
        "global_optimizer_step": global_step,
        "learning_rates": [group["lr"] for group in optimizer.param_groups],
        "amp_scaler": scaler_summary(),
    })

    # -------- Valid --------
    model.eval()
    val_loss = 0.0
    val_step = 0
    with torch.no_grad():
        for raw_batch, (seq, target, identity) in enumerate(valid_loader, start=1):
            identities = batch_identities(identity)
            seq = seq.to(dev, non_blocking=True)
            target = target.to(dev, non_blocking=True)
            if not torch.isfinite(seq).all():
                fail_nonfinite(
                    "validation_inputs", epoch + 1, raw_batch, identities,
                    seq, target
                )
            if not torch.isfinite(target).all():
                fail_nonfinite(
                    "validation_targets", epoch + 1, raw_batch, identities,
                    seq, target
                )
            with autocast_context():
                pred = model(seq)
            if not torch.isfinite(pred).all():
                fail_nonfinite(
                    "validation_model_outputs", epoch + 1, raw_batch,
                    identities, seq, target, pred
                )
            batch_loss = poisson(pred.float().clamp_min(1e-8), target.float())
            if not torch.isfinite(batch_loss).all():
                fail_nonfinite(
                    "validation_loss", epoch + 1, raw_batch, identities,
                    seq, target, pred, batch_loss
                )
            val_loss += batch_loss.item()
            val_step += 1

    avg_val_loss = val_loss / max(1, val_step)
    print(f"[Valid] Epoch {epoch + 1} - Avg Loss: {avg_val_loss:.4f}")
    write_diagnostic({
        "event": "epoch_validation_metrics",
        "epoch_one_based": epoch + 1,
        "mean_poisson_nll": avg_val_loss,
        "batches": val_step,
    })

    # Plateau LR after warmup
    if global_step >= args.warmup_steps:
        prev_lr = optimizer.param_groups[0]["lr"]
        plateau.step(avg_val_loss)
        new_lr = optimizer.param_groups[0]["lr"]
        if new_lr < prev_lr:
            print(f"[LR] ReduceLROnPlateau: {prev_lr:g} -> {new_lr:g} (val={avg_val_loss:.6f})")

    # Checkpoint selection is strictly the lowest finite validation loss.
    # min_delta remains an early-stopping hyperparameter only.
    if avg_val_loss < best_checkpoint_val_loss:
        best_checkpoint_val_loss = avg_val_loss
        print("[INFO] New lowest validation loss. Saving checkpoint...")
        saved_metadata = save_best_checkpoint(epoch + 1, avg_val_loss)
        print(
            f"[INFO] Saved validation-selected epoch {epoch + 1} checkpoint "
            f"SHA-256 {saved_metadata['checkpoint_sha256']}"
        )

    # Preserve the established min_delta/patience early-stopping behavior
    # independently of checkpoint selection.
    if (early_stopping_reference_loss - avg_val_loss) > args.min_delta:
        early_stopping_reference_loss = avg_val_loss
        early_stop_counter = 0
    else:
        early_stop_counter += 1
        print(f"[INFO] No significant improvement. Early stop counter: {early_stop_counter}/{patience}")
        if early_stop_counter >= patience:
            print("[INFO] Early stopping triggered.")
            break

verified_checkpoint = verify_checkpoint(save_path)
checkpoint_metadata = json.loads(checkpoint_metadata_path.read_text())
if checkpoint_metadata.get("amp_mode") != args.amp_mode:
    raise ValueError("Final checkpoint AMP mode differs from current run")
if verified_checkpoint["sha256"] != checkpoint_metadata["checkpoint_sha256"]:
    raise ValueError("Final checkpoint hash differs from checkpoint metadata")
write_json_atomic(training_summary_path, {
    "record_type": "training_terminal_status",
    "status": "clean_complete",
    "reason": (
        "early_stopping_or_max_epochs_completed_without_unrecoverable_nonfinite"
    ),
    "termination_epoch_one_based": epoch + 1,
    "nonfinite_policy": args.nonfinite_policy,
    "amp": {
        "mode": args.amp_mode,
        "initial_scale": args.amp_init_scale,
    },
    "amp_overflow_summary": {
        "total_recovered_overflows": amp_overflow_state.total,
        "consecutive_overflows_at_completion": amp_overflow_state.consecutive,
        "failure_threshold_consecutive": amp_overflow_state.max_consecutive,
        "failure_minimum_scale": amp_overflow_state.minimum_scale,
        "final_scaler": scaler_summary(),
    },
    "checkpoint": {
        **verified_checkpoint,
        "checkpoint_epoch_one_based": checkpoint_metadata[
            "checkpoint_epoch_one_based"
        ],
        "validation_poisson_nll": checkpoint_metadata[
            "validation_poisson_nll"
        ],
        "selection_rule": checkpoint_metadata["selection_rule"],
    },
    "exit_status": 0,
    "completion_time_utc": utc_now(),
})
print("[INFO] Training complete. Best model saved to:", save_path)

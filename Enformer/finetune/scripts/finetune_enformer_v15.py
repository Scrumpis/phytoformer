import torch
import torch.nn as nn
import torch.optim as optim
from enformer_pytorch import from_pretrained
from enformer_pytorch.finetune import HeadAdapterWrapper
from torch.utils.data import Dataset, DataLoader
#from torch.cuda.amp import autocast, GradScaler
from torch.amp import autocast, GradScaler
from tfrecord.torch.dataset import TFRecordDataset as TFRecordTorchDataset
from torch.utils.data import SequentialSampler
from torch.utils.data import IterableDataset
import numpy as np
import random
import glob

# === Parameters ===
sequence_length = 196_608
target_length = 896
num_tracks = 176
batch_size = 1
epochs = 5
patience = 3
reverse_complement_aug = True
warmup_steps = 5000
save_path = "fine_tuned_enformer.pth"
use_fp16_targets = False

# === Device check ===
dev = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
if not torch.cuda.is_available():
    print("[ERROR] CUDA is not available. Check GPU visibility and environment.")
else:
    print("[INFO] CUDA is available.")
    print(f"[INFO] Using device: {dev}")
    print(f"[INFO] Device count: {torch.cuda.device_count()}")
    print(f"[INFO] Device name: {torch.cuda.get_device_name(0)}")

# === Load Enformer ===
print("[INFO] Loading Enformer model...")
enformer = from_pretrained('EleutherAI/enformer-official-rough')

# === Enable gradient checkpointing ===
if hasattr(enformer, 'enformer'):
    if hasattr(enformer.enformer, 'transformer'):
        for block in enformer.enformer.transformer.layers:
            block.gradient_checkpointing = True
        print("[INFO] Gradient checkpointing enabled.")
    else:
        print("[WARNING] Could not locate transformer block for checkpointing.")

# === Wrap for fine-tuning ===
model = HeadAdapterWrapper(
    enformer=enformer,
    num_tracks=num_tracks,
    post_transformer_embed=False
).to(dev)

# === Define feature description for tfrecord.torch ===
tfrecord_description = {
    "sequence": "byte",
    "target": "byte"
}

# === Custom PyTorch TFRecord Dataset ===
NUM_TF_TARGETS = 176                 # from statistics.json
SELECT = None                        # or a list/np.array of column indices length K (e.g., 175)

class EnformerTFRecordDataset(IterableDataset):
    def __init__(self, tfrecord_paths, description, reverse_complement=False):
        if isinstance(tfrecord_paths, str):
            tfrecord_paths = [tfrecord_paths]
        self.paths = tfrecord_paths
        self.description = description
        self.reverse_complement = reverse_complement

    def __iter__(self):
        for path in self.paths:
            ds = TFRecordTorchDataset(path, index_path=None, description=self.description, compression_type="gzip")
            for ex in ds:
                # sequence -> one-hot (A,C,G,T; drop N)
                seq_codes = np.frombuffer(ex["sequence"], dtype=np.uint8)
                seq = torch.from_numpy(seq_codes.astype(np.int64))
                seq_onehot = torch.nn.functional.one_hot(seq, num_classes=5).float()[:, :4]

                # target -> float32, reshape to (bins, num_targets)
                buf = np.frombuffer(ex["target"], dtype=np.float32).copy()
                assert buf.size % NUM_TF_TARGETS == 0, f"Target len {buf.size} not divisible by {NUM_TF_TARGETS}"
                bins = buf.size // NUM_TF_TARGETS
                tgt = buf.reshape(bins, NUM_TF_TARGETS)

                # optionally pick a subset of tracks
                if SELECT is not None:
                    tgt = tgt[:, SELECT]                           # shape: (bins, K)
                target = torch.from_numpy(tgt)

                # reverse complement augmentation
                if self.reverse_complement and random.random() < 0.5:
                    seq_onehot = torch.flip(seq_onehot, dims=[0])  # reverse positions
                    seq_onehot = seq_onehot[:, [3,2,1,0]]          # complement channels
                    target = torch.flip(target, dims=[0])

                yield seq_onehot, target



# === Load Data ===
print("[INFO] Loading datasets...")
train_tfrecords = sorted(glob.glob('/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets/tfrecords/train-*.tfr'))
valid_tfrecords = ['/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets/tfrecords/valid-0.tfr']

train_dataset = EnformerTFRecordDataset(train_tfrecords, tfrecord_description, reverse_complement=True)
valid_dataset = EnformerTFRecordDataset(valid_tfrecords, tfrecord_description, reverse_complement=False)

train_loader = DataLoader(
    train_dataset,
    batch_size=batch_size,
    pin_memory=True
)

valid_loader = DataLoader(
    valid_dataset,
    batch_size=batch_size,
    pin_memory=True
)

# === Sanity check one batch (safe) ===
seq0, tgt0 = next(iter(train_loader))  # this only consumes from this iterator, not the epoch's
print("[DEBUG] batch shapes:", tuple(seq0.shape), tuple(tgt0.shape))
# expect (1, 196608, 4) and (1, 768, 176)  # or 175 if you selected a subset

# Optional: quick forward to confirm model output matches target
seq0 = seq0.to(dev); tgt0 = tgt0.to(dev)
with torch.no_grad(), autocast(device_type='cuda'):
    pred0 = model(seq0)
print("[DEBUG] pred shape:", tuple(pred0.shape))

# === Optimizer, Scheduler, Loss ===
optimizer = optim.Adam(model.parameters(), lr=1e-4)
scheduler = optim.lr_scheduler.LambdaLR(optimizer, lr_lambda=lambda step: min(1.0, step / warmup_steps))
#loss_fn = nn.PoissonNLLLoss(log_input=False, full=True)
scaler = torch.amp.GradScaler(device='cuda')
poisson = nn.PoissonNLLLoss(log_input=False, full=True, eps=1e-8)

# === Training Loop ===
print("[INFO] Starting training loop...")
best_val_loss = float('inf')
early_stop_counter = 0

for epoch in range(epochs):
    model.train()
    train_loss = 0.0
    step_count = 0

    for seq, target in train_loader:
        seq = seq.to(dev, non_blocking=True)
        target = target.to(dev, non_blocking=True)

        optimizer.zero_grad()
        with autocast(device_type='cuda'):
            pred = model(seq)                     # predictions, not loss
            pred = torch.clamp(pred, min=1e-8)    # Poisson requires positive rate
            loss = poisson(pred, target)

        scaler.scale(loss).backward()
        scaler.step(optimizer)
        scaler.update()
        scheduler.step()

        train_loss += loss.item()
        step_count += 1

        if step_count % 10 == 0:
            print(f"[Train] Epoch {epoch+1}, Step {step_count}, Batch Loss: {loss.item():.4f}")

    avg_train_loss = train_loss / step_count
    print(f"[Train] Epoch {epoch+1} - Avg Loss: {avg_train_loss:.4f}")

    # === Validation ===
    model.eval()
    val_loss = 0.0
    val_step = 0
    with torch.no_grad():
        for seq, target in valid_loader:
            seq = seq.to(dev, non_blocking=True)
            target = target.to(dev, non_blocking=True)
            with autocast(device_type='cuda'):
                loss = model(seq, target=target)
            val_loss += loss.item()
            val_step += 1

    avg_val_loss = val_loss / val_step
    print(f"[Valid] Epoch {epoch+1} - Avg Loss: {avg_val_loss:.4f}")

    if avg_val_loss < best_val_loss:
        best_val_loss = avg_val_loss
        early_stop_counter = 0
        print("[INFO] New best model found. Saving...")
        torch.save(model.state_dict(), save_path)
    else:
        early_stop_counter += 1
        print(f"[INFO] No improvement. Early stop counter: {early_stop_counter}/{patience}")
        if early_stop_counter >= patience:
            print("[INFO] Early stopping triggered.")
            break

print("[INFO] Training complete. Best model saved to:", save_path)

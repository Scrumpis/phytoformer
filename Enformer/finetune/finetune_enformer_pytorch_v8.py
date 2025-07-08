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

# === Parameters ===
sequence_length = 196_608
target_length = 896
num_tracks = 1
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
class EnformerTFRecordDataset(IterableDataset):
    def __init__(self, tfrecord_path, description, reverse_complement=False):
        self.dataset = TFRecordTorchDataset(tfrecord_path, index_path=None, description=description, compression_type="gzip")
        self.reverse_complement = reverse_complement

    def __iter__(self):
        for example in self.dataset:
            seq_bytes = np.frombuffer(example["sequence"], dtype=np.uint8)
            tgt_bytes = np.frombuffer(example["target"], dtype=np.float32)

            seq = torch.from_numpy(seq_bytes.astype(np.int64))
            seq_onehot = torch.nn.functional.one_hot(seq, num_classes=5).float()[:, :4]
            tgt_bytes = np.frombuffer(example["target"], dtype=np.float32).copy()
            target = torch.from_numpy(tgt_bytes.reshape(-1, num_tracks))
            if use_fp16_targets:
                target = target.half()

            if self.reverse_complement and random.random() < 0.5:
                seq_onehot = torch.flip(seq_onehot, dims=[0, 1])
                target = torch.flip(target, dims=[0])

            yield seq_onehot, target

# === Load Data ===
print("[INFO] Loading datasets...")
train_dataset = EnformerTFRecordDataset('/mnt/ufs18/rs-028/Weed_lab/projects/dl_cre/enformer/pytorch/arabidopsis_enformer/finetune_At_enformer_pytorch/fastqs/SRR32962270/tai
r10_atac/tfrecords/train-0.tfr', tfrecord_description, reverse_complement=True)
valid_dataset = EnformerTFRecordDataset('/mnt/ufs18/rs-028/Weed_lab/projects/dl_cre/enformer/pytorch/arabidopsis_enformer/finetune_At_enformer_pytorch/fastqs/SRR32962270/tai
r10_atac/tfrecords/valid-0.tfr', tfrecord_description, reverse_complement=False)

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

# === Optimizer, Scheduler, Loss ===
optimizer = optim.Adam(model.parameters(), lr=1e-4)
scheduler = optim.lr_scheduler.LambdaLR(optimizer, lr_lambda=lambda step: min(1.0, step / warmup_steps))
loss_fn = nn.PoissonNLLLoss(log_input=False, full=True)
scaler = torch.amp.GradScaler(device='cuda')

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
            loss = model(seq, target=target)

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

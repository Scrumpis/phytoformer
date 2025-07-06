import torch
import torch.nn as nn
import torch.optim as optim
import tensorflow as tf
from enformer_pytorch import from_pretrained
from enformer_pytorch.finetune import HeadAdapterWrapper
from torch.utils.data import Dataset, DataLoader

# === Parameters ===
sequence_length = 196_608
target_length = 896
num_tracks = 1
batch_size = 4
epochs = 5
device = 'cuda' if torch.cuda.is_available() else 'cpu'

# === Load pretrained Enformer ===
enformer = from_pretrained('EleutherAI/enformer-official-rough')

# === Wrap for fine-tuning ===
model = HeadAdapterWrapper(
    enformer=enformer,
    num_tracks=num_tracks,
    post_transformer_embed=False
).to(device)

# === TFRecordDataset with one-hot-encoding ===
class TFRecordDataset(Dataset):
    def __init__(self, tfrecord_path, sequence_length, num_targets):
        self.dataset = tf.data.TFRecordDataset(tfrecord_path, compression_type='ZLIB')
        self.sequence_length = sequence_length
        self.num_targets = num_targets

        self.features = {
            'sequence': tf.io.FixedLenFeature([], tf.string),
            'target': tf.io.FixedLenFeature([], tf.string)
        }

        self.data = list(self._load_all())

    def _load_all(self):
        for raw_record in self.dataset:
            example = tf.io.parse_single_example(raw_record, self.features)
            seq_raw = tf.io.decode_raw(example['sequence'], tf.uint8)
            tgt_raw = tf.io.decode_raw(example['target'], tf.float32)

            # Convert sequence to one-hot (depth=5 to include N)
            seq = tf.reshape(seq_raw, [self.sequence_length])
            seq_onehot = tf.one_hot(seq, depth=5, dtype=tf.float32)  # shape [196608, 5]
            seq_onehot = seq_onehot[:, :4]  # Drop N channel -> shape [196608, 4]
            #seq_onehot = tf.transpose(seq_onehot, perm=[1, 0])  # Final shape: [4, 196608]

            tgt = tf.reshape(tgt_raw, [-1, self.num_targets])  # e.g., [896, 1]

            yield torch.from_numpy(seq_onehot.numpy()), torch.from_numpy(tgt.numpy())

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        return self.data[idx]

# === Load Data ===
train_dataset = TFRecordDataset('tair10_atac/tfrecords/train-0.tfr', sequence_length, num_targets=num_tracks)
valid_dataset = TFRecordDataset('tair10_atac/tfrecords/valid-0.tfr', sequence_length, num_targets=num_tracks)

train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
valid_loader = DataLoader(valid_dataset, batch_size=batch_size)

# === Optimizer and Loss ===
optimizer = optim.Adam(model.parameters(), lr=1e-4)
loss_fn = nn.MSELoss()

# === Training Loop ===
for epoch in range(epochs):
    model.train()
    running_loss = 0.0
    for seq, target in train_loader:
        seq = seq.to(device)
        target = target.to(device)

        loss = model(seq, target=target)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        running_loss += loss.item()

    print(f"Epoch {epoch + 1} - Train Loss: {running_loss / len(train_loader):.4f}")

# === Save the fine-tuned model ===
torch.save(model.state_dict(), "fine_tuned_enformer.pth")

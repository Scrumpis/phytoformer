# Observe sequence and target values along with % of target values clipped for debugging
import tensorflow as tf
import numpy as np

tfr_path = "/mnt/ufs18/rs-028/Weed_lab/projects/dl_cre/enformer/pytorch/arabidopsis_enformer/finetune_At_enformer_pytorch/fastqs/SRR32962270/tair10_atac/tfrecords
/train-0.tfr"

# Correct compression
raw_dataset = tf.data.TFRecordDataset(tfr_path, compression_type="GZIP")
#raw_dataset = tf.data.TFRecordDataset(tfr_path, compression_type="ZLIB")

# Feature schema
feature_description = {
    'sequence': tf.io.FixedLenFeature([], tf.string),
    'target': tf.io.FixedLenFeature([], tf.string),
}

for raw_record in raw_dataset.take(1):
    example = tf.io.parse_single_example(raw_record, feature_description)

    sequence_raw = tf.io.decode_raw(example['sequence'], tf.uint8)
    target_raw = tf.io.decode_raw(example['target'], tf.float16)

    print("=== Sequence ===")
    print("Flat shape:", sequence_raw.shape)
    print("Expected shape: (196608,) if single-channel sequence")
    print("Preview:", sequence_raw.numpy()[:16])

    target_vals = target_raw.numpy()

    print("\n=== Target ===")
    print("Flat shape:", target_raw.shape)
    print("Expected shape: (1536,) = 196608bp / 128bp bins")
    print("Preview:", target_raw.numpy()[:1000])

   # Clipping stats
    clipped = np.sum(target_vals == 64.0)
    total = target_vals.size
    print(f"\nClipped bins at 64.0: {clipped} / {total} ({clipped / total * 100:.2f}%)")

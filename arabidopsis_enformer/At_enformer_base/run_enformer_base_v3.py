import torch
import polars as pl
import numpy as np
import os
from enformer_pytorch import Enformer, GenomeIntervalDataset

# === Configuration ===
bed_path = '/mnt/ufs18/rs-028/Weed_lab/projects/dl_cre/enformer/pytorch/arabidopsis_enformer/test_At_enformer_base/test1_At_tss_from_gff_Chr4.bed'
fasta_path = '/mnt/ufs18/rs-028/Weed_lab/projects/dl_cre/enformer/pytorch/data/GCF_000001735.4_TAIR10.1_genomic_clean_Chr4.fa'
output_dir = 'tensors'
os.makedirs(output_dir, exist_ok=True)

# === Load dataset ===
ds = GenomeIntervalDataset(
    bed_file=bed_path,
    fasta_file=fasta_path,
    return_seq_indices=True,
    shift_augs=(-2, 2),
    context_length=196_608
)

# === Load model ===
model = Enformer.from_hparams(
    dim=1536,
    depth=11,
    heads=8,
    output_heads=dict(human=5313, mouse=1643),
    target_length=896,
)

# === Loop and save with resume ===
for i in range(len(ds)):
    out_path = os.path.join(output_dir, f"tensor_{i}.npy")
    if os.path.exists(out_path):
        print(f"[{i+1}/{len(ds)}] Skipping sample {i}, file already exists.")
        continue

    seq = ds[i]
    pred = model(seq, head='human')  # shape: (896, 5313)
    pred_np = pred.detach().cpu().numpy()

    np.save(out_path, pred_np)
    print(f"[{i+1}/{len(ds)}] Saved prediction for sample {i}")

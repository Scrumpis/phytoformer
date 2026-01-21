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

# === Load gene names from BED ===
# BED file columns: chrom, start, end, name (we want the 4th column)
bed_df = pl.read_csv(bed_path, separator="\t", has_header=False)
gene_names = bed_df[:, 3].to_list()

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

# === Loop and save with better names ===
for i in range(len(ds)):
    gene_name = gene_names[i]
    out_path = os.path.join(output_dir, f"{gene_name}_pred.npy")
    if os.path.exists(out_path):
        print(f"[{i+1}/{len(ds)}] Skipping {gene_name}, file already exists.")
        continue

    seq = ds[i]
    pred = model(seq, head='human')  # shape: (896, 5313)
    pred_np = pred.detach().cpu().numpy()

    np.save(out_path, pred_np)
    print(f"[{i+1}/{len(ds)}] Saved prediction for {gene_name}")

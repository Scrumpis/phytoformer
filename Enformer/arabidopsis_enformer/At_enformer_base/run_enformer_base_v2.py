import torch
import polars as pl
import numpy as np
from enformer_pytorch import Enformer, GenomeIntervalDataset

#filter_train = lambda df: df.filter(pl.col('column_4') == 'train')

ds = GenomeIntervalDataset(
    bed_file = '/mnt/ufs18/rs-028/Weed_lab/projects/dl_cre/enformer/pytorch/arabidopsis_enformer/test_At_enformer_base/test1_At_tss_from_gff.bed',                
       # bed file - columns 0, 1, 2 must be <chromosome>, <start position>, <end position>
    fasta_file = '/mnt/ufs18/rs-028/Weed_lab/projects/dl_cre/enformer/pytorch/data/GCF_000001735.4_TAIR10.1_genomic_clean.fa',                        # path to fa
sta file
    #filter_df_fn = filter_train,                        # filter dataframe function
    return_seq_indices = True,                          # return nucleotide indices (ACGTN) or one hot encodings
    shift_augs = (-2, 2),                               # random shift augmentations from -2 to +2 basepairs
    context_length = 196_608
    # this can be longer than the interval designated in the .bed file,
    # in which case it will take care of lengthening the interval on either sides
    # as well as proper padding if at the end of the chromosomes
    #chr_bed_to_fasta_map = {
    #    'chr1': 'chromosome1',  # if the chromosome name in the .bed file is different than the key name in the fasta file, you can rename them on the fly
    #    'chr2': 'chromosome2',
    #    'chr3': 'chromosome3',
        # etc etc
    #}
)

model = Enformer.from_hparams(
    dim = 1536,
    depth = 11,
    heads = 8,
    output_heads = dict(human = 5313, mouse = 1643),
    target_length = 896,
)

# Old:
#seq = ds[0] # (196608,)
#pred = model(seq, head = 'human') # (896, 5313)
#print(pred.shape)
#print(pred)

all_preds = []
central_bin = model.target_length // 2  # should be 768 if target_length is 1536

for i in range(len(ds)):
    seq = ds[i]
    pred = model(seq, head='human')  # shape: (1536, 5313)
    pred = pred.detach().cpu().numpy()  # convert to numpy
    all_preds.append(pred)

tss_center_preds = [p[central_bin] for p in all_preds]  # shape: [num_TSSs, 5313]
tss_center_preds = np.stack(tss_center_preds)  # numpy array centered predictions on TS

np.save("enformer_predictions_full.npy", all_preds)
np.savetxt("enformer_tss_center_predictions.csv", tss_center_preds, delimiter=",")

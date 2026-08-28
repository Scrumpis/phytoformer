# Preprocessing execution record — 2026-08-28

The isolated preprocessing run completed successfully on Slurm allocation
`16486390`, host `nfh-005`, using 80 visible CPUs. No training was run.

## Output

`/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap`

Runtime log:

`/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap.basenji_data.20260828T071133-0400.log`

The log contains exactly 176 `basenji_data_read.py` commands:

- 64: `-u sum --clip_soft 256 -s 1` (ATAC)
- 109: `-u sum --clip_soft 608 -s 1` (ChIP)
- 3: `-u sum --clip_soft 64 -s 1` (CAGE)
- hard `-c` clip commands: 0
- `Any NaNs before percentile? True`: 0
- traceback/error/failed-command lines: 0

## Independent validation

`validate_dataset.py --records` completed successfully. It checked every
TFRecord example for finite `896 x 176` targets and compared every encoded
196,608-bp sequence and record order against the corrected `sequences.bed` and
FASTA.

```text
LEAKAGE VALIDATION
train-valid overlapping input windows: 0
train-test overlapping input windows: 0
valid-test overlapping input windows: 0
duplicate windows across folds: 0
window identities vs previous no-overlap dataset: MATCH
STATUS: PASS
record counts: train=473, valid=46, test=46
```

There are 176 per-track HDF5 files and four TFRecord shards.

## SHA-256

```text
ddacc644a52006574df2d0182c13079e28d15b76b5721b9b37151c816fd682a0  sequences.bed
90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d  targets.txt
d56584cf1c28dff4ac283c20a056d86e2c666d40443b6dfcabadf6e5722b09f5  statistics.json
71940734112e766331da17cfb9e92b01ee493d4eec81ec8c4bc97c30640509b1  tfrecords/train-0.tfr
8c4cab4fbd7551a31cd06a62fa0e6e639e50ccc5a863b469cf03c17eb211977e  tfrecords/train-1.tfr
66eb87b0e11cb93822b2c70931a5af2bd65fa52b3a084cd0b8fdc443363c1600  tfrecords/valid-0.tfr
04f30a43dad957dff541cb68055a4a637db653c5f70bfd9d96e4edf6d8f7bfc0  tfrecords/test-0.tfr
3b398784025392f6463187dbce73dadd16fb6f8f2b33b0d4225b96c909cc8e0a  preprocessing log
```

The unchanged statistics hash is expected because geometry, target count, and
split counts are unchanged. The new target-manifest and TFRecord hashes reflect
the prospective target representation. Canonical datasets were not modified.

## Status

Dataset validation is **PASS** and the new dataset is eligible for the planned
isolated fine-tuning A/B run. This does not promote it to canonical status.

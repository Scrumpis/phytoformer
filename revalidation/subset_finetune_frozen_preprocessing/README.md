# Frozen-preprocessing subset fine-tuning

This workflow reproduces the verified manuscript subset identities while using
only the frozen corrected 176-track TFRecords (ATAC soft-256, ChIP soft-608,
CAGE soft-64; sum x1; corrected no-overlap windows). It does not create subset
TFRecords: the pinned trainer decodes 176 channels and slices the ordered parent
indices explicitly.

The historical series contains seven nominal per-assay sizes (1, 2, 4, 8, 16,
32, 64) and three fixed replicate selections, giving 21 fine-tuned models with
2, 4, 8, 16, 32, 64, and 128 total tracks. Each subset contains ATAC and ChIP;
CAGE was not part of this manuscript subset series. A separate 21-cell linear
probe series existed historically and is not launched here.

Historical subset membership and ordering are recovered by exact unique target
identifier. Some legacy subset descriptions predate the curated frozen parent
descriptions. Generated subset manifests therefore preserve historical ordered
identifiers but take descriptions and preprocessing fields from the frozen
parent; `subset_tracks.tsv` records both strings and labels every such update.

Trainer policy is `current_verified`: exact content exported from commit
`8cf4e01d1d01b22d02d05e1a54641085d541a2ab`, SHA-256
`732596f91eb22f9358487286a4475db190d197e5461256ae3d5b751663d9ad67`,
with helper SHA-256 `6824c5b4852fd719090db2a06f7e3d449848307407f9b2623ed7615808cfbfbf`.
Successful production subset runs establish BF16, seed 42, Adam at 1e-4,
batch 2, accumulation 8, 100 epochs maximum, patience 8, warmup 625 optimizer
steps, reverse-complement augmentation, and +/-3 bp jitter. Dates in paths are
labels only and are never used for workflow selection.

## Execution policy

The maintained training and evaluation entry points are ordinary command-line
scripts. They never allocate resources, submit jobs, or enter a container.
Activate a compatible Python environment first, or invoke these scripts from
an externally managed container/allocation. `PYTHON_BIN` may select a Python
executable; data/model/output paths may be overridden with
`PHYTOFORMER_DATA_ROOT`, `PHYTOFORMER_REFERENCE_ROOT`, `PHYTOFORMER_FASTA`,
`PHYTOFORMER_BASE_MODEL`, and `PHYTOFORMER_SUBSET_OUTPUT_ROOT`.

Final paper-reproduction README examples must nevertheless show the external
Singularity command actually used for the paper, including `--nv`, the image,
environment variables, and full scientific arguments. Conda examples are
development/parity controls only. This documentation policy and the exact
command ledger are maintained in `revalidation/PUBLICATION_COMMAND_LEDGER.md`.
Keeping Singularity outside these scripts makes them portable without obscuring
the runtime used for the published analysis.

The verified project Conda environment currently contains `tfrecord 1.14.6`
with `protobuf 4.21.12`. The audited `enformer-pytorch.sif` system Python has
the same `tfrecord` but incompatible `protobuf 3.19.6`, which lacks
`google.protobuf.internal.builder`; it must not be used unchanged for this
workflow. Preflight imports these dependencies before creating a new run.
The corrected model-runtime recipe is `zero_shot/docker/Dockerfile`. It omits
TensorFlow and TensorBoard because the verified trainer/evaluator reads records
through the standalone `tfrecord` package. TensorFlow-dependent dataset
construction remains a separate concern of
`preprocess/docker/basenji-preprocess/Dockerfile`.

The authoritative evaluator is
`revalidation/evaluate_publication_checkpoint.py`, SHA-256
`dd619886102da6cd76b4103d70263e13cb50b8a40974c5ab4d25376437423d17`.
It is the latest strict subset-capable evaluator established during this audit
and uses strict checkpoint loading, the selected-target manifest, held-out test
records only, reverse-complement TTA, BF16 evaluation autocast, and FP32 metric
calculation. Files under `finetune/dev/` and legacy scheduler wrappers are not
authoritative.

Build/verify registry:

```bash
python3 revalidation/subset_finetune_frozen_preprocessing/workflow.py --build
```

Preflight one or every subset (no writes outside this directory, no submit):

```bash
bash revalidation/subset_finetune_frozen_preprocessing/run_subset_finetune.sh --subset tair10_targets_1_rep1 --preflight-only
python3 revalidation/subset_finetune_frozen_preprocessing/workflow.py --all
```

Run training after reviewing PASS:

```bash
bash revalidation/subset_finetune_frozen_preprocessing/run_subset_finetune.sh --subset tair10_targets_1_rep1 --seed 42 --run
```

Paper-reproduction form:

```bash
singularity exec --nv \
  /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif \
  env PYTHON_BIN=/usr/bin/python \
      PHYTOFORMER_SUBSET_OUTPUT_ROOT=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_frozen_preprocessing \
  bash revalidation/subset_finetune_frozen_preprocessing/run_subset_finetune.sh \
    --subset tair10_targets_1_rep1 --seed 42 --run-direct
```

Evaluate a completed run directly on a GPU node:

```bash
bash revalidation/subset_finetune_frozen_preprocessing/evaluate_subset.sh /absolute/run/directory
```

Subset-manifest paths stored in run metadata may be absolute or
repository-relative. The wrapper preserves absolute paths and resolves relative
paths against the repository root. The evaluator also deliberately recognizes
the unambiguous legacy malformed form `<repo-root>/<absolute-path>` when the
malformed path is absent and the recovered absolute file exists. Evaluation
outputs are fail-closed; set `PHYTOFORMER_EVAL_OUTDIR` to a new path when
preserving an incomplete prior attempt.

`dataset_manifest.json`, `subset_registry.tsv`, `subset_tracks.tsv`, each subset
manifest, and every external `run_manifest.json` provide content-derived
dataset/subset/run identities. Output paths fail if already present.

The isolated Conda-versus-Singularity runtime check and optional full-training
control are documented in `parity_test/README.md`. These wrappers manage the
runtime externally; they do not alter the scheduler/container-agnostic core
training or evaluation entry points.

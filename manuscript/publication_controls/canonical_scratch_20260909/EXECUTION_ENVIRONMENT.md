> Superseded for launch guidance by [STANDALONE_SIF.md](STANDALONE_SIF.md).
> The historical environment findings below remain valid; native SIF support
> has since been independently tested and added.

# Execution environment verification, 2026-09-09

## Canonical comparator

The recovered launch path for the fixed `52a66b1b...` checkpoint uses host
Conda for both training and held-out evaluation. Neither launcher invokes
Singularity/Apptainer:

- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/run_finetune_newpreprocess.sh`
- `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/run_evaluate_newpreprocess.sh`

Both activate the environment using:

```bash
module purge
module load Conda/3
eval "$(conda shell.bash hook)"
conda activate enformer
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export PYTHONHASHSEED=42
```

Training then invokes `python -u "$trainer"` on the pinned historical source
with the recorded 176-track settings; evaluation invokes `python -u "$evaluator"`.
The exact evaluator command in the run's `provenance.json` starts with
`/mnt/home/john7932/anaconda3/envs/enformer/bin/python`.
There is no recovered canonical Singularity command to reproduce.

Run root:
`/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100`.
Training provenance is `seed42.provenance.20260828T082502-0400.txt`: job
16487749, nfh-005, start 08:25:02 and completion 09:16:18 EDT on August 28.
Evaluation provenance is
`test_evaluation_rc_tta.20260828T093011-0400/provenance.json`.
It records Python 3.10.8, Torch 2.7.0+cu126, CUDA 12.6, cuDNN 90501,
NumPy 1.26.4, SciPy 1.15.2, NVIDIA H200.
The recorded launch scripts/provenance support host Conda; they are not a
historical OS-level trace of every outer process namespace.

`launch.py` currently calls that explicit Conda Python for both subprocesses.
It has no container re-execution or Singularity/Apptainer entry. If a user
externally places it inside a container, children inherit that container;
this is different from the launcher entering one automatically.

## Current SIF

Absolute path:
`/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif`.

Recomputed SHA-256:
`c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`.

Size: 7,459,897,344 bytes. `singularity inspect` reports Docker source
`scrumpis/enformer-pytorch:0.2`, built August 28, 2026 at 13:45:26 EDT.
That is after the canonical training and evaluation. PUBLICATION_STATUS.md's
older runtime-parity entry independently identifies this hash as a rebuilt
SIF, used for a later two-track Conda-versus-Singularity evaluation check.
It is not established as the image used for the canonical full-176 run.
An older file at the same pathname must not be identified by this new hash.

## Non-training checks actually executed

1. `sha256sum` and `singularity inspect` on the absolute SIF above succeeded.
2. `singularity exec --cleanenv IMAGE python -c ...` verified native core
   imports (Torch/NumPy/SciPy/enformer_pytorch/tfrecord). Native Python is
   `/usr/bin/python`, version 3.10.12; principal package versions agree with
   the locked Conda environment, but Python does not.
3. Executed the unmodified scratch `preflight.py` under native image Python.
   It correctly failed before model construction/output creation with
   `Pinned Python version mismatch`. The frozen environment gate was not
   weakened to make this pass.
4. Executed the complete CPU scratch preflight **inside the SIF with the
   canonical Conda environment explicitly bound read-only**, command below.
   It passed data/source/package hashes, full model construction, all 572
   canonical state keys/shapes, seed42 reproducibility, changed-seed inequality,
   and prohibited learned-weight loads. Results are preserved at
   `preflight_sif_bound_canonical_conda/results.json`; state hashes match the
   host preflight exactly. No forward pass or optimizer step occurred.
5. A clean-container pytest attempt found no pytest in the canonical Conda
   environment. The earlier host tests obtained pytest from an HPC
   Python-bundle-PyPI module on PYTHONPATH. No packages were installed and no
   test dependencies were mixed into the clean container to bypass this.
   The full constructor/data preflight does not require pytest and passed.
6. Rechecked the host Conda source/environment locks and core imports with
   PYTHONPATH/PYTHONHOME removed; passed. This documents independence of the
   scientific runtime from the unrelated module-provided test runner.

Exact successful SIF CPU preflight command (no `--nv`, no GPU job):

```bash
singularity exec --cleanenv \
  --env CUDA_VISIBLE_DEVICES= --env PYTHONDONTWRITEBYTECODE=1 \
  --bind /mnt/gs21/scratch/john7932/test_phytoformer/phytoformer:/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer \
  --bind /mnt/home/john7932/anaconda3/envs/enformer:/mnt/home/john7932/anaconda3/envs/enformer:ro \
  --bind /mnt/gs21/scratch/john7932/enformer/athaliana:/mnt/gs21/scratch/john7932/enformer/athaliana:ro \
  --bind /mnt/home/john7932/.cache/huggingface:/mnt/home/john7932/.cache/huggingface:ro \
  /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif \
  /mnt/home/john7932/anaconda3/envs/enformer/bin/python \
  /mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_controls/canonical_scratch_20260909/preflight.py \
  --output /mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_controls/canonical_scratch_20260909/preflight_sif_bound_canonical_conda
```

Native preflight used the same binds and script with native `python` instead
of the absolute Conda executable; its failure demonstrates the native runtime
is not a drop-in match for this frozen package. The successful bound-Conda
test demonstrates container compatibility, not that this container was the
canonical comparator's historical execution environment. No GPU passthrough,
GPU computation, training or test evaluation was tested in this pass.

## Launch decision

READY TO LAUNCH using the documented canonical host Conda runtime. Preserve
the existing training implementation and image; do not silently substitute
the image's Python 3.10.12. The revised command presentation removes inherited
PYTHONPATH/PYTHONHOME while retaining the pinned executable. This is consistent
with the canonical launchers' module purge/Conda activation, and both source
and environment gates pass in this clean Python environment.

Candidate A, prepared only:

```bash
env -u PYTHONPATH -u PYTHONHOME /mnt/home/john7932/anaconda3/envs/enformer/bin/python /mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_controls/canonical_scratch_20260909/launch.py train --candidate A
```

Candidate B, prepared only:

```bash
env -u PYTHONPATH -u PYTHONHOME /mnt/home/john7932/anaconda3/envs/enformer/bin/python /mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_controls/canonical_scratch_20260909/launch.py train --candidate B
```

Use an existing suitable GPU allocation. No candidate run/selection/evaluation
directory was created. No training implementation or source lock changed.

# Standalone SIF release verification — 2026-09-09

**STANDALONE SIF READY TO LAUNCH. Neither Candidate A nor B was launched.**

This supersedes the earlier host-only launch guidance. The recovered comparator
used host Conda, but the current image's *native* runtime has now passed the
publication-control equivalence checks. No host Conda is required or bound.

## Image identity and native environment

- SIF: `/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif`
- SHA-256: `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`
- Native interpreter `/usr/bin/python`, Python 3.10.12, GCC 11.4.0.
- Canonical interpreter was Python 3.10.8, GCC 10.4.0.
- Both: PyTorch 2.7.0+cu126; CUDA 12.6; cuDNN 90501; NumPy 1.26.4;
  SciPy 1.15.2; enformer-pytorch 0.8.10; transformers 4.51.3;
  tfrecord 1.14.6; einops 0.8.1; protobuf 4.21.12; pandas 2.2.3.
- TensorFlow 2.11.0 was present in the comparator's host environment and is
  absent in the image. These training/evaluation paths use the tfrecord
  package and PyTorch, not TensorFlow. Native TFR decoding passed.
- Native dependency inventory, CUDA package builds and additional dependency
  versions are in `standalone_sif_evidence/construction.json`. Canonical versions
  of every transitive dependency were not preserved, so do not claim a complete
  pip-environment identity. The native extra dependencies are now pinned.
- The installed Enformer source files, intrinsic gamma table, Adam, LR scheduler
  and GradScaler files match **every original locked SHA-256 exactly**.

The original gate failed on strict Python patch-version equality. Additionally,
the implementation hard-coded the host interpreter, host package-source paths
and host intrinsic-gamma path. A version-check relaxation alone would therefore
not have produced a standalone control.

## Changes

- `control.py`: use `sys.executable`; resolve installed package resources in the
  active interpreter. Preserve the intrinsic gamma exception by exact resolved
  resource path. All learned-weight load prohibitions remain active.
- `source_lock.json`: package locations are now interpreter-relative `package:`
  entries with the **same original expected bytes**. Updated isolated source hashes.
- `environment_lock.json`: preserve original Python 3.10.8 profile and add only
  the tested 3.10.12 native-SIF profile. It requires container execution, exact
  image SHA, package/runtime versions and hashed equivalence evidence. Other
  Python patches/images/package changes fail closed.
- `launch.py`: subprocesses inherit native Python; record launcher command,
  actual container path and SHA in run provenance.
- `run_native_sif.sh`: explicit contained native-SIF execution, stage selected
  by the caller; supports installed Apptainer or Singularity.
- `standalone_equivalence.py` and `tests/test_standalone_runtime.py`: independent
  constructor/semantic checks and stdlib-only container runtime tests.
- README and this report replace host-only manual launch guidance.

No trainer, Adam/scheduler settings, accumulation, attempted-boundary warmup,
checkpoint selection, early stopping, candidate configuration, evaluator,
canonical data, preserved code or existing SIF was changed. No image rebuilt.

## Tests actually run

All runtime tests below used the existing SIF's native Python. No Conda Python
was invoked or bound. Final isolated execution additionally asserted that the
host Conda directory does not even exist in the container namespace.

1. Construction equivalence (`standalone_equivalence.py --phase construction`):
   PASS. Three full CPU constructions (42,42,43); exact hashes versus prior host
   evidence, full 572 keys/shapes versus canonical checkpoint, 176x3072 head,
   251762140 parameters, canonical data hashes. No model forward/optimizer.
2. Tiny semantics (`standalone_equivalence.py --phase semantics`): PASS. Extracted
   actual preserved and scratch update functions/callsites, without importing
   the executable trainer. CPU full and partial groups each use 627 attempted
   boundaries, 623 successful, four injected suppressed calls. Parameters, Adam
   moments, scaler, LR, warmup/plateau and temporary checkpoint round-trip agree
   exactly. This protects 625-attempt warmup semantics, including skipped calls.
3. GPU FP16 smoke: PASS on NVIDIA H200. Each of the preserved/scratch synthetic
   4→8→3 Softplus networks uses six attempted boundaries, five successful updates
   and one deliberately injected overflow. Exact paired state agreement. BF16
   linear operation, finite Softplus rates and FP32 retained array conversion
   passed. Tiny resume files lived in TemporaryDirectory and were removed.
4. Native runtime suite: **6 tests PASS**. Active interpreter propagation; no
   Conda resource path; correct intrinsic gamma hash; rejection of wrong image,
   Python or package; real train/valid TFRecord decoding and RC/jitter parity
   between the preserved and isolated dataset classes.
5. Unmodified complete CPU `preflight.py --output .../preflight_native_sif_release`:
   PASS under `--containall --cleanenv`, explicit binds only. Learned-load guards,
   fresh BN buffers, exact seeds, full architecture, manifest/data/split hashes,
   stage isolation and no candidate/test-evaluation launch all passed.
6. Final `verify_sources()` and native environment gate; generated command
   inspection; `launch.py --help`; shell syntax and source/config unchanged
   checks. No candidate output, selection or held-out evaluation directories.

Evidence: `standalone_sif_evidence/` and `preflight_native_sif_release/`.
The current source-lock hash equals the release preflight's recorded hash.
The pytest-dependent older test module was not run in native SIF because pytest
is absent; the new stdlib runtime tests and extracted canonical semantic tests
ran without installing anything.

An initial sandboxed Singularity mount failed; approved execution outside that
sandbox succeeded. The first synthetic GPU test wrongly required the final
Softplus output to be BF16. CUDA autocast promotes Softplus to FP32; the corrected
test verifies BF16 on the linear operation and FP32 storage. No production
numerical code was changed to address that test failure.

## Scope of equivalence

The Python patch/compiler difference showed no effect on tested initialization,
data, optimizer/scheduler/checkpoint or inference-precision behavior. Full-model
initial state is byte-identical. Existing preserved same-checkpoint 2-track
Conda/SIF evaluation evidence also reports exact BF16/RC-TTA prediction and metric
parity; that historical test was not rerun here. These checks justify accepting
this pinned image; they do not promise bitwise-identical 150-epoch GPU trajectories
(the canonical protocol does not force deterministic CUDA algorithms). No full
Enformer training or held-out evaluation was performed in this pass.

## Standalone manual commands — prepared, NOT executed

Run in a suitable GPU allocation. These bind only repository/output workspace,
canonical data/comparator files, pinned model cache and the image for hashing.
They do not bind a host Python environment. The random run reads the pinned
LOCAL configuration and intrinsic gamma resource, not mammalian learned weights.
The readonly model cache retains that local-path configuration behavior.

```bash
REPO=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer
SIF=/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif
PLANT_ROOT=/mnt/gs21/scratch/john7932/enformer/athaliana
HF_CACHE=/mnt/home/john7932/.cache/huggingface
```

Candidate A (random, seed42, LR2e-4, FP16, max150 epochs):

```bash
singularity exec --containall --cleanenv --nv \
  --env "CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0}" \
  --bind "$REPO:$REPO" \
  --bind "$PLANT_ROOT:$PLANT_ROOT:ro" \
  --bind "$HF_CACHE:$HF_CACHE:ro" \
  --bind "$SIF:$SIF:ro" \
  --pwd "$REPO" "$SIF" \
  python "$REPO/publication_controls/canonical_scratch_20260909/launch.py" train --candidate A
```

Candidate B (random, seed42, LR1e-4, FP16, max150 epochs):

```bash
singularity exec --containall --cleanenv --nv \
  --env "CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0}" \
  --bind "$REPO:$REPO" \
  --bind "$PLANT_ROOT:$PLANT_ROOT:ro" \
  --bind "$HF_CACHE:$HF_CACHE:ro" \
  --bind "$SIF:$SIF:ro" \
  --pwd "$REPO" "$SIF" \
  python "$REPO/publication_controls/canonical_scratch_20260909/launch.py" train --candidate B
```

On an Apptainer system, replace `singularity` with `apptainer`; flags are the same.
The current machine exposes Singularity, which is the runtime actually tested.
Equivalent convenience wrapper: `bash .../run_native_sif.sh train --candidate A`
or B. Training still performs no held-out evaluation. Existing dataset/cache
locations are required inputs, not bundled into the model-runtime image; public
users must bind their copies to the expected logical paths for this frozen control.

## Docker provenance

SIF labels recover `docker://scrumpis/enformer-pytorch:0.2`, build date
2026-08-28 13:45:26 EDT. A registry manifest digest is not preserved in the image
metadata examined; the mutable Docker tag must not be presented as an immutable
publication pin. The **local SIF SHA-256 above** is the verified pin.
The maintained recipe is `zero_shot/docker/Dockerfile`; it now includes pytest,
while this existing image does not. Thus the current recipe cannot be claimed
as a byte-exact reconstruction of the existing SIF. No Docker push, rebuild,
pull or replacement was performed or is needed for this verified local control.
A future public Docker rebuild must be given a new immutable digest and tested;
it is not automatically covered by this SIF approval.

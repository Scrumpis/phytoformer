# Installation and first run

Clone the source:

```bash
git clone https://github.com/Scrumpis/phytoformer.git
cd phytoformer
```

Python 3.11+ and Bash suffice for source checks. No Python package installation is required for those
checks. This stage-script repository has no published pip package; a packaging rewrite would not make
its different scientific runtimes interchangeable.

For scientific execution, choose the provenance-matched image from
[container execution](CONTAINER_EXECUTION.md). Preprocessing needs its Basenji/TensorFlow runtime;
training/inference use Enformer/PyTorch; figure rendering has additional R/Python/font requirements.
Use site-provided Singularity/Apptainer on HPC or Docker with a verified corresponding OCI image.
The identified model/metadata SIFs passed bounded CPU/GPU smoke checks on supported HPC;
see the execution guide for historical runtime identities. All four `v0.2.0` images are public; their
verified manifest/configuration digests are in the container guide and release metadata.
Do not substitute an unrelated host environment for a provenance-matched scientific runtime.

## Docker on a workstation

The [container guide](../containers/README.md) lists the published images and their immutable identities. Use `scrumpis/enformer-pytorch:v0.2.0` for inference/fine-tuning;
preprocessing and optional GEO metadata acquisition have separate images. Linux amd64 is the supported
platform; Apple Silicon/ARM64 execution is unverified. Docker needs no local Python environment.

```bash
export PHYTOFORMER_MODEL_IMAGE=docker.io/scrumpis/enformer-pytorch@sha256:3a3760c9db97b821bc1c12f19846339df787e6863c7cb8d01a81ff529c56a810
docker pull --platform linux/amd64 "$PHYTOFORMER_MODEL_IMAGE"
docker run --rm --network none --entrypoint python -v "$PWD:/repo:ro" -w /repo \
  "$PHYTOFORMER_MODEL_IMAGE" -B zero_shot/run_zero_shot.py --help
```

Prefer the verified immutable digest recorded for a release when repeating an experiment. A tag alone
is not evidence of a validated image. For candidate builds see [BUILDING.md](../containers/BUILDING.md).
For HPC execution, pull the same immutable model image into a new SIF and record its local identity:

```bash
export PHYTOFORMER_MODEL_IMAGE=docker.io/scrumpis/enformer-pytorch@sha256:3a3760c9db97b821bc1c12f19846339df787e6863c7cb8d01a81ff529c56a810
export MODEL_SIF=/path/to/new-enformer-v0.2.0.sif
apptainer pull "$MODEL_SIF" "docker://$PHYTOFORMER_MODEL_IMAGE"
sha256sum "$MODEL_SIF"
```

Use `singularity` instead of `apptainer` where provided. For R manuscript figures, use the separate
[plotting image and external-font commands](../reproducibility/README.md#run-the-maintained-builders);
its pinned R additions are already installed.

Set paths for your installation, outside the Git checkout:

```bash
export MODEL_SIF=/path/to/identified-model.sif
export BASENJI_SIF=/path/to/identified-preprocess.sif
export INPUTS=/path/to/read-only-inputs
export OUTPUTS=/path/to/fresh-run
mkdir -p "$OUTPUTS"
sha256sum "$MODEL_SIF"
```

Compare the checksum with the intended image record before running a stage. Keep the source and inputs
read-only in container mounts and give each run a fresh writable output directory.
Stage READMEs give commands: [prediction](../zero_shot/README.md),
[fine-tuning](../finetune/README.md), [preprocessing](../preprocess/README.md),
[annotation evaluation](../annotation/README.md).
[Artifact distribution](DATA_DISTRIBUTION.md) describes the model/data record and checksum verifier.

If a CLI cannot import its packages, check that the image matches the workflow; do not install packages
into the shared host environment. If a SIF cannot mount because FUSE/setuid is unavailable, report the
runtime boundary to the site administrator; no host fallback is certified. If CUDA is absent, distinguish
a CPU-capable command from training, which requires CUDA. For mismatched checkpoints, target order,
chromosome names or missing input paths, resolve the input contract instead of relaxing strict loading.
Historical Slurm resource requests are observations, not measured minimum requirements.

## Minimal functional example

The [zero-shot example](../examples/zero_shot/README.md) supplies a real genomic window, a pinned
pretrained checkpoint acquisition route, Docker/Apptainer commands and deterministic output checks.
It performs actual inference on CPU without the manuscript dataset.

## CLI reference

With `MODEL_SIF` set to the identified model environment, this prints the prediction interface:

```bash
singularity exec --cleanenv --bind "$PWD:/repo:ro" --pwd /repo \
  "$MODEL_SIF" python zero_shot/run_zero_shot.py --help
```

This exercises CLI startup/imports and needs no checkpoint/data/GPU. For actual inference, use the
[functional example](../examples/zero_shot/README.md) or [prediction guide](../zero_shot/README.md). The
[source testing guide](TESTING.md) covers the separate dataset-free maintenance checks.


## Arabidopsis model and dataset

Download `athaliana_176.pth` and the processed dataset using
[model/data installation](DATA_DISTRIBUTION.md#download-and-run-the-arabidopsis-model), which provides the
public download URLs, verified identities, extraction and prediction commands. For an immediate
CPU demonstration without the manuscript dataset, use the [zero-shot example](../examples/zero_shot/README.md).

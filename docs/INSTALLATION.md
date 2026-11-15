# Installation and first run

Clone the source when access is available:

```bash
git clone https://github.com/Scrumpis/phytoformer.git
cd phytoformer
python -B tools/check_release_source.py
```

Python3.11+ and Bash suffice for source checks. No Python package installation is required for those
checks. This stage-script repository has no published pip package; a packaging rewrite would not make
its different scientific runtimes interchangeable.

For scientific execution, choose the provenance-matched image from
[container execution](CONTAINER_EXECUTION.md). Preprocessing needs its Basenji/TensorFlow runtime;
training/inference use Enformer/PyTorch; figure rendering has additional R/Python/font requirements.
Use site-provided Singularity/Apptainer on HPC or Docker with a verified corresponding OCI image.
The identified model/metadata SIFs passed bounded CPU/GPU smoke checks on supported HPC;
see the dated evidence in the execution guide. A public, immutable image acquisition
contract is not yet verified. Stop at that boundary if you do not have the documented runtime.
Do not solve it by installing an unrelated host environment.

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
[Artifact distribution](DATA_DISTRIBUTION.md) describes the private model/data record and checksum verifier.

If a CLI cannot import its packages, check that the image matches the workflow; do not install packages
into the shared host environment. If a SIF cannot mount because FUSE/setuid is unavailable, report the
runtime boundary to the site administrator; no host fallback is certified. If CUDA is absent, distinguish
a CPU-capable command from training, which requires CUDA. For mismatched checkpoints, target order,
chromosome names or missing input paths, resolve the input contract instead of relaxing strict loading.
Historical Slurm resource requests are observations, not measured minimum requirements.

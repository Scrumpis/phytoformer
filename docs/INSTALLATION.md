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
see the execution guide for historical runtime identities. For a release, record the Docker manifest
digest from the successful publication workflow/GitHub release alongside your software version.
Do not substitute an unrelated host environment for a provenance-matched scientific runtime.

## Docker on a workstation

The [container guide](../containers/README.md) lists the three v0.2.0 image targets and their validation
usage. Use `scrumpis/enformer-pytorch:v0.2.0` for inference/fine-tuning;
preprocessing and optional GEO metadata acquisition have separate images. Linux amd64 is the supported
platform; Apple Silicon/ARM64 execution is unverified. Docker needs no local Python environment.

```bash
export PHYTOFORMER_MODEL_IMAGE=docker.io/scrumpis/enformer-pytorch:v0.2.0
docker pull --platform linux/amd64 "$PHYTOFORMER_MODEL_IMAGE"
docker run --rm --network none --entrypoint python -v "$PWD:/repo:ro" -w /repo \
  "$PHYTOFORMER_MODEL_IMAGE" -B zero_shot/run_zero_shot.py --help
```

Prefer the verified immutable digest recorded for a release when repeating an experiment. A tag alone
is not evidence of a validated image. For candidate builds see [BUILDING.md](../containers/BUILDING.md).
For HPC execution, use the separately identified SIF below or a validated OCI-to-SIF conversion.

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

## First command without model weights

With `MODEL_SIF` set to the identified model environment, this prints the prediction interface:

```bash
singularity exec --cleanenv --bind "$PWD:/repo:ro" --pwd /repo \
  "$MODEL_SIF" python zero_shot/run_zero_shot.py --help
```

This exercises CLI startup/imports, not inference, and needs no checkpoint/data/GPU. The local release
review executed this command in the identified SIF. Docker publication is checked by its release workflow. Actual
prediction inputs and commands are in [zero_shot](../zero_shot/README.md). The
[source testing guide](TESTING.md) covers the separate dataset-free maintenance checks.


## Arabidopsis model and dataset

The v0.2.0 model/data record is [Zenodo 10.5281/zenodo.20388787](https://doi.org/10.5281/zenodo.20388787).
The record is openly accessible; component licenses are stated on it. Download these six files:

- `athaliana_176.pth`: the full-176 fine-tuned Arabidopsis checkpoint.
- `phytoformer-v0.2.0-athaliana-dataset.tar.gz`: targets, statistics, splits and four TFRecord shards.
- `ARTIFACTS.json`, `README.md`, `SHA256SUMS` and `SOURCE_SHA256SUMS`.

The following retrieves the record's actual files. Run from a new download directory outside the Git
checkout (the deposit also contains its own `README.md`):

```bash
ZENODO_FILES=https://zenodo.org/api/records/20388787/files
for FILE in athaliana_176.pth phytoformer-v0.2.0-athaliana-dataset.tar.gz ARTIFACTS.json README.md SHA256SUMS SOURCE_SHA256SUMS; do
  curl --fail --location --output "$FILE" "$ZENODO_FILES/$FILE/content" || break
done
sha256sum -c SHA256SUMS
```

[The versioned deposit manifest](../reproducibility/manifests/zenodo-v0.2.0.json) records the scientific
identities and public-to-internal filename mapping. The download URLs above are the file links returned by the public record API. The checkpoint is 1,007,316,143 bytes, SHA-256:

```text
52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4
```

From the download directory, verify the files and extract into a fresh directory outside the repository:

```bash
sha256sum -c SHA256SUMS
mkdir phytoformer-data
tar -xzf phytoformer-v0.2.0-athaliana-dataset.tar.gz -C phytoformer-data
export PHYTOFORMER_DATA="$PWD/phytoformer-data"
export CHECKPOINT_DIR="$PWD"
```

Inference accepts `athaliana_176.pth` directly; it has no required basename. For a bounded CPU run,
provide a 196,608-bp FASTA context named `example.fa`, the complete pinned upstream snapshot
([identities](MODEL_PROVENANCE.md)), and the verified model environment. Set `GENOMES` to the FASTA's
parent, `BASE_MODEL` to that snapshot and `RUN_OUTPUT` to a fresh writable directory.
The upstream snapshot consists of [config.json](https://huggingface.co/EleutherAI/enformer-official-rough/resolve/affe5713ae9017460706a44108289b13c5fee16c/config.json)
and [pytorch_model.bin](https://huggingface.co/EleutherAI/enformer-official-rough/resolve/affe5713ae9017460706a44108289b13c5fee16c/pytorch_model.bin);
download both into `BASE_MODEL` and verify the identities in the provenance guide. These are separate
from the Arabidopsis checkpoint. From the checkout:

```bash
singularity exec --containall --cleanenv --no-home \
  --env OMP_NUM_THREADS=2,MKL_NUM_THREADS=2,OPENBLAS_NUM_THREADS=2,HF_HUB_OFFLINE=1,TRANSFORMERS_OFFLINE=1 \
  --bind "$PWD:/repo:ro,$PHYTOFORMER_DATA:/data:ro,$CHECKPOINT_DIR:/checkpoints:ro,$GENOMES:/genomes:ro,$BASE_MODEL:/base:ro,$RUN_OUTPUT:/outputs" \
  --pwd /repo "$MODEL_SIF" python -B zero_shot/run_zero_shot.py \
  --targets /data/datasets/athaliana/targets.txt --fasta /genomes/example.fa \
  --checkpoint /checkpoints/athaliana_176.pth --base-model /base \
  --outdir /outputs/predictions --device cpu --dtype fp32 --batch-windows 1
```

With Docker and the same `PHYTOFORMER_DATA`, `CHECKPOINT_DIR`, `GENOMES`, `BASE_MODEL` and
fresh `RUN_OUTPUT` directories, the equivalent CPU command is:

```bash
docker run --rm --platform linux/amd64 --network none --entrypoint python \
  --user "$(id -u):$(id -g)" -e HF_HUB_OFFLINE=1 -e TRANSFORMERS_OFFLINE=1 \
  -e OMP_NUM_THREADS=2 -e MKL_NUM_THREADS=2 -e OPENBLAS_NUM_THREADS=2 \
  -v "$PWD:/repo:ro" -v "$PHYTOFORMER_DATA:/data:ro" -v "$CHECKPOINT_DIR:/checkpoints:ro" \
  -v "$GENOMES:/genomes:ro" -v "$BASE_MODEL:/base:ro" -v "$RUN_OUTPUT:/outputs" -w /repo \
  "$PHYTOFORMER_MODEL_IMAGE" -B zero_shot/run_zero_shot.py \
  --targets /data/datasets/athaliana/targets.txt --fasta /genomes/example.fa \
  --checkpoint /checkpoints/athaliana_176.pth --base-model /base \
  --outdir /outputs/predictions --device cpu --dtype fp32 --batch-windows 1
```

GPU inference additionally needs NVIDIA Container Toolkit/compatible drivers and `--gpus all`; select
device/precision using the prediction CLI. The CPU example needs no GPU. These commands use the same
maintained inference implementation; Docker image execution must pass the release validation separately.

The input and coordinate conventions are documented in [prediction](../zero_shot/README.md).
This command uses the maintained interface; your own FASTA is not the previously validated reviewer sequence.
The checkpoint and seven dataset files do not include the runtime or upstream initialization snapshot.

Existing full-reproduction verification uses the internal path `models/athaliana/full176/model.pth`.
To use that compatibility layout, copy explicitly without overwriting an existing checkpoint:

```bash
mkdir -p "$PHYTOFORMER_DATA/models/athaliana/full176"
cp -n -- "$CHECKPOINT_DIR/athaliana_176.pth" "$PHYTOFORMER_DATA/models/athaliana/full176/model.pth"
(cd "$PHYTOFORMER_DATA" && sha256sum -c "$CHECKPOINT_DIR/SOURCE_SHA256SUMS")
```

The internal basename is preserved for existing manifests/tools. It is the same checkpoint, not another model.

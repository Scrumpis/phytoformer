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
review executes this command in the identified SIF; no public image download is asserted. Actual
prediction inputs and commands are in [zero_shot](../zero_shot/README.md). The
[source testing guide](TESTING.md) covers the separate dataset-free maintenance checks.


## Arabidopsis model and dataset

The v0.2.0 model/data record is [Zenodo 10.5281/zenodo.20388787](https://doi.org/10.5281/zenodo.20388787).
Access conditions and component licenses are stated on the record. Download these six files from that record:

- `athaliana_176.pth`: the full-176 fine-tuned Arabidopsis checkpoint.
- `phytoformer-v0.2.0-athaliana-dataset.tar.gz`: targets, statistics, splits and four TFRecord shards.
- `ARTIFACTS.json`, `README.md`, `SHA256SUMS` and `SOURCE_SHA256SUMS`.

[The versioned deposit manifest](../reproducibility/manifests/zenodo-v0.2.0.json) records the scientific
identities and public-to-internal filename mapping. Direct file URLs must come from the actual record;
no guessed download endpoint is required. The checkpoint is 1,007,316,143 bytes, SHA-256:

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
parent, `BASE_MODEL` to that snapshot and `RUN_OUTPUT` to a fresh writable directory. From the checkout:

```bash
singularity exec --containall --cleanenv --no-home \
  --env OMP_NUM_THREADS=2,MKL_NUM_THREADS=2,OPENBLAS_NUM_THREADS=2,HF_HUB_OFFLINE=1,TRANSFORMERS_OFFLINE=1 \
  --bind "$PWD:/repo:ro,$PHYTOFORMER_DATA:/data:ro,$CHECKPOINT_DIR:/checkpoints:ro,$GENOMES:/genomes:ro,$BASE_MODEL:/base:ro,$RUN_OUTPUT:/outputs" \
  --pwd /repo "$MODEL_SIF" python -B zero_shot/run_zero_shot.py \
  --targets /data/datasets/athaliana/targets.txt --fasta /genomes/example.fa \
  --checkpoint /checkpoints/athaliana_176.pth --base-model /base \
  --outdir /outputs/predictions --device cpu --dtype fp32 --batch-windows 1
```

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

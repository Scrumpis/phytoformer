# Models and processed data

## Arabidopsis v0.2.0 deposit

The model/data record is [Zenodo 10.5281/zenodo.20388787](https://doi.org/10.5281/zenodo.20388787).
Its versioned contents are defined by [zenodo-v0.2.0.json](../reproducibility/manifests/zenodo-v0.2.0.json),
which is copied unchanged to the deposit as `ARTIFACTS.json`. Access conditions and component licenses
are stated on the record. See [download and prediction commands](#download-and-run-the-arabidopsis-model) for the
six download filenames, extraction, checksum verification and direct checkpoint inference command.

- `athaliana_176.pth`: canonical seed 42 full-176 Arabidopsis fine-tuned checkpoint; 1,007,316,143 bytes.
- `phytoformer-v0.2.0-athaliana-dataset.tar.gz`: 193,678,040 bytes; exactly seven files, with 193,728,008
  uncompressed source bytes. It contains `targets.txt`, `statistics.json`, `sequences.bed` and four
  TFRecord shards under `datasets/athaliana/`.
- `README.md`, `ARTIFACTS.json`, `SHA256SUMS` and `SOURCE_SHA256SUMS`: usage, provenance and identities.

The checkpoint is separate from the dataset archive. Its public filename is `athaliana_176.pth`;
its existing logical compatibility path is `models/athaliana/full176/model.pth`. The manifest records
both explicitly. Neither the weights nor the seven dataset files were changed by that naming decision.
Inference accepts the public filename directly. Existing full-reproduction tools can use the explicit
copy command below; no implicit filename conversion is required.

The deposit covers the full-176 model and its TAIR10 dataset, not every model or input used by the paper.
The underlying [Enformer initialization](MODEL_PROVENANCE.md#upstream-initialization), a verified
execution environment and a FASTA for new inference are separate dependencies. Do not treat this
bundle as all inputs for scratch/subset/H2A.Z comparisons or cross-species analyses.

Preserve ordered target bytes. Historical file-column BigWig paths are provenance; inference and
processed TFRecord loading do not need those original mount paths. Track-consuming workflows require
an explicit path overlay. Raw-read reproduction follows authoritative accessions and the recorded
reference/preprocessing protocol; raw sequencing data are not duplicated in this deposit.

## Download and run the Arabidopsis model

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
export PHYTOFORMER_MODEL_IMAGE=docker.io/scrumpis/enformer-pytorch@sha256:3a3760c9db97b821bc1c12f19846339df787e6863c7cb8d01a81ff529c56a810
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
maintained inference implementation and the published, tested model image.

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

## Full manuscript dependencies

The frozen [65-artifact inventory](../reproducibility/manifests/data_release.json) retains exact
internal destinations, sizes, hashes, scientific roles and historical access-review fields. It is a
broader reproducibility snapshot, not the current Zenodo upload manifest. Its unchanged bytes are
bound by the manuscript integrity contract. Use the eight-file manifest above for this release;
do not interpret the larger inventory as an instruction to upload all 65 files.

[Original-grid Fig3a/b inputs](../reproducibility/data/fig3ab_inputs.json) and
[corrected-grid Fig3c inputs](../reproducibility/data/fig3c_inputs.json) remain distinct. Additional
observations, annotations, peaks, common masks and comparison checkpoints are identified by the
[current manuscript manifest](../reproducibility/manifest.json) and [reproduction guide](../reproducibility/README.md).
Their presence in an inventory is not evidence that an accessible deposit exists. Use provider
accessions where redistribution is uncertain; never substitute an arbitrary checkpoint or prediction grid.

After obtaining the relevant inputs in the documented internal layout, the existing verifier checks
identities without loading checkpoint pickle contents or downloading anything:

```bash
python -B tools/verify_release_artifacts.py --root "$PHYTOFORMER_DATA" --group retraining
# Requires the additional reference FASTA listed by the broader inventory:
python -B tools/verify_release_artifacts.py --root "$PHYTOFORMER_DATA" --group inference
```

The optional downloader accepts only reviewed HTTPS file URLs and verified sizes/hashes, rejects
escaping paths and refuses to overwrite mismatched files. The broader inventory has no verified
plant-deposit file URLs; use record-provided downloads and the extraction instructions instead of
inventing URLs. This downloader does not extract archives.

Cite the [software v0.2.0 archive](https://doi.org/10.5281/zenodo.25078369) separately from the
[model/data record](https://doi.org/10.5281/zenodo.20388787). Maintain version-specific identifiers
and any all-versions concept DOI distinctly. [Licensing](LICENSING.md) describes attribution boundaries; owner-controlled release
approvals and the GitHub-Zenodo procedure belong in the [maintainer release policy](RELEASE_POLICY.md).

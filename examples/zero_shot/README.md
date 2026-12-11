# Zero-shot prediction in one genomic window

Run the original pretrained Enformer on a real plant sequence, without fine-tuning or downloading
the manuscript dataset. The example selects two human DNase outputs and writes two BigWig tracks.
This demonstrates actual cross-species inference; the values are model signal, not calibrated plant
accessibility measurements.

## Inputs

- `sequence.fa`: 196,608 bp from *A. thaliana* TAIR10.1 chromosome 1, zero-based half-open
  `[27989760,28186368)`, reference assembly `GCF_000001735.4`. [NCBI RefSeq NC_003070.9](https://www.ncbi.nlm.nih.gov/nuccore/NC_003070.9) source data; no raw reads.
  The sequence SHA-256 is `f530667de2e8a8ff5a579c8aeadfc1dd26e5f0718e2b4c23639e5a8b947b1c70`.
- `targets.tsv`: upstream human-head channels 0 and 1, `ENCFF833POA` and `ENCFF110QGM`.
  The channel identities come from `preprocess/targets_human.txt`; no target remapping or training.
- Public initialization `EleutherAI/enformer-official-rough`, revision
  `affe5713ae9017460706a44108289b13c5fee16c`. The helper verifies the exact config/weight hashes.
  Weights are approximately 1 GB; the container is separate and substantially larger. Several GB
  of RAM are needed because this is the full pretrained architecture.

## Docker

From the repository root, with Python 3 and Docker installed:

```bash
export DEMO="$PWD/../phytoformer-demo"
export IMAGE='docker.io/scrumpis/enformer-pytorch@sha256:3a3760c9db97b821bc1c12f19846339df787e6863c7cb8d01a81ff529c56a810'
mkdir -p "$DEMO"
python3 examples/zero_shot/example.py --download-model "$DEMO/model"
docker pull "$IMAGE"
docker run --rm --network none --entrypoint python \
  -e OMP_NUM_THREADS=2 -e MKL_NUM_THREADS=2 -e OPENBLAS_NUM_THREADS=2 \
  -v "$PWD:/work:ro" -v "$DEMO:/data" -w /work "$IMAGE" \
  -B zero_shot/run_zero_shot.py --use-base-enformer --base-head human \
  --base-model /data/model --targets examples/zero_shot/targets.tsv \
  --fasta examples/zero_shot/sequence.fa --outdir /data/predictions \
  --device cpu --dtype fp32 --batch-windows 1
docker run --rm --network none --entrypoint python \
  -v "$PWD:/work:ro" -v "$DEMO:/data:ro" -w /work "$IMAGE" \
  -B examples/zero_shot/example.py --verify-output /data/predictions
```

Use a fresh output directory for a new run. Existing model downloads are reused only after checksum
verification. The helper refuses to replace mismatched files.

## Apptainer / Singularity on HPC

Use the same `DEMO` and `IMAGE` variables and model download above. Replace `apptainer` with
`singularity` if that is the runtime installed on your cluster:

```bash
apptainer pull "$DEMO/enformer.sif" "docker://$IMAGE"
apptainer exec --containall --cleanenv --no-home \
  --env OMP_NUM_THREADS=2,MKL_NUM_THREADS=2,OPENBLAS_NUM_THREADS=2 \
  --bind "$PWD:/work:ro,$DEMO:/data" --pwd /work "$DEMO/enformer.sif" \
  python -B zero_shot/run_zero_shot.py --use-base-enformer --base-head human \
  --base-model /data/model --targets examples/zero_shot/targets.tsv \
  --fasta examples/zero_shot/sequence.fa --outdir /data/predictions \
  --device cpu --dtype fp32 --batch-windows 1
apptainer exec --cleanenv --bind "$PWD:/work:ro,$DEMO:/data:ro" --pwd /work \
  "$DEMO/enformer.sif" python -B examples/zero_shot/example.py --verify-output /data/predictions
```

For a compatible GPU allocation, add `--nv` to `apptainer exec` or `--gpus all` to `docker run`,
and change `--device cpu` to `--device cuda`. No training is performed.

## Expected results

`predictions/preds_list.tsv` lists two files under `predictions/predictions/`:

```text
ENCFF833POA.pred.bin128.bw
ENCFF110QGM.pred.bin128.bw
```

Each contains **896 finite, nonnegative 128-bp bins**, covering local `[40960,155648)` of the supplied
sequence: a total of **896 × 2 predictions**. The 40,960-bp flank on each side is input context.
The verifier checks channel order, contig length, every bin coordinate, finite values and variation.
CPU FP32 example ranges are approximately 0.00646–0.18197 and 0.00698–0.15518; small numerical differences
across devices are possible. This is distinct from the reduced-capacity synthetic model fixture in CI.

For your own inputs, see [prediction](../../zero_shot/README.md). Upstream weight attribution and
terms are in [model provenance](../../docs/MODEL_PROVENANCE.md); software remains Apache-2.0.

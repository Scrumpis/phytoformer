# Build and verify container candidates

The [release map](release-images.json) records all four published `v0.2.0` identities and pins their
build bases by digest. Installation uses those public images; the commands below are for future
intentional builds. Historical SIF origin tags remain separate provenance and do not establish
whole-image equivalence. Runtime recipes do not install or upgrade scientific packages.
The model build checks all 85 active package versions against the existing frozen contract.

The three computational recipes use repository root as the build context. The root `.dockerignore` sends
only required recipes, maintained source/patch inputs and license notices; data, weights, fonts,
scientific artwork and private evidence are excluded.

```bash
# Model runtime; optional HDF5 and test tooling are separate targets.
bash containers/build_model_candidate.sh runtime
bash containers/build_model_candidate.sh test

# Preprocessing: the local float32 clipping reader and GZIP writer are verified at build time.
PREPROCESS_BASE=$(python3 -B tools/prepare_container_release.py --base-ref preprocess)
docker build --platform linux/amd64 --build-arg "PREPROCESS_RUNTIME_IMAGE=$PREPROCESS_BASE" \
  -f preprocess/docker/basenji-preprocess/Dockerfile -t phytoformer-preprocess:candidate .

# Optional GEO metadata acquisition.
GEOQUERY_BASE=$(python3 -B tools/prepare_container_release.py --base-ref metadata)
docker build --platform linux/amd64 --build-arg "GEOQUERY_RUNTIME_IMAGE=$GEOQUERY_BASE" \
  -f preprocess/docker/geoquery/Dockerfile -t phytoformer-metadata:candidate .
```

Preprocessing checks the executed TensorFlow 2.19.0 / NumPy 2.1.3 environment and bwa-mem2 2.2.1, recovered
from the unchanged manuscript preprocessing SIF. The patched reader is copied directly from
`preprocess/scripts/basenji_data_read.py`, not duplicated or fetched from a fork. Its SHA-256 and the
existing GZIP writer's SHA-256 must match before a build succeeds. Scientific files remain unchanged.

The model runtime uses the 85 active versions in `zero_shot/docker/frozen-runtime-packages.json`.
Its analysis target adds only h5py 3.12.1; the test target adds pinned pytest tools without dependency
upgrades. Both recheck the frozen runtime. Source CI's PyYAML 6.0.2 and production PyYAML 6.0.3 remain
separate. Vendored metadata is recorded separately from installed scientific distributions.

CLI checks use source mounted read-only and do not download models:

```bash
docker run --rm --network none --entrypoint python -v "$PWD:/repo:ro" -w /repo \
  phytoformer-model-runtime:candidate -B zero_shot/run_zero_shot.py --help
docker run --rm --network none --entrypoint python3 -v "$PWD:/repo:ro" \
  phytoformer-preprocess:candidate /repo/preprocess/scripts/filter_metadata.py --help
```

Docker build/runtime validation must run on a Docker-capable host or in the manual candidate workflow.
Local SIF results do not certify these Docker builds. Source-only checks can run without Docker:

```bash
python3 -B tools/prepare_container_release.py --validate-configuration
python3 -B -m unittest discover -s tests/release_checks -v
```

After an image is published and verified, Docker and Apptainer can use the same immutable OCI identity:

```bash
: "${PHYTOFORMER_MODEL_OCI:?set the reviewed docker.io/image@sha256:digest}"
: "${PHYTOFORMER_NEW_SIF:?set a new output filename}"
test ! -e "$PHYTOFORMER_NEW_SIF"
apptainer pull "$PHYTOFORMER_NEW_SIF" "docker://$PHYTOFORMER_MODEL_OCI"
sha256sum "$PHYTOFORMER_NEW_SIF"
apptainer exec --cleanenv --bind "$PWD:/repo:ro" --pwd /repo "$PHYTOFORMER_NEW_SIF" \
  python -B zero_shot/run_zero_shot.py --help
```

Add `--nv` for Apptainer GPU use or `--gpus all` for Docker GPU use, with the documented host drivers.
A converted SIF can have different bytes from the historical SIF; record its hash and source OCI digest
separately. Never replace the recorded publication SIF identity. The manuscript R/font environment has
additional requirements described in [container execution](../docs/CONTAINER_EXECUTION.md).

## Manuscript plotting

Build with the restricted plotting context:

```bash
docker build --platform linux/amd64 -t phytoformer-plots:candidate -f plots/Dockerfile plots
```

The recipe reuses the published plots base by digest and installs only the four source/hash-pinned
versions already used by the manuscript. It does not upgrade the base R/Bioconductor packages.
The optional candidate-workflow plots job checks exact versions and genomic-package imports.
The published `v0.2.0` plotting image already contains these additions and has passed exact-image
HPCC rendering with external licensed Arial. Users should pull its
[immutable release digest](README.md), rather than rebuild or mount an extra R library.
The historical SIF/library route remains documented for original analysis environments.

For future approved plotting builds, use the
[plotting-only workflow and HPCC validation](README.md#publish-a-version). It uses this same Dockerfile
and restricted context; HPCC validates the resulting OCI digest with external licensed fonts and native
Cairo/librsvg export. Publication promotes the validated manifest without another build and leaves the
computational images and the approved source tag untouched.

# Build and verify container candidates

The [release map](release-images.json) pins existing Docker Hub bases by digest. The model SIF records
`scrumpis/enformer-pytorch:0.2` as its origin; that tag's recovered digest is a candidate, not proof of
whole-image/SIF equivalence. New runtime recipes do not install or upgrade scientific packages.
The model build checks all 85 active package versions against the existing frozen contract.

All three release recipes use repository root as the build context. The root `.dockerignore` sends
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
separate. The 10 earlier inventory discrepancies were vendored metadata, not missing global packages.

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
Exact artwork still needs external licensed Arial; the [reproduction guide](../reproducibility/README.md)
also documents a fresh-library build in the historical SIF. A SIF/library pass is distinct from
validation of a newly built Docker image. No new plots image is published by these commands.


For independent plotting publication from the approved tag, use the
[plotting-only workflow and HPCC validation](README.md#publish-the-plotting-environment-independently).
Its build uses this exact Dockerfile and restricted context; HPCC validates the resulting OCI digest,
not the historical SIF. Licensed fonts are mounted externally. The R additions are baked into that
candidate, so do not mount the historical external R library when validating it. Native SVG export
remains the explicitly documented HPCC Cairo/librsvg stage. Publishing promotes the validated manifest
without another build; the three computational images and the existing Git tag remain unchanged.

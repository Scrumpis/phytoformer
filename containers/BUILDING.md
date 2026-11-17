# Release-candidate container commands

The unchanged historical SIF has passed bounded CPU/H200 checks. A new image is a separate candidate.
The original `zero_shot/docker/Dockerfile` remains a rebuild reference, not an exact description of that
SIF. Its missing pytest/h5py and PyYAML mismatch are reconciled by separating dependency roles:

| Layer | Dependencies and verification |
|---|---|
| runtime | Immutable verified OCI counterpart of c10042…; no package installation; required 85 active package versions checked, including PyYAML 6.0.3 |
| analysis | Optional h5py 3.12.1, installed without changing dependencies; needed for HDF5 preprocessing/audits, not the successful core model path |
| test | pytest 7.4.0 and explicit test dependencies, reusing frozen versions where already present; production versions checked again |

No numerical package is upgraded. The validated SIF is not changed. Frozen metadata is an expected
version contract, not proof that an arbitrary OCI base equals the historical SIF. Supply its verified
immutable source reference; there is deliberately no floating default. No build was run here.

```bash
export MODEL_RUNTIME_IMAGE='docker.io/scrumpis/enformer-pytorch@sha256:<verified-64-hex-digest>'
bash containers/build_model_candidate.sh runtime
bash containers/build_model_candidate.sh test

docker run --rm --network none --entrypoint python \
  phytoformer-model-runtime:candidate -B /opt/phytoformer/check_release_runtime.py \
  --expected /opt/phytoformer/frozen-runtime-packages.json --imports

docker run --rm --network none --entrypoint python \
  -v "$PWD:/repo:ro" -w /repo phytoformer-model-test:candidate \
  -B -m pytest -p no:cacheprovider tests/publication_readiness tests/h2az_only -m 'not hpc'
```

Replace the placeholder with the actual digest before executing. Docker/Podman are unavailable here,
and the matching OCI digest has not been recovered. The helper rejects a floating tag before any build.
The optional CI model job requires this input and builds runtime/test targets without registry credentials
or push. A test-image pass remains pending; the completed historical HPC profile is not repeated.

For preprocessing/plots, existing build contexts remain unchanged. These recipes are still candidates
with floating upstream packages and unresolved full-pipeline locks; no new validated image is asserted:

```bash
docker build -t phytoformer-preprocess:candidate -f preprocess/docker/basenji-preprocess/Dockerfile preprocess/docker
docker build -t phytoformer-plots:candidate -f plots/Dockerfile plots
# Explicit unresolved preprocessing prerequisite:
docker run --rm --entrypoint bash phytoformer-preprocess:candidate -lc 'command -v bwa-mem2'
```

The current recipe lacks bwa-mem2. Recover the executed aligner/version before changing that environment.
The plots candidate installs Liberation Sans for the separate public plotting entry point; frozen builders
retain external licensed fonts. No TTF/OTF program is sent in that build context. GEOquery remains an
optional acquisition auxiliary; do not silently unify distinct R/Bioconductor versions.

After approved OCI publication, convert the same immutable identity for HPC rather than inventing a new recipe:

```bash
: "${PHYTOFORMER_MODEL_OCI:?set reviewed image@sha256:digest}"
: "${PHYTOFORMER_NEW_SIF:?set a new output filename}"
test ! -e "$PHYTOFORMER_NEW_SIF"
apptainer pull "$PHYTOFORMER_NEW_SIF" "docker://$PHYTOFORMER_MODEL_OCI"
sha256sum "$PHYTOFORMER_NEW_SIF"
apptainer inspect --json "$PHYTOFORMER_NEW_SIF"
apptainer exec --cleanenv "$PHYTOFORMER_NEW_SIF" python -B /opt/phytoformer/check_release_runtime.py \
  --expected /opt/phytoformer/frozen-runtime-packages.json --imports
```

These future commands are not uploads or authorization to publish. Store source commit/dirty-file review,
OCI digest, SIF hash, package/license inventory and test receipts. A converted SIF may have different bytes;
the old profile's checksum must not be silently repointed at it.

## Active inventory correction

The former static inventory contained **93 entries**, not the 98 stated in older reports. Ten mismatches
came from setuptools’ vendored dist-info: eight packages were not independently installed; packaging
and importlib_metadata had different active versions. The corrected contract checks **85 active
packages** and retains all 10 vendor records separately with their metadata paths and original versions.
The paired constraints now describe the active environment. No package was installed, removed or upgraded.

A fresh `check_release_runtime.py --imports` passes all 85 identities in the unchanged c10042… SIF
with user-site packages disabled and no test overlay. Three regression tests protect active/vendor
separation and fail-closed version checks. This resolves the inventory defect, **not** the missing
OCI digest, unexecuted build, whole-image equivalence or full training validation.

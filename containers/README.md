# Container build and release plan

Recipes stay in their existing working build contexts. This directory supplies one release map;
the model release wrapper is distinct from the preserved historical rebuild recipe.
The [current scientific manifest](../reproducibility/manifest.json) maps validated figure/model
runtimes. [Container execution](../docs/CONTAINER_EXECUTION.md) records preprocessing identities.
Immutable source OCI digests remain unrecovered; no arbitrary rebuild is claimed to match a SIF.

| Image role | Canonical recipe | Build context | Evidence / blocker |
|---|---|---|---|
| Preprocess | `preprocess/docker/basenji-preprocess/Dockerfile` | `preprocess/docker` | Includes sibling `basenji_minimal/`; building from the recipe directory alone misses COPY inputs. Missing bwa-mem2; floating scientific dependencies; two historical SIF hashes |
| Model | `zero_shot/docker/Dockerfile.release` | `zero_shot/docker` | Requires verified immutable OCI counterpart of HPC-tested SIF; runtime preserves all 85 active versions; optional HDF5/test layers. Original Dockerfile unchanged; new build pending |
| Plots | `plots/Dockerfile` | `plots` | Historical R4.3.3/Bioconductor smoke; packages/base not locked to immutable build artifacts; mixed Python/R figure chain |
| Metadata acquisition | `preprocess/docker/geoquery/Dockerfile` | `preprocess/docker/geoquery` | Existing separate R/GEOquery tool; preserve while acquisition dependencies are reconciled; no automatic extra GHCR image |

Proposed names follow the actual Git remote owner, lowercased for OCI:
`ghcr.io/scrumpis/phytoformer-preprocess`, `ghcr.io/scrumpis/phytoformer-model`,
`ghcr.io/scrumpis/phytoformer-plots`. These are proposed release names, not claims that images exist.
Use semantic version tags plus recorded immutable digests, with source commit, recipe hash, dependency
inventory and validation report. Historical SIFs and new builds are separate artifact identities.
Do not repoint a historical tag and call it the publication environment.

[Manual candidate CI](../.github/workflows/container-candidates.yml) builds locally without credentials,
registry write permission or push. Preprocessing/plot images build by explicit workflow dispatch;
the large model build is an additional opt-in. No workflow was triggered here.
Model CPU pytest uses the test target, not the frozen production SIF or ordinary PR checks. The unchanged
historical SIF passed bounded CPU/H200 checks on supported HPC; candidate builds still need validation.
Preprocess/plot floating upstream dependencies can still break their candidate builds.

Local candidate commands, **prepared and unexecuted here**:

```bash
docker build -t phytoformer-preprocess:candidate -f preprocess/docker/basenji-preprocess/Dockerfile preprocess/docker
MODEL_RUNTIME_IMAGE='image@sha256:<verified-64-hex-digest>' bash containers/build_model_candidate.sh test
docker build -t phytoformer-plots:candidate -f plots/Dockerfile plots
```

A publishing workflow is deliberately not enabled. Its approved future form should depend on successful
build/CPU checks, an explicit protected release environment, minimal `packages: write` permission,
version-tag validation, manifest-list/digest capture and container license/provenance review. Publish
separate image roles; avoid automatic publication on every push. Add registry cache only once its
location and permissions are approved. A source tag alone must not publish images in this preparation.

After a verified image has been published, workstations and HPC should use the **same OCI identity**.
The following require `MODEL_IMAGE` to contain the reviewed full `ghcr.io/...@sha256:...` reference:

```bash
docker run --rm --gpus all --network none --entrypoint python \
  -v "$PWD:/repo:ro" -w /repo "${MODEL_IMAGE:?set a verified immutable OCI reference}" \
  zero_shot/run_zero_shot.py --help

apptainer pull model.sif "docker://${MODEL_IMAGE:?set a verified immutable OCI reference}"
sha256sum model.sif
apptainer exec --nv --cleanenv --bind "$PWD:/repo:ro" --pwd /repo model.sif \
  python zero_shot/run_zero_shot.py --help
```

Record the locally produced SIF hash as well as the source OCI digest; conversion metadata can produce
a different SIF file even for the same OCI source. Extend mounts explicitly for read-only data and a new
writable output directory. Preprocessing/plots use the same pattern without GPU flags.
No OCI pull/conversion/build or GPU command was run in this task.
Detailed runtime/analysis/test targets, dependency roles and exact verification commands are in
[build and verification commands](BUILDING.md). PyYAML 6.0.3 is
a frozen production dependency; h5py is optional for the core model path, required by HDF5 workflows;
pytest is test-only. Source CI's separate PyYAML 6.0.2 pin is not the scientific runtime.

See [execution evidence](../docs/CONTAINER_EXECUTION.md), [testing](../docs/TESTING.md), and
[release gate](../docs/PUBLIC_DISTRIBUTION.md).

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

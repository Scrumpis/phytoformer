# Container build and release plan

Recipes stay in their existing working build contexts. This directory supplies one release map;
the model release wrapper is distinct from the preserved historical rebuild recipe.
[The machine inventory](../reproducibility/manifests/containers.json) records recipe hashes and13
freshly hashed local SIFs. Immutable source OCI digests remain unrecovered.

| Image role | Canonical recipe | Build context | Evidence / blocker |
|---|---|---|---|
| Preprocess | `preprocess/docker/basenji-preprocess/Dockerfile` | `preprocess/docker` | Includes sibling `basenji_minimal/`; building from the recipe directory alone misses COPY inputs. Missing bwa-mem2; floating scientific dependencies; two historical SIF hashes |
| Model | `zero_shot/docker/Dockerfile.release` | `zero_shot/docker` | Requires verified immutable OCI counterpart of HPC-tested SIF; runtime preserves all 98 recorded versions; optional HDF5/test layers. Original Dockerfile unchanged; new build pending |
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
[CONTAINER_COMMANDS.md](../docs/release_preparation_20261114/CONTAINER_COMMANDS.md). PyYAML 6.0.3 is
a frozen production dependency; h5py is optional for the core model path, required by HDF5 workflows;
pytest is test-only. Source CI's separate PyYAML 6.0.2 pin is not the scientific runtime.

See [execution evidence](../docs/CONTAINER_EXECUTION.md), [testing](../docs/TESTING.md), and
[release gate](../docs/release_preparation_20261114/PUBLIC_RELEASE_GATE.md).

# Docker environments

Public release targets use the existing Docker Hub repositories and the software version:

| Image | Purpose | Needed for ordinary prediction? |
|---|---|---|
| `scrumpis/enformer-pytorch:v0.2.0` | Plant inference, fine-tuning and Python evaluation | Yes |
| `scrumpis/basenji-preprocess:v0.2.0` | Raw-read processing and TFRecord construction | No, when data are already processed |
| `scrumpis/geoquery:v0.2.0` | Optional GEO metadata acquisition | No |

[release-images.json](release-images.json) records immutable candidate bases and separately approved
release sources. A candidate base or a successful runner-local build is not a preserved release image.
Only verified registry digests recorded after an approved persistent run can be promoted. All recovered bases are Linux amd64; ARM64/Apple Silicon
execution has not been tested. The model base is approximately 8 GB compressed; provide adequate disk
(at least 30 GiB free and 200,000 free inodes before pulling/building) and CPU memory.

The existing recipes preserve their pinned runtime packages. They copy the local licensed Basenji
sources and the already maintained reader patch, verify its identity, and include software notices.
There is no mutable Basenji fork checkout. The original model Dockerfile is a historical rebuild
reference; use `Dockerfile.release` through the commands below. Built runtimes and the original SIFs
remain separate identities until tested. The optional `plots/Dockerfile` serves figure-preview work;
it is not one of the three Docker Hub release roles or a certified replacement for manuscript R environments.

## Build and test without publishing

From repository root, with Docker and Python 3 available:

```bash
bash containers/build_model_candidate.sh test
docker run --rm --network none --entrypoint python -e CUDA_VISIBLE_DEVICES= \
  -e OMP_NUM_THREADS=2 -e MKL_NUM_THREADS=2 -v "$PWD:/repo:ro" -w /repo \
  phytoformer-model-test:candidate -B -m pytest -p no:cacheprovider \
  tests/publication_readiness tests/h2az_only tests/reproducibility tests/container -m 'not hpc'
```

The small-capacity inference fixture uses the standard Enformer library and production sequence/bin
geometry. It does not replace loading the real checkpoint or validating manuscript results. The
[installation guide](../docs/INSTALLATION.md#arabidopsis-model-and-dataset) documents real-checkpoint use.
Full build commands and runtime boundaries are in [BUILDING.md](BUILDING.md).

## GitHub Actions and versioned publication

Ordinary PRs/pushes run source/release and portable integration checks. To enable the model CPU job,
set `PHYTOFORMER_MODEL_CPU_CI=true` and, when needed, `PHYTOFORMER_MODEL_CPU_RUNNER` to a suitable runner
label. Without that opt-in the job is explicitly skipped; no scientific CI pass is implied.
Model jobs log Docker storage and remove unused .NET, Android and Haskell SDKs plus unused Docker
images/cache only on disposable GitHub-hosted Ubuntu 24 runners. Local/self-hosted runners are checked
without cleanup. Insufficient capacity fails before the pull; use the existing runner-label setting
for a larger machine. Capacity checks do not establish that a build has passed.
The [candidate workflow](../.github/workflows/container-candidates.yml) manually builds preprocessing
and metadata images, plus model/plots when selected. `preserve_candidates=false` performs no registry
writes. For one final persistent run, select all three release roles (`build_model=true`), leave the
model override blank and specify the exact reviewed `expected_sha`.

## Preserve validated candidates, then promote

The three final repositories are public. Use **one existing private Docker Hub repository** for staging,
selected by the owner; this workflow does not create repositories or change visibility. It checks Hub
metadata for `is_private=true` before uploading. Missing, public or unverifiable destinations fail closed.

Reuse the existing `dockerhub-release` GitHub environment for both manual stages. Configure required
approval where supported by the account plan; an environment name alone does not enforce review.
Allow the temporary release branch, `dev` and reviewed `v*` tags. Final publication additionally
requires an exact tag/version/SHA gate, so permitting candidate branches does not permit public pushes.
Keep its two secrets environment-scoped: `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN` (read/write the
selected private staging repository and the three final repositories).

| Environment variable setting | Value / when to set |
|---|---|
| `PHYTOFORMER_DOCKER_STAGING_REPOSITORY` | Existing private `scrumpis/<name>` selected by the owner |
| `PHYTOFORMER_DOCKER_CANDIDATE_APPROVED_SHA` | Exact reviewed source commit before an authorized preservation run |
| `PHYTOFORMER_DOCKER_RELEASE_APPROVED_VERSION` | `v0.2.0` only when final image publication is approved |
| `PHYTOFORMER_DOCKER_RELEASE_APPROVED_SHA` | Exact final tag commit only when publication is approved |
| `PHYTOFORMER_DOCKER_TAGS_IMMUTABLE` | `true` only after final registry version-tag protections are configured |

These are GitHub environment **Variables**, not shell settings to commit. Do not set the final approval
variables merely to build private candidates. Set only version tags immutable on final Docker Hub
repositories (for example `^v[0-9]+\.[0-9]+\.[0-9]+$`), leave `latest` mutable, and protect staging
`candidate-*` tags as well. Coordinate other publishers: client checks alone cannot eliminate the
check/write race, and removing registry-side protection invalidates the immutability acknowledgement.

Only after explicit upload authorization, dispatch the candidate workflow with `preserve_candidates=true`.
Each role uploads its already-tested local image under a unique commit/run/attempt tag, verifies the
registry manifest and its configuration against the tested image, and records `source_ref`,
`source_commit`, configuration digest and run evidence in the job summary. No image is rebuilt to upload.
The model's production target passes CLI/runtime checks and a CPU forward fixture; its separate test
layer runs the scientific suite. Preview plots are not among the persisted release images.

After the whole run passes, review/copy the three records into [release-images.json](release-images.json),
set its `staging_repository`, and commit only those bindings. Never invent the digests or mark a
runner-local image as preserved. Keep staging tags/digests accessible until publication is verified.

Integrate through `dev` then `main`. The [release workflow](../.github/workflows/dockerhub-release.yml)
is manual only: branch pushes and GitHub release events cannot publish images. After the approved
GitHub version tag/release exists, dispatch on that tag with its exact commit and `publish=true`.
The protected jobs recheck sources and the preserved images, then copy their manifests within Docker
Hub without rebuilding. Existing identical version tags are reused; conflicting versions fail before
writes. Every version digest is verified before Docker Hub `latest` aliases move to the same images;
final digests are recorded in the publishing summary. GitHub uses exact version tags only.

The validated source commit must be an ancestor of the final release, and all source bytes must match
except `containers/release-images.json`. Normal merge commits are supported. Any other intervening source
change requires another validated candidate build, rather than silently mixing code and image versions.
Actual registry upload/promotion requires an authorized hosted run; offline tests do not prove it occurred.

A container correction can use the next software patch version, e.g. v0.2.1, updating citation/release
metadata and image bindings while leaving scientific code and artifacts unchanged. Never replace the
old image tag or repoint its recorded digest. Use one semantic version scheme, not separate image counters.

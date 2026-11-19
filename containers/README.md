# Docker environments

Public release targets use the existing Docker Hub repositories and the software version:

| Image | Purpose | Needed for ordinary prediction? |
|---|---|---|
| `scrumpis/enformer-pytorch:v0.2.0` | Plant inference, fine-tuning and Python evaluation | Yes |
| `scrumpis/basenji-preprocess:v0.2.0` | Raw-read processing and TFRecord construction | No, when data are already processed |
| `scrumpis/geoquery:v0.2.0` | Optional GEO metadata acquisition | No |

[release-images.json](release-images.json) records immutable candidate bases and separately approved
release sources. A candidate base is not proof of a validated release. No v0.2.0 image has been
published or certified by this configuration. All recovered bases are Linux amd64; ARM64/Apple Silicon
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
and metadata images, plus model/plots when selected. It has no login or image push.

After candidate validation, an independently authorized registry staging step must make reviewed
candidate manifests available by digest in the corresponding existing Docker Hub repositories.
Record those identities and actual validation evidence as `source_ref`/`validated` in the release map.
Do not set these fields merely because a base tag was found or a recipe passed static checks.

The [release workflow](../.github/workflows/dockerhub-release.yml) runs on a published GitHub release
or manual dispatch. Before registry writes it repeats source tests and validates the approved image
environments. Publishing also requires a protected `dockerhub-release` environment, approved-version
and immutable-tag opt-ins, and Docker Hub Secrets. It reuses identical version tags, refuses version conflicts,
then updates Docker Hub `latest` aliases to the same digests after all version tags verify. Only
version tags should be immutable; `latest` must remain mutable. It captures actual image digests in its
job summary. GitHub retains exact version tags only. Ordinary pushes never publish images; no workflow
creates a tag or GitHub release. See the [release policy](../docs/RELEASE_POLICY.md).

A container correction can use the next software patch version, e.g. v0.2.1, updating citation/release
metadata and image bindings while leaving scientific code and artifacts unchanged. Never replace the
old image tag or repoint its recorded digest. Use one semantic version scheme, not separate image counters.

# Docker environments

Use Linux amd64 images matching the software version:

The following are the intended release tags. On December 9, 2026, their registry manifests
returned 404; the pinned historical bases remain public. All three candidate builds and the
model scientific CPU suite passed on November 19. Owner-approved publication is still required;
see the [release checklist](../docs/RELEASE_CHECKLIST.md). These tags become usable after that step.

| Image | Purpose |
|---|---|
| `scrumpis/enformer-pytorch:v0.2.0` | Inference, fine-tuning and Python evaluation |
| `scrumpis/basenji-preprocess:v0.2.0` | Raw-read processing and TFRecord construction |
| `scrumpis/geoquery:v0.2.0` | Optional GEO metadata acquisition |

`latest` follows the most recently published version. Use exact version tags or recorded manifest
digests for reproducibility. ARM64/Apple Silicon execution is unverified. Docker commands mount the
source checkout; model weights and datasets are downloaded separately. See [installation](../docs/INSTALLATION.md).
The optional `plots/Dockerfile` serves figure-preview work, not the exact manuscript R environment.

## Build and test

[release-images.json](release-images.json) pins the existing bases and recipes. Scientific dependencies
are not upgraded during a release. [BUILDING.md](BUILDING.md) gives local commands and OCI-to-SIF usage.
The manual [candidate workflow](../.github/workflows/container-candidates.yml) performs build-only checks.
Source PRs/pushes never publish images; the optional model CPU job uses `PHYTOFORMER_MODEL_CPU_CI=true`.

Model jobs log free space/inodes and remove unused SDKs/images/cache only on disposable GitHub-hosted
Ubuntu 24 runners. Local/self-hosted runners receive no cleanup. If capacity is insufficient, select an
existing larger Docker-capable runner with `PHYTOFORMER_MODEL_CPU_RUNNER`. The release job keeps all
three tested images on one runner, removes its test-only image after CPU tests, and does not export
large image archives or transfer them between jobs.

## Publish a version

The manual [Docker Hub release workflow](../.github/workflows/dockerhub-release.yml) builds all three
images from the exact reviewed commit, runs source/integration checks, runtime/CLI smoke tests and the
scientific CPU suite, then publishes only if **all** checks pass. `publish=false` builds/tests only.
No private staging repository, candidate registry or digest-binding approval step is needed.

1. Configure repository Secrets `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN` with write access to the
   three existing repositories. Do not put credentials in Git.
2. On each Docker Hub repository, make only version tags immutable, for example
   `^v[0-9]+\.[0-9]+\.[0-9]+$`; leave `latest` mutable. The helper checks the actual Hub settings,
   rather than relying on an approval variable. It does not change settings.
3. Integrate through `dev` and `main`, verify source CI, and create the approved version tag on main.
4. Dispatch the release workflow on that tag with `version=v0.2.0`, the exact 40-character
   `expected_sha`, and `publish=true`. Normal commits and GitHub release events never publish images.
5. Verify the successful job and copy its recorded manifest digests into the GitHub release notes.
   Then publish the GitHub release and verify the documented image pulls.

The publisher checks every local image's platform, source revision and configuration before writes.
Existing identical version contents are reused without pushing; conflicting versions are rejected.
After pushes it verifies registry manifest/configuration identities. Only after every version verifies
does it update `latest` to the matching manifests. Registry immutability closes concurrent-writer races;
coordinate publishers and do not disable protection. Multi-repository publication is not transactional:
on network/registry failure, inspect the recorded successful digests and existing tags before retrying;
never delete or overwrite a version to recover automatically.

The small CPU forward fixture uses standard Enformer with reduced capacity and full sequence/bin
geometry. It is distinct from real-checkpoint inference and manuscript reproduction. The
[installation guide](../docs/INSTALLATION.md#arabidopsis-model-and-dataset) documents those inputs.
A container-only correction uses the next software patch version; never replace an existing version tag.

# Docker environments

Use only the environments needed for your stage. All listed registry repositories are public;
Linux amd64 is supported. Images mount the source checkout; weights and datasets are separate.

| Environment | Published tag | Registry | Immutable manifest digest |
|---|---|---|---|
| Model: prediction, fine-tuning, evaluation, Python figures | `0.2` | [scrumpis/enformer-pytorch](https://hub.docker.com/r/scrumpis/enformer-pytorch) | `sha256:86029f217ca116d7d8ffad804894da9cc17182ab76123b35831217a4457313d6` |
| Read alignment, coverage and TFRecords | `latest` | [scrumpis/basenji-preprocess](https://hub.docker.com/r/scrumpis/basenji-preprocess) | `sha256:15db167697a4473f305e80e0e974e20504f7c064da07a899893c4a9074d29508` |
| Optional GEO metadata | `1.0` | [scrumpis/geoquery](https://hub.docker.com/r/scrumpis/geoquery) | `sha256:13c0dff1d95660a057984db225640d36781393edb632eb0c8024efe77f30b33a` |
| R figures and genomic-track plots | `0.0.1` | [scrumpis/phytoformer-plots](https://hub.docker.com/r/scrumpis/phytoformer-plots) | `sha256:8431fab75520d48c759da4633afc751daf5d84eacc1f72dd56069bc96853fc60` |

Pin the digest for reproducibility, particularly for preprocessing, whose published tag is mutable.
No `v0.2.0` container tag is available yet. The versioned publication workflow below is a maintainer
procedure, not an installation command. ARM64/Apple Silicon execution is unverified.

## Docker and HPC

```bash
export IMAGE=docker.io/scrumpis/enformer-pytorch@sha256:86029f217ca116d7d8ffad804894da9cc17182ab76123b35831217a4457313d6
docker pull --platform linux/amd64 "$IMAGE"
# HPC: Apptainer or Singularity can pull the same OCI manifest.
apptainer pull model.sif "docker://$IMAGE"
apptainer exec --cleanenv --bind "$PWD:/repo:ro" --pwd /repo model.sif \
  python -B zero_shot/run_zero_shot.py --help
```

Substitute `singularity` for `apptainer` where provided by your HPC site. Mount inputs read-only and
an external output directory writable; add `--nv` for GPU execution. The
[functional example](../examples/zero_shot/README.md) gives full CPU/GPU prediction commands.
OCI-to-SIF conversion yields a new SIF identity: record its SHA-256 and OCI digest together.
The historical manuscript SIFs have separately recorded hashes in [execution environments](../docs/CONTAINER_EXECUTION.md).

### Manuscript plotting

`phytoformer-plots:0.0.1` supports the R-based Fig1, Fig2 and ED5 workflow. Exact final rendering also
requires the compatible R4.3 library (systemfonts 1.3.1, ggplot2 3.5.0, patchwork 1.2.0, svglite 2.2.2),
licensed Arial fonts and native librsvg/Cairo export.
[The source-pinned installer](../plots/install_library.R) rebuilds the four exact library additions
without upgrading base packages; include textshaping 1.0.4 as specified in its lock file. See [commands and requirements](../reproducibility/README.md#fonts-and-rendering-dependencies).
Python figures use the model image. `plots/Dockerfile` is the maintained public plotting recipe;
its recipe adds the same pinned library to the published base. A new Docker build needs separate validation
before publication.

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
[installation guide](../docs/DATA_DISTRIBUTION.md#download-and-run-the-arabidopsis-model) documents those inputs.
A container-only correction uses the next software patch version; never replace an existing version tag.

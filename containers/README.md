# Docker environments

Use only the environments needed for your stage. All listed registry repositories are public;
Linux amd64 is supported. Images mount the source checkout; weights and datasets are separate.

| Environment | Published tag | Registry | Immutable manifest digest |
|---|---|---|---|
| Model: prediction, fine-tuning, evaluation, Python figures | `v0.2.0` | [scrumpis/enformer-pytorch](https://hub.docker.com/r/scrumpis/enformer-pytorch) | `sha256:3a3760c9db97b821bc1c12f19846339df787e6863c7cb8d01a81ff529c56a810` |
| Read alignment, coverage and TFRecords | `v0.2.0` | [scrumpis/basenji-preprocess](https://hub.docker.com/r/scrumpis/basenji-preprocess) | `sha256:a7a129ba96b411fb1f198a724436b6d50b8d9091db00793549b3091658a46da5` |
| Optional GEO metadata | `v0.2.0` | [scrumpis/geoquery](https://hub.docker.com/r/scrumpis/geoquery) | `sha256:a27d1cba14c637d9d64c9e26f5c1f5cf17491491e655c24184e6234cdf9105a8` |
| R figures and genomic-track plots | `v0.2.0` | [scrumpis/phytoformer-plots](https://hub.docker.com/r/scrumpis/phytoformer-plots) | `sha256:ce9c79afc061aa95535baab6d2e2047b8be69a2abeb6cabc9c8b9dc492bf0b10` |

All four environments are published at `v0.2.0`; their `latest` tags resolve to the same digests.
Use the immutable references above for reproducibility. Version tags are protected against overwrite.
ARM64/Apple Silicon execution is unverified. Image/configuration identities, source commits and
publication runs are recorded in [release-images.json](release-images.json).

## Docker and HPC

```bash
export IMAGE=docker.io/scrumpis/enformer-pytorch@sha256:3a3760c9db97b821bc1c12f19846339df787e6863c7cb8d01a81ff529c56a810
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

`scrumpis/phytoformer-plots:v0.2.0` includes the exact R packages needed for Fig1, Fig2 and ED5:
ggplot2 3.5.0, systemfonts 1.3.1, textshaping 1.0.4, svglite 2.2.2 and patchwork 1.2.0, with the
existing Bioconductor genomic packages. No additional R-library installation or host R-library mount
is needed. Licensed Arial fonts remain external; native librsvg/Cairo supplies the documented
SVG→PDF/450-dpi PNG export stage. See the
[copy-pasteable reproduction commands](../reproducibility/README.md#run-the-maintained-builders).
Python manuscript figures use the model image.

The published plotting digest was pulled into Singularity on MSU HPCC and rendered all 33 required
SVG/PDF/PNG figure and panel files. The four canonical PNGs were byte-identical to their references.
The [release metadata](release-images.json) records the validated SIF and receipt hashes. OCI-to-SIF
conversion can produce different SIF bytes on another installation; preserve the OCI digest and record
your converted SIF's SHA-256 separately. Font programs are never included in the public image.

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

All four `v0.2.0` images are already published. Installing or publishing the GitHub release does not
require another image build. Preserve the existing Git tag and the image identities above.

For an intentionally approved future software version, update the existing version/source bindings
and workflow checkout ref, then use the maintained manual workflows:

- [Computational images](../.github/workflows/dockerhub-release.yml): build the three computational
  images from the exact approved tagged commit, run source/integration and scientific CPU checks,
  then publish only after every image passes. `publish=false` builds/tests without registry writes.
- [Plotting image](../.github/workflows/plotting-release.yml): build only the plotting recipe from the
  approved tag and push a unique unversioned candidate. Validate its exact digest on HPCC using the
  helper below, then use `stage=publish` with that digest and the complete external `validation.json`.
  Publication promotes the same validated manifest to its version tag and then `latest`; it does
  not rebuild or write the computational repositories. A successfully uploaded candidate remains
  recoverable by digest if later verification fails; do not rerun a build to recover it.

```bash
python3 -B tools/plotting_release.py validate \
  --source /path/to/clean-approved-tag-checkout \
  --digest sha256:REPLACE_WITH_REVIEWED_DIGEST \
  --font-dir /path/to/licensed-arial --out /path/to/new-persistent-validation-directory
```

Run the helper from the maintained control checkout. It verifies the source/tag, OCI configuration,
baked-in package versions and both font hashes, runs the maintained Fig1/Fig2/ED5 producers, and
exports every format using the documented native HPCC Cairo/librsvg stage. Scientific SVG geometry,
labels and positions must match canonical references. Its receipt binds the digest, converted SIF,
fonts and all 33 output hashes and belongs in persistent storage outside Git.

Both publishers use repository Secrets `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN` with read/write
access to the four existing Docker Hub repositories. Keep version tags immutable, for example
`^v[0-9]+\.[0-9]+\.[0-9]+$`, and `latest` mutable; the helpers verify actual public Hub settings.
Registry writes require manual dispatch and project-owner approval. Ordinary pushes and GitHub
release events never publish containers. Existing identical version contents are reused; conflicting
immutable versions are rejected. Inspect actual registry state after failures; never delete or
overwrite a published version to recover.

The `v0.2.0` [GitHub release](https://github.com/Scrumpis/phytoformer/releases/tag/v0.2.0) and
[Zenodo software archive](https://doi.org/10.5281/zenodo.25078369) identify the existing approved tag.
For future approved releases, include all four manifest digests and verify the separate software
archival. Keep software citations current in the living README/CFF through ordinary documentation
review; citation updates need no software version increment or container build.
See [release policy](../docs/RELEASE_POLICY.md).

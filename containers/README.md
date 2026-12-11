# Docker environments

Use only the environments needed for your stage. All listed registry repositories are public;
Linux amd64 is supported. Images mount the source checkout; weights and datasets are separate.

| Environment | Published tag | Registry | Immutable manifest digest |
|---|---|---|---|
| Model: prediction, fine-tuning, evaluation, Python figures | `v0.2.0` | [scrumpis/enformer-pytorch](https://hub.docker.com/r/scrumpis/enformer-pytorch) | `sha256:3a3760c9db97b821bc1c12f19846339df787e6863c7cb8d01a81ff529c56a810` |
| Read alignment, coverage and TFRecords | `v0.2.0` | [scrumpis/basenji-preprocess](https://hub.docker.com/r/scrumpis/basenji-preprocess) | `sha256:a7a129ba96b411fb1f198a724436b6d50b8d9091db00793549b3091658a46da5` |
| Optional GEO metadata | `v0.2.0` | [scrumpis/geoquery](https://hub.docker.com/r/scrumpis/geoquery) | `sha256:a27d1cba14c637d9d64c9e26f5c1f5cf17491491e655c24184e6234cdf9105a8` |
| R figures and genomic-track plots | `0.0.1` | [scrumpis/phytoformer-plots](https://hub.docker.com/r/scrumpis/phytoformer-plots) | `sha256:8431fab75520d48c759da4633afc751daf5d84eacc1f72dd56069bc96853fc60` |

The three computational environments are published at `v0.2.0`; their `latest` tags currently resolve
to the same digests. The plotting `v0.2.0` image is pending the independent validation/publication
procedure below; `0.0.1` is its available historical base. Pin digests for reproducibility.
ARM64/Apple Silicon execution is unverified.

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
This initial three-image publication has completed for `v0.2.0`; do not rerun it to add plotting.
The independent plotting procedure below leaves those images untouched.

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
A correction to an already-published image requires the next software patch version. First publication
of the missing plotting environment from the unchanged approved source is described below.

### Publish the plotting environment independently

The manual [plotting workflow](../.github/workflows/plotting-release.yml) runs on `main` and checks out
unchanged `v0.2.0` image source separately from the maintained publication helper. It never builds or
writes the other three repositories; their six version/latest references are checked before and after.
Use the same Docker Hub Secrets, with write access to **scrumpis/phytoformer-plots**, and keep its
version tags immutable and `latest` mutable.

1. Dispatch **Plotting image → stage=build** on `main`. This builds only `plots/Dockerfile`, checks the
   baked-in package versions and absence of Arial, and publishes a uniquely named unversioned
   `candidate-…` tag in the existing public plotting repository. The job summary records its digest.
2. On HPCC, use that **digest**, a clean checkout of `v0.2.0`, and the original external licensed fonts:

   ```bash
   python3 -B tools/plotting_release.py validate \
     --source /path/to/clean-v0.2.0-checkout \
     --digest sha256:REPLACE_WITH_CANDIDATE_DIGEST \
     --font-dir /path/to/licensed-arial --out /path/to/new-external-validation-directory
   ```

   Run the helper from the maintained `main` checkout. It pulls the exact OCI digest into a new SIF,
   records its SHA-256, verifies the seven R package versions and both font hashes, and runs the
   approved Fig1/Fig2/ED5 producers with source/fonts mounted read-only. No host R library is mounted.
   The documented native HPCC Cairo/librsvg step exports all 33 SVG/PDF/PNG figure/panel files at
   450 dpi. Scientific geometry, labels and their positions are compared with canonical references.
   `validation.json` stays outside Git; it contains identities and checks, never font programs.
3. After a successful HPCC run, dispatch **stage=publish** on `main` with `candidate_digest` and the
   complete `validation.json` as `validation_receipt`. The helper checks the receipt's source/tag,
   image/configuration, fonts and full-format output identities. It promotes the **same manifest** to
   `v0.2.0` and then `latest`, without rebuilding, and verifies both digests. Conflicting immutable
   tags stop publication. The job summary records the final identity.
4. Record that plotting digest alongside the three published digests in this table,
   [release-images.json](release-images.json) and the GitHub release notes. Only then advertise all
   four `v0.2.0` tags as available.

The plotting recipe, pinned sources and scientific inputs are unchanged from the existing release tag.
This first publication needs no new software version or moved Git tag. A necessary recipe/dependency
correction would require a separate version decision before publication. Proprietary fonts remain
external. Python manuscript figures continue to use the already-published model image.

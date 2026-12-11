# Releases

Use `dev → main` for reviewed changes. A versioned release is a separate, intentional step.
Obtain project-owner approval before merging new changes into main, creating a version tag or
publishing versioned artifacts.
Use Git commits, pull requests and release notes for development history. Keep temporary release
checklists, validation receipts and account-setting records outside tracked source.

The default branch is a living repository. Routine README, documentation, badge, link and citation
metadata updates use normal review and source checks. They do not require a software version
increment, container rebuild, GitHub release or new Zenodo deposit. The version being cited and
existing container/artifact identities stay unchanged during documentation-only maintenance.

Published Git tags, versioned containers and archived scientific artifacts remain immutable.
A future peer-reviewed manuscript may intentionally accompany a new software version; updating
its journal citation alone does not require one.

## Software and containers

Tag the exact approved main-branch commit as `v0.2.0`; never move a published tag. The manual
[Docker workflow](../.github/workflows/dockerhub-release.yml) builds, tests and publishes the three
versioned Docker Hub images on one runner. It uses the existing pinned recipes, preserves tested
images until all checks pass, and requires only the two Docker Hub repository Secrets described in
[the container guide](../containers/README.md#publish-a-version). No private registry or approval
variables are required. Ordinary pushes and GitHub release events cannot publish images.

Docker Hub version tags must be immutable and `latest` mutable; the helper verifies registry policy,
rejects conflicting existing versions, and records final manifest/configuration digests. Update
`latest` only after all version tags verify. Registry failures can leave a partial set of validated
images: inspect actual state and the job summary before retrying. Do not automatically delete, roll
back, overwrite, or rebuild an existing published version to recover.

The initial three computational `v0.2.0` images are published. The missing plotting environment may be
published independently from the **unchanged existing tag** using the manual
[plotting workflow](../.github/workflows/plotting-release.yml) and the exact-image HPCC validation
[procedure](../containers/README.md#publish-the-plotting-environment-independently). This adds its first
version tag without rebuilding the other images or moving the Git tag; it is not an image correction.
Changing a published image's recipe, dependencies or scientific implementation requires a new version.

After all four environments pass their required validation/publication, publish the GitHub release for
that exact tag and include all four image digests. Repository visibility changes, releases and registry writes require project-owner authority;
no workflow changes visibility or creates GitHub releases automatically. Before announcing the release,
verify anonymous source, image and data access. Preserve original scientific artifacts and checkpoints.

## Data and citation

The public checkpoint/dataset record is [10.5281/zenodo.20388787](https://doi.org/10.5281/zenodo.20388787).
Its six files, extraction paths and scientific identities are documented in
[installation](DATA_DISTRIBUTION.md#download-and-run-the-arabidopsis-model) and the
[versioned deposit manifest](../reproducibility/manifests/zenodo-v0.2.0.json).
The public checkpoint is `athaliana_176.pth`; internal compatibility paths remain unchanged.
Software is Apache-2.0; project-controlled checkpoint/data contributions are scoped CC BY 4.0,
with third-party conditions retained. See [licensing](LICENSING.md).

The software DOI is separate from the data DOI. If using GitHub–Zenodo software archiving, enable it
for **Scrumpis/phytoformer only**, after making that repository public and before publishing its first
GitHub release. Keep the private archive integration off. A tag or draft release alone does not
establish a software deposit. Verify the generated software version, creators, snapshot and DOI,
then cross-link the two records without inventing a software DOI.

The manuscript is the [bioRxiv version 1 preprint](https://www.biorxiv.org/content/10.64898/2026.12.09.772491v1),
posted December 10, 2026, DOI `10.64898/2026.12.09.772491`. Its DOI is separate from both software
and model/data identifiers. `CITATION.cff` retains software metadata at the top level and records the
manuscript and model/data deposit as separate typed references.

After software archival, add the assigned software DOI to the live README/CFF. Add any subsequent
journal identifier when available. Intentional version changes to software/containers require
corresponding source/citation metadata updates and fresh appropriate validation.

[Zenodo GitHub setup](https://help.zenodo.org/docs/vcs/enable-repository/),
[CFF metadata](https://help.zenodo.org/docs/vcs/describe-software/citation-file/) and
[Docker tag protection](https://docs.docker.com/docker-hub/repos/manage/hub-images/immutable-tags/).

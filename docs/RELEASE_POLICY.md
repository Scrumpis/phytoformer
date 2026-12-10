# Releases

Use `dev → main → versioned release`. The November 19 preparation was integrated through
PR #1: main `8c3447b28e6fc0255f447f1063caf7e338626853` has the same tree as
dev `a8e30132db24bce6007d45b166f17f3f0fd5bcf0`. Do not repeat that integration.
Future preparation belongs on `dev`; no permanent release branch is needed.
Keep `Scrumpis/phytoformer-private-archive` private and read-only.

The [release checklist](RELEASE_CHECKLIST.md) records the December 9 public-access verification,
completed CI evidence and remaining owner settings/approvals. Obtain owner approval before merging
new changes into main, creating the tag or publishing versioned artifacts.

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

After the image workflow passes, publish the GitHub release for that exact tag and include its image
digests. Repository visibility changes, releases and registry writes require project-owner authority;
no workflow changes visibility or creates GitHub releases automatically. Before announcing the release,
verify anonymous source, image and data access. Preserve original scientific artifacts and checkpoints.

## Data and citation

The public checkpoint/dataset record is [10.5281/zenodo.20388787](https://doi.org/10.5281/zenodo.20388787).
Its six files, extraction paths and scientific identities are documented in
[installation](INSTALLATION.md#arabidopsis-model-and-dataset) and the
[versioned deposit manifest](../reproducibility/manifests/zenodo-v0.2.0.json).
The public checkpoint is `athaliana_176.pth`; internal compatibility paths remain unchanged.
Software is Apache-2.0; project-controlled checkpoint/data contributions are scoped CC BY 4.0,
with third-party conditions retained. See [licensing](LICENSING.md).

The software DOI is separate from the data DOI. If using GitHub–Zenodo software archiving, enable it
for **Scrumpis/phytoformer only**, after making that repository public and before publishing its first
GitHub release. Keep the private archive integration off. A tag or draft release alone does not
establish a software deposit. Verify the generated software version, creators, snapshot and DOI,
then cross-link the two records without inventing a software DOI.

`CITATION.cff` contains software metadata. Update the live default-branch README/CFF with the actual
software, bioRxiv and journal identifiers when available; citation/link updates do not require a new
scientific software release or moving the v0.2.0 tag. Version changes to software/containers require
corresponding source/citation metadata updates and fresh appropriate validation.

[Zenodo GitHub setup](https://help.zenodo.org/docs/vcs/enable-repository/),
[CFF metadata](https://help.zenodo.org/docs/vcs/describe-software/citation-file/) and
[Docker tag protection](https://docs.docker.com/docker-hub/repos/manage/hub-images/immutable-tags/).

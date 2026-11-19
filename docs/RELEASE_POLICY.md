# Release and versioning policy

Phytoformer versions software source, model/data artifacts and container images separately. Scientific
changes require their own review and evidence. Metadata or path changes do not recompute results.
The [distribution scope](PUBLIC_DISTRIBUTION.md), [licensing](LICENSING.md) and
[model provenance](MODEL_PROVENANCE.md) define the relevant boundaries.

## Repository and history boundaries

Use `Scrumpis/phytoformer` for reviewed software. `Scrumpis/phytoformer-private-archive` is the original
private history resource: retain it privately and read-only. Never merge contaminated ancestors from
an old clone or assume current-tree exclusions remove earlier Git objects. Visibility changes, history
rewrites, pushes, tags, data publication and registry publication each require explicit owner approval.

## Internal release gates

These are approval requirements, not archive metadata or evidence of completed authorization:

- Preserve third-party licenses, attribution, provider terms and licensed-font requirements.
  Project-controlled software uses Apache-2.0; project-controlled checkpoint adaptations,
  processed-data compilation and metadata use CC BY 4.0. Neither grant relicenses third-party material.
- Keep software/data creators, funding and citation metadata accurate. `CITATION.cff` records the
  approved software creator; add a software DOI only after the archival release actually assigns it.
- Review historical disclosure and source/package exclusions. Preserve private backups and original science.
- Supply usable, validated environments and actual immutable image identities. Existing recipes are
  candidates; rebuilding one does not establish equivalence with a frozen SIF.
- Run hosted source CI on the integrated release commit. Local tests and historical inference evidence
  do not establish a new GitHub Actions, container-build or full-pipeline result.
- Approve data publication, image publication, source tagging, GitHub release publication and visibility
  separately. Both repositories remain private until the relevant explicit authorization is given.

Component-specific terms and source attribution for the Arabidopsis deposit are documented in
[licensing](LICENSING.md#current-arabidopsis-modeldata-deposit). Preserve its notices and source-accession
crosswalk when publishing; other artwork, annotations and future images retain their separate terms.

## Artifact and metadata contract

The v0.2.0 research-data record is `10.5281/zenodo.20388787`. Reuse the existing record instead of minting
a duplicate. [The versioned deposit manifest](../reproducibility/manifests/zenodo-v0.2.0.json) is the
canonical source for `ARTIFACTS.json`; it contains permanent scientific identities, not workflow status.
The public checkpoint is `athaliana_176.pth`; the existing internal path remains
`models/athaliana/full176/model.pth`. Installation documents the mapping. Never rename original run files.

Upload only the six files listed in [installation](INSTALLATION.md#arabidopsis-model-and-dataset),
not private QC, backups or Git history. Preserve uniquely needed old draft contents before replacement.
Regenerate deliverable checksums after changing metadata. The dataset archive contains only seven
scientific files, so edits to its external README/manifest do not require recompression.

CITATION.cff supplies software metadata. Use actual creators and version, and the actual release date
when set. Do not invent a DOI or date. A data DOI is not a software DOI. No competing `.zenodo.json`
is required; it would override CFF metadata in Zenodo's integration.

## Docker release safeguards

[release-images.json](../containers/release-images.json) binds the three manuscript roles to
`scrumpis/basenji-preprocess:v0.2.0`, `scrumpis/geoquery:v0.2.0` and
`scrumpis/enformer-pytorch:v0.2.0`. Unresolved identities/validation fields are intentional fail-closed
release gates. Recover the exact scientific runtime and preprocessing prerequisites before approval.

The [release workflow](../.github/workflows/dockerhub-release.yml) runs on a published release or
manual dispatch. It validates reviewed image environments before publishing; manual dispatch defaults
to validation without registry writes. It does not rebuild published release images. Fill each source with a validated immutable digest in the same Docker Hub repository.
Reuse an existing identical version tag; conflicting version tags must never be overwritten.
Before publication, configure required reviewers on `dockerhub-release`, restrict it to reviewed tags,
make only version tags immutable (e.g. `^v[0-9]+\.[0-9]+\.[0-9]+$`), leave `latest` mutable,
and coordinate other publishers. An environment name alone does not enforce approval. Add `DOCKERHUB_USERNAME`/`DOCKERHUB_TOKEN` environment secrets only through
authorized account configuration. Set `PHYTOFORMER_DOCKER_RELEASE_APPROVED_VERSION=v0.2.0` and
`PHYTOFORMER_DOCKER_TAGS_IMMUTABLE=true` only after approval and protection setup.

The helper checks all sources/targets before writing, rechecks each destination and verifies resulting
digests. After all version tags verify, it sets each Docker Hub `latest` alias to the same reviewed
digest without rebuilding packages. GitHub uses exact version tags only. Registry
immutability closes the check/write race. Authentication/network failures must not be treated as missing
tags. Stop on partial failure; inspect registry state before retrying, without automatic rollback/deletion.
Validate real promotion behavior with separately approved candidates before the release operation.
Published-release events still require the approved-version variable, immutable-tag acknowledgement
and protected-environment approval. Ordinary branch pushes never publish images. Actual resulting
digests are captured in the publishing job summary. A container-only fix can use the next semantic
patch version with unchanged scientific code; keep citation/release metadata and image tags aligned.

See [immutable tags](https://docs.docker.com/docker-hub/repos/manage/hub-images/immutable-tags/)
and [manifest promotion](https://docs.docker.com/reference/cli/docker/buildx/imagetools/create/).

## Release sequence

1. Resolve the gates above; verify the six data deliverables in the existing Zenodo draft.
2. After approval, integrate source privately, run actual hosted CI and review the exact main commit.
3. Build/test or reuse approved images and record immutable digests and actual validation evidence.
4. After tag authorization, confirm `v0.2.0` is absent locally/remotely, create it on the reviewed main
   SHA and push only that tag. Never move a released tag. Dispatch image publication separately on
   that reviewed tag with its exact 40-character SHA and `publish=true` only after approval.
5. After separate authorization, expose only the intended resources/software repository. Keep the
   historical archive private. The existing model/data record and software archive remain separate.
6. Before publishing the first GitHub release, enable production Zenodo integration for
   **Scrumpis/phytoformer only**, leaving the historical archive OFF. GitHub documents public repository
   access for this integration. A tag push or draft release alone is not a verified software deposit.
7. Publish the GitHub release only after approval; wait for Zenodo processing and inspect its version,
   creators, source snapshot and actual software DOI. Cross-link the software and data records. Record
   version and concept DOIs separately; update default-branch citation metadata without moving the tag.

[Enable GitHub archiving](https://help.zenodo.org/docs/github/enable-repository/),
[CFF metadata](https://help.zenodo.org/docs/github/describe-software/citation-file/) and
[GitHub's archiving guidance](https://docs.github.com/en/repositories/archiving-a-github-repository/referencing-and-citing-content)
explain the external integration. No automated visibility or release-creation step is configured here.

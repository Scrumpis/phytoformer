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

- Confirm authority over original software, artwork, derived records and the checkpoint/head adaptation,
  including institutional/contributor obligations, upstream attribution, provider terms and lawful font use.
  Apache-2.0 software licensing does not clear all model/data or figure rights.
- Approve actual software/data creators, funding, component-specific licenses and citation metadata.
  CC BY 4.0 is selected only for project-controlled licensable checkpoint adaptations, processed-data
  compilation and metadata; software remains Apache-2.0. Selecting terms is not proof of authority.
  The collective `Phytoformer contributors` placeholder must be resolved before software publication.
- Review historical disclosure and source/package exclusions. Preserve private backups and original science.
- Supply usable, validated environments and actual immutable image identities. Existing recipes are
  candidates; rebuilding one does not establish equivalence with a frozen SIF.
- Run hosted source CI on the integrated release commit. Local tests and historical inference evidence
  do not establish a new GitHub Actions, container-build or full-pipeline result.
- Approve data publication, image publication, source tagging, GitHub release publication and visibility
  separately. Both repositories remain private until the relevant explicit authorization is given.

Third-party permission evidence for the eight-file Arabidopsis deposit is documented in
[licensing](LICENSING.md#current-arabidopsis-modeldata-deposit): original-weight Apache terms,
CC BY port terms and NCBI molecular/GEO distribution policies. The deposit README carries the
required model notices/license and the manifest identifies all source accessions. No additional
provider-specific permission requirement was identified in the selected retained records. Do not
confuse final owner authorization/license choices with an asserted third-party prohibition, or extend
this conclusion to unrelated artwork, annotations or future images. Preserve these conditions when
publishing; actual ownership of original contributions is not inferred from commit authorship.

The remaining project-authority gate is concrete: the current manuscript identifies MSU resources,
BASF sponsorship and FFAR/consortium support. Confirm the applicable employment and funding agreements
with the PI and authorized MSU unit/office, including any sponsor/collaborator approval actually required.
Do not infer a sponsor veto merely from funding or a separate copyright merely from coauthorship.
[MSU's research-data policy](https://rio.msu.edu/research-data) gives the PI custodial responsibilities
and defers to specific sponsor data agreements; stewardship alone is not a copyright determination.
[MSU's open-source guidance](https://innovationcenter.msu.edu/wp-content/uploads/2025/01/faculty-patent-handbook_01-16-25.pdf)
points developers to chair/dean authorization and consistency with sponsor obligations. If MSU owns
copyright, apply [BOT 617 section VI](https://trustees.msu.edu/governance/policies/bot-617)'s external-licensing
provisions. Retain actual approval/authority evidence privately; no agreement was supplied or inferred here.
This gate is distinct from publishing clicks, GitHub history review, Docker validation and CI.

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

The [manual workflow](../.github/workflows/dockerhub-release.yml) defaults to offline checks and
performs no build. Fill each source with a validated immutable digest in the same Docker Hub repository.
Reuse an existing identical version tag; conflicting version tags must never be overwritten.
Before publication, configure required reviewers on `dockerhub-release`, restrict it to reviewed tags,
set Docker Hub immutable version tags, and coordinate other publishers. An environment name alone
does not enforce approval. Add `DOCKERHUB_USERNAME`/`DOCKERHUB_TOKEN` environment secrets only through
authorized account configuration. Set `PHYTOFORMER_DOCKER_RELEASE_APPROVED_VERSION=v0.2.0` and
`PHYTOFORMER_DOCKER_TAGS_IMMUTABLE=true` only after approval and protection setup.

The helper checks all sources/targets before writing, rechecks each destination and verifies resulting
digests. It promotes manifests without rebuilding packages or writing `latest` aliases. Registry
immutability closes the check/write race. Authentication/network failures must not be treated as missing
tags. Stop on partial failure; inspect registry state before retrying, without automatic rollback/deletion.
Validate real promotion behavior with separately approved candidates before the release operation.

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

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

The [candidate workflow](../.github/workflows/container-candidates.yml) defaults to build/test only.
Its optional preservation mode requires an owner-approved source SHA and the protected
existing `dockerhub-release` environment. The owner selects one existing private Docker Hub repository;
privacy is checked before upload. Unique candidate tags preserve tested images by manifest digest,
without rebuilding. The [container guide](../containers/README.md#preserve-validated-candidates-then-promote)
lists the exact secrets, variables and protection settings. A successful runner-local build alone does
not supply a retained registry identity.

Review the whole persistent run, copy the three verified records and staging repository into the
release map, and commit the bindings. The final tagged tree must preserve the validated source bytes
except that map. Merge commits preserve provenance; changes to any other source require revalidation.

The [release workflow](../.github/workflows/dockerhub-release.yml) is manual only. Neither a branch
push nor publishing a GitHub release triggers image publication. It requires explicit `publish=true`,
the exact owner-approved version/SHA, the reviewed tag, registry version-tag protection and the
shared protected `dockerhub-release` environment. Preflight pulls/tests the recorded digests without building.
Promotion copies those exact manifests within Docker Hub; identical tags are reused and conflicting
version tags fail. It verifies every resulting version digest before updating mutable `latest` aliases.
GitHub retains exact version tags only. Never make `latest` immutable.

Registry immutability is an owner configuration, not an automatic Docker Hub guarantee. The helper
checks all sources/targets before writes and rechecks destinations, but client checks alone cannot
close concurrent-writer races. Coordinate publishers and protect version/candidate tags. On partial
failure, inspect actual registry state before retrying; there is no automatic rollback or deletion.

See [immutable tags](https://docs.docker.com/docker-hub/repos/manage/hub-images/immutable-tags/)
and [manifest promotion](https://docs.docker.com/reference/cli/docker/buildx/imagetools/create/).

## Release sequence

Use `dev → main → versioned release`; no permanent release-preparation branch is required.
Integrate the current temporary release branch into `dev` with one normal merge PR after checking its
live head; do not squash/rebase away the validated source history. Retire that branch only after
integration approval. Subsequent preparation happens on `dev` and follows the normal main review.

1. Run source CI and container validation on the exact reviewed source commit.
2. After explicit registry-upload authorization, preserve the tested candidates privately; review actual
   manifest/config identities and commit the approved release bindings. Do not rebuild to promote.
3. Integrate the validated work into `dev`, then `main`, preserving history and running source CI on
   the final main commit. Candidate-source byte checks permit only the binding-file change.
4. After separate tag/release authorization, verify `v0.2.0` is absent and create it on that approved main
   commit. Never move a released tag. Publish the GitHub release only after explicit approval.
5. Dispatch Docker promotion on that exact tag with its reviewed SHA and `publish=true`, after protected
   environment approval. Verify version and `latest` registry digests against the approved candidates.
6. After separate authorization, publish the prepared checkpoint/dataset record at
   `10.5281/zenodo.20388787`; no new data licensing audit or duplicate DOI is needed.
7. Verify actual public artifact downloads, image digests, README references and software/data citations.
   Repository visibility is a separate owner decision; keep the historical archive private.

Before the first public GitHub release, enable production Zenodo integration for **Scrumpis/phytoformer
only**, leaving the historical archive OFF. Inspect the generated software DOI, creators, version and
source snapshot; cross-link the separate data DOI. Update default-branch citation metadata afterward
without moving the tag. A tag push or draft release alone is not a verified software deposit.

[Enable GitHub archiving](https://help.zenodo.org/docs/github/enable-repository/),
[CFF metadata](https://help.zenodo.org/docs/github/describe-software/citation-file/) and
[GitHub's archiving guidance](https://docs.github.com/en/repositories/archiving-a-github-repository/referencing-and-citing-content)
explain the external integration. No automated visibility or release-creation step is configured here.

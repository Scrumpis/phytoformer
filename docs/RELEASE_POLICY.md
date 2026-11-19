# Release and versioning policy

Phytoformer separates software source, model/data artifacts and container images. Scientific changes
require their own evidence and review; a presentation/path-only cleanup does not recompute results.
The [distribution scope](PUBLIC_DISTRIBUTION.md) defines what is currently proposed for publication.

## Repositories and branches

- `https://github.com/Scrumpis/phytoformer`: independent clean-history repository, ID 1460743453.
- `https://github.com/Scrumpis/phytoformer-private-archive`: original repository/records, ID 920242704.
- Both remain PRIVATE. Main holds the accepted source baseline; dev contains the integrated
  presentation work. Further scientific simplification is on a dedicated local branch for review.
- Main holds validated source snapshots; dev is for reviewed development. Never merge contaminated
  ancestors from an old clone. Preserve private original-history bundles and migration maps.

Private transfer verification matched all 690 accepted commit identities and scientific trees. New-repo
old-object fetch/API/raw checks rejected the removed font programs; the owner reported both old-SHA
archive links returned 404 with normal repository access. No GitHub-wide cache/backend purge is claimed.

## Publication gates

Public visibility, tags/releases, data/DOI publication and registry pushes each need explicit owner
approval. Choose semantic software versions when assigning a release; no version/tag is invented here.
Record the actual source commit, tests, artifact checksums and environment identities for a release.
Only actual CI runs may be reported as passed; local checks are not a GitHub Actions result.

Original software is Apache-2.0; retained artwork/data, dependencies and weights have distinct terms.
Author redistribution/licensed-font-use sign-off and named citation approval remain separate.
`CITATION.cff` is conservative development metadata until those citation fields are approved.
See the [current gate](PUBLIC_DISTRIBUTION.md) and
[licensing](LICENSING.md). An unbuilt recipe is a candidate, not a validated historical image.

## v0.2.0 preparation and exact approval sequence

The first intended public software release is **v0.2.0**. This section prepares execution; it does not
approve any push, tag, Docker write, DOI publication or visibility change. Both repositories stay private
until the owner explicitly approves the relevant transition. The historical archive is read-only and must
never be enabled for public GitHub-Zenodo archiving.

### Current prepared materials

The existing research-data draft, DOI **10.5281/zenodo.20388787**, now has an owner-local staging package:
a separately downloadable unchanged model.pth, a seven-file dataset archive preserving
`datasets/athaliana/`, README.md, ARTIFACTS.json, SHA256SUMS and SOURCE_SHA256SUMS. Exact private locations
and byte-comparison receipts are supplied to the owner separately; no private staging/audit paths are
public runtime dependencies. Do not upload the private QC directory. All seven tar members and the
standalone model were compared directly with original bytes; canonical files were not edited.

The research record is an **unpublished private draft with outdated contents**, as confirmed by the owner.
Keep that record/identifier; replace obsolete draft members only after retaining any uniquely needed old
bytes. Upload the six prepared deliverables, verify the record's checksums, and leave it unpublished until
metadata/rights and publication approval are complete. Resolve the README’s explicit pending license,
creator and access fields before publication, regenerate the deliverable checksums and replace those
metadata files in the draft if needed. Do not accidentally upload both dataset versions.

Suggested data title: *Phytoformer v0.2.0: canonical Arabidopsis thaliana checkpoint and processed regulatory
genomics dataset*. Version 0.2.0 identifies this release snapshot, not new training. The deposit covers the
full-176 plant checkpoint and frozen A. thaliana dataset, not all subset/scratch/H2A.Z models or cross-species
inputs. Creators, component-specific licenses, funding and the actual publication date need owner approval.
Apache-2.0 software licensing does not by itself license the dataset or adapted weights. Preserve the
upstream CC BY 4.0 source/attribution/change notice and provider obligations. The canonical target file
retains execution-time BigWig paths; keep its bytes and document relocation rather than replacing it.

### Docker Hub publication safeguards

[release-images.json](../containers/release-images.json) is a **pending release binding**, not evidence
that any image is built or validated. Its three targets match the manuscript:

- `docker.io/scrumpis/basenji-preprocess:v0.2.0`
- `docker.io/scrumpis/geoquery:v0.2.0`
- `docker.io/scrumpis/enformer-pytorch:v0.2.0`

Reuse an existing version image if its actual digest passes the intended workflow tests. Otherwise,
after separately approved candidate creation, review/test a candidate in the same Docker Hub repository
and enter its immutable `docker.io/...@sha256:...` source plus actual validation evidence. Never replace
an existing version tag with different bytes. An existing image can be reused; a software source update
does not automatically require a new scientific environment. No `latest`, major or minor alias is written.

The [manual release workflow](../.github/workflows/dockerhub-release.yml) defaults to offline checks.
It performs no build. [The helper](../tools/prepare_container_release.py) rejects unresolved bindings,
wrong versions/repos and unapproved citation creators. Future publishing requires an exact reviewed tag
commit, manual `publish=true`, repository/tag checks, a protected `dockerhub-release` environment and
owner-configured opt-ins. Neither environment, variables nor credentials have been created here.

Before any approved publication, the owner must:

1. Configure required reviewers on the `dockerhub-release` environment and limit deployments to reviewed
   version tags. An environment name alone does not guarantee protection.
2. Configure Docker Hub immutable version tags, e.g. RE2 pattern `^v[0-9]+\.[0-9]+\.[0-9]+$`, for each
   target repository. The feature is documented as beta; confirm account support and actual settings.
3. Add environment secrets `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN` with the minimum necessary rights.
   Add repository variables `PHYTOFORMER_DOCKER_RELEASE_APPROVED_VERSION=v0.2.0` and
   `PHYTOFORMER_DOCKER_TAGS_IMMUTABLE=true` **only after** approval/protections are in place.
4. Coordinate other publishers. The helper reads all source/target identities before its first write,
   rechecks each tag and verifies its resulting digest. Equal tags are no-ops; conflicting tags stop.
   Registry-side immutability closes the remaining check/write race; the client check is not an atomic lease.

Promotion uses Docker Buildx manifest copying with `--prefer-index=false`; it does not rebuild or upgrade
packages. Actual Docker execution is still untested here. Verify the promotion/digest behavior using
approved candidate tags before locking the release tag. Registry auth/network/429 failures stop rather
than being mistaken for a missing tag. Partial failures stop without automatic rollback or deletion;
inspect current digests before retrying. No broad mirror/push operation is used.

Current blockers: no approved source digests; the model OCI counterpart of the validated c10042… SIF
is unrecovered; preprocessing lacks the executed bwa-mem2 identity in its candidate recipe; acquisition
and plotting images remain candidate environments. Registry HEAD reads returned 404 for all three v0.2.0
manifest requests with the available access; no accessible version manifest was found. This does not
authorize creation or establish what a different account can access. Docker/Podman builds are unavailable locally.
The existing candidate workflow now also includes a GEOquery sanity job, but neither that job nor any
new container build has run. Ordinary source CI requires no scientific data, model downloads or GPUs.

Sources: [Docker immutable tags](https://docs.docker.com/docker-hub/repos/manage/hub-images/immutable-tags/),
[manifest copying](https://docs.docker.com/reference/cli/docker/buildx/imagetools/create/),
[manifest HEAD semantics](https://docs.docker.com/reference/api/registry/latest/operations/HeadImageManifest/).

### Recommended release sequence — commands are for later approval

1. Approve software/data creators and component rights, including retained original artwork/numerical
   records and historical disclosure. Review the private history screen; source archives are not history
   purges. Do not change the archive repository. Finalize CITATION.cff creator names/ORCIDs without assuming
   that every manuscript coauthor is a software creator. The provisional “Phytoformer contributors” entry
   is an explicit blocker in the release preflight; version 0.2.0 is prepared, date/DOI remain unset.
2. Manually upload/verify the six data deliverables in the existing private Zenodo draft. Preserve provider
   permissions and identify the version-specific data DOI. Do not publish yet.
3. After approval, integrate the reviewed local source into private dev, run actual hosted source CI, then
   integrate the validated commit into main. Current remote source-CI success belongs to an older commit;
   it does not certify these unpushed changes. Keep the current repository identity and both repositories private.
4. Build/test or reuse the three intended images, record immutable digests and actual validation evidence,
   and validate the image promotion mechanism. No image or dependency modernization is inferred here.
   Confirm that the model environment preserves checkpoint loading/inference and that preprocessing has
   its required tools. Reconcile the existing recipes' floating dependencies before certifying new images.
5. Review the final clean source commit, version/creators, Docker bindings and publication approvals.
   Only then create the annotated tag on that exact commit. The following are **not executed**:

   ```bash
   # Run only after approval, with the actual reviewed main SHA substituted:
   git tag -a v0.2.0 REVIEWED_MAIN_SHA -m 'Phytoformer v0.2.0'
   git push origin refs/tags/v0.2.0
   ```

   Check first that the tag does not already exist locally/remotely; never force-update it. Docker
   publication is separate: dispatch the manual workflow on that tag, supply the exact 40-character commit
   and use publish=true only when the protected environment and approved immutable bindings are ready.
6. Public visibility is a **separate explicit owner decision** after source/history/rights and resource
   checks. Change only Scrumpis/phytoformer when approved; retain phytoformer-private-archive as private.
   Make the intended images/data accessible only under their separately approved publication actions.
7. Before publishing the first GitHub release, connect the production Zenodo account to GitHub, sync the
   repository list and enable **Scrumpis/phytoformer only**. Keep the archive OFF. GitHub documents that
   Zenodo integration requires a public repository. Thus this integration cannot be fully exercised while
   both repositories remain private. Do not create a test release or a second hosted repository here.
8. Create/review a GitHub draft release for the already approved tag; paste the release-note draft below.
   After the final approval, publish the GitHub release. A tag push/draft is not a verified software deposit.
   Zenodo should ingest the release and issue its own **software DOI**. Wait for processing, inspect the
   record's version, creators, source snapshot and DOI, and verify archival success. No guessed DOI.
9. Record the software **version DOI** and concept DOI separately if both exist. Link the software and
   data records using appropriate related identifiers (software uses data/model; data complements software).
   Do not reuse the data DOI as the software DOI. Update the default-branch citation/availability text with
   the actual software DOI; do not move the already archived tag merely to insert its DOI into itself.
   Do not create another release solely to manufacture the same DOI citation.

Zenodo supports CITATION.cff for release metadata; `.zenodo.json` would override it. No competing
`.zenodo.json` is introduced. See [enabling a repository](https://help.zenodo.org/docs/github/enable-repository/),
[CFF metadata](https://help.zenodo.org/docs/github/describe-software/citation-file/),
[GitHub release archiving](https://help.zenodo.org/docs/github/archive-software/github-upload/) and
[GitHub's public-repository requirement](https://docs.github.com/en/repositories/archiving-a-github-repository/referencing-and-citing-content).
No application settings, secrets, tags, releases or visibility were changed in this preparation.

### GitHub release-note draft — use only after validation/publication

Phytoformer v0.2.0 is the first public release of the Enformer-based framework for plant regulatory genomics.
It includes stage-based preprocessing, plant fine-tuning, sequence inference, evaluation and manuscript
reproduction workflows, with separate canonical figure sources and scientific provenance. Enformer is
credited to its original developers; enformer-pytorch and upstream pretrained weights retain their own terms.

The release uses the canonical seed 42 full-176 checkpoint and frozen dataset identities, distributed through
research-data DOI 10.5281/zenodo.20388787. Model/data payloads are external to the software archive. Insert
only verified Docker Hub digests and actual tested-platform limitations here. Scientific inference/training
and saved-source rendering are distinct reproduction levels. Source-only CI, bounded CPU inference and
historical GPU evidence must not be described as a fresh full-pipeline reproduction.

Software archival DOI: **PENDING until Zenodo processes the published GitHub release**.

### Two citations and availability text — post-publication templates

- **Software:** [approved software creators]. *Phytoformer* (v0.2.0) [Computer software]. Zenodo.
  **Software version DOI: PENDING**.
- **Data/model:** [approved data creators]. *Phytoformer v0.2.0: canonical Arabidopsis thaliana checkpoint
  and processed regulatory genomics dataset* [Dataset and model]. Zenodo.
  https://doi.org/10.5281/zenodo.20388787 (confirm final version-specific identifier in the existing record).

Use only once the stated resources are actually public:

> Phytoformer v0.2.0 source code and manuscript reproduction workflows are available at
> https://github.com/Scrumpis/phytoformer/releases/tag/v0.2.0 and archived at [SOFTWARE VERSION DOI,
> pending generation]. The canonical A. thaliana checkpoint, ordered 176-target definitions, genomic
> partitions and processed train/validation/test TFRecords are available at
> https://doi.org/10.5281/zenodo.20388787. Versioned Docker environments are available as
> scrumpis/basenji-preprocess:v0.2.0, scrumpis/geoquery:v0.2.0 and scrumpis/enformer-pytorch:v0.2.0
> [insert verified immutable digests]. Third-party attribution, software/model/data terms and
> reproduction boundaries accompany the corresponding distributions.

The software DOI is deliberately not assigned or copied from the research-data record. Creator lists,
actual release dates, software DOI and image digests remain pending human/hosted validation steps.


### Checks executed for this preparation

- 58 source/release tests and three integration tests passed, including 11 offline promotion failure-mode tests.
- Source checks passed (177 Python files, 80 shell files, 180 maintained-guide links); 383 scientific
  source/reference hashes, 103 dependency paths and 72 reviewed result/provenance records passed.
- The 65-artifact release manifest passed schema validation; this is not a fresh hash check of all 65 external files.
- The unchanged scientific SIF parsed all workflow YAML and citation metadata successfully under its existing
  PyYAML 6.0.3. Source CI separately pins 6.0.2; full actionlint/CFF schema validation is not asserted.
- All eight staged source identities matched; the checkpoint and seven archive members matched original
  bytes. Gzip integrity and the five deliverable checksum entries passed.
- The offline release plan deliberately exits 2 while image bindings remain unapproved. Creator placeholders
  also block publication. Tests of promotion use mocks; no registry writes or image builds were executed.

Read-only GitHub checks found both repositories private, remote main at cdacbef and dev at 81f6df6, with
no advertised tags or published releases. The latest [actual Source checks run](https://github.com/Scrumpis/phytoformer/actions/runs/44027104897)
passed on 81f6df6. These local changes and the five intervening scientific/reviewer-preparation commits have
not been pushed. The new workflow has not run on GitHub. Prior CPU/GPU inference and scientific-test
receipts remain separate; none were rerun merely to prepare this release.

The local reachable-history screen covered 697 commits and found no known excluded font blobs, standalone
font programs or high-confidence credential-prefix matches. It still found internal historical documents
and execution-time institutional paths. Owner disclosure/redistribution review remains necessary; this
bounded screen is not comprehensive legal/security clearance or a hidden-object purge. No history changed.

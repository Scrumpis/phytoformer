# v0.2.0 release checklist

Status checked on **9 December 2026**. The manuscript was submitted to bioRxiv today;
its public preprint identifier is not yet known. This checklist does not authorize a merge, tag,
image push or GitHub/Zenodo release.

| Requirement | Status and evidence | Next action |
|---|---|---|
| Recover November 19 source | Complete. [PR #1](https://github.com/Scrumpis/phytoformer/pull/1) merged dev `a8e30132db24bce6007d45b166f17f3f0fd5bcf0` into main `8c3447b28e6fc0255f447f1063caf7e338626853`; both have tree `4bbca68cef03d2806cd871c6be829cda4b035688`. | Prepare new fixes against public main; preserve the private archive and older local checkouts. |
| Anonymous source access | Complete. Fresh HTTPS clone succeeded without credential helpers, global/system Git configuration or prompts. Source contains 558 tracked files and no symlinks. | Repeat at the final approved tag. |
| Source CI | Complete for existing main: [44481170814](https://github.com/Scrumpis/phytoformer/actions/runs/44481170814). Fresh clone: 82 release tests and 3 integration tests passed. Release preparation plus typography: 90 release tests and 3 integration tests passed; 72 reviewed records and all 383 sealed identities unchanged. | Integration through dev/main is owner-approved; require source CI on each new head. |
| Candidate container validation | Complete for the same source tree: [44479760471](https://github.com/Scrumpis/phytoformer/actions/runs/44479760471). All three builds passed; model CLI/runtime checks and 247 scientific CPU tests passed. Plots was skipped. | Reuse this evidence; the publication workflow also tests its own builds before pushing. |
| Scientific preservation | Complete for this preparation: no algorithm, dependency pin, model/dataset identity, scientific manifest, sealed source, reference figure or submitted manuscript changes. Prior strict-checkpoint CPU/H200 evidence remains separate. | Preserve all scientific identities through release. |
| Public model/data | Open [version DOI 10.5281/zenodo.20388787](https://doi.org/10.5281/zenodo.20388787), concept DOI `10.5281/zenodo.20388786`; record type Dataset, six files, CC BY 4.0 metadata with scoped third-party terms in README. | Retain this record; do not create a duplicate data DOI. |
| Artifact integrity | Complete: all six files redownloaded anonymously in full. All five SHA256SUMS entries match, including the 1,007,316,143-byte checkpoint and 193,678,040-byte dataset archive. All seven safe archive members match the frozen source identities. `ARTIFACTS.json` equals the unchanged Git deposit manifest. No checkpoint deserialization or inference. | Preserve the version DOI and hashes; no further large download is needed for this unchanged deposit. |
| Pearson-label typography | Complete: 36 corrected SVG/PDF/PNG figure/panel outputs use explicit italic r glyphs. Non-text geometry hashes agree before/after. Four legacy R labels and new presentation wrappers are updated; all sealed producers/references remain unchanged. See [corrected figures](../reproducibility/figures/typography_20261209/README.md). | Use these derivatives for manuscript assembly. No scientific recomputation or reference-seal rewrite. |
| Licensing and distribution | Apache-2.0 software, Basenji/Phil Wang notices, upstream-weight attribution/adaptation notices and scoped CC BY 4.0 data/model grant are present. No font programs found in the public tree. Source CI preparation now rejects force-added/renamed fonts and local credential paths. The existing CITATION.cff passes the official 1.2.0 schema. | Keep component terms; full manuscript/provider inputs and exact licensed typography retain documented boundaries. No blanket dependency/history rights clearance is asserted. |
| Main/dev safeguards | Active rules protect both against deletion/force-push. Main requires PRs, resolved threads and strict GitHub Actions `source` status. | Preserve these settings. |
| Release-tag safeguards | **Owner action.** Active [protect_tags](https://github.com/Scrumpis/phytoformer/rules/27618875) has an empty `conditions.ref_name.include`; it selects no release-tag pattern. | Set the target to `refs/tags/v*` (UI: tag pattern `v*`), retain update/deletion restrictions and the intended owner-only creation/bypass route. Verify before tagging. |
| Docker Hub settings | **Owner action.** All three repositories are public, but each reports `immutable_tags_settings.enabled=false`. Pinned base manifests are anonymously accessible and hash-verified. All three `v0.2.0` manifests return HTTP 404; historical tags are distinct. | In each repository, Settings → General → Specific tags are immutable: `^v[0-9]+\.[0-9]+\.[0-9]+$`; leave `latest` mutable. |
| Registry credentials | **Owner confirmation.** Local `gh` has no authentication; the connected GitHub tool does not expose Actions secret metadata. Existence/scopes cannot be verified here. | In GitHub Settings → Secrets and variables → Actions → Repository secrets set `DOCKERHUB_USERNAME=scrumpis` and `DOCKERHUB_TOKEN` to a Docker Hub personal access token with Read & Write. Account access must cover enformer-pytorch, basenji-preprocess and geoquery. Delete permission is unnecessary; no extra GitHub/Zenodo PAT is needed by the prepared image workflow/automatic archival. Do not send token values in chat. |
| Software archival | **Owner action.** No GitHub release or tag exists. A public Zenodo repository-link search found no matching software record; this does not prove no record exists under other metadata. Integration state requires account access. | Enable Zenodo integration for `Scrumpis/phytoformer` before its first GitHub release; keep the private archive disabled. Confirm any existing software record before creating another. |
| Manuscript availability | Submitted PDF lines 574–581 name source v0.2.0, all three image v0.2.0 tags and the data DOI. Source/data are public; software/images are still pending. The deposit contains one canonical full176 checkpoint. | Close the software/image steps before announcing availability; preserve the PDF. Add the actual preprint DOI when issued. |
| Manuscript reproduction scope | Saved numerical/vector sources, producers, immutable references and prior numerical/rendering checks are retained. The public deposit covers the full176 TAIR10 model/dataset. | Additional scratch/subset/H2A.Z models, Fig3 external signals/peaks/annotations and matched R-library/licensed fonts remain separately required. Do not describe this release as a complete public raw-input manuscript bundle. See [reproduction](../reproducibility/README.md) and [data scope](DATA_DISTRIBUTION.md). |

## Approval and publication sequence

1. Complete the three owner settings: Docker version immutability, GitHub tag target, and Zenodo
   software integration. Confirm Actions registry secrets. Review prepared fixes and their test evidence.
2. Obtain owner approval for new changes into main. Integrate through dev and a main PR; require
   successful source CI. Record the resulting exact 40-character main SHA. Documentation-only work
   and the distribution scanner do not require repeating completed scientific analyses.
3. Obtain approval to create `v0.2.0` at that exact main SHA and publish the three Docker artifacts
   and GitHub/Zenodo software release. Neither the existing data DOI nor a base-image digest is a
   substitute for these release identities. Never move an existing published version.
4. Dispatch [dockerhub-release.yml](../.github/workflows/dockerhub-release.yml) on the approved tag
   with `version=v0.2.0`, `expected_sha=APPROVED_MAIN_SHA` and `publish=true`. It builds/tests all
   images on one runner, verifies immutable version/config digests, then updates `latest` only after
   all version tags verify. An interrupted multi-repository push requires inspecting actual state
   before retrying; do not delete or overwrite tags.
5. Verify anonymous versioned manifest/layer access and CLI startup in the published images on a
   Docker-capable host. Record all three final manifest and configuration digests in the GitHub release.
   Publish that release for the same tag only after the image checks pass.
6. Verify the automatically archived software version, creator, license, source snapshot and version
   DOI in Zenodo. Link it separately from the model/data DOI. Confirm archival status rather than
   treating a tag or draft release as a completed deposit. Update live README/CFF/preprint links
   after the identifiers exist, without moving the release tag.

[Docker immutability settings](https://docs.docker.com/docker-hub/repos/manage/hub-images/immutable-tags/),
[GitHub ruleset matching](https://docs.github.com/en/rest/repos/rules#create-a-repository-ruleset),
[Zenodo integration](https://help.zenodo.org/docs/vcs/enable-repository/) and
[software archival](https://help.zenodo.org/docs/vcs/archive-software/vcs-upload/) describe these
account-side steps. Do not add an invented software DOI or preprint identifier.

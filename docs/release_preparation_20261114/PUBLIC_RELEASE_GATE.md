# Public-release readiness

## Completed private transition

The source baseline is `cdacbef` (690 commits). Main/dev in the independent
[Phytoformer repository](https://github.com/Scrumpis/phytoformer) match that source/tree.
The [original archive](https://github.com/Scrumpis/phytoformer-private-archive) retains ID 920242704
and unchanged main/dev at `13842b5`. New repository ID 1460743453 is independent/non-fork; both are PRIVATE.

Independent Git verification matched all 690 commit identities, source tree and fsck; the two Arial
blobs were absent. Old-object Git/API/raw lookups were rejected in the new repository; the owner
reported old-SHA ZIP/tar 404s with normal signed-in access. The original old SHA remains privately
accessible in the historical archive and unfiltered history remains recoverable from private bundles.
This is scoped access evidence, not a GitHub-wide purge claim. No further history rewrite is proposed.

## Remaining gates

| Gate | Current evidence | Required action |
|---|---|---|
| Organization/presentation | Remote dev includes alias retirement at `13fcda0`; root-record relocation/navigation is under separate local review, with owned packages retained. | Review patch/root layout and validate clean source before push/merge. |
| Source tests | Local exact commands/results are recorded with the review. | Use only executed checks as evidence; synthetic/CLI checks do not certify a full pipeline. |
| GitHub Actions | [Source checks passed on dev `13fcda0`](https://github.com/Scrumpis/phytoformer/actions/runs/44007918364). | New local root-record changes require their own post-integration CI run; a baseline pass does not validate an unpublished revision. No container build is implied. |
| Author rights | Apache software choice is approved; original artwork/derived-record permissions and licensed font use remain author confirmations. | Confirm ownership/provider obligations or name file-specific exceptions; see [distribution boundaries](../PUBLIC_DISTRIBUTION.md). |
| Citation | Collective development credit, no invented release version/publication/DOI. | Approve named contributors and paper/version metadata when issuing a versioned release. |
| Public visibility | Both repositories remain PRIVATE. | Separate explicit owner approval, then recheck anonymous access and excluded old objects. Never expose the original archive. |

The first distribution is source and existing reproduction records. Checkpoints, training TFRecords,
full reference/annotation downloads and built images remain external; their DOI/download/image
validation is separate, not falsely cleared by source publication. See [data access](../DATA_DISTRIBUTION.md),
[container status](../CONTAINER_EXECUTION.md), [licensing](../LICENSING.md) and [testing](../TESTING.md).

The two formerly held PDFs contain small matched font subsets with document-embedding permissions
and remain unchanged. This resolved their technical embedding hold, not artwork ownership or proof
of lawful font acquisition. Standalone proprietary fonts remain excluded.

## Manuscript submission is separate

The submission package/manuscript/frozen artwork are unchanged. Earlier mechanical verification
accounted for 234 files = 233 checksum entries plus SHA256SUMS. Cover letter, editorial/author sign-off,
reporting forms and availability statements remain separate from repository presentation/visibility.

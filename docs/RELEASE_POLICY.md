# Release and versioning policy

Phytoformer separates software source, model/data artifacts and container images. Scientific changes
require their own evidence and review; a presentation/path-only cleanup does not recompute results.
The [distribution scope](PUBLIC_DISTRIBUTION.md) defines what is currently proposed for publication.

## Repositories and branches

- `https://github.com/Scrumpis/phytoformer`: independent clean-history repository, ID 1460743453.
- `https://github.com/Scrumpis/phytoformer-private-archive`: original repository/records, ID 920242704.
- Both remain PRIVATE. Main retains the accepted `cdacbef` source baseline; dev includes reviewed presentation commit
  `13fcda0`. Further root-record/navigation edits remain on a dedicated local branch for review.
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
See the [current gate](release_preparation_20261114/PUBLIC_RELEASE_GATE.md) and
[licensing](LICENSING.md). An unbuilt recipe is a candidate, not a validated historical image.

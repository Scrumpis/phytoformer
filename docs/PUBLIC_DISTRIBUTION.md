# Public distribution boundaries

The public source distribution contains maintained software, meaningful scientific tests/protocols,
current manuscript builders, approved artwork, compact numerical source records and licensing notices.
The [current manifest](../reproducibility/manifest.json) defines manuscript authority.
Source recipes are candidates; no built images, checkpoints, TFRecords, raw reads, complete genome
or annotation downloads, proprietary fonts, private backups or internal execution evidence are bundled.

Superseded artwork (including the two previously held historical PDFs), formatting audits, abandoned
candidates, migration inventories and internal journals were removed from the current tree after
verified private archival preservation. Earlier Git commits still contain historical materials;
this simplification does not rewrite history or claim their GitHub object deletion.

## Public access and remaining release work

On 9 December 2026, an anonymous HTTPS clone of `Scrumpis/phytoformer` succeeded at
`8c3447b28e6fc0255f447f1063caf7e338626853`. The model/data version record
[20388787](https://zenodo.org/records/20388787) is open, with six downloads matching the prepared
inventory. The separate historical archive remains unavailable anonymously; keep it private.
Source CI rejects standalone font programs (including renamed files), selected local credential
directories and broken/external symlinks, in addition to the bounded credential-signature screen.
These checks do not certify all historical content or all third-party rights.

1. Retain the component-specific licenses for original artwork and derived source records in
   `reproducibility/figures/`, `reproducibility/data/fig3/` and `reproducibility/records/20261022/`.
   The Apache-2.0 software license does not assign licenses to those assets.
2. Confirm lawful licensed font use in the existing documents. Document-subset permission does
   not establish acquisition rights; no standalone Arial program is distributed.
3. Confirm provider obligations for derived records, especially JGI/Phytozome annotation-based
   results and any future genome/annotation redistribution. Full external inputs remain provider links.
4. Use the public version DOI and the [deposit manifest](../reproducibility/manifests/zenodo-v0.2.0.json)
   for the released Arabidopsis model/dataset. Keep the broader frozen manuscript inventory unchanged;
   additional manuscript inputs retain their separate access and rights requirements.
5. Publish and verify the three versioned OCI images after owner approval. The November 19 hosted
   candidate run passed all three builds and 247 scientific CPU tests; it did not publish images.
   On December 9 the pinned bases were anonymously accessible, but all three `v0.2.0` manifests
   returned 404. Configure version-tag immutability before publication; see the
   [release checklist](RELEASE_CHECKLIST.md). No version tag exists; a software archive is not yet verified.

See [licensing](LICENSING.md), [model provenance](MODEL_PROVENANCE.md),
[data access](DATA_DISTRIBUTION.md) and [reproduction status](../reproducibility/README.md).
No local test, source export or historical object check substitutes for these author decisions.

[The current publication assessment](../reproducibility/PUBLICATION_READINESS.md) supersedes older
release-gate interpretations. Current-tree exclusions do not clear all historical content. The fresh
local reachable-history screen found no proprietary font programs or bounded credential-pattern matches;
internal historical records still need owner disclosure/redistribution review. This is not evidence
that all historical records are prohibited, nor authorization for another history rewrite.

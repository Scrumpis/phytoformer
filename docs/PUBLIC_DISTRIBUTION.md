# Public distribution boundaries

The proposed distribution contains maintained software, meaningful scientific tests/protocols,
current manuscript builders, approved artwork, compact numerical source records and licensing notices.
The [current manifest](../reproducibility/manifest.json) defines manuscript authority.
Source recipes are candidates; no built images, checkpoints, TFRecords, raw reads, complete genome
or annotation downloads, proprietary fonts, private backups or internal execution evidence are bundled.

Superseded artwork (including the two previously held historical PDFs), formatting audits, abandoned
candidates, migration inventories and internal journals were removed from the current tree after
verified private archival preservation. Earlier Git commits still contain historical materials;
this simplification does not rewrite history or claim their GitHub object deletion.

## Author decisions before publication

1. Confirm redistribution authority over retained original artwork in
   `reproducibility/figures/*/reference/` and derived source/numerical records under
   `reproducibility/figures/*/data/`, `reproducibility/data/fig3/` and `analysis_records/20261022/`, including contributor and
   institutional obligations. Apache-2.0 software licensing is not a blanket artwork/data grant.
2. Confirm lawful licensed font use in the existing documents. Document-subset permission does
   not establish acquisition rights; no standalone Arial program is distributed.
3. Confirm provider obligations for derived records, especially JGI/Phytozome annotation-based
   results and any future genome/annotation redistribution. Full external inputs remain provider links.
4. Reconcile the existing private Zenodo record/version/file metadata and populate actual immutable
   download URLs in the [data inventory](../reproducibility/manifests/data_release.json).
5. Validate and publish the intended immutable OCI environments separately, then review actual CI
   on the integrated source and approve repository visibility. Both repositories remain private.

See [licensing](LICENSING.md), [model provenance](MODEL_PROVENANCE.md),
[data access](DATA_DISTRIBUTION.md) and [reproduction status](../reproducibility/README.md).
No local test, source export or historical object check substitutes for these author decisions.

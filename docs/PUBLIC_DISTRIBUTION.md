# Initial public distribution scope

The proposed first distribution is **software source and existing reproduction records**.
It is not a model/data deposit or a release of validated OCI/SIF images. Repository visibility
and any published release remain separate owner decisions.

## Included

- The accepted 689-commit, font-sanitized development history through `e1f0554`, preserving
  authorship, dates and chronological attribution. Final licensing/documentation edits need
  review and a separate commit before an exact final release HEAD is assigned.
- Stage scripts, shared utilities, configurations, tests, documentation, source-only candidate
  container recipes, and the existing frozen artwork/source tables/provenance records.
- Calico/Basenji-derived preprocessing source with retained Apache notices; Phil Wang's
  verified MIT license text accompanies the imported dependency's attribution.
- The two historical PDFs previously held for non-subset labels; actual stream inspection
  shows small document subsets. They remain unchanged. Original asset rights and licensed
  font use require author confirmation; original software licensing does not license artwork.

## External, not redistributed here

| Material | Authoritative source / next step |
|---|---|
| Raw sequencing reads | Use study-specific [NCBI SRA](https://www.ncbi.nlm.nih.gov/sra) / [GEO](https://www.ncbi.nlm.nih.gov/geo/) accessions recorded in target/provenance tables; no raw-read mirror. |
| Reference genomes / complete annotations | Use recorded assembly/version identities at [NCBI Datasets](https://www.ncbi.nlm.nih.gov/datasets/genome/) or [Phytozome/JGI](https://phytozome-next.jgi.doe.gov/). The recorded `Alyrata_384_v2.1` annotation is a JGI/Phytozome input; no complete annotation download is bundled. |
| Processed TFRecords, observed BigWigs, model weights | Separate [artifact identities/distribution plan](DATA_DISTRIBUTION.md); no payloads added to Git or source archives. Existing derived tables/arrays/coordinate summaries are reproduction records and retain source-specific provenance and rights. |
| Upstream Enformer weights | Link to the [recorded upstream revision](https://huggingface.co/EleutherAI/enformer-official-rough/tree/affe5713ae9017460706a44108289b13c5fee16c), CC BY4.0. See [attribution/adaptation provenance](MODEL_PROVENANCE.md). |
| Plant checkpoint/data deposit | Existing private Zenodo `10.5281/zenodo.20388787`; owner must reconcile version/concept/file metadata and permissions before opening. No duplicate DOI or invented download link. |
| Built container images | None included or published. Frozen SIF evidence is preserved; source recipes remain candidates. Later OCI publishing/build validation is separate. |
| Proprietary font programs / private archives and evidence | Never part of source/export/container assets. Exact manuscript typography uses appropriately licensed external fonts. |

NCBI [molecular-data policy](https://www.ncbi.nlm.nih.gov/home/about/policies/#data) imposes no
NCBI reuse restriction but does not transfer submitter rights. JGI inputs retain their
[data-provider policy](https://jgi.doe.gov/Data-Policy-Support). Provider access is not a blanket
license grant. Obtain author confirmation for retained original figures and derived records;
prefer authoritative links for any future input whose redistribution terms are uncertain.

## Validation and limitations

Accepted S validation is reused, not repeated. Fast source/archive checks are independent of
weights and large datasets. Installation/runtime guides state the existing scientific SIF mapping
and unavailable public image/download contract; this scope does not claim a complete publicly
downloadable reproduction bundle. No full pipeline, new image build or GitHub Actions run is asserted.

Before publication, confirm rights, review/commit the final notices/policy edits, and verify an
independent new PRIVATE GitHub repository's actual refs, archives and excluded old-object access.
Keep the historical repository private. No successful local export alone proves GitHub cache purge.

# Initial public distribution scope

The proposed first distribution is **software source and existing reproduction records**.
It is not a model/data deposit or a release of validated OCI/SIF images. Repository visibility
and any published release remain separate owner decisions.

## Included

- The accepted 690-commit, font-sanitized source baseline through `cdacbef`, preserving
  authorship, dates and chronological attribution. The private GitHub transition is complete;
  organization/presentation changes are under separate local review before push/merge.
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
downloadable reproduction bundle. No full pipeline or new image build is asserted. The
[current gate](release_preparation_20261114/PUBLIC_RELEASE_GATE.md) records actual baseline source CI;
new local changes still require their own GitHub run after integration.

Before publication, confirm rights, review the current presentation/source changes and actual CI
results, and obtain a separate visibility decision. The independent PRIVATE repository's refs and
excluded old-object checks have already passed the documented private-transfer verification.
Keep the historical repository private. No successful local export alone proves GitHub cache purge.

## Exact author confirmations still required

- Authority to distribute retained original artwork and derived numerical/source records, including
  contributor/institutional obligations; no blanket artwork/data grant follows from Apache software.
- Applicable provider obligations for existing derived records (for example JGI/Phytozome-derived
  gene/TSS/promoter BEDs and assay-derived arrays); uncertain full inputs remain authoritative links.
- Lawful licensed font use in existing publication documents. Document-subset permission does not
  establish acquisition rights, and standalone font binaries remain excluded.

The baseline file-level review lists 1,283 artwork and 1,024 derived/provenance paths; it is a sign-off
checklist, not 2,307 infringement findings. Specific examples include the two historical Fig.3 PDFs,
`revalidation/fig3c_final_source_only_assessment_20261031/run/beds/complete_gene_TSS.bed`,
`promoter_fixed500.bed` in that directory, and the existing independent-score NPZs under
`audit/fig3c_PR_AP_candidates_20261111/source_data/`. No new permission is inferred here.

## Prioritized scope recommendations (not removals)

1. Keep maintained stages, tests/configuration, notices, current manuscript packages and the exact
   source/numerical/provenance dependencies needed to explain or reproduce them.
2. Keep useful `research/` examples and reviewed `analysis_records/` with explicit approval status;
   they are not automatically alternative manuscript results.
3. Before excluding any `archive/`, `audit/`, `publication_audit/` or `revalidation/` subtree, trace
   every current panel's dependencies. Some older artwork/builders and scientific controls are required.
   Retain those dependencies and attribution; do not remove whole directories by age or filename.
4. Consider omitting unreferenced superseded presentations, failed/scratch explorations, internal
   agent reports and unpromoted `triage/` material from a future source snapshot, while preserving the
   original private archive and a file-level exclusion/retention map. This requires separate review.
5. Keep large generated data, checkpoints and runtime images in their separately authorized deposits,
   not Git. Derived records/artwork still require the author/provider sign-off listed above.

This pass relocates root records and improves navigation; it does not implement those broader
distribution reductions or erase earlier Git history. The historical journal's previously committed
bytes remain version-controlled; its full locally edited continuation is preserved privately.

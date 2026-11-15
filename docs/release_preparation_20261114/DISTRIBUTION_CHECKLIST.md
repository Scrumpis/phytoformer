# Versioned software and archival data checklist

## Software source release

- Approve an immutable source snapshot and named citation/version metadata.
- Preserve the completed, verified font-only update in the existing canonical repository. Resolve
  retained GitHub object/cache access and held PDF rights before any separate visibility approval.
- Confirm no standalone font programs or held historical PDFs appear in the export; review remaining
  audit/private path content before publishing. The export receipt lists exact included hashes/exclusions.
- Run source, metadata, integrity-tool and public-structure checks; validate candidate scientific tests.
- Record version, commit, archive hash, dependency/image manifests and immutable OCI/SIF identities.
- Publish only after explicit approval; software DOI metadata must identify the software snapshot.

## Separate research-data/model archive

The existing owner-controlled record is Zenodo 20388787 / DOI 10.5281/zenodo.20388787, currently private.
Do not create a second record for the same content. No private-record access was attempted in this turn.
Please provide an owner-side metadata/inventory export containing:

- Record state: draft/reserved, restricted published version, or public version; resource type and version.
- Version DOI, concept DOI, publication date and related identifiers (including software/paper links).
- Exact filenames, byte counts, deposited checksums and access/reviewer-sharing policy.
- Dataset/model licenses, authors, source accessions, adaptation attribution and redistribution permissions.

Compare that export with the existing 65-entry artifact manifest: 28,537,702,352 bytes total, including
193,728,008 bytes for the parent TFRecord/metadata set and the 1,007,316,143-byte selected plant checkpoint.
Required components include targets.txt, sequences.bed, statistics.json, split TFRecords, reference identity,
checkpoint and training/selection provenance. Manuscript-only subset/probe/scratch/H2A.Z/seed checkpoints
are separate roles, not substitutes for the recommended full176 model. Full reproduction also needs the
historical/corrected predictions, peaks, annotations, masks and source tables; the 65-file list is not that
entire closure. Retain all historical dependencies locally even if they are not minimal-release downloads.

Keep original compressed records/checkpoints unchanged. Package many small files losslessly only with
per-file and archive checksums; no archive compression size is invented. Raw read accessions can replace
unnecessary duplication of raw sequencing files. Optional Hugging Face mirrors must use the same frozen
bytes and verified immutable revisions and link back to the existing versioned research record.

Populate exact download URLs only after matching the actual record inventory. The download verifier
currently rejects missing URLs before network access. No record, DOI, upload or public release was made.

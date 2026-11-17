# Model and processed-data distribution plan

The owner confirms ownership of [Zenodo record20388787](https://doi.org/10.5281/zenodo.20388787),
currently private, with access planned at preprint submission together with GitHub.
The available browser could not inspect its files or API. This does not establish whether the identifier
is a reserved draft, a published restricted version, or a concept/version DOI. Check owner-side metadata
before creating any new record or changing the manuscript's citation. No upload was performed here.

[The release artifact manifest](../reproducibility/manifests/data_release.json) lists65 exact destinations,
byte counts, SHA-256 values, roles and identity-verification status. The fresh checks match the canonical
full176 plant checkpoint and all seven TAIR10 dataset files. All65 selected artifact sizes and SHA-256 values matched the preceding release-preparation native file-verifier checks;
no checkpoint was loaded and no model prediction was run. The complete historical candidate catalogue stays local.

| Download group | Current measured payload | Required companion inputs |
|---|---|---|
| Inference |3 files,1,127,981,669 bytes: full176 checkpoint, ordered TAIR10 targets, exact cleaned FASTA | Pinned upstream Enformer snapshot/config/weights; matching model image; choose your own genome for another species |
| Retraining dataset |7 files,193,728,008 bytes | Upstream initialization, model runtime and exact fit/selection config; checkpoint is optional for fresh fitting |
| Listed manuscript data/models |65 files,28,537,702,352 bytes (overlaps groups above) | Plot tables, corrected and historical predictions, original observed tracks, annotations/peaks/common masks, selected-run protocols and containers are additional dependencies |
| Other history |747 checkpoint paths inventoried across the external workspace; not all belong to the manuscript | Keep local; use panel/run identity, not filename/date, before selecting archive members |

The role `manuscript` in this manifest is a dependency inventory, **not a complete self-contained
manuscript reproduction bundle**. The [coverage report](../reproducibility/README.md)
and current manuscript manifest record additional prerequisites and historical-model distinctions.
No A.lyrata-fine-tuned model is required for the main zero-shot transfer claim; do not deposit an unrelated
recipient-trained checkpoint merely because an older availability statement mentioned one.

Proposed extraction layout under a user-selected `PHYTOFORMER_DATA` directory:

```text
datasets/athaliana/{targets.txt,sequences.bed,statistics.json,tfrecords/}
datasets/alyrata/{targets.txt,sequences.bed,statistics.json,tfrecords/}
models/athaliana/full176/model.pth
models/manuscript/<manifest-selected historical run paths>
references/athaliana/GCF_000001735.4_TAIR10.1_genomic_clean.fa
```

Preserve original target files byte-for-byte; historical `filename` columns can contain site paths.
Inference uses the ordered channel identities. If track-consuming stages need relocated BigWigs,
create an explicit portable path overlay rather than editing the frozen target file or its checksum.
Raw-read reproduction starts from SRA/GEO accessions and exact reference/preprocessing provenance;
raw sequencing data need not be duplicated in the deposit. Source-specific redistribution rights,
mutant/library exceptions, replicate membership and accession-to-target relationships still require review.

Recommended records: software source snapshots through GitHub+Zenodo, linked to a separate research
model/data record (reuse20388787 if it already has that scope). Optional Hugging Face mirrors may improve
convenience, but should match immutable deposit bytes and cite that version. Do not make a second DOI
for the same content. Cite a version DOI for exact reproduction and record a concept DOI separately if
one exists. Zenodo documents [DOI reservation and reuse](https://help.zenodo.org/docs/deposit/describe-records/reserve-doi/)
and [versioning](https://help.zenodo.org/docs/deposit/manage-versions/).

The listed core payload fits Zenodo's current standard50GB/100-file record limit; the full additional
prediction/track package must be sized separately. See [official file limits](https://help.zenodo.org/docs/deposit/manage-files/).
Keep already-compressed TFRecords and weights unchanged. Package metadata/many small files in a
lossless tar archive only if helpful; record both per-file checksums and archive checksum. Archive sizes
and compression ratios are **not measured**, because no large archive was built. Reserve at least the
payload size for extracted files and another payload-sized space if retaining a downloaded archive;
full manuscript inference/retraining needs more than these core files.

A clean download destination contract is prepared, but URLs are intentionally null until the private
record's exact file inventory is verified. Do not invent a public link or require users to guess directory
moves. Once a reviewed archive is downloaded/extracted with the layout above, verify it with:

```bash
python -B tools/verify_release_artifacts.py --root "$PHYTOFORMER_DATA" --group inference
python -B tools/verify_release_artifacts.py --root "$PHYTOFORMER_DATA" --group retraining
# All listed dependencies, including manuscript-only models:
python -B tools/verify_release_artifacts.py --root "$PHYTOFORMER_DATA"
```

The verifier hashes bytes without loading checkpoint pickle contents, rejects escaping paths/symlinks,
and fails on missing, size-mismatched, corrupted or unresolved artifacts. Verification mode performs no downloads. The optional `--download` mode checks all selected HTTPS
URLs and identities before any network request, verifies each temporary file, and refuses to overwrite
an existing mismatched file. Its transfer tests use mocked responses; no artifact download was run here.
Actual file URLs remain blocked on inspection of the owner's private record. Once populated and reviewed,
use `python -B tools/verify_release_artifacts.py --download --root "$PHYTOFORMER_DATA" --group inference`.
With the current unresolved URLs it fails before network I/O; no manual directory rearrangement is needed
when the selected individual files become available at the declared destinations. Archive extraction is
not automated by this file downloader.

## Remaining manuscript input bundles

The current manifest also links [178 original-grid Fig3a/b tracks](../reproducibility/data/fig3ab_inputs.json)
(1,625,244,479bytes) and [62 corrected-grid Fig3c inputs](../reproducibility/data/fig3c_inputs.json)
(722,065,477bytes). Their row identities/destinations are exact; they are not downloadable merely because
an inventory exists. Keep original/corrected predictions separate even where basenames match. Full
FASTA/GFF/observations need provider-specific clearance or authoritative acquisition instructions.
The public metadata and local cached bytes for the two upstream snapshot files have now been checked;
their revision-pinned source URLs are recorded under `upstream_model` in the existing artifact inventory.
No private plant deposit contents or DOI-version relationships were inferred from this public check.

There are305 catalog rows across the three input manifests, with overlaps. Lossless per-workflow archives
with both archive and member checksums can avoid Zenodo’s100-file cap; compression/archived sizes remain
unmeasured. Owner tasks: confirm the existing record’s scope/version DOI, creators and contributor roles,
licenses/permissions per payload, embargo/reviewer access, file inventory and permanent file URLs. Link a
versioned software deposit and research-data record without creating duplicate records for the same content.
The [publication report](../reproducibility/PUBLICATION_READINESS.md#5-artifact-publication-inventory)
identifies release necessity and separates access blockers from optional mirrors.

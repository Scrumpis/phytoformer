# Models and processed data

## Arabidopsis v0.2.0 deposit

The model/data record is [Zenodo 10.5281/zenodo.20388787](https://doi.org/10.5281/zenodo.20388787).
Its versioned contents are defined by [zenodo-v0.2.0.json](../reproducibility/manifests/zenodo-v0.2.0.json),
which is copied unchanged to the deposit as `ARTIFACTS.json`. Access conditions and component licenses
are stated on the record. See [installation](INSTALLATION.md#arabidopsis-model-and-dataset) for the
six download filenames, extraction, checksum verification and direct checkpoint inference command.

- `athaliana_176.pth`: canonical seed 42 full-176 Arabidopsis fine-tuned checkpoint; 1,007,316,143 bytes.
- `phytoformer-v0.2.0-athaliana-dataset.tar.gz`: 193,678,040 bytes; exactly seven files, with 193,728,008
  uncompressed source bytes. It contains `targets.txt`, `statistics.json`, `sequences.bed` and four
  TFRecord shards under `datasets/athaliana/`.
- `README.md`, `ARTIFACTS.json`, `SHA256SUMS` and `SOURCE_SHA256SUMS`: usage, provenance and identities.

The checkpoint is separate from the dataset archive. Its public filename is `athaliana_176.pth`;
its existing logical compatibility path is `models/athaliana/full176/model.pth`. The manifest records
both explicitly. Neither the weights nor the seven dataset files were changed by that naming decision.
Inference accepts the public filename directly. Existing full-reproduction tools can use the explicit
copy command in the installation guide; no implicit filename conversion is required.

The deposit covers the full-176 model and its TAIR10 dataset, not every model or input used by the paper.
The underlying [Enformer initialization](MODEL_PROVENANCE.md#upstream-initialization), a verified
execution environment and a FASTA for new inference are separate dependencies. Do not treat this
bundle as all inputs for scratch/subset/H2A.Z comparisons or cross-species analyses.

Preserve ordered target bytes. Historical file-column BigWig paths are provenance; inference and
processed TFRecord loading do not need those original mount paths. Track-consuming workflows require
an explicit path overlay. Raw-read reproduction follows authoritative accessions and the recorded
reference/preprocessing protocol; raw sequencing data are not duplicated in this deposit.

## Full manuscript dependencies

The frozen [65-artifact inventory](../reproducibility/manifests/data_release.json) retains exact
internal destinations, sizes, hashes, scientific roles and historical access-review fields. It is a
broader reproducibility snapshot, not the current Zenodo upload manifest. Its unchanged bytes are
bound by the manuscript integrity contract. Use the eight-file manifest above for this release;
do not interpret the larger inventory as an instruction to upload all 65 files.

[Original-grid Fig3a/b inputs](../reproducibility/data/fig3ab_inputs.json) and
[corrected-grid Fig3c inputs](../reproducibility/data/fig3c_inputs.json) remain distinct. Additional
observations, annotations, peaks, common masks and comparison checkpoints are identified by the
[current manuscript manifest](../reproducibility/manifest.json) and [reproduction guide](../reproducibility/README.md).
Their presence in an inventory is not evidence that an accessible deposit exists. Use provider
accessions where redistribution is uncertain; never substitute an arbitrary checkpoint or prediction grid.

After obtaining the relevant inputs in the documented internal layout, the existing verifier checks
identities without loading checkpoint pickle contents or downloading anything:

```bash
python -B tools/verify_release_artifacts.py --root "$PHYTOFORMER_DATA" --group retraining
# Requires the additional reference FASTA listed by the broader inventory:
python -B tools/verify_release_artifacts.py --root "$PHYTOFORMER_DATA" --group inference
```

The optional downloader accepts only reviewed HTTPS file URLs and verified sizes/hashes, rejects
escaping paths and refuses to overwrite mismatched files. The broader inventory has no verified
plant-deposit file URLs; use record-provided downloads and the extraction instructions instead of
inventing URLs. This downloader does not extract archives.

The software archive and research-data record are separate citations. Do not assign the data DOI to
the software or create duplicate data records. Maintain version-specific identifiers and any concept
DOI distinctly. [Licensing](LICENSING.md) describes attribution boundaries; owner-controlled release
approvals and the GitHub-Zenodo procedure belong in the [maintainer release policy](RELEASE_POLICY.md).

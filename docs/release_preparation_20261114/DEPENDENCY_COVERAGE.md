# Manuscript dependency coverage and availability

The root [scientific manifest](../../CANONICAL_SCIENTIFIC_MANIFEST.json) remains the authority for
panel identities and generation provenance. The [22-unit dependency routes](RESULT_DEPENDENCIES.md)
map the producers, executed settings, inputs and outputs. Neither table is a new scientific result.

The [artifact manifest](../../reproducibility/manifests/data_release.json) contains 65 selected frozen
model/data components with roles, byte counts, SHA-256 and expected destinations. Its schema passes;
the earlier full local size/hash verification remains documented evidence, not public availability.
This selection is not the entire manuscript reproduction dependency closure. Predictions, masks,
peaks, annotations, original run-bound script bytes and some checkpoints remain separate prerequisites.

The full machine-specific availability audit is retained privately with its historical hashes and
generation mismatches. It is not a portable download manifest or permission to substitute current
source for run-bound historical code. Missing public URLs, software/container identities and producer
portability still limit independent reproduction. See [the reproduction levels](../../reproducibility/README.md)
and [the release gate](PUBLIC_RELEASE_GATE.md). Do not infer reproduction from existing files alone.

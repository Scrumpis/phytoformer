# Model provenance and distribution terms

The [artifact manifest](../reproducibility/manifests/data_release.json) binds exact files,
roles, sizes and checksums. The [data distribution guide](DATA_DISTRIBUTION.md) describes
the proposed layout and unresolved download contract. This document records attribution;
it does not publish a checkpoint or claim a license for the training datasets.

## Upstream initialization

- Model: [EleutherAI/enformer-official-rough](https://huggingface.co/EleutherAI/enformer-official-rough),
  identified by the model card as DeepMind Enformer weights ported to PyTorch.
- Recorded snapshot: `affe5713ae9017460706a44108289b13c5fee16c`.
- Recorded weight SHA-256: `99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c`.
- Implementation: [enformer-pytorch](https://github.com/lucidrains/enformer-pytorch), Phil Wang,
  MIT; frozen package version 0.8.10. This is distinct from DeepMind's Apache-2.0 source.
- Credit: DeepMind; Avsec et al., [Effective gene expression prediction from sequence by
  integrating long-range interactions](https://doi.org/10.1038/s41592-021-01252-x), 2021;
  EleutherAI for the published port; Phil Wang for enformer-pytorch.
- The [exact pinned upstream model card](https://huggingface.co/EleutherAI/enformer-official-rough/blob/affe5713ae9017460706a44108289b13c5fee16c/README.md)
  was retrieved successfully and declares [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Do not infer weight rights from either implementation's software license. The installed
  enformer-pytorch 0.8.10 package's MIT text was also verified in the frozen SIF.

## Plant adaptation

The recommended general-use checkpoint is the validation-selected seed42 full176 model
(epoch66/stopped74; HeadAdapterWrapper176), initialized from the snapshot above and fine-tuned
on plant data with a plant output head. Its immutable manifest identity is:

```text
models/athaliana/full176/model.pth
sha256 52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4
```

Describe this fine-tuning and head adaptation when distributing the weights; do not present
the plant checkpoint as an unmodified upstream model or relicense it solely under Apache-2.0.
Retain CC BY attribution/source/license and change notices for the upstream material.
The owner must approve the adaptation's license statement and confirm rights in the contributed
head/training material before deposition. No endorsement by upstream authors is implied.

Historical checkpoints selected by manuscript panels remain separate dependencies; the
general-use checkpoint does not replace them. Frozen Fig.3a/b original predictions and corrected
Fig.3c predictions retain separate grids and executed-source identities. A new source commit is
not a regeneration or retrospective reclassification of those results.

## Required release-side metadata

1. Retain the verified pinned model-card attribution; verify downloadable weight/config identities when distributing artifacts.
2. Approve attribution parties, adaptation license/change notice and data redistribution terms.
3. Confirm version-specific model/data files and checksums in the existing owner-controlled
   private Zenodo record `10.5281/zenodo.20388787`; establish draft/concept/version relationships
   before assigning any new record. Populate verified download URLs, not guessed links.
4. For a later image release, bind the runtime to a verified immutable OCI digest and retain dependency notices.
5. State limitations, assembly/ordered targets, training/validation/test provenance and intended
   use in the deposit; cite the exact software and artifact version used.

The initial source distribution includes no checkpoint or processed training-dataset payloads;
existing numerical reproduction records remain included. Link to the authoritative
upstream model/provider accessions; the owner-controlled plant-data deposit remains separate.
No model weights or datasets were downloaded, changed or uploaded in preparing these notices.

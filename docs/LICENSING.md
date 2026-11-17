# Licensing and redistribution boundaries

Phytoformer's original software uses the owner-approved [Apache-2.0 LICENSE](../LICENSE).
Retain [NOTICE](../NOTICE) and upstream copyright/license headers. This is a software
license, not a grant for every model, dataset or figure in the repository.

## Redistributed source

Basenji-derived files in `preprocess/docker/basenji_minimal/` and
`preprocess/scripts/basenji_data_read.py` are covered by the
[Calico Basenji Apache-2.0 license](https://github.com/calico/basenji/blob/06ce5d387e20b47184d05433b3983163c5f923cd/LICENSE).
The seven substantive bundled files were compared with that pinned reference. `bam_cov.py`,
`dna_io.py`, `genome.py` and `util.py` match byte-for-byte; differences in the others are
interpreter/whitespace and the already marked GZIP writer. The separate reader also carries
its existing marked float32 clipping patch. Preserve these modification notices and Calico
headers; the namespace initializer is empty. The comparison reference is not an invented
original import revision. That reference's root contains no separate NOTICE file.

## Imported dependencies and external weights

| Component | Terms and attribution | Distribution boundary |
|---|---|---|
| DeepMind Enformer | [Apache-2.0](https://github.com/google-deepmind/deepmind-research/blob/master/LICENSE); DeepMind; [Avsec et al., 2021](https://doi.org/10.1038/s41592-021-01252-x) | Upstream implementation reference; do not infer model/data rights from its source license. Preserve applicable notices if bundling its code later. |
| Phil Wang's enformer-pytorch | MIT; Copyright (c) 2021 Phil Wang | Imported package, frozen version 0.8.10. The installed SIF package's license matches the [included MIT text](licenses/enformer-pytorch-MIT.txt), SHA-256 `fe74654058fe2ba069808dbf36defd6e207baf8859f36366a6a3ceae5aa6ecc5`. Preserve that full license with redistributed copies, including future container installations. |
| EleutherAI/enformer-official-rough | [Pinned model card](https://huggingface.co/EleutherAI/enformer-official-rough/blob/affe5713ae9017460706a44108289b13c5fee16c/README.md) declares [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); DeepMind weights ported to PyTorch | External model, no checkpoint payload in the Git/source distribution. Retain upstream attribution, source/license links and adaptation notices for later weight distribution; see [model provenance](MODEL_PROVENANCE.md). |

Apache-2.0 and MIT notices are retained together. CC BY weight attribution is separate;
no upstream author endorses this work. Existing code and artifact authorship is preserved.
The owner must confirm authority over original contributions, institutional obligations and
original figure/data assets; commit authorship alone cannot establish that authority.

## Figures, data and containers

The [minimal distribution scope](PUBLIC_DISTRIBUTION.md) keeps raw reads, full genome/annotation
downloads, processed TFRecords, checkpoints and built containers external. Use authoritative
accessions/provider links and respect their terms. Retained figure/source tables are existing
study outputs, not newly generated data or newly granted rights. Their ownership/redistribution
authorization needs author confirmation; they are not silently relicensed under Apache-2.0.

The two previously held historical PDFs were inspected at their actual embedded streams.
All six fonts are small subsets of the preserved Arial originals; glyph outlines/metrics and
hint programs match. The source fonts permit installable/editable document embedding and
have no no-subsetting or bitmap-only flags. The earlier non-subset labels accompany
incomplete PDF font names; the actual streams contain small subsets. The documents are retained unchanged;
this conclusion concerns embedding, not ownership of the artwork or proof of licensed font
acquisition. Authors must confirm licensed publication use. See Microsoft's
[document-embedding guidance](https://learn.microsoft.com/en-us/typography/fonts/font-faq#document-embedding).

No standalone proprietary font may be redistributed. Public plotting uses the existing open
font configuration; exact manuscript typography needs the user's licensed installation.
See [font requirements](MANUSCRIPT_REPRODUCTION.md#font-requirements). No artwork was changed.
Original private font/history archives stay outside distribution. The independent private repository transition and scoped old-object access checks are complete;
see the [current gate](release_preparation_20261114/PUBLIC_RELEASE_GATE.md). The original archive
remains private; no blanket GitHub-wide cache purge is asserted.

Source recipes are candidates, not certified distributed images. Any later container release
requires its actual base/package license inventory and validation. Neither future weights/data
nor unbuilt images are cleared or published by these software notices.

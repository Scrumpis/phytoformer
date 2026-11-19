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

## Current Arabidopsis model/data deposit

The original DeepMind TF-Hub model is covered by the published-model Apache-2.0 default, independently
of the Apache code license; the EleutherAI port additionally declares CC BY 4.0. The permission chain,
versioned evidence and redistribution notices are in [model provenance](MODEL_PROVENANCE.md).
The dataset/model README includes the full Apache license, upstream credits, source/CC BY links and
an explicit fine-tuning/output-head modification notice. A weight-license declaration does not license
experimental observations or predictions as a class.

The 176 dataset channels trace through curated replicate groups to 409 public SRA runs, 82 studies/
BioProjects and 409 GSM samples. The [release manifest](../reproducibility/manifests/zenodo-v0.2.0.json)
contains their per-target accession crosswalk. Their governing policies are
[NCBI molecular-data usage](https://www.ncbi.nlm.nih.gov/home/about/policies/#molecular-data-usage) and [GEO's disclaimer](https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html):
NCBI imposes no use/distribution restrictions, but does not transfer or guarantee third-party rights.
The retained selected records identify Arabidopsis, public consent and no dbGaP accession; no additional
restriction wording was found. This is repository-policy evidence, not an inference from downloadability
or a blanket license to relicense third-party inputs. No separate permission from all 82 depositors is
imposed by those policies. Encoded reference contexts come from NCBI RefSeq TAIR10.1.

This conclusion concerns these eight identities only, not every external annotation, figure source or
model in the broader manuscript inventory. JGI/Phytozome annotations, other manuscript assets and
actual container images retain their separate distribution boundaries. Owner authority over original
additions, final license selection and publication authorization remain separate from third-party terms.

CC BY 4.0 is the selected grant for Phytoformer-controlled licensable contributions in the adapted
checkpoint, processed Arabidopsis compilation and associated metadata. It excludes upstream weights,
underlying datasets and rights of institutions/collaborators that have not authorized the grant.
Apache-2.0 remains the software license.

[MSU BOT 617](https://trustees.msu.edu/governance/policies/bot-617) distinguishes student-owned academic
works from employee-created University-owned works and preserves sponsor-contract constraints;
external licensing of University-owned works has separate author-agreement/authorization provisions.
Student ownership of a dissertation does not automatically determine ownership of research software,
data compilations or weights. The applicable employment/sponsorship terms must be established before
an unconditional project grant; neither Git authorship nor manuscript coauthorship proves ownership.

## Figures, data and containers

The [minimal distribution scope](PUBLIC_DISTRIBUTION.md) keeps raw reads, full genome/annotation
downloads, processed TFRecords, checkpoints and built containers external. Use authoritative
accessions/provider links and respect their terms. Retained figure/source tables are existing
study outputs, not newly generated data or newly granted rights. Their ownership/redistribution
authorization needs author confirmation; they are not silently relicensed under Apache-2.0.

Earlier historical PDFs were inspected as permitted document font subsets, distinct from standalone
font programs. Those superseded documents are now retained privately rather than distributed in the
current source tree. Approved current artwork remains unchanged and still requires author confirmation
of original asset rights and lawful licensed font use. Microsoft's
[document-embedding guidance](https://learn.microsoft.com/en-us/typography/fonts/font-faq#document-embedding)
does not establish artwork ownership or font acquisition rights.

No standalone proprietary font may be redistributed. Public plotting uses the existing open
font configuration; exact manuscript typography needs the user's licensed installation.
See [font requirements](MANUSCRIPT_REPRODUCTION.md#font-requirements). No artwork was changed.
Original private font/history archives stay outside distribution. The independent private repository transition and scoped old-object access checks are complete;
see the [current distribution boundaries](PUBLIC_DISTRIBUTION.md). The original archive
remains private; no blanket GitHub-wide cache purge is asserted.

Source recipes are candidates, not certified distributed images. Any later container release
requires its actual base/package license inventory and validation. Additional weights/data and unbuilt images are not cleared by software notices alone; the current
Arabidopsis deposit has the component-specific terms above. No publication is authorized here.

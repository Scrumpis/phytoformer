# Developer task routing

Read [AGENTS](../AGENTS.md) and the owning stage README. Use the [scientific manifest](../reproducibility/manifest.json)
for named paper results, and [testing](TESTING.md) for validation boundaries.

## Start from the public checkout

1. Read the [README](../README.md) for framework scope, demonstrated applications, stage choices and
   citations. Use the [installation guide](INSTALLATION.md) and the published image/digest mapping
   in [containers](../containers/README.md). Images, checkpoints, genomes and datasets are separate inputs.
2. For a known-good execution check, run the [zero-shot example](../examples/zero_shot/README.md)
   in the model image and use its verifier: two ordered BigWigs, 896 finite nonnegative 128-bp bins
   each, with exact central-crop coordinates. It uses real pretrained weights; the smaller CI fixture
   is synthetic. For the plant checkpoint, use [model/data installation](DATA_DISTRIBUTION.md).
3. For manuscript work, use the [reproduction guide](../reproducibility/README.md), manifest and
   owning producer. Compact rendering inputs and canonical outputs are public. Raw-input recomputation
   and model reruns have additional named input inventories; the model/data deposit covers the full-176
   Arabidopsis checkpoint/dataset rather than every experiment. Verify required identities and report
   missing inputs explicitly. Published plotting packages are included; licensed Arial remains external.
4. Use the [repository map](REPOSITORY_MAP.md) and task skill below to find implementation and tests.
   Preserve the scientific invariants in AGENTS. Keep software, manuscript and model/data citations
   distinct using [CITATION.cff](../CITATION.cff). Routine live documentation updates do not require a new
   software version; published tag/image/artifact identities remain immutable under the
   [release policy](RELEASE_POLICY.md).

Maintained guides, manifests, source and tests provide the shared project context. Keep new enduring
knowledge in its owning guide and temporary working records outside Git.

Repository skills are ordinary readable Markdown. Automatic tool discovery is not assumed:

- [Usage](../skills/phytoformer-usage/SKILL.md): existing CLI operation.
- [Development](../skills/phytoformer-development/SKILL.md): shared scientific code changes.
- [Reproduction](../skills/phytoformer-reproduction/SKILL.md): a named figure/result.
- [Audit](../skills/phytoformer-audit/SKILL.md): provenance and correctness.
- [Challenge](../skills/phytoformer-challenge/SKILL.md): independent controls and falsification.

For inference changes, state coordinates and expected values independently, then exercise terminal,
short-chromosome, partial-bin, strict-load and finite-output contracts. For preprocessing, protect
ordered targets and full input-context split separation. For evaluation, name the exact population,
mask, aggregation and uncertainty unit. For model extensions, separate architecture construction,
checkpoint mapping and dataset/output-head assumptions without changing established interfaces.

Use `reproducibility/render.py` for fresh rendering and
`reproducibility/analyses/` for numerical work. Do not follow historical figure revision chains.
Authorized presentation corrections belong in the current producer, followed by regenerated canonical
outputs and updated checksums. Preserve scientific data, values and methods. Do not create overlays,
dated audit directories or tracked agent journals; use Git history. Transient debugging and release
preparation records belong outside Git. Preserve enduring decisions and meaningful regression tests.

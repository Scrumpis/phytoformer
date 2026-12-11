# Developer task routing

Read [AGENTS](../AGENTS.md) and the owning stage README. Use the [scientific manifest](../reproducibility/manifest.json)
for named paper results, and [testing](TESTING.md) for validation boundaries.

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

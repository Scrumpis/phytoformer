# Current canonical Figure 3 — frozen12November2026

Explicitly approved by the author. Use **Fig3.svg**, **Fig3.pdf** and **Fig3.png**
for the current manuscript. **Fig3c.*** supplies the matching standalone c panel.
Artwork is an exact-byte copy of the approved final candidate, including the
matching upper/lower "Average precision" axis titles. No redesign or rerender.

- `FREEZE.json`: approval, exact source commit, hashes, scientific authority/scope.
- `source_data/VERIFIED_PRIMARY_METRICS.tsv`: all unrounded AP/control references.
- `source_data/LEGEND_c.md`: existing validated candidate panel-c legend.
- `PROVENANCE.md`: renderer/audit lineage and historical authority snapshot.
- `SHA256SUMS`: complete package integrity without relying on file timestamps.

Panel c: H3K4me3 TSS±2kb, modelAP0.876 vs position-only0.685, randomAP0.616;
H3K27me3 gene bodies, modelAP0.625 vs position-only0.212, randomAP0.212.
The recorded values retain full precision. The claims/limitations are those of the
independent scientific audit, not a new scientific assessment or manuscript-text
approval. Earlier enrichment and interval-recovery analyses are supporting history,
not primary metrics in this artwork. All old frozen artwork/audits remain intact.

Verify from any checkout using native standard-library file/hash checks:

```sh
python -B manuscript/figure3_canonical_20261112/code/verify_freeze.py
```

This checks sealed bytes, exact source copies (if present), registry selection and
correct identities of all6files. No numerical evaluation, GPU or container run is
needed to freeze existing bytes. Rendering reproduction belongs in a new directory
using the exact approved source/runtime, never in this frozen package.

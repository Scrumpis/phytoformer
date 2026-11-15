# Container execution and verification

**The bounded CPU and GPU profiles passed on supported HPC.** Evidence is in
`logs/post-cleanup-scientific-smoke.09kThc/` and `logs/post-cleanup-scientific-smoke.tKA4SS/`.
Both SIF hashes, evaluation, six zero-shot boundary contracts, terminal merge and metadata filtering pass.
The GPU run verifies both checkpoints, strict loading and one-context `(1, 896, 176)` inference on H200.
This is not full preprocessing, training, whole-genome inference or manuscript reproduction.

The earlier FUSE/setuid/Unix-socket restriction applies to the Codex process, not to the successful HPC
environment or scientific software. No permission/security change or host scientific fallback was used.
Do not rerun the completed profile merely to replace the existing evidence.

| Workflow | Image identity | Status |
|---|---|---|
| Core model | c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c | Bounded HPC CPU/H200 validation passed; unchanged |
| Metadata preprocessing | 5b63e934991a9ac8217c794b5871568e110fdb179efc7c582e9f02248292a84c | Fixture passed; not the canonical full raw pipeline |
| Historical coverage/target construction | 00f9543d5b1cd3df0529c6f7db3982a942dc972ec372f50b98063ed7f9058e3b | Identity matches executed provenance; full fresh pipeline not run |
| R plots | 2d9c2eff3bcb67d2b361a0729e322d859b12bb30191b418d2ac6a90670122ebe | Prior R/Bioconductor smoke; full mixed-runtime reproduction separate |

The frozen model runtime has PyYAML 6.0.3 and lacks pytest/h5py. PyYAML is a production transitive
dependency; pytest is test-only; h5py supports preprocessing and some audits. Missing optional tools
are not evidence that the successful core model path failed. The old rebuild recipe remains unchanged.
A separate release recipe preserves runtime versions and layers analysis/test tools explicitly.

Use the exact mapped SIF on HPC or its verified immutable OCI counterpart. Native Python is for
source/receipt checks unless a scientific workflow separately documents it. No image digest is invented.
The public OCI acquisition contract and new candidate builds/full scientific pytest remain pending.

See [release commands](release_preparation_20261114/CONTAINER_COMMANDS.md),
[test handoff](release_preparation_20261114/HPC_VALIDATION.md),
[font requirements](../plots/FONTS.md), and [final decision](release_preparation_20261114/PUBLIC_RELEASE_GATE.md).
Historical and corrected Fig.3 prediction generations remain distinct and all frozen outputs are untouched.

The portable boundary/terminal smoke profile additionally requires the separately reviewed scientific
correction, two boundary/merge test files and merge helper. They are held outside the engineering
commits pending approval. Without them, the optional handoff stops at its explicit source preflight;
the isolated engineering checks do not require them. Existing successful HPC evidence is retained.

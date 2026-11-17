---
name: phytoformer-audit
description: Audit scientific correctness and provenance of a named Phytoformer result.
---

Read AGENTS.md, docs/AGENT_GUIDE.md and reproducibility/README.md. Consult historical audits only for the named claim, not as current instructions.
Read `docs/CONTAINER_EXECUTION.md` for the current verified image map and runtime boundaries.
For canonical computations and tests, use the verified Apptainer/Singularity SIF on HPC or the
corresponding Docker/OCI image on workstations. Do not silently substitute host Python/Conda; if the
runtime or image is unavailable, record that boundary. Enformer-PyTorch verification is pending the
maintainer's updated Dockerfile.
Trace the named result through code and artifacts; older findings must be rechecked. Inspect input-context
split overlap, coordinate/crop conventions, RC orientation, strict model loading, single Softplus, ordered
tracks, finite/constant tracks, pooling and replication units. Use focused existing publication_readiness
tests and small synthetic examples. Separate directly verified evidence, inference and inaccessible checks.
Produce ranked scientific findings, evidence, realistic failure modes and minimum detecting tests.
Audit-only work must not change production algorithms or original scientific outputs.

# HPC validation and test handoff

The prepared historical profile has now passed on supported HPC. Do not repeat it for this release task.
Evidence: `logs/post-cleanup-scientific-smoke.09kThc/` (CPU) and
`logs/post-cleanup-scientific-smoke.tKA4SS/` (CPU plus GPU). Both image identities, evaluation,
six geometry tests, terminal merge and metadata fixture pass. The GPU run additionally verifies the
frozen plant/base checkpoints, strict loading and one-context `(1, 896, 176)` forward on NVIDIA H200.
The original logs and local command file are preserved unchanged. This resolves startup for that HPC
environment; restricted Codex socket/FUSE behavior remains a process-specific limitation.

`tools/validate_hpc_runtime.sh` is a portable handoff derived from those successful commands. It adds
preflight failures, unique output directories, a JSON status/version receipt and preserves pinned HF
snapshot→blob links. It never submits jobs, overwrites prior runs or writes checkpoints. Source/inputs
are mounted read-only; fixtures/logs go to a fresh ignored logs directory. Its new reporting/preflight
code is syntax/failure-mode tested; it has not been rerun on HPC simply to obtain another pass.

For a future deliberate repeat, set the identified image paths. GPU mode additionally requires the
checkpoint and pinned Hugging Face cache snapshot. Run only inside an existing suitable allocation:

```bash
export PHYTOFORMER_MODEL_SIF=/path/to/enformer-pytorch.sif
export PHYTOFORMER_PREPROCESS_SIF=/path/to/basenji-preprocess.sif
bash tools/validate_hpc_runtime.sh cpu
# Optional only when a changed runtime needs validation, in an existing BF16-capable GPU allocation:
export PHYTOFORMER_CHECKPOINT=/path/to/frozen/model.pth
export PHYTOFORMER_BASE_MODEL=/path/to/model-repository/snapshots/affe5713ae9017460706a44108289b13c5fee16c
bash tools/validate_hpc_runtime.sh --gpu
```

The image hashes remain c10042… (model) and 5b63… (metadata preprocessing). The canonical raw target
construction image is the separate 00f954… identity. The profile uses one synthetic context, two metadata
rows and small BigWig fixtures, not an expensive genome run. H200 is the observed device; no measured
minimum GPU/RAM bound is claimed. CPU threads are limited to one per numerical library. CUDA/BF16
and cache layout failures are explicit; there is no silent host/precision fallback.

Each future run records validation.log and report.json, including exit code, failing/completed stage,
expected image hashes, checked input paths, actual interpreter/library versions and log hash. Host Python
writes only the receipt; scientific operations run in the SIF. For the legacy completed runs, the logs are
primary evidence; a new receipt cannot retroactively claim unrecorded environment fields.

Remaining new-image checks use the test target from [CONTAINER_COMMANDS.md](CONTAINER_COMMANDS.md).
The frozen production SIF intentionally lacks pytest; do not install test tools into it or equate the
successful bounded profile with the full scientific suite, preprocessing pipeline or manuscript reproduction.

The portable boundary/terminal smoke profile additionally requires the separately reviewed scientific
correction, two boundary/merge test files and merge helper. They are held outside the engineering
commits pending approval. Without them, the optional handoff stops at its explicit source preflight;
the isolated engineering checks do not require them. Existing successful HPC evidence is retained.

# Phytoformer scientific software

Read `PUBLICATION_STATUS.md`, `docs/reorganization/historical_root/PUBLICATION_AUDIT.md`, ignored `PUBLICATION_PATHS.local.yaml`
when present, and task-specific guidance before work. Current routing is in `docs/REPOSITORY_MAP.md`;
`CANONICAL_SCIENTIFIC_MANIFEST.json` binds panel identities. Consult
`docs/PUBLICATION_READINESS.md` for newer draft reconciliation. Older audit headings are historical.

## Scientific invariants

Correctness, provenance and reproducibility take priority. Trace a named claim from original data,
assembly, genomic coordinates, splits, preprocessing, track order and model/head/checkpoint to
statistics and artwork before proposing scientific changes. State expected behavior independently.
Inspect actual code and executed provenance; plausible plots do not validate computations.

Keep train/validation/test separation at full input-context width. Test bin orientation, cropping,
RC augmentation/TTA and chromosome naming. Preserve strict checkpoint loading, single intended
output activation, target/channel order and explicit missing/nonfinite handling. Distinguish pooled
bin correlations, per-track summaries and replicate-level uncertainty. A. lyrata validation-guided
channel selection is target-species adaptation of selection even when model weights are zero-shot.

Do not silently alter algorithms, data selection, statistics, precision, CLI or output schemas.
For scientific changes: audit first unless implementation is explicitly authorized, make the smallest
fix, add a deterministic test that detects a realistic defect, then run narrow and broader checks.
Separate CPU checks from weights/container/GPU/HPC validation. Report exact commands and actual
outcomes, skipped checks and remaining uncertainty. Never fabricate results or provenance.

## Container-first execution

Canonical computational workflows use the exact documented Apptainer/Singularity SIF on HPC or its
corresponding Docker/OCI image on workstations. Verify the image identity and workflow-to-image mapping
before execution. If the supported image or runtime is unavailable, stop at that boundary and report it;
do not silently substitute host Python/Conda, create an unrelated environment, or claim container
validation. Native Python is a secondary route only when explicitly documented for that workflow. Read
`docs/CONTAINER_EXECUTION.md` before running computational commands; its verification boundaries are
current, while older workflow commands may be historical. The current Enformer-PyTorch SIF passes
bounded CLI/CUDA smoke checks but remains pending release revalidation against the user's updated
Dockerfile.

## Organization and safe work

- `manuscript/`: selected paper packages/support; current Fig.3 is the November12 freeze, with original a/b and corrected
  annotation-aware c prediction generations. Current ED1/2/3/4/6 were frozen November14.
- `research/`: current work without automatic paper approval.
- `archive/deprecated/`: preserved superseded presentations; not safe to delete.
- `triage/unknown/`: unpromoted material, including former dev code; not automatically deprecated.
- `finetune/`, `zero_shot/`, `preprocess/`, `annotation/`: shared software.
- `revalidation/`, `audit/`, `publication_audit/`: evidence and validation workflows of mixed age;
  follow named manifest entries, never select by filename/date alone.
- `skills/`: repository skills; `.agents/` is read-only in this session. See agent guide.

Legacy paths are recorded in `docs/reorganization/retired_root_aliases.json`. Use current physical
paths for maintained code; historical scripts may require `tools/legacy_paths.py --restore` only in
a disposable reproduction copy. Root aliases are no longer distributed. Do not overwrite frozen files or rewrite their
hash records. Preserve dirty work, raw data, weights, outputs, logs and failed attempts. Do not reset,
stash destructively, clean, commit, switch branches, push, open PRs, change external resources,
install shared/global packages, download large inputs, or submit jobs without explicit authorization.
Use existing environments; never assume local dependencies equal the publication runtime.

Before finishing publication work, append branch/commit, work, exact commands/outcomes, blockers,
output/provenance paths and smallest next action to `PUBLICATION_STATUS.md`.
Full pre-reorganization guidance is preserved in `docs/reorganization/original_AGENTS.md`.

## Load repository skills explicitly

Until automatic discovery is verified, read the selected file directly:

- `skills/phytoformer-usage/SKILL.md` — existing CLI operation.
- `skills/phytoformer-development/SKILL.md` — shared scientific development.
- `skills/phytoformer-reproduction/SKILL.md` — named-panel reproduction.
- `skills/phytoformer-audit/SKILL.md` — provenance and correctness review.
- `skills/phytoformer-challenge/SKILL.md` — negative controls and falsification.

`python tools/validate_repository_structure.py` checks portable source/artifacts. Use
`--include-local-artifacts` only in the full retained worktree; ignored data are listed in
`docs/integration_audit/artifact_policy.json`. Neither command proves biological validity.

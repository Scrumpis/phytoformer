# Testing without HPC datasets

Core source checks use native Python3.11+, Bash and the standard library:

```bash
python -B tools/check_release_source.py
python -B tools/verify_release_artifacts.py --validate-manifest
python -B -m unittest discover -s tests/release_checks -v
python -B analysis_records/20261022/verify_record.py
python -B tools/validate_repository_structure.py
```

`tools/validate_release_metadata.py` additionally uses PyYAML6.0.2 from the existing environment
(or the pinned source-only CI requirement) for YAML and bounded citation/action contracts.
The source checker parses maintained Python, runs `bash -n` on stage/tool shell scripts, checks selected
guide links and manifest JSON, and screens small current Git candidate files for specific credential
signatures. It does not import scientific modules or claim a full history/security audit.
Artifact tests detect same-size corruption, missing identities, path traversal, escaping symlinks and
unknown-group empty selection. Mocked download tests check preflight blocking, corruption cleanup
and refusal to overwrite an existing mismatched file. Manifest-schema success is distinct from available/verifiable data.
The structural checker retains the full historical move policy and source/result hashes, including relocated root-record identities. The
[legacy-path crosswalk](LEGACY_PATHS.md) resolves retired root aliases without requiring them in the
default checkout. `--public-export` remains a compatible spelling of the same source check; there
are no missing-PDF exemptions. Its local-artifact option additionally requires ignored retained
files, so it is not an ordinary PR check. The two formerly held PDFs are present unchanged under
the [distribution/author-signoff boundary](PUBLIC_DISTRIBUTION.md).

[Source workflow](../.github/workflows/source-checks.yml) is read-only, time-bounded, action-SHA-pinned,
and uses no weights, private inputs or GPU. [Container candidates](../.github/workflows/container-candidates.yml)
is manual and build-only: no registry credentials or pushes. Its model build is opt-in because of its
large CUDA dependencies and runner disk requirements. The model wrapper requires a verified immutable
OCI counterpart of the tested SIF and separates runtime, optional HDF5 analysis and test tools.
Preprocess/plot floating dependencies can still reveal build failures; new builds remain candidates.

Scientific CPU tests must run in the identified model image, for example after a candidate build:

```bash
docker run --rm --network none --entrypoint python \
  -v "$PWD:/repo:ro" -w /repo phytoformer-model-test:candidate \
  -B -m pytest -p no:cacheprovider tests/publication_readiness tests/h2az_only -m 'not hpc'
```

This full-suite command remains unexecuted. Build its pinned test layer using
[the container commands](release_preparation_20261114/CONTAINER_COMMANDS.md); the retained SIF lacks
pytest and must remain unchanged. The user-run CPU/GPU HPC smoke profiles passed on Singularity CE
4.1.2, including six geometry tests, terminal merge, metadata/evaluation and strict one-context H200
inference. See [the evidence and portable handoff](release_preparation_20261114/HPC_VALIDATION.md).
Those bounded passes resolve HPC startup; the Codex process restriction is environment-specific.
They do not certify the full suite or pipeline. The approved S hardening and its permanent regression tests are included in the source baseline;
the earlier two-test export selection is historical. Root-path migration tests exercise location
resolution, conflict preflight, idempotent restoration and rollback without scientific computation.

GPU and real-data tests are separate opt-in work: CUDA fixed-input smoke, compatible checkpoint loading,
bounded BigWig inference/evaluation, dataset schema and full-context split checks, RC/cropping/bin
orientation, and complete named-panel reproduction. Their hardware/data/runtime requirements are in
[container execution](CONTAINER_EXECUTION.md) and [reproduction](../reproducibility/README.md).
No CI job submits Slurm work or runs an unbounded genome/training task. A dedicated GPU runner workflow
and full raw-preprocessing synthetic integration remain unimplemented pending runtime validation.

Actual command outcomes, failures, skips and limits are in
[the task test report](release_preparation_20261114/TEST_REPORT.md). CI configuration is not evidence
that GitHub executed the workflow. Full actionlint/CFF schema/history-secret tools remain separate
release checks; YAML parsing alone does not validate GitHub workflow semantics.

The boundary/terminal correction, merger and permanent regression tests are approved in S commit
`e1f0554`. The focused SIF suite passed 41 tests; earlier bounded HPC evidence remains preserved.
This source approval does not validate a newly built OCI image or rerun frozen manuscript results.

## Authority-location checks

The release suite tests literal expected locations for the relocated JSON contracts, resolution of
the recorded additional-analysis indices, and the hash-bound historical ED2/current ED5 component.
The source checker parses the relocated JSONs and checks maintained agent/plot guides too.
These tests do not import scientific libraries or recompute results.

Direct frozen verifiers retain root filenames in their unchanged source. Run them after explicit
alias restoration in a disposable source copy as documented in
[reproduction](MANUSCRIPT_REPRODUCTION.md#verify-saved-identities); default source/structure checks
need no aliases. The older ED1 registry-equality assertion predates later promotions; the current
combined verifier checks its preserved bytes and current pointers.

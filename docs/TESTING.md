# Testing

## Source-only checks

Native Python 3.11+, Bash and base R (for optional font configuration probes):

```bash
python -B tools/check_release_source.py
python -B tools/verify_release_artifacts.py --validate-manifest
python -B -m unittest discover -s tests/release_checks -v
python -B -m unittest discover -s tests/integration -v
python -B reproducibility/records/20261022/verify_record.py
python -B tools/validate_repository_structure.py
```

`python -B tools/validate_release_metadata.py` additionally requires PyYAML (source CI pins6.0.2).
It checks bounded YAML/action/CFF contracts, not full actionlint or CFF schema compliance.
The source checker parses all current scientific/test/tool Python, checks Bash syntax, maintained
links, reproducibility JSON and bounded current-file credential signatures. It also rejects selected
local credential directories, standalone font programs even when renamed or over the text-size limit,
and broken/external distribution symlinks. It is not a full-history secret audit.
Structure validation checks the **current** dependency closure and SHA-256 identities,
not discarded migration history. Missing or changed source/reference files fail closed.

Source tests cover corruption, unsafe paths, external symlinks, missing identities, unapproved
downloads, source-export filtering, renderer collision/atomic-completion behavior and agent navigation.
Font configuration probes use controlled base-R fixtures; they do not render scientific results.

## Scientific tests

Use the [model environment](CONTAINER_EXECUTION.md). The frozen production SIF lacks pytest;
[the separate test image](../containers/BUILDING.md) passed the November 19 hosted candidate run.
To test a locally built candidate without publishing:

```bash
docker run --rm --network none --entrypoint python \
  -e CUDA_VISIBLE_DEVICES= -e OMP_NUM_THREADS=2 -e MKL_NUM_THREADS=2 \
  -v "$PWD:/repo:ro" -w /repo phytoformer-model-test:candidate \
  -B -m pytest -p no:cacheprovider tests/publication_readiness tests/h2az_only tests/reproducibility tests/container -m 'not hpc'
```

`tests/container/` adds a small standard-Enformer CPU forward fixture using the full sequence/bin
geometry; it does not load or validate the manuscript checkpoint. The [container guide](../containers/README.md)
explains the opt-in PR CPU job and its runner storage requirements.

The retained scientific tests cover split/input overlap, sequence encoding, terminal geometry and
BigWig merging, nonfinite data, RC/TTA, target identity, activation, strict loading, accumulation,
selection/retry/resume safeguards, metric definitions and regional AP controls. Current Fig3b fixtures
exercise real BigWig display geometry; the separate numerical command verifies the seven actual local
correlations. No test silently falls back to superseded artwork or predictions.

The current CPU run used the exact SIF plus a **read-only test-tool layer** from existing audited tools:
pytest7.4.0, pluggy1.2.0, iniconfig2.0.0, exceptiongroup1.1.1, py1.11.0 and tomli2.0.1.
No scientific dependency was installed or replaced. This historical local run is separate from the OCI test image;
tomli2.0.1 here differs from that candidate's2.4.0 pin. See [actual reproduction outcomes](../reproducibility/README.md).

Source CI is [read-only, pinned and time-bounded](../.github/workflows/source-checks.yml).
[Container builds](../.github/workflows/container-candidates.yml) are manual, with no publication.
Local checks are distinct from GitHub Actions runs. Main source CI passed on November 19
([run 44481170814](https://github.com/Scrumpis/phytoformer/actions/runs/44481170814)); its optional
model-CPU job was skipped. The separate candidate build
([run 44479760471](https://github.com/Scrumpis/phytoformer/actions/runs/44479760471)) passed the model,
preprocessing and metadata builds, CLI/import checks and **247 scientific CPU tests**. Its plots job
was skipped. These were build-only checks; no versioned images were published.
HPC/GPU smoke evidence is reused separately: strict frozen-checkpoint one-context H200 inference
passed previously; no new training, whole-genome inference or GPU work was run for this cleanup.

`reproducibility/records/20261022/verify_record.py --check-originals --original-root ORIGINAL_CHECKOUT`
additionally checks recorded execution-relative originals without restoring root aliases. The default
command verifies current saved records only. Historical `original` fields remain unchanged.

The simplification phase reported 265 scientific CPU tests, 38 source/release tests and 3 integration
contracts passing, plus all 9 figures rendered in their mapped environments. Those scientific/rendering
receipts were inspected, not rerun wholesale for the publication audit. The new metadata-only correction
has 42 passing source/release tests (including 3 inventory and 1 authority-pointer regression), 3 passing integration contracts and
85 passing active runtime identities/imports in the unchanged SIF. The [readiness report](../reproducibility/PUBLICATION_READINESS.md#8-changes-and-validation)
separates freshly executed checks from prior scientific/H200 evidence.

The model SIF’s missing-Liberation probe fails clearly; this is a public-preview plotting dependency,
not a failed model calculation. The plots candidate installs it. Exact manuscript fonts remain external.
Those local audit outcomes are historical; the subsequent hosted build results are recorded above.
No new GPU run is needed to refresh documentation.

The subsequent [reviewer handoff](../reproducibility/REVIEWER_ACCESS.md) adds 5 dataset-free safety tests
(47 source/release tests total; 3 integration checks) and two actual real-sequence CPU forward runs.
The clean recipient reproduced 157,696 values exactly in the same SIF with no development checkout/home
mount. This does not rerun the 265 scientific tests, H200, manuscript-wide metrics or full training.

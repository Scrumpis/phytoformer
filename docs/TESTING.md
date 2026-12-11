# Testing

## Source checks

Native Python 3.11+ and Bash:

```bash
python3 -B tools/check_release_source.py
python3 -B tools/verify_release_artifacts.py --validate-manifest
python3 -B -m unittest discover -s tests/release_checks -v
python3 -B -m unittest discover -s tests/integration -v
python3 -B reproducibility/results/verify_record.py
python3 -B tools/validate_repository_structure.py
```

`tools/validate_release_metadata.py` additionally needs PyYAML (source CI pins 6.0.2).
Source checks cover syntax, maintained links, scientific identities, metadata and bounded credential
signatures. Distribution guards reject credential directories, external/broken symlinks and standalone
font programs, including renamed files. They do not replace a full-history secret review.
The scientific checksum contract describes the current files and must be deliberately refreshed after
authorized canonical maintenance. It does not prohibit ordinary software or typography corrections.

## Scientific and integration tests

Use the [model environment](CONTAINER_EXECUTION.md) or the [test image](../containers/BUILDING.md):

```bash
docker run --rm --network none --entrypoint python   -e CUDA_VISIBLE_DEVICES= -e OMP_NUM_THREADS=2 -e MKL_NUM_THREADS=2   -v "$PWD:/repo:ro" -w /repo phytoformer-model-test:candidate   -B -m pytest -p no:cacheprovider tests/publication_readiness tests/h2az_only tests/reproducibility tests/container -m 'not hpc'
```

The production model SIF lacks pytest. An existing read-only test-tool layer can supply pytest 7.4.0,
pluggy 1.2.0, iniconfig 2.0.0, exceptiongroup 1.1.1, py 1.11.0 and tomli 2.0.1 without replacing scientific
packages. HDF5 tests additionally need their documented h5py environment; mark missing boundaries explicitly.
The maintained suite tests coordinates/cropping/RC/TTA, full-context split overlap, strict loading,
activation/target order, nonfinite handling, accumulation/resume/selection and regional AP controls.

`tests/container/` uses a synthetic reduced-capacity standard Enformer with full input/bin geometry.
It is a lightweight CPU functional test, distinct from a genuine pretrained checkpoint. The
[zero-shot example](../examples/zero_shot/README.md) executes the latter and verifies two 896-bin BigWigs.
It downloads about 1 GB, so ordinary PR source CI does not download the full checkpoint.

[Source CI](../.github/workflows/source-checks.yml) is read-only and time-bounded. Set repository variable
`PHYTOFORMER_MODEL_CPU_CI=true` to enable its optional Docker CPU integration job. The
[candidate workflow](../.github/workflows/container-candidates.yml) builds and tests without publication.
Local execution, hosted CI, real-checkpoint CPU inference, GPU validation and full manuscript reproduction
are distinct checks; none implies that all the others ran.

Figure generation and saved-result commands are in the [reproduction guide](../reproducibility/README.md).
`reproducibility/results/verify_record.py --check-originals --original-root ORIGINAL_CHECKOUT` additionally
checks recorded original execution paths without restoring historical root aliases.


The independent [plotting publication procedure](../containers/README.md#publish-the-plotting-environment-independently)
requires real Fig1/Fig2/ED5 rendering from the exact candidate OCI digest on HPCC, with externally
mounted licensed fonts and native Cairo/librsvg export. Its offline release tests cover mismatched
receipts, altered scientific SVG geometry/labels, immutable-tag conflicts and plotting-only promotion;
those simulations do not establish an actual image/render validation pass.

# Scientific execution environments

Use the exact workflow SIF, or its independently verified immutable OCI counterpart.
Docker Hub bases are pinned by digest in the release configuration. Hosted builds and bounded
scientific CPU tests have passed; final registry identities are recorded by the manual publication workflow;
see [build commands](../containers/BUILDING.md) and [data/model access](DATA_DISTRIBUTION.md).
Never silently replace a publication runtime with host Python/Conda or upgrade its scientific packages.

| Workflow | Recorded SIF SHA-256 | Verification boundary |
|---|---|---|
| Model, evaluation and Python figures | `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c` | Fresh hash checked; bounded CPU numerical/rendering runs now pass; prior H200 one-context strict load/inference passed |
| Metadata preprocessing | `5b63e934991a9ac8217c794b5871568e110fdb179efc7c582e9f02248292a84c` | Prior metadata fixture; not complete raw preprocessing |
| Coverage/target construction | `00f9543d5b1cd3df0529c6f7db3982a942dc972ec372f50b98063ed7f9058e3b` | Executed identity; fresh whole-pipeline run not performed |
| R figures | `2d9c2eff3bcb67d2b361a0729e322d859b12bb30191b418d2ac6a90670122ebe` | Fresh hash checked; Fig1/2/ED5 rendered using recorded additional R library |

The R SIF supplies ggplot2 3.5.0; final artwork also needs systemfonts 1.3.1, textshaping 1.0.4,
patchwork 1.2.0 and svglite 2.2.2. The [checksum-pinned installer](../plots/install_library.R)
rebuilds exactly these additions from public source into a fresh external library. See the
[reproduction commands](../reproducibility/README.md#fonts-and-rendering-dependencies).
Set `R_LIBS` to that library; `R_LIBS_USER` alone can select the older base packages.
The existing runtime is preserved. Licensed manuscript fonts are separate external inputs.

## Bounded invocation

Verify `sha256sum "$MODEL_SIF"` or `"$PLOTS_SIF"` against the table. Mount source/data/font inputs
read-only and only the fresh output parent writable. The model runtime uses Python3.10 with NumPy1.26.4;
its production PyYAML6.0.3 differs from source CI's6.0.2. pytest is test-only and h5py is an optional
HDF5 analysis dependency, absent from the unchanged production SIF.

Read-only test-tool layering and its scope are described in [testing](TESTING.md).
Published OCI identities and Docker/Apptainer commands are in the [container guide](../containers/README.md).
A locally converted OCI image has a different SIF hash; record both identities and validate that runtime
separately. The manuscript dispatcher intentionally requires the recorded scientific SIF.

## Native vector export

The original figure workflows explicitly used native librsvg/Cairo for final SVG export, a supported
secondary route for this rendering-only step. Use `reproducibility/figures/export_svg.py` on a **fresh
SVG-only render directory**; it refuses existing PDF/PNG outputs. It needs native librsvg/Cairo and an
external licensed font directory, not NumPy, model weights or scientific recomputation.

Fig2/ED5 use the white-canvas, rounded per-axis 450-dpi policy (`--pixel-fit-white`).
The canonical dispatcher performs this export automatically and outlines italic correlation symbols
before rasterization. SVG source geometry and numerical inputs remain inspectable. Different library
versions may alter rasterization and PDF metadata. Compare outputs before updating canonical references
for an authorized correction; then refresh their checksum records.

General evaluation plots default to Matplotlib’s bundled DejaVu Sans, available in the model runtime.
Use `PHYTOFORMER_PLOT_FONT` to select another explicitly installed font. This is separate from the exact manuscript font contract.
The model runtime check validates 85 active distribution identities; vendored metadata is recorded
separately, not installed as replacement scientific packages.

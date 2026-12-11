# Scientific execution environments

Use the exact workflow SIF, or its independently verified immutable OCI counterpart.
All four `v0.2.0` OCI images are public and pinned by manifest/configuration digest in the
[release configuration](../containers/release-images.json). Hosted builds and bounded scientific CPU
tests have passed. See [build commands](../containers/BUILDING.md) and [data/model access](DATA_DISTRIBUTION.md).
Never silently replace a publication runtime with host Python/Conda or upgrade its scientific packages.

## Historical analysis SIFs

| Workflow | Recorded SIF SHA-256 | Verification boundary |
|---|---|---|
| Model, evaluation and Python figures | `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c` | Fresh hash checked; bounded CPU numerical/rendering runs now pass; prior H200 one-context strict load/inference passed |
| Metadata preprocessing | `5b63e934991a9ac8217c794b5871568e110fdb179efc7c582e9f02248292a84c` | Prior metadata fixture; not complete raw preprocessing |
| Coverage/target construction | `00f9543d5b1cd3df0529c6f7db3982a942dc972ec372f50b98063ed7f9058e3b` | Executed identity; fresh whole-pipeline run not performed |
| R figures | `2d9c2eff3bcb67d2b361a0729e322d859b12bb30191b418d2ac6a90670122ebe` | Fresh hash checked; Fig1/2/ED5 rendered using recorded additional R library |

## Published model image

The public model digest has passed a fresh anonymous OCI pull and Singularity conversion on MSU
HPCC, all 85 frozen package/import checks, real pretrained CPU inference (two ordered 896-bin tracks),
and strict-load inference with the public full-176 checkpoint (176 ordered 896-bin tracks). All four
Python figure groups and saved-result consistency checks passed; their seven canonical PNGs were
byte-identical to the references. Together with the plotting validation below, every maintained
manuscript figure group has been rendered in its published environment.

The validated model SIF SHA-256 is
`9573897ceaffe44a7832e75659e25dcf962c90cd360ea02a4879999d293f9e37`; another OCI conversion can
produce different SIF bytes. This bounded inference/rendering validation does not rerun training,
raw-read preprocessing or raw-input manuscript evaluations. Those protocols retain their own input
and execution contracts.

## Published plotting image

The public plotting image contains ggplot2 3.5.0 and the exact manuscript additions: systemfonts 1.3.1,
textshaping 1.0.4, patchwork 1.2.0 and svglite 2.2.2. Its OCI digest was converted to SIF and validated
on MSU HPCC against the maintained Fig1/Fig2/ED5 workflows. All 33 SVG/PDF/PNG outputs passed, and
Fig1/Fig2/Fig2c/ED5 PNGs were byte-identical to canonical references. The validated SIF SHA-256 is
`026d03122f8dc4066899e78ddf1696a6fcb7781268ab22e9af7ce36dff98ac15`; the OCI/configuration and
receipt identities are in the release configuration. Another conversion can have different SIF bytes.

No external R library is needed for that public image. The historical R SIF above instead needs the
same four additions from the [checksum-pinned installer](../plots/install_library.R), with `R_LIBS`
pointing to the rebuilt library. The [reproduction guide](../reproducibility/README.md#run-the-maintained-builders)
distinguishes both execution routes. Licensed fonts remain separate external inputs in both cases.

## Bounded invocation

Verify historical SIF hashes against the table, or record a public-image conversion’s OCI digest and
local SIF SHA-256 separately. Mount source/data/font inputs
read-only and only the fresh output parent writable. The model runtime uses Python3.10 with NumPy1.26.4;
its production PyYAML6.0.3 differs from source CI's6.0.2. pytest is test-only and h5py is an optional
HDF5 analysis dependency, absent from the unchanged production SIF.

Read-only test-tool layering and its scope are described in [testing](TESTING.md).
Published OCI identities and Docker/Apptainer commands are in the [container guide](../containers/README.md).
A locally converted OCI image has a different SIF hash; record both identities and validate that runtime
separately. The dispatcher’s outer `--image` option requires the recorded historical SIF; execute the same
maintained dispatcher inside a verified public image as shown in the reproduction guide.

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

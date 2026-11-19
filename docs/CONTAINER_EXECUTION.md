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

The R SIF is **not self-contained** for these final figures. Set `R_LIBS` to the existing recorded R4.3
user library (systemfonts1.3.1, ggplot2 3.5.0, patchwork1.2.0, svglite2.2.2), mounted read-only at the
same path. `R_LIBS_USER` alone selects an older systemfonts1.0.6 in this SIF and fails svglite startup.
Do not fix that by upgrading the historical image. Public reproducibility needs a distributable locked
R-library/environment counterpart; its currently private path is not a public acquisition mechanism.

## Bounded invocation

Verify `sha256sum "$MODEL_SIF"` or `"$PLOTS_SIF"` against the table. Mount source/data/font inputs
read-only and only the fresh output parent writable. The model runtime uses Python3.10 with NumPy1.26.4;
its production PyYAML6.0.3 differs from source CI's6.0.2. pytest is test-only and h5py is an optional
HDF5 analysis dependency, absent from the unchanged production SIF.

The earlier restricted-process FUSE/setuid limitation is environmental, not a scientific defect.
The supported HPC Singularity CE4.1.2 route works. Do not disable security mechanisms to bypass it.
Read-only test-tool layering and its scope are described in [testing](TESTING.md).

## Native vector export

The original figure workflows explicitly used native librsvg/Cairo for final SVG export, a supported
secondary route for this rendering-only step. Use `reproducibility/figures/export_svg.py` on a **fresh
SVG-only render directory**; it refuses existing PDF/PNG outputs. It needs native librsvg/Cairo and an
external licensed font directory, not NumPy, model weights or scientific recomputation.

The inherited HPC module library route reproduces Fig3/3c PNG bytes; a system-library route changes
rasterization. Fig2/ED5 use the recorded white-canvas, rounded per-axis450dpi policy (`--pixel-fit-white`).
Their SVGs match the approved bytes, while PNG rasterization still differs; PDFs also differ in export
metadata/runtime. Keep the original reference artifacts. Matching source SVGs does not justify
silently replacing approved PNG/PDFs. Record actual library versions for any future image release.

The frozen model SIF lacks Liberation Sans. New research-preview defaults therefore fail clearly
until that open font is supplied by the plotting environment; the unbuilt plots recipe installs it.
For synthetic tests only, `PHYTOFORMER_PLOT_FONT="DejaVu Sans"` selected its already installed
Matplotlib font explicitly. No font substitution or historical image modification was performed.

The corrected release-runtime check passes85 active distribution identities in this unchanged SIF.
The10 former mismatches were setuptools vendored metadata, recorded separately rather than installed
as global packages. See [the inventory correction](../containers/BUILDING.md).
The SIF origin tag and base registry digest are identified in the release configuration. Historical
SIF bytes and newly built Docker images remain separate identities; publication checks do not imply
whole-image byte equivalence or a complete manuscript/GPU training reproduction.

# Reproduce the manuscript

Companion workflows for [*Mammalian gene regulatory information transfers to plants through deep learning*
(bioRxiv, version 1)](https://www.biorxiv.org/content/10.64898/2026.12.09.772491v1).

[manifest.json](manifest.json) maps each figure to its generating code, required inputs, expected
statistics and model identities. [SHA256SUMS](SHA256SUMS) verifies the maintained sources and canonical
outputs. These records describe the current workflow; Git preserves implementation history.

## Inputs, code and expected results

| Figure | Required inputs | Maintained producer | Expected output |
|---|---|---|---|
| 1 | [Observed/null correlations, maxima and local signal](figures/fig1/data) | [Fig1](figures/fig1/assemble_fig1_vector.R) | Fig1 and panels a–d; 5313 × 176 correlations, 176 maxima |
| 2 | [Paired tracks, subset results, local signal](figures/fig2/data) | [Fig2](figures/fig2/assemble_fig2_vector.R) | Fig2 and panels a–c; 176 paired tracks, 42 subset cells/14 summaries |
| 3 | [Heatmap, regional AP and retained vector components](figures/fig3) | [Fig3](figures/fig3/build.py) | Fig3 and standalone c; 352 heatmap values, 294 AP rows |
| Extended Data 1 | Architecture/preprocessing schematic definitions | [ED1](figures/ed1/build_ed1.py) | Extended_data_fig1 |
| Extended Data 2–4 | [Donor-structure tables](results/fig1) | [ED2–4](figures/ed234/figures.py) | Extended_data_fig2, fig3 and fig4 |
| Extended Data 5 | [Paired scratch/fine-tuned results](figures/fig2/data/paired_176_tracks.tsv) | [ED5](figures/ed5/render.R) | Extended_Data_scratch_vs_fine_tuning |
| Extended Data 6 | [H2A.Z metrics, enrichment and locus signals](figures/ed6/data) | [ED6](figures/ed6/render_ed6.py) | Extended_data_fig6 |

Each canonical figure has SVG, PDF and PNG outputs in its `reference/` directory. Three supplementary
tables are in [data/tables](data/tables). Scientific supporting results and execution provenance are
in [results](results/RECORD_MANIFEST.json); [protocols](protocols/README.md) and
[experiments](experiments) retain the scientific calculations, controls and model configurations.

## Run the maintained builders

Use the published `v0.2.0` environments in the [container guide](../containers/README.md). R figures
(`fig1`, `fig2`, `ed5`) need only the plotting image; Python figures (`fig3`, `ed1`, `ed234`, `ed6`)
need only the model image. Both use the same maintained dispatcher. No training or inference is
performed when rendering saved manuscript inputs.

Set `FONTS` to the externally licensed Arial directory, `OUTPUTS` to an existing writable directory
outside the checkout, and `PLOTS_SIF` to a new SIF filename. For example, reproduce Fig1 on HPC:

```bash
export PLOTS_OCI=docker.io/scrumpis/phytoformer-plots@sha256:ce9c79afc061aa95535baab6d2e2047b8be69a2abeb6cabc9c8b9dc492bf0b10
apptainer pull "$PLOTS_SIF" "docker://$PLOTS_OCI"
sha256sum "$PLOTS_SIF"
apptainer exec --containall --cleanenv --no-home \
  --bind "$PWD:/repo:ro,$OUTPUTS:/outputs,$FONTS:/fonts:ro" --pwd /repo \
  "$PLOTS_SIF" python3 -B reproducibility/render.py \
  fig1 --out /outputs/fig1 --font-dir /fonts --svg-only
python3 -B reproducibility/figures/export_svg.py \
  --folder "$OUTPUTS/fig1" --font-dir "$FONTS"
```

The plotting image includes the pinned R library; do not install another library or mount host R
packages. Repeat with `fig2` or `ed5` and a new destination, adding `--pixel-fit-white` to their native
export command. Docker can run the identical producer with read-only inputs:

```bash
docker run --rm --platform linux/amd64 --network none --entrypoint python3 \
  -v "$PWD:/repo:ro" -v "$OUTPUTS:/outputs" -v "$FONTS:/fonts:ro" -w /repo \
  "$PLOTS_OCI" -B reproducibility/render.py fig1 \
  --out /outputs/fig1 --font-dir /fonts --svg-only
```

Use a fresh destination for each example. Run the same native export command afterward.
For Python figures, pull the model digest from the container guide into `MODEL_SIF` and run, for example:

```bash
apptainer exec --containall --cleanenv --no-home \
  --bind "$PWD:/repo:ro,$OUTPUTS:/outputs,$FONTS:/fonts:ro" --pwd /repo \
  "$MODEL_SIF" python -B reproducibility/render.py \
  ed234 --out /outputs/ed234 --font-dir /fonts
```

ED1/ED2–4/ED6 produce all formats directly. Fig3 uses the model image with `--svg-only`, followed by
the same native SVG export command without `--pixel-fit-white`. Substitute `singularity` for
`apptainer` where provided by your site. Record the OCI digest and converted SIF SHA-256 separately;
SIF conversion can produce different bytes across installations.

Pearson labels use italic *r* in every format, including PNG. `render.json` is an external completion
receipt; existing destinations are never overwritten. For authorized artwork maintenance, compare
fresh renders before replacing reviewed canonical outputs and refreshing the existing checksum
contract. No historical correction steps are required.

### Fonts and rendering dependencies

Exact manuscript artwork uses externally licensed Arial regular (`arial.ttf`, SHA-256
`413c78f91bd39e134f3c0bb204b1d5a90f29df9efddc8fd26950a178058d5d74`) and bold
(`ArialBold.ttf`, SHA-256 `d72db21f9242aedd6b917d8549ad5921766b24d5f8d0becfda2ff4c620b3c2e0`).
Font binaries are not distributed. Supply them under your own license.

The published R4.3 environment includes ggplot2 3.5.0, systemfonts 1.3.1, textshaping 1.0.4,
svglite 2.2.2 and patchwork 1.2.0, together with the existing genomic packages. Their sources and
SHA-256 identities are pinned in [plots/requirements.tsv](../plots/requirements.tsv), and the maintained
[Dockerfile](../plots/Dockerfile) installs them without upgrading the base scientific packages.
Native librsvg/Cairo supplies SVG→PDF/450-dpi PNG export. This rendering-only host step needs those
system libraries and the licensed fonts, rather than a host scientific Python/R environment. Library
versions can alter rasterization or PDF metadata without changing plotted values.

### Historical analysis SIFs

The dispatcher also supports the separately recorded original SIFs in
[execution environments](../docs/CONTAINER_EXECUTION.md). Its outer `--image` convenience option
intentionally verifies those historical SIF hashes; use the explicit inside-container commands above
for converted public images. This preserves original image identities without conflating them with
new conversions.

The historical plotting SIF needs the four pinned R additions in an external library. Existing users
of that SIF can rebuild the exact library into a fresh output directory, without upgrading base packages:

```bash
mkdir -p "$OUTPUTS/r-build-tmp"
singularity exec --containall --cleanenv --no-home \
  --env TMPDIR=/outputs/r-build-tmp \
  --bind "$PWD:/repo:ro,$OUTPUTS:/outputs" "$PLOTS_SIF" \
  Rscript /repo/plots/install_library.R /outputs/r-library
export R_LIBRARY="$OUTPUTS/r-library"
python3 -B reproducibility/render.py fig1 --image "$PLOTS_SIF" \
  --r-library "$R_LIBRARY" --font-dir "$FONTS" --out "$OUTPUTS/fig1"
```

Here `PLOTS_SIF` must be the recorded historical SIF, not the public `v0.2.0` image. The installer
checks source hashes and installed versions, refuses a nonempty destination, and supports verified
source tarballs as an optional second argument for offline builds. Both environment routes call the
same maintained figure producers; neither replays old figure revisions.

## Verify saved results

Native source and identity checks:

```bash
python3 -B tools/validate_repository_structure.py
python3 -B reproducibility/results/verify_record.py
```

In the model container:

```bash
singularity exec --cleanenv --bind "$PWD:/repo:ro" --pwd /repo "$MODEL_SIF"   python -B reproducibility/validate_saved_results.py
```

This verifies retained numerical results; it does not repeat inference or training.

## Recompute evaluations

[Regional AP](analyses/fig3c/README.md) has an independent raw-input implementation and a comparison
against the original producer and scikit-learn. [fig3c_inputs.json](data/fig3c_inputs.json) identifies
62 inputs totaling 722,065,477 bytes. Arrange them under `DATA` at their recorded destinations or supply
an explicit `--path-map` JSON; these additional manuscript inputs are separate from the public
Arabidopsis training dataset.

```bash
singularity exec --cleanenv --env OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1   --bind "$PWD:/repo:ro,$DATA:/data:ro,$OUTPUTS:/outputs" --pwd /repo "$MODEL_SIF"   python -B reproducibility/analyses/fig3c/recompute.py   --data-root /data --out /outputs/fig3c
```

[Fig3a/b inputs](data/fig3ab_inputs.json) deliberately identify the original prediction grid separately
from the annotation-aware Fig3c predictions. The original-grid inference implementation is retained
for that scientific purpose. Do not substitute the current corrected terminal-alignment defaults
when reproducing those particular results. [Local correlations](analyses/fig3/local_correlations.py)
checks seven Fig3b correlations from eight inputs; global evaluation requires the full original inputs.

[Donor structure](analyses/donor_structure.py) runs from the retained matrices/annotations with
`--out NEW_DIRECTORY` in the model container. Default 1,000 candidate draws and 100,000 category
permutations measure candidate-set sensitivity, not genomic replication. Optional raw-array checks
require explicit `--predictions` and `--targets` inputs.

## Model-level reproduction and limits

Use [prediction](../zero_shot/README.md), [fine-tuning](../finetune/README.md),
[preprocessing](../preprocess/README.md) and the [scientific protocols](protocols/README.md).
[Model/data access](../docs/DATA_DISTRIBUTION.md) distinguishes the public checkpoint/training dataset
from separately inventoried manuscript inputs and upstream initialization.
Preserve full-context split separation, target order, checkpoint identity and preprocessing settings.
HPC launchers require explicit local paths/resources and fresh output roots.

Fig3a violin shapes and Fig3b signal curves are retained vector inputs: composing them is not
independent regeneration from raw measurements. Complete raw preprocessing, training and whole-genome
inference are distinct from saved-result validation and figure rendering. See [testing](../docs/TESTING.md)
for the supported validation commands and CPU/GPU boundaries.

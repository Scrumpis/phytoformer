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

Select the exact [documented environment](../docs/CONTAINER_EXECUTION.md). R figures (`fig1`, `fig2`,
`ed5`) use `PLOTS_SIF`; Python figures (`fig3`, `ed1`, `ed234`, `ed6`) use `MODEL_SIF`.
Set `FONTS` to the licensed font directory and `R_LIBRARY` to the compatible R library below.
`OUTPUTS` must be an existing writable directory outside the checkout; each destination must be new.

```bash
python3 -B reproducibility/render.py fig1 --image "$PLOTS_SIF"   --r-library "$R_LIBRARY" --font-dir "$FONTS" --out "$OUTPUTS/fig1"
python3 -B reproducibility/render.py ed234 --image "$MODEL_SIF"   --font-dir "$FONTS" --out "$OUTPUTS/ed234"
```

The dispatcher verifies the SIF identity, mounts inputs read-only, runs the current producer and exports
all three formats. Pearson labels use italic *r* in the canonical workflow, including PNGs.
`render.json` is an external run-completion receipt. Existing destinations are never overwritten.
For intentional artwork maintenance, compare a fresh render and replace the reviewed canonical outputs,
then update the existing checksum contract; no dated correction directory is required.

### Fonts and rendering dependencies

Exact manuscript artwork uses externally licensed Arial regular (`arial.ttf`, SHA-256
`413c78f91bd39e134f3c0bb204b1d5a90f29df9efddc8fd26950a178058d5d74`) and bold
(`ArialBold.ttf`, SHA-256 `d72db21f9242aedd6b917d8549ad5921766b24d5f8d0becfda2ff4c620b3c2e0`).
Font binaries are not distributed. Supply them under your own license.

The recorded R4.3 runtime supplies ggplot2 3.5.0. Four additions are pinned by source URL and SHA-256
in [plots/requirements.tsv](../plots/requirements.tsv): systemfonts 1.3.1, textshaping 1.0.4,
svglite 2.2.2 and patchwork 1.2.0. Rebuild them into a fresh external library in the plots SIF:

```bash
mkdir -p "$OUTPUTS/r-build-tmp"
singularity exec --containall --cleanenv --no-home \
  --env TMPDIR=/outputs/r-build-tmp \
  --bind "$PWD:/repo:ro,$OUTPUTS:/outputs" "$PLOTS_SIF" \
  Rscript /repo/plots/install_library.R /outputs/r-library
export R_LIBRARY="$OUTPUTS/r-library"
```

The installer checks source hashes and installed versions, leaves base packages unchanged and refuses
a nonempty destination. An optional second argument supplies a directory of verified source tarballs
for offline builds. The [plotting Dockerfile](../plots/Dockerfile) uses the same installer and pinned
public base; it is a build recipe, not a newly published image. Licensed fonts remain external.
Native librsvg/Cairo provide the documented SVG→PDF/450-dpi PNG export stage; library versions can
change rasterization or PDF metadata without changing plotted values.

### Public OCI images and converted SIFs

The `--image` convenience command verifies the exact historical SIF hash. For an independently
converted SIF from the [public OCI digest](../containers/README.md), record its new SHA-256 and use
the same builder explicitly inside that image. For R figures, supply the verified library above:

```bash
singularity exec --containall --cleanenv --no-home --env R_LIBS=/r-library \
  --bind "$PWD:/repo:ro,$OUTPUTS:/outputs,$FONTS:/fonts:ro,$R_LIBRARY:/r-library:ro" \
  --pwd /repo "$PLOTS_SIF" python3 -B reproducibility/render.py \
  fig1 --out /outputs/fig1 --font-dir /fonts --svg-only
python3 -B reproducibility/figures/export_svg.py \
  --folder "$OUTPUTS/fig1" --font-dir "$FONTS"
```

Use `--pixel-fit-white` for Fig2/ED5 export. Fig3 uses the model image followed by the same native
export. ED1/ED2–4/ED6 use the model image and export all formats directly; omit `--svg-only`.
This separates computational rendering and native vector export; both call the maintained producers.
Use `apptainer` in place of `singularity` on sites that provide it. A newly converted image's execution
must be validated separately from the recorded SIF; a matching origin digest is not whole-SIF byte identity.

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

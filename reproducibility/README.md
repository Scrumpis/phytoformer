# Reproduce the Phytoformer manuscript

**December 9 typography correction:** use the [corrected Pearson-label images](figures/typography_20261209/README.md)
for current manuscript assembly. All PNG/PDF/SVG derivatives share visibly italic r glyphs; historical
references and every sealed source remain unchanged. Follow the linked finalization step after rendering.

Start here for the current main and Extended Data figures. [manifest.json](manifest.json) is the
single current scientific authority: producers, expected numerical results, approved artwork,
model identities, inputs and validations. [SHA256SUMS](SHA256SUMS) binds current sources and immutable
references. No historical figure-revision chain or root compatibility aliases are needed.

## Choose a workflow

- **Saved sources:** verify statistics and render retained numerical/vector sources. No models or
  training are needed. This does not independently recompute predictions or experimental evaluations.
- **Evaluation:** recompute metrics from frozen predictions, experimental signals, peaks and
  annotations. Check every external input identity; do not substitute another prediction generation.
- **Models and data:** repeat inference, preprocessing or training with the exact checkpoint,
  upstream initialization, ordered targets, splits, configuration and scientific environment.
  GPUs, substantial storage/time and external data are required. Training is unnecessary for saved-source rendering/evaluation.

## Scientific material

- `figures/`, `analyses/`, `data/` and [manifest.json](manifest.json): canonical manuscript
  builders, calculations, numerical references and scientific authority.
- [experiments/](experiments/): H2A.Z-only adaptations and full-176 seed repeats; inclusion here
  does not automatically promote additional experiments to manuscript results.
- [protocols/](protocols/README.md): training/evaluation protocols, validation and controls.
- [records/20261022/](records/20261022/RECORD_MANIFEST.json): frozen reviewed supporting records.
  Their original execution paths and hashes remain historical provenance, not current source paths.

## Find a figure

| Figure | Numerical calculation / source | Canonical rendering input |
|---|---|---|
| 1 | [Human-to-plant correlations](protocols/regenerate_fig1_human_zero_shot.py); [fixed window selection](protocols/prepare_fig1_canonical_panels.py) | [fig1](figures/fig1): observed/null5313×176 correlations, maxima and fixed local signal |
| 2 | [Strict checkpoint evaluation](protocols/evaluate_publication_checkpoint.py); [subset protocol](protocols/subset_finetune_frozen_preprocessing/workflow.py) and [linear probe](protocols/linear_probe_converged_final/workflow.py) | [fig2](figures/fig2): both176-track distributions,42 subset cells,14 summaries and measured/predicted local tracks |
| 3a/b | Original September4-v2 BigWigs and [seven local correlation checks](analyses/fig3/local_correlations.py) | [fig3](figures/fig3): numerical heatmap plus saved violin/signal vector components |
| 3c | [Primary annotation-aware regional AP](analyses/fig3c/recompute.py), [method](analyses/fig3c/README.md), [frozen per-channel reference](analyses/fig3c/reference/CHANNEL_AP.tsv) | Same [fig3 builder](figures/fig3/build.py); unrounded model/control AP |
| ED1 | Architecture/preprocessing schematic | [ed1](figures/ed1/build_ed1.py) |
| ED2–4 | [Donor-structure calculation](analyses/donor_structure.py), [reviewed source tables](records/20261022/fig1) | [ed234](figures/ed234/figures.py) |
| ED5 | Scratch/fine-tuning paired176-track results | [ed5](figures/ed5/render.R); historical filename says ED2, current identity is ED5 |
| ED6 | [Three H2A.Z-only adaptations](experiments/h2az_only/README.md), [replicate summary](experiments/h2az_only/summarize_replicates.py) | [ed6](figures/ed6/render_ed6.py), saved metrics, enrichment and three locus tables |

Fig3 is the November12 freeze; ED1/2/3/4/6 are the November14 freezes. The approved SVG/PDF/PNG
reference files are retained under `figures/*/reference/`. Frozen `reproducibility/records/20261022` tables
remain reviewed supporting records, not competing authority or automatic manuscript promotion.

## Verify and render saved sources

Native source/identity checks:

```bash
python -B tools/validate_repository_structure.py
python -B reproducibility/records/20261022/verify_record.py
```

In the verified model SIF:

```bash
singularity exec --cleanenv --bind "$PWD:/repo:ro" --pwd /repo "$MODEL_SIF" \
  python -B reproducibility/validate_saved_results.py
```

For a final figure, set `OUTPUTS` to an existing writable external parent, `FONTS` to the licensed
font directory, and select the [recorded environment](../docs/CONTAINER_EXECUTION.md). Example for
Fig1 (use `fig2`/`ed5` with the R image; `fig3`/`ed1`/`ed234`/`ed6` with the model image):

```bash
singularity exec --cleanenv --env "R_LIBS=$R_LIBRARY" \
  --bind "$PWD:/repo:ro,$OUTPUTS:/outputs,$FONTS:/fonts:ro,$R_LIBRARY:$R_LIBRARY:ro" \
  --pwd /repo "$PLOTS_SIF" python3 -B reproducibility/render.py \
  fig1 --out /outputs/fig1-new --font-dir /fonts
```

Every destination must be new and outside the repository. Final labels/export styling are applied by
one current producer, without replaying historical revisions. `render.json` records completion and
output identities; a missing marker means an incomplete run. Existing references are never inputs
that are overwritten. For Fig2/3/ED5, use `--svg-only` when native export is a separate runtime step:

```bash
python3 -B reproducibility/figures/export_svg.py \
  --folder "$OUTPUTS/fig2-new" --font-dir "$FONTS" --pixel-fit-white
# Omit --pixel-fit-white for the recorded Fig3 export policy.
```

Exact publication typography needs [external licensed fonts](../docs/MANUSCRIPT_REPRODUCTION.md#font-requirements).
General-purpose public plots separately default to Liberation Sans. The R user-library and native
export versions are additional dependencies; a newly built plots image has not been certified.

## Recompute numerical evaluations

The current Fig3c producer was recovered from its hash-verified original source. The primary workflow
uses both original producer mathematics and independent raw-input primitives, comparing them and
scikit-learn before checking the saved reference. No fitting, inference, alignment or new peak calling:

```bash
singularity exec --cleanenv --env OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  --bind "$PWD:/repo:ro,$DATA:/data:ro,$OUTPUTS:/outputs" --pwd /repo "$MODEL_SIF" \
  python -B reproducibility/analyses/fig3c/recompute.py \
  --data-root /data --out /outputs/fig3c-new
```

Arrange inputs at the destinations in [fig3c_inputs.json](data/fig3c_inputs.json), or supply an explicit
private `--path-map` JSON of input IDs to existing files.62 inputs total722,065,477bytes; no URLs are
invented. Current figures use primary regional AP; older threshold curves/technical proxies are not
substitutes. The [Fig3a/b inventory](data/fig3ab_inputs.json) deliberately identifies original-grid
BigWigs separately:176 original-grid outputs and2 observations for whole-genome Figure3a;
only8 inputs are required for the local Figure3b check. Saved global352-row metrics and the original
A.lyrata split/target/preprocessing metadata are in [data/fig3](data/fig3). The sealed original track
hashes were retained; only the local subset was freshly rehashed. The global evaluation uses
`zero_shot/eval_zero_shot.py --whole-genome --bin 128 --use-target-sumstat-from-list`; see the recorded launcher in the manifest. Do not run its
prediction step with current corrected defaults when reproducing original a/b.
`analyses/fig3/local_correlations.py` accepts the same data-root/path-map convention.

Donor statistics are portable from retained observed/null matrices and reviewed annotations:
`python -B reproducibility/analyses/donor_structure.py --out NEW_EXTERNAL_DIRECTORY` in the model SIF.
Default1000 paired candidate draws and100000 category permutations preserve the recorded RNG policy;
these ranges describe candidate-set sensitivity, not genomic replication. Optional `--predictions`
and `--targets` enable the distinct raw-array correlation check; saved-source success does not imply it ran.

## Inference, preprocessing and training

Use [prediction](../zero_shot/README.md), [fine-tuning](../finetune/README.md),
[preprocessing](../preprocess/README.md) and the retained [scientific protocols](protocols/README.md).
[Data release identities](manifests/data_release.json) enumerate split TFRecords, target/split metadata,
current and historical checkpoints and the upstream snapshot. The [access guide](../docs/DATA_DISTRIBUTION.md)
links the public v0.2.0 Arabidopsis checkpoint and processed dataset at
[Zenodo](https://doi.org/10.5281/zenodo.20388787), alongside separately required archival inputs.
Large payloads are not stored in Git; see the container guide for image publication status.

Current inference uses corrected terminal alignment. To reproduce original Fig3a/b predictions,
[the exact baseline inference source](analyses/fig3/inference_original_grid.py) is retained solely for
that historical grid; it is not the recommended general-use CLI. Frozen corrected Fig3c predictions
must never be substituted into a/b. Historical model-level shell/Slurm protocols require explicit HPC
path/resource configuration and fresh output roots. Full-context split separation, target order,
checkpoint selection and preprocessing identities are scientific requirements.

## What was actually demonstrated

- Saved-source statistics passed:935088 observed/null cells,176 maxima and paired tracks,42 subset
  cells/14 summaries,352 heatmap values (also matched to the original global-metric rows) and294 frozen regional AP rows.
- Full Fig3c **primary numerical recomputation** passed from62 verified raw inputs:49 channels,
  294 metric rows and12 summaries agree within1e-12; one CPU, about69seconds, peakRSS688MiB.
- Figure1 donor statistics were recomputed with the recorded1000 draws/100000 permutations;
  the optional raw check also passed for48 predetermined observed/null correlation pairs. This is
  a bounded independent check, not recomputation of every935088 pair from raw arrays.
- Seven current Fig3b local correlations independently matched original-grid BigWigs;2001 display
  bins include the final single bp. This is not whole-genome correlation re-evaluation.
- All nine main/Extended Data figures rendered from current packages in their mapped environments.
  Fig1/2/3/ED1/ED5 and standalone2c/3c SVGs match approved bytes. Fig1/3/ED1/ED2/ED3/ED4/ED6 PNGs
  match approved bytes. Current Fig2 exports include an explicit space after italic *r* in panel b;
  only that title changes in the SVG. Native PNG/PDF export versions can affect rasterization/metadata.
  ED5 SVGs match while PNG rasterization differs; PDF exports differ in metadata/runtime.
  ED2/3/4/6 SVG timestamps/IDs may differ despite identical PNG pixels.
- Fig3a violin shapes and3b signal curves are retained frozen vector components. Composition
  success is **not** independent regeneration of those components from raw scientific values.
- Prior strict checkpoint/H200 smoke evidence is reused. No training, full raw preprocessing,
  whole-genome inference or new OCI build is claimed. Further current test outcomes are in
  [testing](../docs/TESTING.md); local passes are not a GitHub Actions run.

The three canonical supplementary tables are retained byte-for-byte in [data/tables](data/tables);
their original generation source is identified in the manifest. They were checked for identity,
not independently rebuilt from external inputs in this pass.

The public Arabidopsis deposit covers the general-use checkpoint and processed training dataset;
separately listed manuscript inputs still require their recorded sources. Remaining reproduction
limitations include self-contained locked figure environments, full raw-to-figure reconstruction of
Fig3 vector components, and independent full model-level reruns. These do not change scientific results.

The [publication-readiness report](PUBLICATION_READINESS.md) classifies **demonstrated evidence** as
A (full calculation/render reproduction within the stated input boundary), B (scientific calculation
reproduced; graphics differences), C (artifact/provenance verified) or D (essential material missing).
These evidence grades are distinct from the three workflow choices above. The manifest retains its
existing A/B/C workflow keys for compatibility; they are not evidence grades. Exact byte identity is
reported separately. A frozen-prediction evaluation pass does not establish inference or training reproduction.

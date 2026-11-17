# Manuscript reproduction commands and boundaries

The default source tree has no root compatibility aliases. Frozen commands below require their recorded root view. Follow [legacy-path migration](LEGACY_PATHS.md) before
running frozen builders in a disposable copy; the original sources and manifest hashes are retained.

Start with [the current panel/result map and reproduction levels](../reproducibility/README.md).
[The relocated scientific manifest](../reproducibility/manifests/CANONICAL_SCIENTIFIC_MANIFEST.json) is the sole cross-figure authority. Figure3 is the November12 canonical freeze;
ED1/2/3/4/6 are the November14 freezes, and the historical scratch-comparison ED2 directory is current ED5.
The current local Word identity and exact private submission inventory are in the release report.
Earlier October PDFs and V1 audit hashes do not identify the latest author-edited Word bytes.

The source-table, evaluation, inference and fitting levels require different inputs. File existence is
availability evidence; hashes establish identity; neither proves an independent scientific reproduction.

## Font requirements

Figures in the original publication were prepared using Arial. The separate public plotting entry point
defaults to [Liberation Sans](https://github.com/liberationfonts/liberation-fonts), an openly licensed,
metric-compatible alternative. Users with an appropriately licensed Arial installation may select
`PHYTOFORMER_PLOT_FONT=Arial` using their external Fontconfig configuration.

[New public plots](../plots/README.md) require Fontconfig and Liberation Sans (`fonts-liberation2`)
and a fresh output directory outside the repository. Frozen manuscript builders retain their original
typography and [font identities](../plots/FONTS.md); the public wrapper does not replace them.
`Rscript plots/run_public_plot.R --check-font` may run natively as a configuration-only probe,
without loading plotting packages, reading scientific data or rendering output.

## Verify saved identities

From the default repository root, run `python -B tools/validate_repository_structure.py` and
`python -B analysis_records/20261022/verify_record.py`. They resolve historical names directly.

For the exact frozen verifiers below, first use a **separate disposable copy of the same source**.
Restore its recorded root names, then run the native read-only identity checks:

```bash
python -B tools/legacy_paths.py --restore
python -B analysis_records/20261022/verify_record.py
python -B tools/validate_repository_structure.py
python -B manuscript/figure3_canonical_20261112/code/verify_freeze.py
python -B manuscript/extended_data_figures_2_3_4_6_canonical_20261114/code/verify_freeze.py
# Pure file-identity check for Figure1:
(cd manuscript/figure1_canonical_20261004 && sha256sum -c SHA256SUMS)
```

The November14 combined verifier checks ED1/ED5 sealed bytes and current registry pointers too.
Figure1's `verify_freeze.py` also imports NumPy/pandas and checks numerical maxima; that scientific
verifier requires its documented environment. It is not a native standard-library identity check.
The older frozen ED1 standalone verifier compares the whole registry to its earlier snapshot, so its
registry-equality assertion predates the authorized ED2/3/4/6 additions. Preserve its bytes and use the
current combined check. Figure2 artwork is checked through its SHA256SUMS, not an invented builder API.

For level1 plotting, select the recorded image, verify its hash, and bind source and output paths.
The following are **prepared commands, not executed in this task**. Replace `MODEL_SIF` and
`OUTPUTS` with the identified image and a new output directory outside the canonical packages.
Approved Python figure rendering used SIF SHA-256
`c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`,
Python3.10.12 and Matplotlib3.10.0. Rendering also requires the recorded project fonts.

```bash
singularity exec --cleanenv \
  --env PYTHONDONTWRITEBYTECODE=1,MPLCONFIGDIR=/tmp/phytoformer-mpl,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  --bind "$PWD:/repo:ro,$OUTPUTS:/outputs" --pwd /repo "$MODEL_SIF" \
  python -B manuscript/extended_data_figure1_canonical_20261114/code/build_ed1.py \
  --out /outputs/ed1

singularity exec --cleanenv \
  --env PYTHONDONTWRITEBYTECODE=1,MPLCONFIGDIR=/tmp/phytoformer-mpl,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  --bind "$PWD:/repo:ro,$OUTPUTS:/outputs" --pwd /repo "$MODEL_SIF" \
  python -B manuscript/extended_data_figures_2_3_4_6_canonical_20261114/code/figures.py \
  --source revalidation/fig1_donor_structure_20261022/results_v2 --out /outputs/ed234

singularity exec --cleanenv \
  --env PYTHONDONTWRITEBYTECODE=1,MPLCONFIGDIR=/tmp/phytoformer-mpl,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  --bind "$PWD:/repo:ro,$OUTPUTS:/outputs" --pwd /repo "$MODEL_SIF" \
  python -B manuscript/extended_data_figures_2_3_4_6_canonical_20261114/code/render_ed6.py \
  --source research/experiments/h2az_only/runs/three_single_track_summary_v1 --out /outputs/ed6
```

The saved donor/H2A.Z input directories are not fully distributed through Git. Mount retained inputs at
the paths expected by these source readers before claiming a clean-clone reproduction. Source identities
are in the frozen packages' input manifests. A new output path does not make missing inputs available.

For Figures1/2, use exact frozen R code and source data under the identified plotting runtime.
Figure1's assembler writes diagnostic tables beside its source tables even with a new outdir:
copy its complete package to a fresh work directory first. Do not mount its original source directory
writable. Figure2's historical assembler emits earlier Observed labels preceding the approved
Measured-label edit; rendering it alone does not recreate final approved artwork. Later source/label/export
steps must follow the generation record. Figure3 presentation has parent-builder dependencies and mixed
Python/R history. Its current c builder references frozen audit results. None is promoted to a generic
one-command portable figure builder by this task.

For levels2–4 follow the recorded commands/configs at their source:

| Workflow | Recorded command/config authority |
|---|---|
| Human→plant inference/evaluation/null | `revalidation/run_fig1_human_zero_shot.sh`, canonical Fig1 source manifest and provenance |
| Full176 fitting | `revalidation/full_176_protocol_comparison/canonical_fp16_lr2e-4.json`; selected-run logs/recorded trainer in the scientific manifest |
| Subsets | `revalidation/subset_finetune_frozen_preprocessing/`; pinned trainer, nested indices and21 run manifests |
| Probes | `revalidation/linear_probe_converged_final/`; frozen feature/cache contract and21 head checkpoints |
| Scratch | `manuscript/publication_controls/canonical_scratch_20260909/selection.json` and selected trainer/evaluator/config |
| Plant→plant original-grid a/b | `revalidation/run_fig3_final_canonical_checkpoint.sh`; original prediction-stage provenance |
| Final annotation-aware c | `audit/fig3c_annotation_aware_evaluation_20261109/COMMANDS.md`, `POLICY.json`, producer and input identities; fixed corrected-grid parent arrays |
| Donor classes / ED2–4 | `revalidation/fig1_donor_structure_20261022/COMMANDS.md` and v2/v4 executed provenance |
| H2A.Z / ED6 | `research/experiments/h2az_only/` configs, selected runs and frozen summary source records |

`revalidation/PUBLICATION_COMMAND_LEDGER.md` preserves historical exact HPC commands. Resolve its local
paths deliberately; do not execute into prior output directories. Existing Slurm scripts are historical
resource/path templates, not a submission instruction for this cleanup.

Heavy levels require full predictions/data and appropriate CUDA resources. Prior bounded H200 inference
used one GPU with an80-CPU/300GiB allocation; that is an allocation record, not a measured minimum.
No trustworthy per-panel end-to-end runtime/peak-memory minimum is established by this task.
Level2's genome/annotation arrays can need substantial RAM; level4 additionally requires raw reads,
alignment scratch and multiple selected-run checkpoints. Recover measured resource logs or conduct a
separately approved bounded benchmark before quoting runtime/storage minima. The source artifact sizes
are measured in the release inventory; no GPU/training/preprocessing job was submitted here.

See [container verification](CONTAINER_EXECUTION.md), [test report](release_preparation_20261114/TEST_REPORT.md),
[dependency coverage](release_preparation_20261114/DEPENDENCY_COVERAGE.md) and
[release gate](release_preparation_20261114/PUBLIC_RELEASE_GATE.md) for remaining prerequisites.

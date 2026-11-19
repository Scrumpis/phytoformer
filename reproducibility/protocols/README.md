# Scientific protocols and controls

These scripts calculate or validate model results, splits, preprocessing equivalence, subset
selection, linear probes and statistical controls. They are distinct from final artwork builders.
Start with [manuscript reproduction](../README.md) for an approved result.

- `regenerate_fig1_human_zero_shot.py`: human-model prediction/observed/null correlations;
  `prepare_fig1_canonical_panels.py`: fixed local-window selection.
- `evaluate_publication_checkpoint.py`: strict, single-activation checkpoint evaluation.
- `figure2_publication/`, subset protocols and linear-probe protocols: Figure 2 populations,
  independently selected subsets, frozen preprocessing and validation-only selection.
- `merge_terminal_predictions.py`: bounded manuscript-specific terminal correction; existing
  strict 14-scaffold/5,840-bin expectations are not generic genome defaults.
- `figure3_target_preprocessing/`: observed-target preprocessing; `select_fig3c_channels.py` and
  retrieval-grid tools retain additional signal-retrieval controls. They do not produce the current
  annotation-defined Fig3c regional AP; use `reproducibility/analyses/fig3c/recompute.py`.

Some retained shell/Slurm scripts are **original HPC execution templates**, with historical absolute
paths, environments and output roots. Inspect and configure a copy before any execution. They are
not portable final-render entry points, and no job submission is implicit. The relocated subset
launcher is `launchers/run_subset_grid_lr1e-4_final.sh`; old root/triage aliases are retired.
Current shared stage CLIs and current reproduction commands use explicit input/output locations.
Do not run historical regeneration launchers against frozen results.

## Source paths after v0.2.0 consolidation

Run commands from the checkout root. Former `revalidation/...` source commands now use
`reproducibility/protocols/...`; former `research/experiments/...` and `experiments/...` source
commands use `reproducibility/experiments/...`. No compatibility links are installed. For Slurm,
submit from the checkout root or export `PHYTOFORMER_REPO_ROOT` to that checkout before submission.
The launchers retain their original external data and output defaults: inspect them and select fresh
outputs before execution. Existing run directories and recorded provenance paths are not moved.
Experiment summaries resolve the historical `experiments/...` design entries under `reproducibility/`;
absolute run paths remain absolute. Frozen Fig. 2 generation-code hashes describe original sources,
not the relocated launchers; use the current reproduction guide for current figure builds.

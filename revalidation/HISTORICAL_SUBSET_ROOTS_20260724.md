# Historical subset roots excluded from the final LR=1e-4 grid

The final user-run workflow reads and writes only:

```text
/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_grid_lr1e-4_final_20260724
```

It has no automatic import path. The roots below were inspected on
2026-07-24 and remain historical or diagnostic evidence:

| Root | Status | Final-grid treatment |
|---|---|---|
| `subsets_no_overlap_20260723` | Earlier audit output; no accepted markers found | Preserved; never read |
| `pilot_rerun_seed42_amp_recovery_20260724` | Earlier `2e-4` and interrupted-grid evidence, including evaluated/recovered cells | Preserved; never read or aggregated |
| `manual_subset_grid_v1` | Three rejected task-1 numerical attempts at `2e-4` | Preserved; never read |
| `complete_fixed_lr_pilots_20260724` | Interrupted diagnostic-heavy task-0 attempt with a failure marker | Preserved as incomplete diagnostic evidence |
| `complete_fixed_lr_pilots_boundary_20260724` | Clean complete `1e-4` task-0 and task-1 training pilots; task 1 selected epoch 19 | Preserved as approved stabilization provenance; not accepted as final-grid cells because it lacks the final root and final accepted/evaluated structure |
| `pilot_rerun_seed42_20260724` | Failed early local pilot | Preserved; never read |
| `pilot_rerun_seed42_amp_recovery_20260724.partial.20260724_090847` | Interrupted/partial pilot evidence | Preserved; never read |
| `pilot_epoch23_preserved_20260724` | Historical preserved task-0 checkpoint/evaluation at `2e-4` | Preserved; excluded from final aggregation |
| `pilot_amp_diagnostics_20260724` | Short AMP diagnostics, when present | Preserved; never read |

Inspection found no symlinks, stale aggregate tables, completion manifests, or
partial `accepted_plotting_outputs` directories in these roots that point into
the new final root. Consequently no historical checkpoint, log, metadata, or
evaluation result was deleted. Isolation is enforced by final-root-relative
accepted-attempt validation in `revalidation/finalize_subset_grid.py`.

# Phytoformer publication controls (2026-07-27)

This isolated directory evaluates zero-shot spatial/label nulls, simple
genomic-covariate residualization, and the design for matched mammalian-
pretrained versus random initialization controls. Existing publication
artifacts are read-only.

Reproduce the completed CPU analyses from the repository root:

```bash
bash publication_controls_20260727/report/COMMANDS.sh
```

The command is collision-protected; use a fresh copy/directory for a complete
rerun. Tests, scripts, configs, logs, results, tables, figures, failed-attempt
archives, and reports are in their corresponding subdirectories.

Completed: 100-permutation spatial null, 100-permutation assay-label null,
cross-fitted GC/N residualization, and one full 60-epoch genuinely
random-initialized replicate matched to canonical pretrained replicate 1.
Incomplete: random full-model replicates 2–3 and frozen-random-trunk training.

See [report/RESULTS.md](report/RESULTS.md) for interpretation and caveats.

## Full 176-track paired controls

The exact manual entry-point commands for the seed-42, seed-43, and seed-44
full-track pretrained-versus-random controls are maintained in
[`report/COMMANDS.sh`](report/COMMANDS.sh). All GPU launchers invoke the pinned
container:

```text
singularity exec --nv \
  /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif
```

The launchers also record the fully expanded and shell-escaped container
command in each run's `train/stdout_stderr.log` or `evaluation.log`, along with
timestamps, seed, initialization arm, Git commit, checkpoint path, and
checkpoint hash. This gives two levels of provenance:

1. the stable human-readable reproduction commands in `report/COMMANDS.sh`;
2. the exact resolved command executed for each individual run.

These isolated instructions can be promoted into the repository's main README
after the paired runs and evaluations have completed and their artifacts have
passed integrity checks.

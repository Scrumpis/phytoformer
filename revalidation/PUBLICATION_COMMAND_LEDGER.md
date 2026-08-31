# Publication command ledger and documentation policy

## Policy

Final user-facing `README.md` reproduction instructions for Phytoformer paper
analyses must show the **Singularity invocation actually used for the paper**.
Each scientific workflow should include at least one literal, copy-pasteable
command with the image path, `--nv` when GPU access is required, environment
variables, script path, and material arguments shown explicitly.

The underlying Python and shell programs remain runtime-agnostic: they must not
allocate resources or invoke Singularity, Slurm, or Conda internally. The README
wraps those ordinary programs with the external Singularity command. Conda
commands may be retained as clearly labelled development or parity controls,
but they are not the canonical paper-reproduction example.

Commands must be recorded when they are executed, not reconstructed later from
timestamps or memory. Record the command, working directory, image SHA-256,
repository commit and dirty status, input/output paths, exit status, and any
result/provenance path. Never infer command identity from mtime.

## Frozen subset fine-tuning example

Working directory:

```text
/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer
```

Canonical Singularity form for one frozen-preprocessing subset:

```bash
singularity exec --nv \
  /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif \
  env \
    PYTHON_BIN=/usr/bin/python \
    PHYTOFORMER_SUBSET_OUTPUT_ROOT=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_frozen_preprocessing \
  bash revalidation/subset_finetune_frozen_preprocessing/run_subset_finetune.sh \
    --subset tair10_targets_1_rep3 \
    --seed 42 \
    --run-direct
```

Canonical Singularity form for evaluating a completed subset:

```bash
run_dir=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_frozen_preprocessing/tair10_targets_1_rep3/run_1124fbade9d3e602

singularity exec --nv \
  /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif \
  env \
    PYTHON_BIN=/usr/bin/python \
    PHYTOFORMER_SUBSET_OUTPUT_ROOT=/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_frozen_preprocessing \
    PHYTOFORMER_EVAL_OUTDIR="$run_dir/evaluation" \
  bash revalidation/subset_finetune_frozen_preprocessing/evaluate_subset.sh \
    "$run_dir"
```

These examples use frozen dataset ID `dataset_403c3e65774b1253` and the rebuilt
image SHA-256
`c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`.

## Executed Conda-versus-Singularity parity commands

The runtime-parity audit deliberately executed both environments. These are
audit controls, not replacements for the canonical Singularity documentation.

```bash
bash revalidation/subset_finetune_frozen_preprocessing/parity_test/run_environment_comparison.sh
bash revalidation/subset_finetune_frozen_preprocessing/parity_test/run_same_checkpoint_evaluation.sh conda
bash revalidation/subset_finetune_frozen_preprocessing/parity_test/run_same_checkpoint_evaluation.sh singularity
bash revalidation/subset_finetune_frozen_preprocessing/parity_test/run_same_checkpoint_comparison.sh
```

Outputs:

```text
/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/conda_vs_singularity_parity/
```

The optional full Singularity fine-tuning command was validated with
`--preflight-only`; it has not yet been executed as a training run.

## Future ledger entries

For each paper workflow, append:

```text
workflow:
scientific purpose:
working directory:
exact command:
container path:
container SHA-256:
repository commit:
repository dirty status:
input identities/hashes:
output path:
exit status:
provenance/log path:
```

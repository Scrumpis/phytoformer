---
name: phytoformer-usage
description: Operate existing Phytoformer training, inference and evaluation tools.
---

Read README.md, docs/REPOSITORY_MAP.md, docs/CONTAINER_EXECUTION.md and the task component README. Use the canonical Apptainer/Singularity
SIF on HPC or corresponding Docker/OCI image on workstations. Verify the image identity and container
command before running a workflow. If its image is unavailable or unvalidated, stop and report the blocker;
do not silently use host Python/Conda or create an unrelated environment. The Enformer-PyTorch image is
pending the maintainer's updated Dockerfile and revalidation. Locate the real CLI in
finetune/finetune_enformer.py, zero_shot/run_zero_shot.py, zero_shot/eval_zero_shot.py or
revalidation/evaluate_publication_checkpoint.py. Inspect argparse definitions before constructing a command;
legacy READMEs contain historical examples. Check local paths and recorded containers.
Provide an exact command with assembly, head/checkpoint, targets, split, output directory and runtime.
Do not execute training/downloads/jobs without authorization. For code changes run the relevant
publication_readiness tests and report actual outcomes, inputs still missing and expected outputs.

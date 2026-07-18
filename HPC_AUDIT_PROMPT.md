Perform an HPC evidence-verification pass for the Phytoformer publication audit.

Before beginning, read:

* `AGENTS.md`
* `PUBLICATION_AUDIT.md`
* `PUBLICATION_PATHS.local.yaml`

The existing `PUBLICATION_AUDIT.md` was produced from a source-code checkout without access to most publication artifacts. Treat its verified code findings as prior evidence, its inferred findings as hypotheses, and its unresolved findings as questions to investigate. Do not repeat the entire static audit unless the HPC checkout differs materially from the audited Git commit.

## Safety and scope

Treat all existing repository files, production code, data, checkpoints, containers, result files, logs, figures, and publication artifacts as read-only.

Do not directly create, edit, move, rename, delete, overwrite, or repair any existing file. Do not modify `PUBLICATION_AUDIT.md`.

Do not submit or launch Slurm workloads. In particular, do not invoke `sbatch`, `srun`, `salloc`, training, fine-tuning, genome-wide inference, preprocessing pipelines, container builds, or other expensive computations. Codex may itself be running inside a Slurm batch allocation; this does not authorize nested Slurm jobs.

Do not execute a script merely because it is referenced by a workflow. Inspect scripts, commands, metadata, manifests, logs, and existing outputs instead.

Read-only shell commands and lightweight analyses are permitted when they do not modify artifacts or initialize expensive computations. If a command is blocked by the environment or sandbox, record the limitation and continue without requesting broader permissions.

Return the complete audit report as the final response in Markdown. Do not write the report directly to the repository; the external job wrapper will save the final response as `PUBLICATION_AUDIT_HPC.md`.

## Required report contents

The report must contain:

1. The HPC repository path, Git commit, branch, and worktree state.
2. Whether this checkout differs from commit `6091e699a08706e12ee7366ca43dd391f34358f5`.
3. An inventory of publication-relevant artifacts found through `PUBLICATION_PATHS.local.yaml`, including missing, inaccessible, ambiguous, and stale paths.
4. Mappings from each major conclusion and figure panel to the actual:

   * generating script;
   * command or Slurm script;
   * input files;
   * configuration;
   * package or container environment;
   * checkpoint;
   * log;
   * intermediate output;
   * result table;
   * plotting script;
   * final figure.
5. Comparisons between committed scripts and copied or archived runtime scripts found in HPC run directories.
6. Evidence that confirms, corrects, contradicts, or leaves unresolved every major finding in `PUBLICATION_AUDIT.md`.
7. The exact commands executed during this pass and any limitations of the environment.

For every artifact-lineage claim, provide concrete paths and distinguish direct evidence from inference. When available, include modification times, file sizes, relevant identifiers, small-file hashes, Git blob or commit information, and relationships recorded in logs or commands.

Do not infer that a file generated a result merely because its name appears compatible. Require supporting evidence such as commands, logs, timestamps, embedded configuration, checkpoint identifiers, matching track names, matching dimensions, or exact table values.

## Priority questions

Prioritize the following questions:

* Which exact `zero_shot/eval_zero_shot.py` version generated the relevant Figures 1 and 3 outputs, and does that runtime version contain the reported syntax error?
* Do the nominal 64-ATAC plus 64-ChIP subsets contain 128 tracks, 125 tracks, or another number at each stage of selection, training, evaluation, and plotting?
* Which exact `enformer-pytorch` version and `HeadAdapterWrapper` implementation were used, and does each relevant evaluation path apply Softplus once or twice?
* Which checkpoint generated each A. lyrata prediction, and can the A. thaliana-only checkpoint be distinguished from A. lyrata-informed checkpoints?
* Do the archived train, validation, and test sequence inputs overlap after accounting for the 40,960-bp context on each side?
* Which source tables generated every displayed correlation and figure panel?
* Which Singularity or Apptainer image and package environment were used for each workflow?

Do not assume that manuscript figure numbering, directory names, or filenames are internally consistent. State explicitly when a reference such as “Figure 1” or “Figure 3” is ambiguous.

## Large-file policy

For large files, first inspect:

* file metadata;
* directory structure;
* manifests;
* indexes;
* headers;
* logs;
* configuration;
* recorded commands;
* sidecar files;
* checkpoint metadata;
* small representative records where safe.

Do not hash every TFRecord, BigWig, checkpoint, FASTA, BAM, or container during this pass. Hashing small scripts, manifests, configurations, environment files, result tables, Slurm scripts, and plotting inputs is permitted.

Do not load entire large files into memory when metadata, indexed access, headers, or targeted reads are sufficient.

## Classification

Classify every investigated conclusion as exactly one of:

* **Verified**
* **Contradicted**
* **Still unresolved**
* **Requires recomputation**

For every classification, include:

* the claim;
* the classification;
* the supporting or conflicting evidence;
* exact relevant paths;
* remaining uncertainty;
* the smallest next action needed to resolve it, when applicable.

Do not propose repository cleanup, file removal, directory reorganization, or code refactoring until the generating code and artifact lineage have been mapped.

If the audit cannot be completed within the current execution, prioritize producing a coherent partial report that records what was inspected, what was established, and exactly where investigation should resume.

## Publication

Also locate the publication PDF referenced in `PUBLICATION_PATHS.local.yaml` and use it as the authoritative reference for the claims, figure numbering, panel labels, captions, methods descriptions, reported numerical values, and stated workflow.

Treat the PDF as evidence of what was reported, not evidence of how the results were generated. Generation lineage must still be established from scripts, commands, logs, checkpoints, tables, and output artifacts.

For each major figure and conclusion:

* identify the exact wording and numerical values reported in the PDF;
* map the manuscript figure and panel labels to the corresponding final figure files;
* map each displayed value to its source table or calculation;
* flag discrepancies between the PDF, figure files, source tables, scripts, and `PUBLICATION_AUDIT.md`;
* distinguish manuscript terminology from actual filenames and directory names.

If direct PDF inspection is unavailable, use a read-only extraction tool such as `pdftotext` when available and record the extraction command and any limitations. Do not alter the original PDF.

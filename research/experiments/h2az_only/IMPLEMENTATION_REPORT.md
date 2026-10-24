# H2A.Z-only experiment: implementation and execution record

**Latest update:** active design is three disjoint single-track WT H2A.Z
datasets, sources139/38/99, all BF16/seed42 after the documented numerical
failure of the first FP16 pilot. Each H200 job requests general-short,1:59:00.
GPU jobs19650537→19650750→19650751 are submitted sequentially; CPU finalizer
19650829 follows all three. See `REPLICATE_DESIGN.md`, `replicate_runs.json`
and the newest `PUBLICATION_STATUS.md` entry. The original FP16 pilot job19647300
failed at11:03 with nonfinite forward outputs despite finite stored state;
it was not evaluated. The three-by-three alternative is deferred and not run.
The sections below retain the initial audit/execution chronology.

Prepared 22 October 2026 on `publication-audit-hpc`, commit
`38a8d56bafe2d44caa7dac1dceecf0bda8d2114b`. The requested permanent `main`
branch exists, but this checkout started on the publication audit branch with
substantial unrelated edits and outputs. No switch, commit, push, production
code modification or existing-result overwrite was performed. New code lives
only in `experiments/h2az_only/` and `tests/h2az_only/`; project status is updated.

## Scientific scope and conclusions supported

The proposed supplement tests whether a single predicted H2A.Z output has
cross-feature associations with observed H3K4me3 and H3K27me3 in A. lyrata.
The complete data flow, fixed analysis definitions and commands are in
`README.md` and `config.json`. No biological result is available yet.
Association with both contexts would support Hypothesis A; enrichment alone
does not support Hypothesis B, direct prediction of either other mark, or a
benefit attributable to mammalian pretraining without matched controls.

## Audit evidence and decisions

Canonical authority is `CANONICAL_SCIENTIFIC_MANIFEST.json`, not older README
commands. Original mammalian weights, full plant checkpoint, TAIR10 metadata,
all565 TFRecords and their coordinate geometry, A. lyrata observed files and
the same-channel full-model prediction were found and verified. Their exact
paths and SHA-256 values are saved in each run manifest. No download was needed.
Expected geometry independently means each896-bin target spans114,688 bp at
the center of a196,608-bp sequence, with40,960-bp context on each side.
All565 encoded sequences were directly matched to the canonical TAIR10 FASTA
and BED; no expanded input interval overlaps another split (or its own split).

The canonical H2A.Z inventory is:

| Source index | Averaged target | Metadata context | Primary |
|---|---|---|---|
| 3 | SRR28566021_avg2 | rosette leaf, 3rd–4th pair,16/8h,20°C | no |
| 7 | SRR22253154_avg2 | seedling | no |
| 24 | SRR11685306_avg2 |14d seedling,0.75 alcohol20min | no |
| 38 | SRR31537811_avg2 |14d seedling,16/8h,22°C | no |
| 99 | SRR22306265_avg2 |12d seedling,16/8h,22°C | no |
| 102 | SRR22306274_avg2 |12d seedling,hta6712 | no |
| 103 | SRR22306278_avg2 |12d seedling,ddm1 | no |
| 138 | SRR11680171_avg2 |14d seedling,27°C | no |
| 139 | SRR11680167_avg2 |14d wild-type Col-0 seedling,22°C | **yes** |
| 155 | SRR7242010_avg2 |7d seedling,35S_SUC2 | no |
| 165 | SRR29564191_avg2 |15d seedling,16/8h,22°C | no |

All use canonical sum128/scale1/softclip608 targets; the primary uses only
139 after the full-width TFRecord decode. Curated group297 contains
SRR11680167 and SRR11680168, titled replicate1 and2. Technical versus biological
replicate status is not resolved by the inspected table. Genotype/tissue/condition
selection preceded evaluation; no A. lyrata observations select the output.

Canonical original-mammal loading plus a new one-track adapter initializes the
model; the full plant checkpoint is verified only as a reference. Training
hyperparameters and checkpoint selection match the canonical FP16 full-model
protocol, with explicit failure on OOM or unrecoverable numerical problems.
The original trainer's behavior and output schemas are preserved.

### Findings ranked by scientific materiality

1. **Interpretation:** A. lyrata observations include only H3K4me3/H3K27me3;
   direct H2A.Z transfer accuracy cannot be estimated. Separate heads for those
   marks are absent from the new model. No fabricated direct performance panel.
2. **Confounding:** promoter sequence properties could explain both associations.
   Match chromosome/TSS-distance and additionally GC; report shared support,
   fixed-threshold sensitivity and spatial-block uncertainty before any claim.
3. **Evaluation:** the older general evaluator uses arbitrary tie ranks and
   batch-averaged Spearman. Reuse the strict publication evaluator with pooled
   SciPy ranks; do not modify unrelated production evaluation code.
4. **Validity:** canonical missing-data zero fill could obscure incomplete
   inference coverage. New analysis uses identical complete-coverage masks for
   all compared signals and logs exclusions; it explicitly differs in this
   regard from historical zero-fill metrics.
5. **Annotation:** test windows include scaffold9/13/14 absent from the supplied
   scaffolds1–8 GFF. Primary v2 retains their valid signals in correlations and
   category prevalence but reports their unsupported promoter matches. They
   are not silently treated as distant intergenic sequence. Initial pending
   job19647043 was canceled, and its immutable v1 inputs were preserved.
6. **Provenance:** the existing branch differs from requested main. Existing
   dirty work is retained; actual source snapshots and hashes make the run
   reviewable without implying a clean committed revision.

Remaining uncertainty: no mappability track was identified; ACGT filtering is
not a mappability correction. Signal-tail categories are not called peaks,
expression states or evidence of mark-specific prediction. A single training
seed does not measure training variability. Annotation v2.1/v1 scaffold
compatibility follows existing repository practice and is recorded explicitly.

## Implementation

- `config.json`: immutable primary assay/init/paths/hyperparameters and analysis definitions.
- `prepare.py`: hash, metadata, all-record/FASTA/split validation, source snapshots,
  remapped one-output metadata and fixed A. lyrata evaluation windows.
- `run.py`: logged fail-closed training, strict held-out evaluation, zero-shot
  inference, analysis/figure stages; version/resource/exit provenance and cleanup
  of worker process groups on failure; no persistent shell sessions.
- `analysis.py`: common masks; pooled Pearson/Spearman with spatial uncertainty;
  four-category summaries, fixed enrichment, promoter/GC matching, block
  bootstrap, descriptive oriented TSS profiles, fixed illustrative locus.
- `figure.py`: saved-table three-panel SVG/PDF supplement plus learning curves,
  distributions and TSS QC; checked-in manuscript Arial fonts.
- `submit.sb`: existing-environment scheduler worker,1H200/20CPUs/160GB/1:59:00 max in general-short (updated at the user's request; original submission requested72h).
- `.gitignore`: excludes complete generated run directories and scheduler output.
- `tests/h2az_only/`:12 deterministic scientific/unit/integration tests, including
  a mutation check that catches deliberately removed supervision slicing.

## Commands executed and validation

```bash
MPLCONFIGDIR=/tmp/h2az_test_mpl XDG_CACHE_HOME=/tmp/h2az_test_cache \
 /mnt/home/john7932/anaconda3/envs/enformer/bin/python \
 -m unittest discover -s tests/h2az_only -v
```

**PASS:12 tests**, including synthetic BigWig→tables→SVG/PDF with analytically
perfect reference agreement, partial/missing-bin exclusions, all four labels,
promoter-only confounding, negative supervision and coordinate/rank controls.
Synthetic outputs existed only in temporary test directories and are not
experimental results. Tests were written first; the initial test command failed
because the implementation modules did not yet exist. Subsequent tests passed.

`python -m py_compile` on the four new Python modules, `bash -n` on the scheduler
wrapper and `git diff --check` passed. `git check-ignore` confirmed generated runs
are excluded. GPU availability and Slurm allocations were checked read-only.

```bash
/mnt/home/john7932/anaconda3/envs/enformer/bin/python \
 experiments/h2az_only/prepare.py --out experiments/h2az_only/runs/smoke_seed42_v2 --smoke
/mnt/home/john7932/anaconda3/envs/enformer/bin/python \
 experiments/h2az_only/run.py --run "$PWD/experiments/h2az_only/runs/smoke_seed42_v2"
```

**PASS on allocated H200:** shape(batch2,196608,4)→(batch2,896,1), forward/loss/
backward and4 actual optimizer updates at positive LR, after4 expected FP16
scale-calibration skips. Controller elapsed27.32s; exact `/usr/bin/time -v`
measurements remain in the log. A prior one-boundary v1 smoke run only calibrated
the scaler and performed no update; it is retained and not treated as an update
validation. Neither smoke run provides a selected scientific checkpoint.

```bash
/mnt/home/john7932/anaconda3/envs/enformer/bin/python \
 experiments/h2az_only/prepare.py --out experiments/h2az_only/runs/primary_seed42_v2
sbatch --parsable experiments/h2az_only/submit.sb \
 "$PWD/experiments/h2az_only/runs/primary_seed42_v2"
```

Both primary preparations passed all565 record/FASTA checks and baseline/input
hash checks. All95 A. lyrata test windows are nonoverlapping,896 bins long;
pre-mask total85,120 bins. Primary v1 job19647043 was submitted and then canceled
before execution to preserve the annotation correction as a separate snapshot.
Current job identity/state is recorded in `PUBLICATION_STATUS.md` and the
generated `runs/submission_record.json`.

## Completed versus pending deliverables

**Completed:** source/configuration, assay/initialization/provenance audit,
CPU scientific and figure integration tests, GPU update smoke, prepared
immutable primary run and scheduler submission.

**Pending:** actual primary training/validation curve/selected checkpoint and
resource totals, held-out TAIR10 result, A. lyrata metrics/enrichment/profiles,
real supplementary SVG/PDF and manuscript conclusion. No numeric scientific
result or real figure is claimed. These stages execute automatically when the
scheduler allocates the primary job. No test-set/A. lyrata optimization occurs.

**Conditional:** scratch and frozen-trunk controls after a promising primary
result and resource review; these are not claimed complete or used to infer
pretraining benefit. Phase3 has not been launched and still requires approval.

Artifacts are preserved under `experiments/h2az_only/runs/`; the primary v2 run
contains executable code, input hashes, dataset membership, all95 test windows,
supervision metadata and source-state records. Its `execution.json` appears when
the allocated worker starts and is the source of truth for stage status.
The smallest next action is to monitor the submitted primary job, then review
its results before deciding whether to execute Phase2. No new data are needed
to finish the primary cross-feature analysis.

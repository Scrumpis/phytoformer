# Supplementary runtime inventory

`build_table.py` reads the named canonical training/probe/reference workflow
roots and produces a compact fine-tuning table plus all identified attempt
records in CSV/TSV. It changes no scientific source data or existing result.
Use a fresh `--out` directory each time; completed output is never overwritten.

The first extraction, `results_v1/`, contains53 records. Its eight-row
fine-tuning summary contains21 canonical subset runs and the full176-track
reference. `results_v2/` adds a compact CSV and clarifies the audited probe
resume timer scope. All runs use473 train/46 validation windows; output-channel
count is not the number of genomic training samples. GPU identity comes from
the original log, not from today's allocation.

Subset records have UTC first-diagnostic and completion timestamps, so their
reported intervals exclude model startup and the initial microbatch and are
explicit lower bounds. The full176 launcher records explicit start/end,
including its startup/identity checks. Differences in convergence, LR,
precision, logging and unrecorded resource contention prevent interpreting
the table as a controlled track-count speed benchmark. Queue waiting is excluded.

The original mammalian→TAIR10 and full plant→A.lyrata reference prediction
logs lack a usable explicit elapsed time or timezone-aware endpoint pair.
Their zero-shot timing entries are missing, not guessed from output-file mtimes
or README recollections. The current pilot records GNU-time durations separately
for training, held-out evaluation and genome-wide zero-shot inference, including
process startup and output writing. Analyses/plotting and inference are separate.

Linear-probe `wall_seconds` is the final fitting invocation: the timer resets
after a resume load. It excludes earlier resumed work and the shared feature
cache. Such numbers remain in the detailed inventory but must not be used as
full probe or fine-tuning costs. Failed, incomplete, superseded and smoke runs
remain visible and are excluded from the canonical fine-tuning summary.

Commands actually used:

```bash
/mnt/home/john7932/anaconda3/envs/enformer/bin/python -m unittest discover -s tests/h2az_only -p test_runtime_extraction.py -v
/mnt/home/john7932/anaconda3/envs/enformer/bin/python revalidation/runtime_supplement_20261022/build_table.py --out revalidation/runtime_supplement_20261022/results_v1
```

The first extraction refused a quarantined failed attempt carrying a duplicate
run ID. The corrected collector requires the accepted destination as well as
the manifest ID/checkpoint match; failed attempts stay separate. Two focused
tests cover time units and timezone normalization and refusal of naive/negative
durations. `provenance.json` hashes all consumed sources and the extraction code.

`refresh_after_pilot.sb` requests two CPUs,8GB,10min and **no GPU**. An
`afterany` dependency on the primary job refreshes the inventory after completion
or failure. Its unique output directory preserves both earlier extractions.

The active H2A.Z design is three disjoint single-track datasets, sources139/38/99.
The collector uses `experiments/h2az_only/replicate_runs.json` to distinguish
accepted destinations from superseded/failed attempts. Completed active H2A.Z
training processes add a one-track, ChIP-only row to the timing summary; failures
remain in the detailed inventory. The CPU final-report job19650829 rebuilds the
runtime inventory and vector table after the full three-run sequence terminates.
Early FP16 pilot job19647300 failed at11:03 allocation time; it remains visible
and is not counted as a completed adaptation.

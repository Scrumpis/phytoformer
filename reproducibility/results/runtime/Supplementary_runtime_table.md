# Recorded Phytoformer runtimes

Fine-tuning only; 473 training and 46 validation windows for every row. Track count changes target channels, not genomic training-set size. Queue waiting is excluded.

| Total tracks | Per assay (ATAC/ChIP) | Runs | Median min | Range min | Epochs | Precision | Timing evidence |
|---:|---:|---:|---:|---:|---:|---|---|
| 1 | 0 ATAC / 1 ChIP | 3 | 23.00 | 15.96–23.83 | 21–33 | bf16 | measured |
| 2 | 1 | 3 | 32.11 | 28.86–60.24 | 31–46 | bf16 | lower bound |
| 4 | 2 | 3 | 42.06 | 35.41–55.80 | 37–42 | bf16 | lower bound |
| 8 | 4 | 3 | 48.97 | 36.90–58.33 | 38–55 | bf16 | lower bound |
| 16 | 8 | 3 | 54.48 | 54.04–55.35 | 50–58 | bf16 | lower bound |
| 32 | 16 | 3 | 83.06 | 48.27–84.34 | 44–50 | bf16 | lower bound |
| 64 | 32 | 3 | 42.88 | 39.14–109.92 | 41–70 | bf16 | lower bound |
| 128 | 64 | 3 | 48.61 | 44.09–54.36 | 44–56 | bf16 | lower bound |
| 176 | mixed full set | 3 | 32.90 | 26.92–51.27 | 38–74 | fp16 | measured |

**Lower bound:** subset logs provide the first UTC diagnostic and terminal completion, not a process-start timestamp; startup and the initial microbatch are excluded. Full176 records launcher start/end and includes preflight/model startup. These scopes, LR/precision and logging intensity differ, so this is practical runtime provenance, not a controlled scaling benchmark.

## Zero-shot inference (separate from adaptation and evaluation)

| Run | Outputs | Wall time (min) | Evidence |
|---|---:|---:|---|
| A. lyrata genome | 176 | Not logged | not logged |
| TAIR10 | 5313 | Not logged | not logged |
| A. lyrata whole-genome sequence | 1 | 1.76 | measured |
| A. lyrata whole-genome sequence | 1 | 1.77 | measured |
| A. lyrata whole-genome sequence | 1 | 1.76 | measured |

Missing durations are not zero. The current H2A.Z pipeline records GNU-time process duration separately for training, held-out evaluation and zero-shot inference; rebuild this table in a fresh output directory after completion.

## Additional records

All identified subset attempts, canonical cached linear probes, full-model scratch candidates, H2A.Z smoke/prepared runs are retained in `all_logged_runs.tsv`/`.csv`. Incomplete and untimed runs stay visible. Probe cached-head fitting excludes the shared Enformer feature-cache cost and must not be described as end-to-end fine-tuning. Source audit confirms the probe timer starts after loading a resume state: completion wall_seconds is the final fitting invocation, excluding any earlier resumed work. Smoke tests are not adaptation runtimes.

Every source read has a SHA-256 in `provenance.json`. No timing was inferred from filesystem modification dates, checkpoint size, queue limits or README recollections. This inventory covers the explicitly named canonical workflow roots, not every historical file on the HPC filesystem.

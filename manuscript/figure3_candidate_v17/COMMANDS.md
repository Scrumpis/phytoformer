# Executed command ledger

All commands were run from `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer` unless noted.
No package installations, model inference, commits, branch changes or original-artifact writes.

```bash
git status --short
git branch --show-current
git rev-parse HEAD
python analysis_records/20261022/verify_record.py
python tools/validate_repository_structure.py
env -u PYTHONPATH /mnt/home/john7932/anaconda3/envs/enformer/bin/python -B manuscript/figure3_candidate_v17/code/audit.py
env -u PYTHONPATH /mnt/home/john7932/anaconda3/envs/enformer/bin/python -B manuscript/figure3_candidate_v17/code/test_completion.py
bash -n manuscript/figure3_candidate_v17/code/compute.sb
```

Outcomes: initial tree clean; main/bbbef0752a7d28114ec752482dff8edab7931ada;72 record files PASS;
2083 structure files PASS;24 prior results/10 missing tick rows audited; four new tests PASS;
shell syntax PASS. Audit maximum existing-SVG coordinate residual <0.005pt.

```bash
squeue -u john7932 -o '%.18i %.15P %.40j %.10T %.10M %R'
sinfo -o '%P %a %l %D'
scontrol show partition general-short
sbatch --parsable manuscript/figure3_candidate_v17/code/compute.sb
scontrol show job 19787276
scontrol update JobId=19787276 Partition=general-short TimeLimit=00:20:00
scontrol show job 19787276
sacct -j 19787276 --format=JobID,JobName,Partition,State,ExitCode,Elapsed,AllocCPUS,ReqMem,MaxRSS -P
```

Submission returned19787276. Actual settings verified general-short/2CPUs/4GB/20min. Final accounting
COMPLETED/0:0 for all three records, elapsed2:41, batch RSS461592K. Full wrapper in `code/compute.sb`
sets thread caps1, unsets PYTHONPATH, and invokes:

```bash
/mnt/home/john7932/anaconda3/envs/enformer/bin/python -u manuscript/figure3_candidate_v17/code/compute.py
```

Outcome:24 original summaries reproduced,10 missing summaries computed,18 labeled ticks complete,
all34 peak-set comparisons PASS; all278 protected hashes unchanged. See `logs/compute-19787276.*`.
`logs/job_acceptance.json` was written only after parsing final `sacct` records and asserting all
states COMPLETED, all exits0:0 and the main partition general-short.

```bash
PYTHONDONTWRITEBYTECODE=1 /mnt/home/john7932/anaconda3/envs/enformer/bin/python -m pytest tests/publication_readiness/test_fig3_regeneration_contract.py -q
PYTHONDONTWRITEBYTECODE=1 MPLCONFIGDIR=/tmp/phytoformer-fig3c-v17-mpl XDG_CACHE_HOME=/tmp/phytoformer-fig3c-v17-cache /mnt/home/john7932/anaconda3/envs/enformer/bin/python -m pytest -m 'not hpc' tests/publication_readiness tests/h2az_only tests/reorganization tests/integration -q
FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf python manuscript/figure3_candidate_v17/code/render.py
PYTHONDONTWRITEBYTECODE=1 /mnt/home/john7932/anaconda3/envs/enformer/bin/python manuscript/figure3_candidate_v17/code/validate.py
env -u PYTHONPATH /mnt/home/john7932/anaconda3/envs/enformer/bin/python -B manuscript/figure3_candidate_v17/code/coverage.py
pdfinfo manuscript/figure3_candidate_v17/Fig3_v17.pdf
pdfinfo manuscript/figure3_candidate_v17/Fig3c_v17.pdf
git diff --check
```

Outcomes:7 narrow tests PASS;206 broader tests PASS,1 HPC deselected,10 existing warnings;
SVG/PDF/PNG export PASS;34 vertices/18markers validated, inverse-coordinate fold error6.04e-8;
panels a/b pixel-identical; all278 protected hashes unchanged; coverage masks match saved arrays exactly;
one-page PDFs with original dimensions;
whitespace check PASS. Both new PNGs were visually inspected with the image viewer.

Non-successful attempts retained/disclosed:

- Initial Slurm query inside the filesystem/network sandbox could not create a socket; authorized
  scheduler commands succeeded through escalation. Querying literal partition `short` returned
  absent; the established partition is `general-short`.
- `scontrol update JobId=19787276 Partition=general-short` alone returned invalid/missing time limit.
  Repeating with `TimeLimit=00:20:00` succeeded; no resubmission.
- The first narrow pytest command with `env -u PYTHONPATH` returned `No module named pytest`;
  its log is `logs/fig3_contract_tests.log`. Existing site path was retained for the successful tests.
- Login-shell discovery calls initially yielded without output; subsequent local inspection used
  non-login shells. No resulting source mutation.
- The first local coverage-mask audit repeatedly decompressed NPZ members during its boundary loop;
  it was interrupted (exit130) before producing mask files. The attempt's code and log are preserved
  as `code/snapshots/coverage_attempt1.py.snapshot` and `logs/coverage.log`. Loading each array once
  fixed the overhead; the same coverage command was rerun with output in `logs/coverage_v2.log`.
  This did not affect the completed Slurm enrichment calculations or figure.

Reproduction must use a **fresh package directory** under `manuscript/`, copying only `code/` and
adjusting the Slurm wrapper output paths. Audit/compute/render refuse to replace their existing
scientific outputs. Keep v16 and the original September4 source tree accessible. Run audit, tests,
one short job, confirm final scheduler state, then render/validate. No historical builder is run in place.

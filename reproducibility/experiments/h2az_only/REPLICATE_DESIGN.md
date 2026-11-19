# Active design: three disjoint single-track H2A.Z adaptations

Latest user clarification: run the original **one track × three replicates**
design. The alternative three tracks × three replicates is **deferred**, logged
below, and must not be launched as part of the active design.

These are three dataset/assay-subset replicates, each with one output, not three
random-seed repeats of one assay. Use the same seed42, original mammalian weights,
canonical genomic partitions and training budget for all three. No source track
or underlying SRR is reused between these three runs. The single-track FP16
failure and its BF16 numerical restart are attempts within replicate1, not extra
scientific replicates. No A.lyrata performance selects these tracks or weights.

| Replicate | Source channel | Averaged H2A.Z target | Underlying runs | Context |
|---|---:|---|---|---|
| 1 | 139 | SRR11680167_avg2 | SRR11680167; SRR11680168 | Col-0 WT,14d seedlings,22°C |
| 2 | 38 | SRR31537811_avg2 | SRR31537811; SRR31537810 | Col WT,14d seedlings,16/8h,22°C |
| 3 | 99 | SRR22306265_avg2 | SRR22306265; SRR22306266 | WT,12d seedlings,16/8h,22°C |

Chosen using existing curated biological metadata, favoring standard-condition
wild type and avoiding an explicit mutant/temperature/transgene contrast. This
does not remove study/antibody/age differences. All six SRRs are distinct;
curated groups3,101,297 in the inspected pre-renumbering table each contain the
two listed runs. Run preparation verifies group membership and target identity.
Each target remains canonical sum128/scale1/ChIP softclip608; only its one source
channel enters the loss. Compare against the corresponding full-model H2A.Z
channel, never a best cross-feature match selected from A.lyrata observations.

Replicate1's original FP16 attempt failed on nonfinite forward predictions in
epoch15, despite finite inputs, targets, stored parameters and optimizer state.
Its11:03 allocation time is preserved. BF16 restart begins from the original
mammalian checkpoint, not from the failed run's saved weights. The only numerical
change is FP16→BF16; LR2e-4, batch2,accum8, max100,patience8,warmup625 and seed42
remain fixed. Replicates2/3 use that same declared BF16 protocol. Failed attempts
remain in the runtime inventory and are never silently pooled into successful
fine-tuning times.

All H200 allocations request at most1:59:00. Because the site submission plugin
may add a long partition even when the wrapper says general-short, verify the
actual job and restrict its partition after submission if necessary. Jobs can
run sequentially using dependencies; no long-lived background shell is needed.

Submitted GPU jobs:19650537 (replicate1 BF16 restart),19650750 (replicate2,
afterany19650537),19650751 (replicate3,afterany19650750). Their actual scheduler
records were verified as general-short,1H200,1:59:00. CPU-only final report
job19650829 follows19650751 and writes
`runs/three_single_track_summary_v1/`, with a refreshed runtime inventory and
vector runtime table. It preserves every outcome and withholds a successful-only
aggregate if any source run fails. Combined comparisons require identical
evaluation-bin coordinates and observed category labels across all three runs.

## Deferred alternative (do not launch)

Three runs, each supervised by three H2A.Z tracks, nine unique tracks in total,
with no track/SRR overlap across those three groups. Excluding hta6712 and ddm1
leaves nine candidate tracks, including rosette tissue,27°C and35S_SUC2. The
parent metadata's alcohol shorthand describes seed sterilization in the original
growth protocol, not a post-growth H2A.Z treatment; this must not be mislabeled.
Some pairs require the final manually curated grouping file to recover both
SRRs. No assignment or execution of this alternative was finalized. Revisit
only after the three single-track runs, if the user chooses that extension.

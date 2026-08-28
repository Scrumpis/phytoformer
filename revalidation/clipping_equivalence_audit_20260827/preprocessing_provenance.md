# Preprocessing provenance

## Verified target path

The executed Basenji reader is byte-identical to `preprocess/scripts/basenji_data_read.py` (SHA-256 `13a5cb28a3a301bcaf15fd6578734ad34832d8991ee08550e925bacbfbd10982`). Lines 113–180 implement:

```text
BigWig bases -> float32 -> missing/blacklist baseline handling -> crop
-> multiply per-base values by scale
-> reshape into complete 128-base bins
-> sum or arithmetic mean
-> soft clip, if clip_soft is configured
-> hard clip, if clip is configured
-> float16/global extreme-safety handling -> HDF5 -> TFRecord
```

The soft function is `x` for `x <= T` and `T - 1 + sqrt(x - T + 1)` for `x > T`. Historical manifests populated `clip`, which selects hard clipping. The prospective threshold audit evaluates the verified soft function; it does not silently equate hard and soft clipping.

Every corrected window has length 114,688 bp and exactly 896 complete 128-bp bins. Direct BigWig checks in the prior audit established `sum = 128 × mean` exactly. Missing values were zero/baseline in the audited windows; the mean denominator is always 128. No partial chromosome-edge bin is used.

## Historical versus corrected ChIP

| regime | source | aggregation | scale | clipping |
|---|---|---:|---:|---|
| Historical training/runtime | `/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap/targets.txt` | mean | 2 | hard 32 |
| Corrected candidate | `revalidation/sumstat_scale_audit_20260827/final_targets_candidate/targets_sum_scale1.with_curated_descriptions.txt` | sum | 1 | provisional old numeric value only; not approved |
| Statistical threshold run | `revalidation/softclip_threshold_selection_sum_scale1_20260827` | sum | 1 | raw estimate 615.263; rounded prospective soft threshold 608 |

Across all 46,195,072 ChIP training observations, the independently generated tensors satisfy `NEW = 64 × OLD` with maximum absolute and relative error zero. Therefore:

```text
min(NEW, 2048) = 64 × min(OLD, 32)
```

Historical hard 32 is exactly equivalent to corrected hard 2048, not corrected 64. A prospective soft threshold cannot reproduce the historical hard plateau. Matching historical fractional mass compression with the soft function gives approximately 1985.8; matching affected-bin fraction, percentile, or peak-bin boundary gives exactly 2048.

## Upstream signal units

ATAC, ChIP, and CAGE use the same recovered production command:

```text
bam_cov.py -m 10 -s 32 -g -f <TAIR10 FASTA> <deduplicated BAM> <BigWig>
```

This creates GC-corrected, multimapper-redistributed alignment-end-event coverage. The `-s 32` smoothing is used to allocate multimappers; output smoothing is zero. Neither fragment-center shifting nor read-span coverage is enabled. Values below 0.003 are suppressed, and run BigWigs are stored with float16-valued signal. Replicates are averaged basewise with unweighted `np.nanmean` before target binning.

No CPM/RPM/RPGC, total-read divisor, downsampling, spike-in normalization, or ChIP/input correction was found. Those facts define the target units but do not alter the exact factor-64 OLD→NEW conversion. ChIP remains simple event coverage rather than fold enrichment or log fold-change; that separate scientific limitation is not resolved by choosing a clip.

## Current assay representations

- ATAC: `sum × 1`, 128 bp; historical hard 64; statistical soft-threshold candidate 256.
- ChIP: corrected `sum × 1`, 128 bp; statistical soft-threshold candidate 608; no approved training clip.
- CAGE: `sum × 1`, 128 bp; historical hard 384; generic statistical candidate 32, previously rejected as sparse-assay biased.

No called-peak, narrowPeak, or broadPeak file was found beneath the local preprocessing tree, so overlap with independently called peaks could not be established. Local continuity, same-mark recurrence, and CAGE TSS proximity were used as supporting—not definitive—biological-coherence evidence.

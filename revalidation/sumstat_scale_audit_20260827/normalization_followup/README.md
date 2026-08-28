# Library-depth and ChIP-control normalization follow-up

## Conclusion

The absence of CPM/RPM in these BigWigs is faithful to the local Basenji raw-BAM count/event pipeline; it is not by itself evidence of an implementation error. Nevertheless, target magnitude is almost a direct function of indexed mapped-record depth: across final tracks, Pearson correlations between mean replicate depth and total un-clipped training target mass are 0.996 for ATAC and 0.994 for ChIP. CAGE is also 1.000 in a sample of only three final tracks and must not be overinterpreted. This creates material, track-dependent Poisson weighting under the current count scale.

The strongest unresolved scientific issue is ChIP control treatment, not the arbitrary `scale=2`. The 109 final ChIP tracks are unweighted means of GC-corrected ChIP alignment-event coverage. No matched input is read by `bam_cov.py`, no input subtraction/fold enrichment/log fold-change occurs, and no pseudocount is used. Twenty-seven explicit input-labelled runs exist in the surviving metadata, but their exact target matches are not preserved; `chip_control_audit.tsv` therefore labels nearest-accession candidates as candidates only, never as proven controls.

## Depth evidence

The audit reconstructed 409 source runs: 159 ATAC, 241 ChIP, and 9 CAGE. Indexed mapped-record counts (a documented proxy, not exact usable fragments) range:

| assay | minimum | median | maximum | max/min | interpretation |
|---|---:|---:|---:|---:|---|
| ATAC | 5,806,373 | 29,855,932 | 105,959,408 | 18.25 | strongly heterogeneous |
| ChIP | 1,294,134 | 26,588,745 | 229,835,148 | 177.60 | extremely heterogeneous |
| CAGE | 301,881 | 367,704 | 443,716 | 1.47 | modest among nine runs, but mapping is exceptionally low and requires QC review |

`samtools idxstats` cannot separate primary, secondary, or supplementary records, report proper pairs, or reproduce the exact `NH≤20` accepted-event set. Consequently those requested fields are explicitly `UNKNOWN` in `library_depth_audit.tsv`. The BigWig `sumData` header is reported as a post-processing event-mass proxy. Original duplicate rates are also unavailable because only post-dedup BAMs were audited.

For the prospective `sum × 1` representation, median target means are 33.88 (ATAC), 30.67 (ChIP), and 0.412 (CAGE); maxima across tracks are 110.24, 221.34, and 0.421. At a common Poisson rate of 1, the median mean absolute log-rate gradient is 32.88 for ATAC, 29.67 for ChIP, and 1.22 for CAGE. This is a diagnostic illustration of magnitude-dependent loss leverage, not a training result and not an optimization criterion.

## Recommendation

- **ATAC:** retain event/count scale without CPM/RPM, `sum`, `scale=1` (moderate confidence). This follows the local raw-BAM Basenji paradigm and has a clear integrated-event interpretation. The strong depth coupling is real and should be disclosed; deciding to change to RPM would be a prospective modeling decision, not a correction supported by a hidden unit conversion.
- **ChIP:** do not freeze the upstream signal representation until matched input/control provenance is resolved. If simple event coverage is deliberately retained, `sum`, `scale=1` remains the coherent setting and `scale=2` has no evidentiary basis. Confidence is low-to-moderate because control-normalized enrichment may be scientifically preferable and would require reconsidering aggregation and clipping.
- **CAGE:** retain event scale without RPM, `sum`, `scale=1` (moderate-high confidence for aggregation/scale). Its integrated event interpretation is strong, but the very low mapped fraction observed in a checked run and the exact endpoint/strand semantics require source QC.

Depth-normalizing each source before averaging would make replicate contributions comparable in RPM units, but it weakens the literal count/Poisson interpretation and departs from the recovered Basenji raw-BAM workflow. The diagnostic comparison therefore reports constant per-library RPM transforms without using their appearance or model performance to select a representation.

## Effect on the prior recommendation

ATAC `sum × 1` is strengthened as a faithful and meaningful count representation, though depth-driven weighting is now quantified. CAGE `sum × 1` survives, subject to mapping/source QC. ChIP `sum × 1` survives only conditionally if event coverage is the intended target; the overall ChIP preprocessing recommendation is weakened by the unresolved absence of control normalization.

Clipping must be recalibrated after the underlying representations are frozen. In particular, any ChIP fold-enrichment/log representation would occupy a fundamentally different numerical space. This audit deliberately did not recalibrate clipping, read predictions, run a model, or modify canonical artifacts.

## Reproduction

```bash
bash revalidation/run_normalization_followup.sh
```

The wrapper performs read-only indexed BAM/BigWig inspection and writes only this directory. Exact inputs and SHA-256 hashes are in `provenance.json`; executed commands are in `normalization_followup.log`.

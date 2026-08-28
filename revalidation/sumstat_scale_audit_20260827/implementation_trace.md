# Implementation trace: BigWig to Phytoformer TFRecord target

## Executed implementation identity

The corrected canonical dataset was launched by `preprocess/scripts/slurm/basenji_data_no_split_overlap.sb` using `/mnt/gs21/scratch/john7932/enformer/athaliana/singularity/basenji-preprocess.sif` (SHA-256 `00f9543d5b1cd3df0529c6f7db3982a942dc972ec372f50b98063ed7f9058e3b`). The target manifest passed to that job has SHA-256 `c7c8e41c54beb6626272133f44244f0bea21aed0ecebbea2985516d638d82543`, identical to the copied corrected-dataset `targets.txt`.

Direct inspection of the SIF SquashFS established these source hashes:

| Container path | SHA-256 | Repository match |
|---|---|---|
| `/opt/basenji_minimal/basenji_data.py` | `95f786ad...d9064a` | `preprocess/docker/basenji_minimal/basenji_data.py` exact |
| `/opt/basenji_minimal/basenji_data_read.py` | `13a5cb28...982` | `preprocess/scripts/basenji_data_read.py` exact |
| `/opt/basenji_minimal/basenji_data_write.py` | `d6c6ec35...260bc` | `preprocess/docker/basenji_minimal/basenji_data_write.py` exact |
| `/opt/basenji_minimal/bam_cov.py` | `4cd53c8d...3369` | `preprocess/docker/basenji_minimal/bam_cov.py` exact |

The repository Docker-copy reader is not the executed reader; the executed reader matches the patched `preprocess/scripts` copy. The patch changes the final extreme-percentile handling, not the order or meaning of `scale`, pooling, or assay clipping.

## BigWig generation

1. `preprocess/scripts/align_dedup.sh:159-186` aligns with BWA-MEM2, sorts, uses `fixmate` for paired data, removes duplicates with `samtools markdup -r`, and indexes the final BAM.
2. `preprocess/scripts/slurm/bam_cov.sb:77-81` runs `bam_cov.py -m 10 -s 32 -g -f FASTA BAM BW`.
3. `bam_cov.py:1213-1233` ignores unmapped, duplicate, missing-chromosome, and excessively multimapped alignments. `bam_cov.py:1237-1259` shows that `-a/--all_overlap` is not active: each alignment contributes at a single alignment endpoint. `-c/--shift_center` is also absent, so fragment centers are not modeled.
4. Unique alignments add one event weight; multimappers are distributed by EM (`bam_cov.py:1290-1306`, with the production `-m 10`). The `-s 32` setting smooths coverage estimates used for multimapper allocation; output smoothing remains its zero default.
5. `bam_cov.py:1689-1699` applies the learned GC correction. There is no CPM/RPM/RPGC/RPKM or other library-depth normalization, and the code does not restore the pre-GC total mass. Paired mates contribute separately because the paired-data division by two is conditional on inactive `shift_center`.
6. Values below 0.003 are set to zero and values are float16-quantized before one-base-step BigWig output (`bam_cov.py:1701-1730`).
7. `preprocess/scripts/avg_bw_groups.py:10-55` opens the run-level BigWigs and writes a basewise `np.nanmean` across the group. The final identifiers encode 2-5 averaged runs. `averaged_metadata.tsv` preserves only the first member's metadata, not the complete membership list.

Therefore, one final BigWig value is best described as a float16-quantized, GC-corrected fractional alignment-end-event weight per genomic base, arithmetically averaged across replicate runs. It is not a library-depth-normalized fold-enrichment or continuous fragment-occupancy signal.

## Target reader and order of operations

`preprocess/docker/basenji_minimal/basenji_data.py:355-390` reads each target row and passes `-w`, `-u sum_stat`, `-c clip` or `--clip_soft`, and `-s scale` to `basenji_data_read.py`.

The executed reader then performs:

1. Read every base from the BigWig and cast to float16 in `CovFace.read` (`preprocess/scripts/basenji_data_read.py:318-320`), then cast to float32 for calculation (`:113-115`).
2. Compute the window median baseline; without `-i`, replace NaNs with that baseline (`:121-141`). The observed direct checks found zero missing values.
3. No target-reader blacklist is active. The Slurm `-g` argument is a genome gap file used when constructing eligible contigs; it is not the reader's `-b` blacklist argument. Thus no mask changes a mean denominator.
4. Multiply every base by `scale` (`:147-148`). Because pooling is linear, applying scale here is algebraically equivalent to applying it after sum/mean.
5. Reshape each 114,688-bp target interval into exactly 896 × 128 positions (`:150-151`). Sum uses float32 sum (`:152-153`); mean uses float32 mean with denominator exactly 128 (`:158-159`).
6. Apply soft clip, if a `clip_soft` column is supplied: `f(x)=x` for `x<=T`, and `f(x)=T-1+sqrt(x-T+1)` for `x>T` (`:176-179`). Then apply hard symmetric `np.clip` if a `clip` column is supplied (`:180-181`). The current canonical manifest supplies only hard `clip`; the proposed v2 would supply soft clipping instead.
7. Clip to float16 range, cast, calculate the per-track extreme percentile, and write a float16 HDF5 target array (`:183-213`).
8. `preprocess/docker/basenji_minimal/basenji_data_write.py:91-116` loads each per-track HDF5 in numeric target order into `(sequence, bin, track)` float16 arrays. Lines 162-174 serialize those arrays to TFRecords.

The exact mathematical core is therefore:

`BigWig base values -> NaN replacement -> scale × base value -> exact 128-base sum or mean -> assay clip -> float16/extreme-safety handling -> HDF5 -> TFRecord`.

## Geometry, edges, and masking

- Target span: 114,688 bp.
- Pool width: 128 bp.
- Output: 896 complete bins.
- Every corrected target interval is within its chromosome and divisible by 128; target coverage is not padded at chromosome edges.
- The 196,608-bp DNA input has separate 40,960-bp flanks. Boundary `N` padding in sequence writing does not alter the central target denominator.
- No corrected target intersects the supplied gap BED. Gaps affect eligible interval construction, not per-bin mean denominators.
- All direct checked bins had 128 defined BigWig positions. Across all tracks, exact BigWig `sum/mean` was 128 with zero observed error.

## Silent-error risks relevant to interpretation

- Treating these BigWigs as fold enrichment or normalized intensity would be incorrect.
- Treating `scale=2` as restoration of replicate sums is incorrect: replicate counts vary from 2 to 5 while scale remains fixed.
- Treating the CAGE BigWig as a strand-specific 5-prime event track is not established. The common generator is unstranded and counts alignment endpoints, including both mates for paired data.
- Mean and sum preserve identical spatial shape here but change target units, Poisson gradients, and cross-assay weighting by exactly 128.

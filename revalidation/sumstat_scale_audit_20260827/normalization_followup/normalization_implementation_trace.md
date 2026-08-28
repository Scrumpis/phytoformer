# Normalization implementation trace

## Executed local implementation

The production image is `/mnt/gs21/scratch/john7932/enformer/athaliana/singularity/basenji-preprocess.sif` (SHA-256 `00f9543d5b1cd3df0529c6f7db3982a942dc972ec372f50b98063ed7f9058e3`). No internal Git metadata survives in the image, so its upstream Basenji commit is **UNKNOWN**. The relevant image files were extracted read-only in the preceding audit and are byte-identical to these repository files:

| executable/module | local authoritative copy | SHA-256 | version evidence |
|---|---|---|---|
| `bam_cov.py` | `preprocess/docker/basenji_minimal/bam_cov.py` | `4cd53c8d596bfd482642cb1765e31e08ddd2c38459a0960e1d88dc6851453369` | byte-identical to image; upstream commit UNKNOWN |
| `basenji_data.py` | `preprocess/docker/basenji_minimal/basenji_data.py` | `95f786ad1203c203a175808cd070deeb81af5b52f5218f0fb0bfc5a207d9064a` | byte-identical to image |
| `basenji_data_read.py` | `preprocess/scripts/basenji_data_read.py` | `13a5cb28a3a301bcaf15fd6578734ad34832d8991ee08550e925bacbfbd10982` | byte-identical to image |
| `basenji_data_write.py` | `preprocess/docker/basenji_minimal/basenji_data_write.py` | `d6c6ec3583526d1df7e1078ecd5ba68fc77ecc7501655a9cf8652292efec60bc` | byte-identical to image |

The repository files and SIF have modification dates of 2026-08-16; modification time is not treated as source-version evidence. No difference indicating a local modification was found between the executed image and the copies above.

## BAM to BigWig

The recovered production invocation at `preprocess/scripts/slurm/bam_cov.sb:78-81` is:

```text
python3 /opt/basenji_minimal/bam_cov.py -m 10 -s 32 -g -f <TAIR10 FASTA> <dedup BAM> <dedup BigWig>
```

Surviving `stdout.bam_cov.*` logs independently show this path running and fitting GC models. Its operations are:

1. consume the already deduplicated BAM;
2. retain mappings accepted by the local reader (multimapping candidates up to `NH=20`);
3. create one alignment-end event per alignment because neither `-a` (span/all-overlap) nor `-c` (fragment-center shifting) was supplied; paired mates therefore contribute separately;
4. redistribute multimapping event weight for ten EM iterations (`-m 10`), using Gaussian smoothing SD 32 only in the allocation estimate (`-s 32`);
5. learn/apply GC-bias correction (`-g -f`);
6. write unsmoothed output because `--smooth_out` remained zero, suppress values below 0.003, and store float16-valued BigWig signal.

There is no CPM, RPM, RPGC, RPKM, mapped-read divisor, total-tag scaling, spike-in scaling, downsampling, or control track argument. GC correction, EM redistribution, deduplication, and the 0.003 output floor alter the signal but are not library-size normalization.

Replicates are combined by `preprocess/scripts/avg_bw_groups.py:35-37` using basewise `np.nanmean`; there is no depth weighting or pre-average depth normalization. This audit reconstructed all 409 source-run memberships of the 176 final tracks. Auto groups were recovered from the documented normalized-title/track-label rule. Forty-four curated groups were recovered by arithmetic from the stored average, and sampled positions reproduce the final BigWigs within float precision. The lost curated manifest remains a provenance weakness; recovered memberships are in `replicate_provenance.tsv`.

## BigWig to binned target to TFRecord

`preprocess/scripts/basenji_data_read.py:113-180` performs:

```text
BigWig bases
-> float32
-> optional blacklist/baseline and NaN replacement
-> crop
-> multiply each base by target scale
-> reshape into complete 128-base rows
-> sum or arithmetic mean over exactly 128 bases
-> soft clip, if requested: T - 1 + sqrt(x - T + 1) for x > T
-> hard clip, if requested
-> HDF5
-> TFRecord writer
```

Thus scale is before aggregation, although linearity makes it equivalent to scaling the aggregate. The canonical command uses 114,688-bp windows divisible by 128, so every output bin has 128 positions. NaNs are replaced by the computed baseline (zero for these tracks in the audited path). A blacklist, if supplied, replaces/clamps bases before pooling but does not alter the denominator: mean always divides by 128. Chromosome-edge windows are not partial pooled bins; sequence generation constrains/pads window geometry upstream. Direct checks in the prior audit proved `sum = 128 × mean` exactly for all 176 tracks.

## Two Basenji paradigms

The plant ATAC, ChIP, and CAGE BigWigs most closely match the count/event-coverage Basenji paradigm: GC-corrected, multimapper-aware event-like coverage naturally summed into 128-bp bins. They do **not** match ENCODE processed log-fold-change tracks. That distinction is straightforward for ATAC and CAGE. For ChIP, it exposes a substantive concern: the current plant tracks are simple ChIP event coverage without matched-input normalization, whereas ENCODE log-fold-change products already encode replicate/control processing.

The detailed correction inventory is in `normalization_operations.tsv`.

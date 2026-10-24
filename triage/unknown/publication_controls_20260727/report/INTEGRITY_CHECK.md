# Integrity check

- JSON validation: 12 valid, 0 invalid.
- Numeric table scan: no non-finite numeric cells.
- External files read: 232 paths listed with hashes in `external_files_read.tsv`.
- Current tracked modifications are pre-existing: PUBLICATION_STATUS.md, plots/fig2a_track_correlation_histogram.R, plots/fig2c_genomic_tracks.R.
- New untracked paths outside the control root: ['?? revalidation/extract_fig2c_heldout_tracks.py'].
- Every task-created path is under `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/publication_controls_20260727`.
- Canonical artifacts were opened read-only; no canonical output path was used as a write target.
- Important output checksums are recorded in `checksums.sha256`.
- Spatial permutations: 100; best-match targets: 176; all-pairs rows: 935,088.
- Matched training-policy comparison: completed for replicate 1. Random
  replicates 2–3 and the frozen-random arm remain outstanding.

## Git status

```
 M PUBLICATION_STATUS.md
 M plots/fig2a_track_correlation_histogram.R
 M plots/fig2c_genomic_tracks.R
?? publication_controls_20260727/
?? revalidation/extract_fig2c_heldout_tracks.py
```

## JSON failures

None.

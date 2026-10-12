# Canonical A. lyrata target correction for Figure 3

**Current authority (12 October 2026):** `CANONICAL_SCIENTIFIC_MANIFEST.json`.
The target dataset described here remains canonical. September 4 v2 now
supplies all downstream Figure 3 panels/statistics. The August 31 downstream
results and reproduction command below are historical and must not supply
submission values. See `revalidation/figure3_publication/README.md`.

This workflow matches the canonical A. thaliana fine-tuning target semantics:
training-only procedural clipping, 128-bp `sum`, scale 1, Basenji's operation
order and float dtypes, and leakage-safe sequence windows. The immutable result
root used for the publication figure is:

`/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_target_preprocessing_20260831`

The only observed manifest accepted by the corrected evaluation is:

`canonical_observed_bigwigs_exact_extremeclip/canonical_observed_targets.tsv`

The sibling directories `canonical_observed_bigwigs/` and
`canonical_observed_bigwigs_exact/` are preserved failed validation attempts.
They omit, respectively, Basenji's pre-pooling float16 quantization and its
default post-soft-clip extreme-quantile cap. They must not be used.

The validated target report is `TARGET_VALIDATION.json`. Downstream evaluation,
retrieval, figure assembly, and artwork validation can be regenerated in one
collision-safe command (choose fresh output paths):

```bash
FIG3_RESULT_ROOT=/path/to/new/result \
PHYTOFORMER_FIG3_OUTPUT_ROOT=/path/to/new/figure \
bash revalidation/figure3_target_preprocessing/run_corrected_figure3.sh all
```

The historical, superseded downstream result root is
`/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_canonical_targets_20260831`;
the historical, superseded artwork is
`revalidation/figure3_publication/canonical_figure3_sum1_softclip192_20260831/`.

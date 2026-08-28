# Phytoformer clipping-equivalence audit

This audit distinguishes statistical tail detection from training-time dynamic-range compression. It is read-only with respect to canonical artifacts. No target manifest, preprocessing default, BigWig, TFRecord, checkpoint, prediction cache, result table, or manuscript figure was modified, and no model inference or training was run.

## Principal result

The corrected ChIP representation is exactly 64 times the historical representation before clipping. Historical hard 32 therefore corresponds to corrected hard 2048; a corrected soft threshold near 1986 matches its mass compression. ChIP 608 is a statistical-tail threshold, not a validated training clip. Relative to soft 64, it preserves 26.9% more raw mass and creates 6.85-fold greater target variance. High values are locally and cross-track coherent, so the rationale for clipping them is optimization control rather than demonstrated artifact removal.

The recommended controlled experiment is ChIP soft 64 versus 128 versus 608, with ATAC 256 and CAGE 64 fixed. No threshold is frozen.

## Outputs

- `preprocessing_provenance.md`: exact old/new units, operation order, and mathematical conversion.
- `chip_old_vs_new_equivalence.tsv`: matched-bin linearity and ratio summaries.
- `chip_historical_equivalence_criteria.tsv`: hard and soft historical-equivalence estimates.
- `chip_threshold_sensitivity.tsv`: aggregate and per-track target consequences.
- `chip_biological_coherence.tsv`: local and same-mark recurrence diagnostics.
- `assay_balance_sensitivity.tsv`: ATAC/ChIP/CAGE target-mass balance.
- `chip_loss_sensitivity.tsv`: exact local Poisson-objective diagnostic using cached predictions.
- `chip_prediction_sensitivity.tsv` and summary: evaluation-only sensitivity.
- `chip_zero_shot_sensitivity.tsv` and mark summary: cached Figure 1 sensitivity.
- `atac_threshold_sensitivity.tsv`, `atac_prediction_sensitivity.tsv`.
- `cage_threshold_sensitivity.tsv`, `cage_tss_support.tsv`.
- `clipping_equivalence_summary.md`: interpretation and minimum training design.
- `provenance.json`, `audit.log`, and `run_history.tsv`: commands, inputs, hashes, environment, dirty worktree, and failures.

## Reproduction

```bash
bash revalidation/run_clipping_equivalence_audit.sh
```

The wrapper reads the completed old/new training tensors and cached test predictions. It writes only `revalidation/clipping_equivalence_audit_20260827/`. A `--dry-run` validates manifests without opening arrays.

## Limitations

1. Existing Arabidopsis predictions were produced by the historical-scale trained model. Evaluation-only target transformations are sensitivity diagnostics, not estimates of retrained performance.
2. The Poisson loss uses the actual `full=True`, `log_input=False`, mean-over-all-elements objective, but unchanged predictions are amplitude-calibrated to historical targets. Target-mass/variance balance is more prospective than the absolute loss values.
3. No independently mapped called-peak files were available. Biological coherence uses neighboring bins, recurrence in same-mark tracks, mark composition, and CAGE TSS proximity.
4. ChIP remains non-control-normalized event coverage; clipping cannot resolve that upstream signal-definition issue.

# Consequential decisions

- All existing repository and external publication artifacts are read-only. This intentionally overrides the repository-wide request to update `PUBLICATION_STATUS.md`, because this task explicitly requires every write to remain in the isolated control directory.
- The corrected persisted no-input-overlap dataset is used for adaptation provenance: 46 held-out test examples, 896 bins, 196,608-bp inputs, and 114,688-bp targets.
- The canonical nominal two-track subset is preserved exactly. Inspection shows that “2” means two descriptions per assay and therefore four output tracks (two ATAC plus two ChIP), not one track of each assay.
- Initial sandboxed CUDA/Singularity probes failed, but the explicitly requested
  escalated `singularity exec --nv` path exposed one H200. One full random
  replicate was therefore run through 60 epochs and evaluated. Replicates 2–3
  were not started so that evaluation, integrity checks, and reporting could
  complete. The frozen-random control remains unrun.
- Spatial nulls operate on the existing Figure 1 TSS-centered, non-overlapping Chr4 evaluation windows at 512-bp resolution. A common nontrivial circular shift is applied across prediction tracks within every window, preserving each window/track distribution and autocorrelation.
- To keep the vector-level controls tractable, spatial and covariate analyses use the observed best human match for each of 176 plant tracks. All-pairs and assay-label statistics use the full persisted 935,088-pair table.
- Covariate residualization uses GC and ambiguous-base fractions, cross-fitted by evaluation window. Annotation covariates are not included because all canonical Figure 1 windows are TSS-centered and promoter-proximal by construction; such columns would be constant or definitionally selected. This is a limited sequence-composition control, not causal evidence.

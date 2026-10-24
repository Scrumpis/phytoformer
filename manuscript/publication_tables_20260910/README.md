# Phytoformer canonical manuscript tables

Descriptive titles and filenames are intentionally unnumbered. Final citation numbering is deferred until manuscript order is settled; no manuscript text was edited.

- **Extended_Data_Table_scratch_vs_pretraining**: compact descriptive comparison supporting the pretraining-control Results/Extended Data; 33 rows, separating condition summaries, per-track delta summaries and differences between condition medians. Markdown and printable HTML include title and statistical legend.
- **Supplementary_Table_At176_scratch_vs_pretrained**: 176 paired target rows supporting detailed reproducibility of the pretraining comparison.
- **Supplementary_Table_At_targets_176**: all canonical A. thaliana target metadata and preprocessing fields.
- **Supplementary_Table_Alyrata_targets**: the two experimentally observed canonical A. lyrata ChIP targets used by final Figure 3, with observed-signal representation metadata.

Each has a full-precision TSV and identical-value CSV; Markdown files provide inspection previews (the compact comparison and two-track catalog are complete). CSV companions are supplied for journal-compatible data upload, without reliance on spreadsheet number rounding. The Extended Data HTML is an editable/printable review layout, not a replacement for final journal typesetting.

## Journal presentation

Guidance checked 2026-09-10: [Nature Plants AIP and formatting](https://www.nature.com/nplants/submission-guidelines/aip-and-formatting) and [Nature Genetics AIP and formatting](https://www.nature.com/ng/submission-guidelines/aip-and-formatting). Both request clear titles/captions and explanatory statistical legends, and accept CSV/Excel for complex supplementary tables. Accordingly, files include descriptive titles, explicit sample units, metric/difference definitions and full numerical source data. No unsupported P values, seed-based inference, colours or significance symbols were added. Final submission numbering/citations and document placement remain editorial assembly steps, intentionally not assigned here.

Source metadata are preserved, including verbatim descriptions; assay display labels use ATAC, ChIP and CAGE. A manifest identifier ending in _avg2/_avg3/_avg4 is retained as supplied and is not expanded into an invented replicate-accession list. Internal source_genome_index is not interpreted as an assembly identifier. Undefined separate metadata fields are omitted, not guessed.

**Difference convention:** mammalian pretrained → fine-tuned minus random initialization for all metrics. Positive Pearson/Spearman differences favor pretraining; negative NLL differences favor pretraining. A median paired difference is not the difference of the two medians.

See PROVENANCE.md, source_files.json, validation.json and SHA256SUMS. No retraining, inference, Candidate A test evaluation, canonical artifact modification or figure regeneration was performed.

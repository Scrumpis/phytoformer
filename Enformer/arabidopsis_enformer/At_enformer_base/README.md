# Run Enformer base model on Arabidopsis thaliana data to calculate base level predictions for comparison
tss_from_bed.py: 
- Extracts proxy TSSs: start (+) or end (-) of genes from GFF3 file as pseudo TSS. 
- Will be used to compare to CAGE-Seq alignment to see how much accuracy is lost from this
- The assumption is that a well-annotated GFF3 file like TAIR10 should have most genes boundaries starting or ending with a TSS

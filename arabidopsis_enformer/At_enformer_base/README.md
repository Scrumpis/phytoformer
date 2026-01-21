# Run Enformer base model on Arabidopsis thaliana data to calculate base level predictions for comparison
tss_from_bed.py: 
- Extracts proxy TSSs: start (+) or end (-) of genes from GFF3 file as pseudo TSS. 
- Will be used to compare to CAGE-Seq alignment to see how much accuracy is lost from this
- The assumption is that a well-annotated GFF3 file like TAIR10 should have most genes boundaries starting or ending with a TSS

plot_tracks.py - Untested rough draft. Saving progress before HPCC maintenance. Should update to take as input the CSV or pred object output of the prediction tensors. Ideally CSV so you don't have to run the predictions each time you want to plot.
run_enformer_base_v2.slurm - Killed from lack of memory. Updated from 128gb to 400gb and time to 96hrs. Now running just with Chr4 (least amount of TSSs). Submits run_enformer_base_v2.py
run_enformer_base_v2.py - Not sure if it works yet. Running now. Should make predictions with 196kbp windows now and save the predictions. TSS centered predictions are currently the only ones saved directly to CSV. I will use these to hopefully compare to true CAGE-Seq peaks. Want to plot these also as you would a peak


run_enformer_base_v4.py is untested. The update from v3 is small, output tensors will now be named with the gene name input from the bed 4th column.  
extract_chr4_cage_bigwig.py is a small script for extraxctng CAGE data from a bigwig for a single chr, in this case chr4, from a larger CAGE dataset
compare_pred_true_all_v2.py - Calculates correlation between CAGE data and each track in each tensor

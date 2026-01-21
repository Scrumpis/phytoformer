import gffutils
import os

# Input files
gff_file = "/mnt/ufs18/rs-028/Weed_lab/projects/dl_cre/enformer/pytorch/data/GCF_000001735.4_TAIR10.1_genomic_clean.gff"     # Replace with your GTF/GFF file
bed_out = "test1_At_tss_from_gff.bed"          # Output BED file

# Create or connect to a database
db_fn = "temp_annotation.db"
if not os.path.isfile(db_fn):
    db = gffutils.create_db(gff_file, db_fn, force=True, keep_order=True, merge_strategy='merge', sort_attribute_values=True)
else:
    db = gffutils.FeatureDB(db_fn, keep_order=True)

# Open BED file for writing
with open(bed_out, 'w') as out_bed:
    for gene in db.features_of_type('gene'):
        chrom = gene.chrom
        strand = gene.strand
        gene_id = gene.id

        # TSS is the start for + strand, end for - strand
        if strand == '+':
            tss = gene.start - 1  # BED is 0-based
        else:
            tss = gene.end - 1

        # Write as a narrow window around the TSS (can modify width here)
        out_bed.write(f"{chrom}\t{tss}\t{tss+1}\t{gene_id}\n")

print(f"TSS BED saved to: {bed_out}")

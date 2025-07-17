# This script needs to be edited directly to be used, could change this, although it is meant to be run upfront, outside of the pipeline
# This produces the gaps.bed of assembly gaps for basenji_data.py input
# This may need to be replace with unmappable script in basenji. New species may not have a gaps file on hand, and it might be better to follow basenji protocol. We only used assembly gaps as opposed to low mapping regions, although I think basenji_data.py handles low mapping and excludes from bed
with open("GCF_000001735.4_TAIR10.1_genomic_gaps.txt") as infile, open("gaps_tair10.bed", "w") as out:
    for line in infile:
        if line.startswith("#"): continue
        fields = line.strip().split("\t")
        chrom, start, end, length = fields[0], int(fields[1]), int(fields[2]), int(fields[3])
        if length >= 1000:
            out.write(f"{chrom}\t{start}\t{end}\n")

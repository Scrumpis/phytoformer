with open("GCF_000001735.4_TAIR10.1_genomic_gaps.txt") as infile, open("gaps_tair10.bed", "w") as out:
    for line in infile:
        if line.startswith("#"): continue
        fields = line.strip().split("\t")
        chrom, start, end, length = fields[0], int(fields[1]), int(fields[2]), int(fields[3])
        if length >= 1000:
            out.write(f"{chrom}\t{start}\t{end}\n")

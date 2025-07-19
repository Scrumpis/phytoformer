# Might want to rewrite this so that it grabs all SRR names from the directory names in outdir/ in case not all download or fail QC
# Then pull those rows from filtered_metadata.tsv
# Then since it is short we could make it just do the averaging of bw values too amongst groups
# Or keep them separate because you may want to manually look at groups it determined

import re
import csv
from collections import defaultdict

group_dict = defaultdict(list)

def normalize_title(title):
    # Convert title to lowercase for uniformity
    title = title.lower()
    
    # Remove variations of "rep", "rep-1", "rep-2", "replicate-1", "replicate-2", etc.
    title = re.sub(r'(\brep(?:licate)?[-\s]*\d+\b)', '', title)
    
    # Replace multiple spaces with a single space
    title = re.sub(r'\s+', ' ', title).strip()
    
    return title

# Reading the input file
with open("filtered_metadata_trim.tsv", newline='') as f:
    reader = csv.DictReader(f, delimiter="\t")
    for row in reader:
        srr = row["Run"]
        geo_title = row.get("GEO_Title", "NA")
        group_id = normalize_title(geo_title)  # Normalize title to remove replicate info
        group_dict[group_id].append((srr, geo_title))

# Write the groupings to a file for manual review
with open("replicate_groups_to_curate.tsv", "w", newline='') as out:
    writer = csv.writer(out, delimiter="\t")
    writer.writerow(["Group_ID", "SRR", "GEO_Title"])
    for group_id, entries in group_dict.items():
        for srr, title in entries:
            writer.writerow([group_id, srr, title])

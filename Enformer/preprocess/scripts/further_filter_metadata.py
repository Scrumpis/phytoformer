# shows replicate groups and how they will be collapsed
import re
import csv
from collections import defaultdict

group_dict = defaultdict(list)

def normalize_title(title):
    title = title.lower()
    title = re.sub(r'rep(licate)?\s*\d+', '', title)
    title = re.sub(r'\s+', ' ', title).strip()
    return title

with open("filtered_metadata.tsv", newline='') as f:
    reader = csv.DictReader(f, delimiter="\t")
    for row in reader:
        srr = row["Run"]
        geo_title = row.get("GEO_Title", "NA")
        group_id = normalize_title(geo_title)
        group_dict[group_id].append((srr, geo_title))

# Write groups for manual review
with open("replicate_groups_to_curate.tsv", "w", newline='') as out:
    writer = csv.writer(out, delimiter="\t")
    writer.writerow(["Group_ID", "SRR", "GEO_Title"])
    for group_id, entries in group_dict.items():
        for srr, title in entries:
            writer.writerow([group_id, srr, title])

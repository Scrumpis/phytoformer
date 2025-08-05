# singularity exec ../singularity/basenji-preprocess.sif python3 ../scripts/group_by_geotitle_v4.py replicate_groups_to_curate_man.tsv /mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/

import os
import re
import csv
import sys
from collections import defaultdict, OrderedDict

def normalize_title(title):
    title = title.lower()
    title = re.sub(r'[_\-\s]?(rep(?:licate)?)[_\-\s]?(\d+)', '', title)
    title = re.sub(r'[\s\-_]+', ' ', title).strip()
    return title

def main(metadata_tsv, srr_dir):
    manual_mode = False
    rows = []
    manual_groups = {}
    max_manual_group = 0

    # === First pass: Load file and detect manual column ===
    with open(metadata_tsv, newline='') as f:
        reader = csv.DictReader(f, delimiter="\t")
        fieldnames = reader.fieldnames
        manual_mode = "Manual" in fieldnames

        for row in reader:
            srr = row["Run"]
            track_label = row.get("Track_Label", "NA")
            library_strategy = row.get("LibraryStrategy", "NA")
            geo_title = row.get("GEO_Title", "NA")
            manual = row.get("Manual", "NA").strip() if manual_mode else "NA"
            dedup_bw_path = os.path.join(srr_dir, srr, f"{srr}.dedup.bw")

            if not os.path.isfile(dedup_bw_path):
                continue

            # Skip rows explicitly marked as "x"
            if manual.lower() == "x":
                continue

            row_data = {
                "Run": srr,
                "Track_Label": track_label,
                "LibraryStrategy": library_strategy,
                "GEO_Title": geo_title,
                "Manual": manual,
                "Norm_Title": normalize_title(geo_title),
            }

            if manual_mode and manual != "NA":
                group_num = int(manual)
                manual_groups[group_num] = manual_groups.get(group_num, []) + [row_data]
                max_manual_group = max(max_manual_group, group_num)
            else:
                rows.append(row_data)

    # === Second pass: Auto group remaining rows ===
    auto_groups = OrderedDict()
    next_group_num = max_manual_group + 1

    for row in rows:
        key = f"{row['Norm_Title']}__{row['Track_Label']}"
        if key not in auto_groups:
            auto_groups[key] = {
                "Group_ID": next_group_num,
                "entries": []
            }
            next_group_num += 1
        auto_groups[key]["entries"].append(row)

    # === Write final output ===
    out_file = "replicate_groups_to_curate.tsv"
    with open(out_file, "w", newline='') as out:
        writer = csv.writer(out, delimiter="\t")
        writer.writerow(["Group_ID", "Run", "LibraryStrategy", "GEO_Title", "Track_Label", "Manual"])

        # Write manual groups first
        for group_id in sorted(manual_groups.keys()):
            for row in manual_groups[group_id]:
                writer.writerow([group_id, row["Run"], row["LibraryStrategy"], row["GEO_Title"], row["Track_Label"], group_id])

        # Write auto groups
        for group in auto_groups.values():
            group_id = group["Group_ID"]
            for row in group["entries"]:
                writer.writerow([group_id, row["Run"], row["LibraryStrategy"], row["GEO_Title"], row["Track_Label"], "NA"])

    print(f"✅ Written: {out_file}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python group_replicates.py <filtered_metadata.tsv> <srr_dir_path>")
        sys.exit(1)

    metadata_tsv = sys.argv[1]
    srr_dir = sys.argv[2]
    main(metadata_tsv, srr_dir)

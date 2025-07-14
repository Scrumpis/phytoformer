import csv
import re
from collections import defaultdict

input_file = "arabidopsis_epigenomics_with_geo.tsv"
output_file = "filtered_metadata.tsv"
na_threshold = 0.9  # Drop columns with >90% NA

# === First pass: scan for all keys in GEO_Characteristics ===
print("First pass: identifying keys in GEO_Characteristics...")
all_keys = set()
with open(input_file, newline='') as f:
    reader = csv.DictReader(f, delimiter="\t")
    for row in reader:
        characteristics = row.get("GEO_Characteristics", "")
        matches = re.findall(r'([\w\s\-]+?):', characteristics)
        for key in matches:
            all_keys.add(key.strip().lower().replace(" ", "_"))
all_keys = sorted(all_keys)

# === Second pass: count non-NA occurrences ===
print("Second pass: counting non-NA entries per key...")
value_counts = defaultdict(int)
total_rows = 0
with open(input_file, newline='') as f:
    reader = csv.DictReader(f, delimiter="\t")
    for row in reader:
        total_rows += 1
        characteristics = row.get("GEO_Characteristics", "")
        for match in re.finditer(r'([\w\s\-]+?):\s*([^;]+)', characteristics):
            key = match.group(1).strip().lower().replace(" ", "_")
            if match.group(2).strip() and key in all_keys:
                value_counts[key] += 1

# === Filter out sparse columns ===
print("Filtering keys by NA threshold...")
kept_keys = [k for k in all_keys if value_counts[k] / total_rows >= (1 - na_threshold)]
print(f"Keeping {len(kept_keys)} keys out of {len(all_keys)}:", kept_keys)

# === Prepare final fieldnames ===
fieldnames = ["Run", "LibraryStrategy", "GEO_Characteristics"] + kept_keys

# === Third pass: extract and write filtered output ===
print("Third pass: writing filtered metadata...")
with open(input_file, newline='') as f_in, open(output_file, "w", newline='') as f_out:
    reader = csv.DictReader(f_in, delimiter="\t")
    writer = csv.DictWriter(f_out, fieldnames=fieldnames, delimiter="\t")
    writer.writeheader()

    for row in reader:
        output = {
            "Run": row.get("Run", "NA"),
            "LibraryStrategy": row.get("LibraryStrategy", "NA"),
            "GEO_Characteristics": row.get("GEO_Characteristics", "NA")
        }
        for key in kept_keys:
            output[key] = "NA"

        characteristics = row.get("GEO_Characteristics", "")
        for match in re.finditer(r'([\w\s\-]+?):\s*([^;]+)', characteristics):
            key = match.group(1).strip().lower().replace(" ", "_")
            val = match.group(2).strip()
            if key in kept_keys:
                output[key] = val

        writer.writerow(output)

print(f"✅ Done. Output written to: {output_file}")

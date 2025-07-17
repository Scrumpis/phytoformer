import csv
import re
from collections import defaultdict

input_file = "arabidopsis_epigenomics_with_geo.tsv"
output_file = "filtered_metadata.tsv"
na_threshold = 0.9  # Drop columns with >90% NA

# === Required genotypes and allowed categories ===
required_genotype = ["col0", "col-0", "columbia", "columbia-0", "columbia0", "wildtype (col-0)", "wildtype", "wild type", "wild-type", "wt"]
allowed_categories = ["ecotype", "genotype", "background", "cultivar", "strain", "variation"]

# === Library strategies to filter ===
valid_library_strategies = ["atac-seq", "chip-seq"]  # Expandable list of valid strategies

# === Optional mapping of SRRs to data types ===
srr_to_data_type = {}  # Dictionary to store SRR -> data_type mappings

# === Disallowed terms (e.g., "input", "mutant") ===
excluded_terms = ["input", "mutant", "transgene", "chloroplast", "mitochondria"]  # Expandable list of excluded terms

# === Accepted ChIP Antibodies (terms you want to keep) ===
accepted_chip_antibodies = [
    "myc2", "h3k27ac", "h3k4me3", "h3k36me3", "atac-seq", "dnase-seq", "ctcf", 
    "h3k27me3", "h3k4me1", "h3k79me2", "h2az", "h3k9ac"  # Add more relevant antibodies here
]

# Optionally, load a mapping of SRRs to their correct data types from a file (e.g., "srr_data_type_mapping.tsv")
def load_srr_mapping(mapping_file):
    global srr_to_data_type
    with open(mapping_file, newline='') as f:
        reader = csv.reader(f, delimiter='\t')
        for row in reader:
            if len(row) == 2:  # SRR, data_type
                srr_to_data_type[row[0].strip()] = row[1].strip()

# === Function to decide whether to exclude a row ===
def should_exclude_row(run, strategy, geo_title, characteristics):
    # Bypass filtering for SRRs listed in srr_to_data_type mapping
    if run in srr_to_data_type:
        return False  # Skip the filtering checks for these SRRs

    combined = f"{strategy} {geo_title} {characteristics}".lower()

    # Exclude rows containing any disallowed terms
    for term in excluded_terms:
        if term in combined:
            return True

    # Check if any of the allowed categories are present
    matched_genotype = False
    all_matched_genotypes = []
    for category in allowed_categories:
        # Match patterns like "genotype: value", capturing the value after the colon
        matches = re.findall(rf'({category}[\w\s\-]*?):\s*([^;]+)', characteristics.lower())
        for match in matches:
            value = match[1].strip().lower()
            if category == "genotype" or category == "strain":
                # For genotype or strain, we need to check all the values in the list
                values = [x.strip() for x in value.split(",")]
                if any(genotype in values for genotype in required_genotype):
                    all_matched_genotypes.append(True)
                else:
                    all_matched_genotypes.append(False)
            else:
                # For other categories, we only care if the value matches one of the required genotypes
                if any(genotype in value for genotype in required_genotype):
                    matched_genotype = True

    # If there are unmatched genotypes (from either 'genotype' or 'strain' categories), exclude the row
    if all(not match for match in all_matched_genotypes):
        return True

    # Ensure LibraryStrategy is valid
    if strategy.lower() not in valid_library_strategies:
        return True

    return False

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

# === Third pass: extract and write filtered output with filters applied ===
print("Third pass: normalizing LibraryStrategy and writing filtered metadata...")
seen_rows = set()

# Adding GEO_Source and GEO_Growth_Protocol to the fieldnames
with open(input_file, newline='') as f_in, open(output_file, "w", newline='') as f_out:
    reader = csv.DictReader(f_in, delimiter="\t")
    fieldnames = ["Run", "LibraryStrategy", "GEO_Title", "GEO_Characteristics", "GEO_Source", "GEO_Growth_Protocol"] + kept_keys
    writer = csv.DictWriter(f_out, fieldnames=fieldnames, delimiter="\t")
    writer.writeheader()

    for row in reader:
        run = row.get("Run", "NA")
        strategy = row.get("LibraryStrategy", "NA")
        selection = row.get("LibrarySelection", "NA")
        geo_title = row.get("GEO_Title", "NA")
        characteristics = row.get("GEO_Characteristics", "NA")
        geo_source = row.get("GEO_Source", "NA")
        geo_growth_protocol = row.get("GEO_Growth_Protocol", "NA")

        if strategy == "RNA-Seq" and selection == "CAGE":
            strategy = "CAGE-Seq"

        # Check if SRR exists in the mapping and relabel LibraryStrategy accordingly
        if run in srr_to_data_type:
            strategy = srr_to_data_type[run]  # Relabel based on the data type

        # Apply filtering if not bypassed by the SRR mapping
        if should_exclude_row(run, strategy, geo_title, characteristics):
            continue

        # New filtering step to check for relevant ChIP antibodies in GEO_Title or GEO_Characteristics
        if not any(accepted_chip_antibody in geo_title.lower() or accepted_chip_antibody in characteristics.lower() for accepted_chip_antibody in accepted_chip_an
tibodies):
            continue  # Skip rows that don't contain any of the accepted ChIP antibodies

        # Compose output row
        output = {
            "Run": run,
            "LibraryStrategy": strategy,
            "GEO_Title": geo_title,
            "GEO_Characteristics": characteristics,
            "GEO_Source": geo_source,
            "GEO_Growth_Protocol": geo_growth_protocol
        }
        for key in kept_keys:
            output[key] = "NA"

        for match in re.finditer(r'([\w\s\-]+?):\s*([^;]+)', characteristics):
            key = match.group(1).strip().lower().replace(" ", "_")
            val = match.group(2).strip()
            if key in kept_keys:
                output[key] = val

        # De-duplicate
        row_signature = tuple(sorted(output.items()))
        if row_signature in seen_rows:
            continue
        seen_rows.add(row_signature)

        writer.writerow(output)

print(f"✅ Done. Output written to: {output_file}")

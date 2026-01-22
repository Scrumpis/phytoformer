# Version 1 for Arabidopsis thaliana

import csv
import re
import string

input_file = "arabidopsis_epigenomics_with_geo.tsv"
output_file = "filtered_metadata.tsv"

# === Filters ===
required_genotype = ["col0", "col-0", "columbia", "columbia-0", "columbia0", "wildtype (col-0)", "wildtype", "wild type", "wild-type", "wt"]
allowed_categories = ["ecotype", "genotype", "background", "cultivar", "strain", "variation"]
#valid_library_strategies = ["atac-seq", "chip-seq", "cage-seq", "rna-seq"]
valid_library_strategies = {
    "atac-seq": {"required_layout": "PAIRED"},
    "chip-seq": {"required_layout": "PAIRED"},
    "cage-seq": {"required_layout": "SINGLE"},
    # You can add this in the future:
    # "rna-seq": {"required_layout": "PAIRED"}
}
excluded_terms = ["input", "mutant", "transgene", "chloroplast", "mitochondria"]
accepted_keywords = [
    "myc2", "h3k27ac", "h3k4me3", "h3k36me3", "ctcf", 
    "h3k27me3", "h3k4me1", "h3k79me2", "h2az", "h3k9ac"
]
srr_to_data_type = {}

# === Characteristic summarizer ===
def extract_characteristics_label(characteristics):
    values = []
    matches = re.findall(r'[\w\s\-]+:\s*([^;]+)', characteristics)
    for val in matches:
        val = val.strip()
        if val:
            values.append(val)
    return " ".join(values)

# === Growth condition summarizer ===
def extract_growth_conditions(text, window=2):
    text = text.lower()
    text = re.sub(r"[^\w\s.%°℃/]", "", text)  # keep useful symbols
    tokens = text.split()

    number_words = {
        "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
        "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10",
        "eleven": "11", "twelve": "12", "thirteen": "13", "fourteen": "14",
        "fifteen": "15", "sixteen": "16", "seventeen": "17", "eighteen": "18",
        "nineteen": "19", "twenty": "20"
    }

    stopwords = set([
        "the", "and", "or", "of", "a", "an", "in", "on", "at", "for", "to", "with", "as", "by", "then",
        "were", "was", "after", "before", "from", "into", "this", "that", "under", "using", "we", "is"
    ])

    # Convert word-numbers to digits
    tokens = [number_words.get(t, t) for t in tokens]

    phrases = set()

    # Explicit photoperiod phrases
    #if "long day" in text or "long-day" in text or "longday" in tokens:
      #  phrases.add("16h light / 8h dark")

    #if "short day" in text or "short-day" in text or "shortday" in tokens:
     #   phrases.add("8h light / 16h dark")

    # Stratification phrase
    strat = re.search(r"(stratified.*?(\d{1,2})).*?(°c|celsius|c)", text)
    if strat:
        days_match = re.search(r'(\d{1,2})\s*(d|day|days)', strat.group(0))
        temp_match = re.search(r'(\d{1,2})\s*°?[c℃]', strat.group(0))
        if days_match:
            strat_phrase = f"{days_match.group(1)}d strat"
            if temp_match:
                strat_phrase += f" @ {temp_match.group(1)}°C"
            phrases.add(strat_phrase)

    # Number/percent windows
    for i, token in enumerate(tokens):
        if re.match(r'^\d+(\.\d+)?$', token) or any(char in token for char in "°%"):
            start = max(0, i - window)
            end = min(len(tokens), i + window + 1)
            window_tokens = [t for t in tokens[start:end] if t not in stopwords]
            phrase = " ".join(window_tokens)
            phrases.add(phrase)

    return " | ".join(sorted(phrases)) if phrases else "NA"

# === Exclusion filter ===
def should_exclude_row(run, strategy, geo_title, characteristics):
    if run in srr_to_data_type:
        return False

    combined = f"{strategy} {geo_title} {characteristics}".lower()

    if any(term in combined for term in excluded_terms):
        return True

    found_category = False
    genotype_allowed = False

    for category in allowed_categories:
        matches = re.findall(rf'{category}[\w\s\-]*?:\s*([^;]+)', characteristics.lower())
        if matches:
            found_category = True
            for value in matches:
                values = [x.strip() for x in value.split(",")]
                for val in values:
                    if val in required_genotype:
                        genotype_allowed = True
                    else:
                        return True  # ❌ Found a category with disallowed genotype

    # If no category present, allow. If present and acceptable genotype found, allow.
    if not found_category or genotype_allowed:
        return False

    return True  # Found category but no acceptable genotype



# === Output columns ===
output_columns = [
    "Run", "LibraryStrategy", "LibrarySelection", "GEO_Title",
    "GEO_Characteristics", "GEO_Source", "GEO_Growth_Protocol", "Track_Label"
]

# === Read, filter, and write ===
seen = set()
with open(input_file, newline='') as f_in, open(output_file, "w", newline='') as f_out:
    reader = csv.DictReader(f_in, delimiter="\t")
    writer = csv.DictWriter(f_out, fieldnames=output_columns, delimiter="\t")
    writer.writeheader()

    for row in reader:
        run = row.get("Run", "NA")
        strategy = row.get("LibraryStrategy", "NA")
        selection = row.get("LibrarySelection", "NA")
        geo_title = row.get("GEO_Title", "NA")
        characteristics = row.get("GEO_Characteristics", "NA")
        growth_protocol = row.get("GEO_Growth_Protocol", "NA")
        layout = row.get("LibraryLayout", "NA")

        if strategy == "RNA-Seq" and selection == "CAGE":
            strategy = "CAGE-Seq"

        strategy_lc = strategy.lower()

        # ❗ Skip if strategy is not in whitelist
        if strategy_lc not in valid_library_strategies:
            continue

        expected_layout = valid_library_strategies[strategy_lc].get("required_layout")
        if expected_layout and layout.upper() != expected_layout:
            continue

        if run in srr_to_data_type:
            strategy = srr_to_data_type[run]

        if should_exclude_row(run, strategy, geo_title, characteristics):
            continue

        if strategy_lc in ["chip-seq"]:
            if not any(term in geo_title.lower() or term in characteristics.lower() for term in accepted_keywords):
                continue
                
        char_label = extract_characteristics_label(characteristics) #, keys_of_interest=["genotype", "ecotype", "tissue", "strain", "variation"])
        growth_label = extract_growth_conditions(growth_protocol)
        track_label = f"{char_label} | {growth_label}"

        #filtered_row = {col: row.get(col, "NA") for col in output_columns if col != "Track_Label"}
        filtered_row = {}
        for col in output_columns:
            if col == "Track_Label":
                continue
            elif col == "LibraryStrategy":
                filtered_row[col] = strategy  # use possibly updated strategy
            else:
                filtered_row[col] = row.get(col, "NA")

        filtered_row["Track_Label"] = track_label

        sig = tuple(filtered_row.items())
        if sig in seen:
            continue
        seen.add(sig)

        writer.writerow(filtered_row)

print(f"✅ Done. Output written to: {output_file}")

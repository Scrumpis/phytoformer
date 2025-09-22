#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import csv
import re
import argparse
from collections import Counter

# ------------------------------------------------------------
# Helpers
# ------------------------------------------------------------

def extract_characteristics_label(characteristics: str) -> str:
    """Extract values after 'key: value' style pairs; join into a compact label."""
    if characteristics is None:
        return "NA"
    values = []
    # capture the text after any 'key:' up to the next semicolon
    matches = re.findall(r'[\w\s\-]+:\s*([^;]+)', characteristics)
    for val in matches:
        val = val.strip()
        if val:
            values.append(val)
    return " ".join(values) if values else "NA"


def extract_growth_conditions(text: str, window: int = 2) -> str:
    """Crude growth-condition summarizer that keeps small numeric windows and a stratification phrase."""
    if not text:
        return "NA"

    t = text.lower()
    # keep %, degrees, slashes; drop most punctuation
    t = re.sub(r"[^\w\s.%°℃/]", "", t)
    tokens = t.split()

    number_words = {
        "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
        "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10",
        "eleven": "11", "twelve": "12", "thirteen": "13", "fourteen": "14",
        "fifteen": "15", "sixteen": "16", "seventeen": "17", "eighteen": "18",
        "nineteen": "19", "twenty": "20"
    }

    stopwords = {
        "the","and","or","of","a","an","in","on","at","for","to","with","as","by","then",
        "were","was","after","before","from","into","this","that","under","using","we","is"
    }

    # convert number-words → digits
    tokens = [number_words.get(tok, tok) for tok in tokens]

    phrases = set()

    # Stratification phrase, e.g., "3d strat @ 4°C"
    strat = re.search(r"(stratified.*?(\d{1,2})).*?(°c|celsius|c)", t)
    if strat:
        days_match = re.search(r'(\d{1,2})\s*(d|day|days)', strat.group(0))
        temp_match = re.search(r'(\d{1,2})\s*°?[c℃]', strat.group(0))
        if days_match:
            phrase = f"{days_match.group(1)}d strat"
            if temp_match:
                phrase += f" @ {temp_match.group(1)}°C"
            phrases.add(phrase)

    # small numeric/percent windows (e.g., "16 h light", "22 °c", "1% sucrose")
    for i, tok in enumerate(tokens):
        if re.match(r'^\d+(\.\d+)?$', tok) or any(ch in tok for ch in "°%"):
            start = max(0, i - window)
            end = min(len(tokens), i + window + 1)
            window_tokens = [w for w in tokens[start:end] if w not in stopwords]
            phrase = " ".join(window_tokens)
            phrases.add(phrase)

    return " | ".join(sorted(phrases)) if phrases else "NA"


# ------------------------------------------------------------
# Filtering logic
# ------------------------------------------------------------

def should_exclude_row(row, cfg, reasons: Counter) -> bool:
    """
    Returns True if row should be excluded based on:
      - excluded terms
      - strategy whitelist and layout requirements
      - optional genotype restriction (if provided)
      - optional ChIP keyword gate
    """
    run = row.get("Run", "NA")
    strategy = row.get("LibraryStrategy", "NA")
    selection = row.get("LibrarySelection", "NA")
    geo_title = row.get("GEO_Title", "") or ""
    characteristics = row.get("GEO_Characteristics", "") or ""
    layout = (row.get("LibraryLayout", "NA") or "NA").upper()

    # Normalize strategy aliases (e.g., RNA-Seq + CAGE → CAGE-Seq)
    if strategy == "RNA-Seq" and selection == "CAGE":
        strategy = "CAGE-Seq"
    strategy_lc = strategy.lower()

    # Strategy whitelist
    if strategy_lc not in cfg["valid_library_strategies"]:
        reasons["not_whitelisted_strategy"] += 1
        return True

    # Layout requirement (None = accept both)
    expected_layout = cfg["valid_library_strategies"][strategy_lc].get("required_layout")
    if expected_layout is not None:
        if layout != expected_layout:
            reasons["bad_layout"] += 1
            return True

    # Excluded terms in combined text
    combined = f"{strategy} {geo_title} {characteristics}".lower()
    if any(term in combined for term in cfg["excluded_terms"]):
        reasons["excluded_terms"] += 1
        return True

    # Optional genotype restriction
    req_genos = cfg["required_genotype"]
    if req_genos:
        req = {g.lower() for g in req_genos}
        found_category = False
        has_allowed = False
        for category in cfg["allowed_categories"]:
            matches = re.findall(rf'{category}[\w\s\-]*?:\s*([^;]+)', characteristics.lower())
            if matches:
                found_category = True
                for value in matches:
                    for val in (x.strip().lower() for x in value.split(",")):
                        if val in req:
                            has_allowed = True
        # If genotype restriction is active:
        if not found_category:
            reasons["genotype_required_but_missing_category"] += 1
            return True
        if not has_allowed:
            reasons["genotype_required_but_not_matched"] += 1
            return True

    # Optional ChIP keyword gate
    if strategy_lc == "chip-seq" and cfg["accepted_keywords"]:
        title_lc = geo_title.lower()
        char_lc = characteristics.lower()
        if not any(k in title_lc or k in char_lc for k in cfg["accepted_keywords"]):
            reasons["chip_keyword_gate"] += 1
            return True

    return False


# ------------------------------------------------------------
# Main
# ------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Filter epigenomics metadata TSV to retain desired assays and optional genotypes."
    )
    parser.add_argument("--input", "-i", required=True, help="Input TSV with SRA/GEO metadata")
    parser.add_argument("--output", "-o", required=True, help="Output filtered TSV")
    parser.add_argument("--required-genotypes", default="",
                        help="Comma-separated list of allowed genotypes (empty = allow any)")
    parser.add_argument("--chip-keywords", default="",
                        help="Comma-separated keywords required for ChIP-seq (empty = no keyword gate)")
    parser.add_argument("--accept-chip-layout-any", action="store_true", default=True,
                        help="(default true) Accept either SINGLE or PAIRED for ChIP-seq")
    parser.add_argument("--atac-layout", default="PAIRED", choices=["PAIRED","SINGLE","ANY"],
                        help="Required layout for ATAC-seq (ANY accepts both)")
    parser.add_argument("--cage-layout", default="SINGLE", choices=["PAIRED","SINGLE","ANY"],
                        help="Required layout for CAGE-seq (ANY accepts both)")
    args = parser.parse_args()

    # Config
    required_genotype = [g.strip() for g in args.required_genotypes.split(",") if g.strip()]
    accepted_keywords = [k.strip().lower() for k in args.chip_keywords.split(",") if k.strip()]

    def req_layout(val):
        if val == "ANY":
            return None
        return val

    valid_library_strategies = {
        "atac-seq": {"required_layout": req_layout(args.atac_layout)},
        "cage-seq": {"required_layout": req_layout(args.cage_layout)},
        "chip-seq": {"required_layout": None},  # accept both by default
    }

    cfg = {
        "required_genotype": required_genotype,  # [] → allow any genotype
        "allowed_categories": ["ecotype", "genotype", "background", "cultivar", "strain", "variation"],
        "valid_library_strategies": valid_library_strategies,
        "excluded_terms": ["mutant", "transgene", "chloroplast", "mitochondria"],
        "accepted_keywords": accepted_keywords,   # [] → no keyword gate
    }

    output_columns = [
        "Run", "LibraryStrategy", "LibrarySelection", "GEO_Title",
        "GEO_Characteristics", "GEO_Source", "GEO_Growth_Protocol", "Track_Label"
    ]

    srr_to_data_type = {}  # optional overrides (SRR → data type); kept for compatibility

    reasons = Counter()
    seen = set()
    kept = 0
    read_rows = 0

    with open(args.input, newline='') as f_in, open(args.output, "w", newline='') as f_out:
        reader = csv.DictReader(f_in, delimiter="\t")
        writer = csv.DictWriter(f_out, fieldnames=output_columns, delimiter="\t")
        writer.writeheader()

        for row in reader:
            read_rows += 1

            # Map SRR → data type if provided
            if row.get("Run") in srr_to_data_type:
                row["LibraryStrategy"] = srr_to_data_type[row["Run"]]

            if should_exclude_row(row, cfg, reasons):
                continue

            # Normalize strategy after potential RNA-Seq + CAGE aliasing
            strategy = row.get("LibraryStrategy", "NA")
            selection = row.get("LibrarySelection", "NA")
            if strategy == "RNA-Seq" and selection == "CAGE":
                strategy = "CAGE-Seq"

            geo_title = row.get("GEO_Title", "NA")
            characteristics = row.get("GEO_Characteristics", "NA")
            growth_protocol = row.get("GEO_Growth_Protocol", "NA")

            char_label = extract_characteristics_label(characteristics)
            growth_label = extract_growth_conditions(growth_protocol)
            track_label = f"{char_label} | {growth_label}"

            # Build output row
            filtered_row = {}
            for col in output_columns:
                if col == "Track_Label":
                    continue
                elif col == "LibraryStrategy":
                    filtered_row[col] = strategy  # possibly updated
                else:
                    filtered_row[col] = row.get(col, "NA")

            filtered_row["Track_Label"] = track_label

            sig = tuple(filtered_row.items())
            if sig in seen:
                reasons["duplicate_row_signature"] += 1
                continue
            seen.add(sig)

            writer.writerow(filtered_row)
            kept += 1

    # Summary
    print("✅ Done.")
    print(f"Input rows: {read_rows}")
    print(f"Kept rows : {kept}")
    if reasons:
        print("Filtered counts by reason:")
        for k, v in reasons.most_common():
            print(f"  - {k}: {v}")

if __name__ == "__main__":
    main()

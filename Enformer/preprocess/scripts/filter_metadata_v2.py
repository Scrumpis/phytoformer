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


def extract_growth_conditions(text: str) -> str:
    if not text:
        return "NA"

    t = text.lower()

    # --- normalize units ---
    t = re.sub(r'\bhours?\b', 'h', t)
    t = re.sub(r'\bdays?\b',  'd', t)
    t = re.sub(r'\s*degrees?\s*(c|f)\b', r' \1', t)  # "22 degrees c" -> "22 c"

    # --- number words -> digits (only when followed by unit/percent/temp) ---
    number_words = {
        "one":"1","two":"2","three":"3","four":"4","five":"5","six":"6","seven":"7",
        "eight":"8","nine":"9","ten":"10","eleven":"11","twelve":"12","thirteen":"13",
        "fourteen":"14","fifteen":"15","sixteen":"16","seventeen":"17","eighteen":"18",
        "nineteen":"19","twenty":"20"
    }
    nw_pat = r'\b(' + '|'.join(number_words.keys()) + r')\b(?=\s*(h|d|%|°?\s*[cf]\b))'
    t = re.sub(nw_pat, lambda m: number_words[m.group(1)], t)

    phrases = set()

    # photoperiod: "16h light/8h dark" (or separate)
    m = re.search(r'(\d+(?:\.\d+)?)\s*h\s*light\s*/\s*(\d+(?:\.\d+)?)\s*h\s*dark', t)
    if m:
        phrases.add(f"{m.group(1)}h light/{m.group(2)}h dark")
    else:
        light = re.search(r'(\d+(?:\.\d+)?)\s*h\s*light', t)
        dark  = re.search(r'(\d+(?:\.\d+)?)\s*h\s*dark',  t)
        if light: phrases.add(f"{light.group(1)}h light")
        if dark:  phrases.add(f"{dark.group(1)}h dark")

    # long-/short-day hints
    if "long day" in t or "long-day" in t or re.search(r'\bld\b', t): phrases.add("long-day")
    if "short day" in t or "short-day" in t or re.search(r'\bsd\b', t): phrases.add("short-day")

    # temperature: "22.5C", "4 c", "22 °c"
    for val, unit in re.findall(r'(\d+(?:\.\d+)?)\s*°?\s*(c|f)\b', t):
        phrases.add(f"{val}°{unit.upper()}")

    # percent additives: "1% sucrose", "0.8% agar"
    for val, thing in re.findall(r'(\d+(?:\.\d+)?)\s*%\s*([a-z][a-z0-9\-_]*)', t):
        phrases.add(f"{val}% {thing}")

    # stratification: "... stratified ... 3 d ... 4 c"
    strat = re.search(r'(stratif\w+).*?(\d+(?:\.\d+)?)\s*d.*?(\d+(?:\.\d+)?)\s*°?\s*c', t)
    if strat:
        phrases.add(f"{strat.group(2)}d strat @ {strat.group(3)}°C")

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
    # Policy:
    # - If ANY of the identity categories are present, then:
    #     * Every value in those categories must be in the whitelist (required_genotype)
    #     * At least one value must intersect the whitelist (guard against all-NAs or weird tokens)
    #   Otherwise -> EXCLUDE.
    # - If NONE of the identity categories are present -> EXCLUDE (safer default: no mutants slip by).
    req_genos = cfg["required_genotype"]
    if req_genos:
        req = {g.lower() for g in req_genos}

        def get_vals(cat: str, text: str) -> set:
            # capture "cat: value1, value2; ..." blocks; split by commas; trim
            matches = re.findall(rf'{cat}[\w\s\-]*?:\s*([^;]+)', text.lower())
            vals = set()
            for m in matches:
                for v in m.split(","):
                    v = v.strip()
                    if v:
                        vals.add(v)
            return vals

        id_cats = cfg["allowed_categories"]  # e.g., ["genotype","ecotype","background","cultivar","strain","variation"]
        present_any = False
        seen_any_allowed = False

        for cat in id_cats:
            vals = get_vals(cat, characteristics)
            if not vals:
                continue
            present_any = True

            # hard fail if any value in this category is NOT in the whitelist
            disallowed = [v for v in vals if v not in req]
            if disallowed:
                reasons[f"{cat}_contains_disallowed"] += 1
                return True

            # track at least one allowed value overall
            if vals & req:
                seen_any_allowed = True

        if not present_any:
            reasons["identity_category_missing"] += 1
            return True  # strict: exclude when none present

        if not seen_any_allowed:
            reasons["identity_category_present_but_no_allowed_values"] += 1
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

    # Symmetric layout controls
    parser.add_argument("--atac-layout", default="PAIRED", choices=["PAIRED","SINGLE","ANY"],
                        help="Required layout for ATAC-seq (ANY accepts both)")
    parser.add_argument("--cage-layout", default="SINGLE", choices=["PAIRED","SINGLE","ANY"],
                        help="Required layout for CAGE-seq (ANY accepts both)")
    parser.add_argument("--chip-layout", default="PAIRED", choices=["PAIRED","SINGLE","ANY"],
                        help="Required layout for ChIP-seq (ANY accepts both)")

    args = parser.parse_args()

    # Config
    required_genotype = [g.strip() for g in args.required_genotypes.split(",") if g.strip()]
    accepted_keywords = [k.strip().lower() for k in args.chip_keywords.split(",") if k.strip()]

    def req_layout(val):
        return None if val == "ANY" else val

    valid_library_strategies = {
        "atac-seq": {"required_layout": req_layout(args.atac_layout)},
        "cage-seq": {"required_layout": req_layout(args.cage_layout)},
        "chip-seq": {"required_layout": req_layout(args.chip_layout)},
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

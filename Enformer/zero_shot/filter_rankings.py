#!/usr/bin/env python3
import re, csv, argparse
from typing import Optional, List, Dict

# Filters output of eval_zero_shot.py

# --- Antibody extraction ------------------------------------------------------

# Known antibody marks (we normalize to these labels)
KNOWN = {
    "H2AZ": "H2AZ", "H2A.Z": "H2AZ",
    "H3K27ME3": "H3K27me3", "H3K27AC": "H3K27ac", "H3K9AC": "H3K9ac",
    "H3K4ME3": "H3K4me3", "H3K4ME1": "H3K4me1", "H3K36ME3": "H3K36me3",
    "H3": "H3",  # occasionally just 'H3'
}

# Regexes that robustly capture antibodies in messy text
# - handles case/spacing/punctuation/brackets and H2A.Z vs H2AZ
RXES: List[re.Pattern] = [
    re.compile(r'\bH2A\.?Z\b', re.I),                  # H2AZ / H2A.Z
    re.compile(r'\bH3K27\s*me\s*3\b', re.I),           # H3K27me3
    re.compile(r'\bH3K27\s*ac\b', re.I),               # H3K27ac
    re.compile(r'\bH3K9\s*ac\b', re.I),                # H3K9ac
    re.compile(r'\bH3K4\s*me\s*3\b', re.I),            # H3K4me3
    re.compile(r'\bH3K4\s*me\s*1\b', re.I),            # H3K4me1
    re.compile(r'\bH3K36\s*me\s*3\b', re.I),           # H3K36me3
    re.compile(r'\banti-?\s*(H2A\.?Z|H3K\d+\s*(?:me\s*[1-3]|ac)|H3)\b', re.I),
    re.compile(r'\[(H2A\.?Z|H3K\d+\s*(?:me\s*[1-3]|ac)|H3)\]', re.I),
    re.compile(r'\b(H2A\.?Z|H3K\d+\s*(?:me\s*[1-3]|ac)|H3)\b', re.I),
]

def normalize_antibody(raw: str) -> Optional[str]:
    if not raw:
        return None
    s = raw.upper()
    s = re.sub(r'\s+', '', s)  # remove spaces
    s = s.replace('.', '')     # H2A.Z -> H2AZ
    # Standardize ME/ac casing after digit groups
    # Try direct dictionary first
    if s in KNOWN:
        return KNOWN[s]
    # Normalize generic patterns like H3K27ME3, H3K9AC, etc.
    m = re.match(r'^(H[1-4]K\d+)(ME[1-3]|AC)$', s)
    if m:
        base, mod = m.groups()
        # downcase 'me' but keep digit; 'ac' lower
        if mod.startswith('ME'):
            return base + 'me' + mod[-1]
        else:
            return base + 'ac'
    # H2AZ special
    if s == 'H2AZ':
        return 'H2AZ'
    # plain H3
    if s == 'H3':
        return 'H3'
    return None

def extract_antibody(text: str) -> Optional[str]:
    if not text:
        return None
    for rx in RXES:
        m = rx.search(text)
        if m:
            token = m.group(1) if m.lastindex else m.group(0)
            return normalize_antibody(token)
    return None

# --- Main filtering / sampling ------------------------------------------------

KEEP_COLS_BASE = [
    "rank","targ_idx","pred_idx","pearson_raw","targ_dtype","pred_description","targ_description"
]

def main():
    ap = argparse.ArgumentParser(description="Filter rankings.tsv and output head/tail TSV for PPT.")
    ap.add_argument("--in", dest="infile", required=True, help="Input rankings.tsv")
    ap.add_argument("--out", dest="outfile", required=True, help="Output subset.tsv")
    ap.add_argument("-k", type=int, default=5, help="Rows for head and tail (default: 5)")
    ap.add_argument("--mode", choices=["basic","chipmatch"], default="basic",
                    help="basic: targ_dtype==pred_dtype; chipmatch: also require CHIP and matching antibodies")
    ap.add_argument("--include-nonchip-in-basic", action="store_true",
                    help="(basic mode only) keep non-CHIP rows too (default true).")
    args = ap.parse_args()

    with open(args.infile, encoding="utf-8", newline="") as f:
        r = csv.DictReader(f, delimiter="\t")
        rows = list(r)

    # 1) Base filter: require targ_dtype == pred_dtype
    def clean(s): return (s or "").strip()
    eq_dtype: List[Dict[str,str]] = []
    for row in rows:
        td = clean(row.get("targ_dtype"))
        pd = clean(row.get("pred_dtype"))
        if td == pd and td != "":
            eq_dtype.append(row)

    # 2) Optional: antibody extraction + equality for CHIP
    out_rows: List[Dict[str,str]] = []
    if args.mode == "chipmatch":
        for row in eq_dtype:
            td = clean(row.get("targ_dtype"))
            if td.upper() != "CHIP":
                # In chipmatch mode, we only keep CHIP↔CHIP
                continue
            pred_ab = extract_antibody(row.get("pred_description", ""))
            targ_ab = extract_antibody(row.get("targ_description", ""))
            if pred_ab and targ_ab and pred_ab == targ_ab:
                row = dict(row)  # copy
                row["pred_antibody"] = pred_ab
                row["targ_antibody"] = targ_ab
                out_rows.append(row)
    else:
        # basic mode: keep CHIP and non-CHIP (default), no antibody requirement
        for row in eq_dtype:
            row = dict(row)
            # Still extract antibodies when present (nice to see on slide)
            row["pred_antibody"] = extract_antibody(row.get("pred_description","")) or ""
            row["targ_antibody"] = extract_antibody(row.get("targ_description","")) or ""
            out_rows.append(row)

    # 3) Column selection (add antibody columns at the end)
    keep_cols = KEEP_COLS_BASE + ["pred_antibody","targ_antibody"]
    pruned = [{c: (row.get(c, "") or "") for c in keep_cols} for row in out_rows]

    # 4) head/tail K without duplicates
    k = max(0, args.k)
    n = len(pruned)
    top = pruned[:k]
    start_tail = max(k, n - k)
    bottom = pruned[start_tail:]
    subset = top + bottom

    # 5) Write TSV
    with open(args.outfile, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(keep_cols)
        for row in subset:
            w.writerow([row[c] for c in keep_cols])

    print(f"[OK] Input: {len(rows)} rows | dtype== match: {len(eq_dtype)} | kept(after mode): {len(pruned)}")
    print(f"[OK] Wrote {len(subset)} rows (+ header) to {args.outfile}")

if __name__ == "__main__":
    main()

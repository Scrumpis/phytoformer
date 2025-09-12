#!/usr/bin/env python3
import argparse, csv, json, random, re
from pathlib import Path

def parse_args():
    p = argparse.ArgumentParser(
        description="Make cumulative ATAC+ChIP target subsets from a TAIR10 targets.tsv"
    )
    p.add_argument("targets", type=Path, help="Input TSV with header like your example")
    p.add_argument("-o","--outdir", type=Path, default=Path("targets_subsets"),
                   help="Output dir (default: targets_subsets)")
    p.add_argument("--sizes", type=str,
                   default="1,2,3,4,5,10,15,20,30,40,50,64",
                   help="Comma-separated N values (N ATAC + N ChIP per file)")
    p.add_argument("--seed", type=int, default=1337, help="RNG seed")
    p.add_argument("--replicates", type=int, default=1,
                   help="Number of cumulative sequences to generate (different seeds)")
    # Classification knobs
    p.add_argument("--desc_col", type=str, default="description",
                   help="Column holding assay description (default: description)")
    p.add_argument("--atac_pat", type=str, default=r"(?i)\bATAC\b|^ATAC:",
                   help="Regex for ATAC identification")
    p.add_argument("--chip_pat", type=str, default=r"(?i)\bCHIP\b|H3K\d+|H2A\.?Z|TF|ChIP-seq",
                   help="Regex for ChIP/histone/TF identification")
    p.add_argument("--exclude_pat", type=str, default=r"(?i)\bCAGE\b|\bRNA\b",
                   help="Exclude lines matching this regex ('' to disable)")
    # Grouping to avoid multiple reps of same assay
    p.add_argument("--group_by_regex", type=str, default="",
                   help=("Optional regex to derive a group key from description to avoid duplicate assays. "
                         "If provided, group key is first capture group if present; else whole match. "
                         "Examples:\n"
                         r"  ATAC:.*?:(.*?)(_bio_\d+)?\b      (captures base label sans _bio_X)\n"
                         r"  CHIP:.*?\b(H3K[0-9acme]+)\b      (captures histone mark only)"))
    p.add_argument("--prefix", type=str, default="tair10_targets",
                   help="Output file prefix (default: tair10_targets)")

    # Index renumbering controls
    p.add_argument("--renumber-index", dest="renumber_index", action="store_true", default=True,
                   help="Renumber the 'index' column in each subset to 0..N-1 (default: on)")
    p.add_argument("--keep-original-index", dest="renumber_index", action="store_false",
                   help="Keep original 'index' values from the full TSV")

    return p.parse_args()

def read_tsv(path: Path):
    with path.open("r", newline="") as f:
        sample = f.read(2048); f.seek(0)
        dialect = csv.excel_tab if "\t" in sample else csv.excel
        reader = csv.DictReader(f, dialect=dialect)
        header = reader.fieldnames
        rows = [row for row in reader]
    return header, rows

def classify_rows(rows, desc_col, atac_pat, chip_pat, exclude_pat):
    atac, chip, skipped = [], [], []
    for row in rows:
        desc = (row.get(desc_col,"") or "").strip()
        if exclude_pat and exclude_pat.search(desc):
            skipped.append(row); continue
        is_atac = bool(atac_pat.search(desc)) if atac_pat else False
        is_chip = bool(chip_pat.search(desc)) if chip_pat else False
        # Resolve collisions: if both match, prefer explicit ATAC; else prefer CHIP
        if is_atac and not is_chip:
            atac.append(row)
        elif is_chip and not is_atac:
            chip.append(row)
        elif is_atac and is_chip:
            if re.search(r"(?i)\bATAC\b|^ATAC:", desc):
                atac.append(row)
            else:
                chip.append(row)
        else:
            skipped.append(row)
    return atac, chip, skipped

def group_key(text, pat):
    if not pat:
        return text
    m = re.search(pat, text)
    if not m:
        return text
    return m.group(1) if m.groups() else m.group(0)

def pick_unique(rows, want, rng, desc_col, grouping_pat):
    chosen, seen = [], set()
    pool = rows[:]  # copy
    rng.shuffle(pool)
    for r in pool:
        key = group_key(r.get(desc_col, ""), grouping_pat)
        if key in seen:
            continue
        chosen.append(r)
        seen.add(key)
        if len(chosen) == want:
            break
    return chosen

def write_tsv(path: Path, header, rows, renumber=False, index_col="index"):
    # Ensure header contains index_col if renumbering or if index exists in rows
    header = header[:] if header else []
    if (renumber and index_col not in header) or \
       (not renumber and (rows and index_col in rows[0] and index_col not in header)):
        header = [index_col] + [h for h in header if h != index_col]

    out_rows = []
    if renumber:
        for i, r in enumerate(rows):
            r2 = dict(r)
            r2[index_col] = str(i)
            out_rows.append(r2)
    else:
        out_rows = [dict(r) for r in rows]

    # If header is empty for some reason, infer from first row
    if not header and out_rows:
        header = list(out_rows[0].keys())

    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=header, dialect=csv.excel_tab, extrasaction="ignore")
        writer.writeheader()
        for r in out_rows:
            writer.writerow(r)

def main():
    args = parse_args()
    args.outdir.mkdir(parents=True, exist_ok=True)

    header, rows = read_tsv(args.targets)
    sizes = [int(x) for x in args.sizes.split(",") if x.strip()]
    atac_pat = re.compile(args.atac_pat) if args.atac_pat else None
    chip_pat = re.compile(args.chip_pat) if args.chip_pat else None
    excl_pat = re.compile(args.exclude_pat) if args.exclude_pat else None

    atac_all, chip_all, skipped = classify_rows(rows, args.desc_col, atac_pat, chip_pat, excl_pat)

    maxN = max(sizes)
    if len(atac_all) < maxN or len(chip_all) < maxN:
        raise SystemExit(f"Need at least {maxN} ATAC and {maxN} ChIP; got ATAC={len(atac_all)}, ChIP={len(chip_all)}")

    manifest = {
        "input": str(args.targets), "outdir": str(args.outdir),
        "sizes": sizes, "seed": args.seed, "replicates": args.replicates,
        "counts": {"ATAC": len(atac_all), "ChIP": len(chip_all), "excluded_or_unclassified": len(skipped)},
        "files": []
    }

    for rep in range(args.replicates):
        rng = random.Random(args.seed + rep)

        # Build frozen cumulative orders (respecting grouping)
        atac_order = pick_unique(atac_all, maxN, rng, args.desc_col, args.group_by_regex)
        chip_order = pick_unique(chip_all, maxN, rng, args.desc_col, args.group_by_regex)

        # Save the orders for reproducibility
        rep_suffix = f"_rep{rep+1}" if args.replicates > 1 else ""
        (args.outdir / f"atac_order{rep_suffix}.txt").write_text(
            "\n".join([r[args.desc_col] for r in atac_order]) + "\n"
        )
        (args.outdir / f"chip_order{rep_suffix}.txt").write_text(
            "\n".join([r[args.desc_col] for r in chip_order]) + "\n"
        )

        for n in sizes:
            subset_rows = atac_order[:n] + chip_order[:n]
            out = args.outdir / f"{args.prefix}_{n}{rep_suffix}.txt"
            write_tsv(out, header, subset_rows, renumber=args.renumber_index, index_col="index")
            manifest["files"].append({
                "subset": out.name, "replicate": rep+1, "N_per_class": n,
                "ATAC_count": n, "ChIP_count": n,
                "ATAC_desc": [r[args.desc_col] for r in atac_order[:n]],
                "ChIP_desc": [r[args.desc_col] for r in chip_order[:n]]
            })

    (args.outdir / "manifest.json").write_text(json.dumps(manifest, indent=2))
    print(f"ATAC={len(atac_all)} | ChIP={len(chip_all)} | skipped={len(skipped)}")
    print(f"Wrote {len(manifest['files'])} subset files to {args.outdir}")
    print(f"Orders saved to atac_order*.txt / chip_order*.txt")
    print(f"Manifest: {args.outdir/'manifest.json'}")

if __name__ == "__main__":
    main()

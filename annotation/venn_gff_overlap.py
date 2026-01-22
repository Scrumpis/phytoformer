#!/usr/bin/env python3
"""
FAST Venn-style overlap between two GFF3 files.

What it does
------------
- Parses two GFF3s (A and B) into 0-based, half-open intervals per chromosome.
- Adds an A<->B edge when features overlap on the same chromosome under user-defined criteria:
    * >= --min-overlap-bp bases (after applying --slop-bp expansion)
    * AND overlap/len(A) >= --min-frac-A
    * AND overlap/len(B) >= --min-frac-B
- Uses a Union-Find (DSU) over all A and B features to cluster connected overlaps and
  counts components as A-only, B-only, or both (shared).
  NOTE: "both" ≠ identical start/stop; it means "at least one A overlaps at least one B"
        subject to the thresholds above.

Outputs
-------
  * PNG Venn diagram (transparent fills so the middle region is clearly visible)
  * Optional TSV: one row per overlap cluster with member feature IDs from A and B
  * Console summary

Examples
--------
# Very loose: allow near-misses up to 256 bp and any overlap >= 1 bp
python venn_gff_overlap_v2.py \
  --gffA A.gff --labelA Predicted \
  --gffB B.gff --labelB Targets \
  --slop-bp 256 --min-overlap-bp 1 \
  --out venn.png --out-tsv clusters.tsv

# Reciprocity: require at least 10% of each feature to overlap, plus 128 bp slop
python venn_gff_overlap_v2.py \
  --gffA A.gff --labelA Predicted \
  --gffB B.gff --labelB Targets \
  --slop-bp 128 --min-frac-A 0.10 --min-frac-B 0.10 \
  --out venn.png

# Normalize seqids by stripping a leading 'chr'/'Chr'
python venn_gff_overlap_v2.py \
  --gffA A.gff --gffB B.gff --strip-chr-prefix --out venn.png
"""
import argparse
import re
from dataclasses import dataclass
from typing import List, Dict, Tuple

# Headless backend for HPC
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

# Global font: bold sans (Arial if available)
plt.rcParams["font.weight"] = "bold"
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans", "Liberation Sans", "Nimbus Sans"]

@dataclass
class Feature:
    chrom: str
    start0: int  # 0-based, half-open
    end0:   int
    id:     str

class DSU:
    def __init__(self, n: int):
        self.p = list(range(n))
        self.sz = [1] * n
    def find(self, x: int) -> int:
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x
    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return
        if self.sz[ra] < self.sz[rb]:
            ra, rb = rb, ra
        self.p[rb] = ra
        self.sz[ra] += self.sz[rb]

_attr_kv = re.compile(r"([^=;]+)=([^;]+)")

def parse_gff(path: str, strip_chr_prefix: bool) -> List[Feature]:
    def norm_chrom(c: str) -> str:
        if strip_chr_prefix:
            return re.sub(r'^(chr|Chr|CHR)', '', c.strip())
        return c.strip()

    feats: List[Feature] = []
    with open(path) as fh:
        for line in fh:
            if not line or line.startswith("#"):
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 9:
                continue
            chrom, source, ftype, start, end, score, strand, phase, attrs = parts
            chrom = norm_chrom(chrom)
            try:
                s = int(start) - 1  # GFF 1-based inclusive -> 0-based half-open
                e = int(end)
            except ValueError:
                continue
            # Extract ID if present
            id_val = None
            for m in _attr_kv.finditer(attrs):
                if m.group(1).strip() == "ID":
                    id_val = m.group(2).strip()
                    break
            if id_val is None:
                id_val = f"{chrom}:{s}-{e}"
            feats.append(Feature(chrom, s, e, id_val))
    return feats

def draw_venn(count_left: int, count_both: int, count_right: int,
              label_left: str, label_right: str, out_png: str,
              alpha: float, label_fs: int, count_fs: int) -> None:
    fig, ax = plt.subplots(figsize=(6.5, 5.2), dpi=150)
    ax.set_aspect("equal")

    # Layout
    r = 1.8
    cx_left, cy = -1.2, 0.0
    cx_right = 1.2

    # Transparent fills so overlap shows clearly
    circA = Circle((cx_left,  cy), r, fill=True,  facecolor="#6A5ACD", edgecolor="black",
                   linewidth=2, alpha=alpha, zorder=1)  # purple-ish
    circB = Circle((cx_right, cy), r, fill=True,  facecolor="#2E8B57", edgecolor="black",
                   linewidth=2, alpha=alpha, zorder=1)  # green
    ax.add_patch(circA)
    ax.add_patch(circB)

    # Axes limits with margins
    x_min = min(cx_left - r,  cx_right - r)  - 0.6
    x_max = max(cx_left + r,  cx_right + r)  + 0.6
    y_min = cy - r - 0.9
    y_max = cy + r + 0.9
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)
    ax.axis("off")

    # Labels
    ax.text(cx_left,  y_max - 0.15, label_left,  ha="center", va="top", fontsize=label_fs, color="black", zorder=2)
    ax.text(cx_right, y_max - 0.15, label_right, ha="center", va="top", fontsize=label_fs, color="black", zorder=2)

    # Counts (smaller)
    ax.text(cx_left - 0.35,  cy, str(count_left),  ha="center", va="center", fontsize=count_fs, color="black", zorder=2)
    ax.text(0.0,             cy, str(count_both),  ha="center", va="center", fontsize=count_fs, color="black", zorder=2)
    ax.text(cx_right + 0.35, cy, str(count_right), ha="center", va="center", fontsize=count_fs, color="black", zorder=2)

    fig.savefig(out_png, bbox_inches="tight")
    plt.close(fig)

def main():
    ap = argparse.ArgumentParser(description="FAST bipartite-overlap Venn between two GFF3s")
    ap.add_argument("--gffA", required=True)
    ap.add_argument("--gffB", required=True)
    ap.add_argument("--labelA", default="Set A")
    ap.add_argument("--labelB", default="Set B")

    # Overlap criteria
    ap.add_argument("--min-overlap-bp", type=int, default=1,
                    help="Minimum bp overlap to count as overlapping (applied AFTER --slop-bp expansion).")
    ap.add_argument("--slop-bp", type=int, default=0,
                    help="Expand each interval by this many bp on both sides BEFORE overlap check (captures near misses).")
    ap.add_argument("--min-frac-A", type=float, default=0.0,
                    help="Require overlap/len(A) >= this fraction (0..1).")
    ap.add_argument("--min-frac-B", type=float, default=0.0,
                    help="Require overlap/len(B) >= this fraction (0..1).")
    ap.add_argument("--strip-chr-prefix", action="store_true",
                    help="Normalize seqids by removing a leading 'chr/Chr/CHR' from both files.")

    # Figure styling
    ap.add_argument("--out", required=True, help="Output PNG for Venn diagram")
    ap.add_argument("--alpha", type=float, default=0.12, help="Fill transparency for circles (0=transparent, 1=opaque).")
    ap.add_argument("--label-fontsize", type=int, default=14)
    ap.add_argument("--count-fontsize", type=int, default=12)

    # Optional TSV
    ap.add_argument("--out-tsv", default=None, help="Optional TSV listing clusters with member IDs")
    args = ap.parse_args()

    # Parse
    A = parse_gff(args.gffA, strip_chr_prefix=args.strip_chr_prefix)
    B = parse_gff(args.gffB, strip_chr_prefix=args.strip_chr_prefix)

    na, nb = len(A), len(B)
    dsu = DSU(na + nb)

    # Group by chrom and sort by start
    from collections import defaultdict
    A_by: Dict[str, List[Tuple[int, int, int]]] = defaultdict(list)
    B_by: Dict[str, List[Tuple[int, int, int]]] = defaultdict(list)
    for i, f in enumerate(A):
        A_by[f.chrom].append((i, f.start0, f.end0))
    for j, f in enumerate(B):
        B_by[f.chrom].append((j, f.start0, f.end0))

    all_chroms = set(A_by.keys()) | set(B_by.keys())
    for chrom in all_chroms:
        if chrom in A_by:
            A_by[chrom].sort(key=lambda t: t[1])
        if chrom in B_by:
            B_by[chrom].sort(key=lambda t: t[1])

    minov   = max(0, int(args.min_overlap_bp))
    slop    = max(0, int(args.slop_bp))
    minfA   = max(0.0, float(args.min_frac_A))
    minfB   = max(0.0, float(args.min_frac_B))

    # Two-pointer sweep per chromosome to add A<->B edges
    for chrom in all_chroms:
        Al = A_by.get(chrom, [])
        Bl = B_by.get(chrom, [])
        i = j = 0
        while i < len(Al) and j < len(Bl):
            ai, as0, ae0 = Al[i]
            bj, bs0, be0 = Bl[j]

            # Apply slop for proximity-based overlap
            asS, aeS = as0 - slop, ae0 + slop
            bsS, beS = bs0 - slop, be0 + slop

            # Fast non-overlap checks on slopped intervals
            if aeS <= bsS:
                i += 1
                continue
            if beS <= asS:
                j += 1
                continue

            # Overlap (after slop)
            ov = min(aeS, beS) - max(asS, bsS)
            if ov > 0:
                # Base-pair threshold
                ok_bp = (ov >= minov)
                # Reciprocal fraction thresholds (computed vs ORIGINAL lengths)
                lenA = max(1, ae0 - as0)
                lenB = max(1, be0 - bs0)
                ok_frac = (ov / lenA >= minfA) and (ov / lenB >= minfB)
                if ok_bp and ok_frac:
                    dsu.union(ai, na + bj)

            # Advance the one that ends first (using slopped ends keeps the sweep robust with slop)
            if aeS <= beS:
                i += 1
            else:
                j += 1

    # Tally components
    compA: Dict[int, List[int]] = {}
    compB: Dict[int, List[int]] = {}
    for i in range(na):
        r = dsu.find(i)
        compA.setdefault(r, []).append(i)
    for j in range(nb):
        r = dsu.find(na + j)
        compB.setdefault(r, []).append(j)

    roots = set(compA.keys()) | set(compB.keys())
    a_only = b_only = both = 0

    outfh = None
    if args.out_tsv:
        outfh = open(args.out_tsv, "w")
        print("cluster_id", "type", "A_ids", "B_ids", sep="\t", file=outfh)

    cid = 0
    for r in sorted(roots):
        Aa = compA.get(r, [])
        Bb = compB.get(r, [])
        cid += 1
        if Aa and Bb:
            both += 1
            typ = "both"
        elif Aa:
            a_only += 1
            typ = "A_only"
        else:
            b_only += 1
            typ = "B_only"
        if outfh:
            a_ids = ";".join(A[i].id for i in Aa)
            b_ids = ";".join(B[j].id for j in Bb)
            print(cid, typ, a_ids, b_ids, sep="\t", file=outfh)

    if outfh:
        outfh.close()

    # Draw the diagram
    draw_venn(a_only, both, b_only,
              args.labelA, args.labelB, args.out,
              alpha=args.alpha, label_fs=args.label_fontsize, count_fs=args.count_fontsize)

    # Console summary
    print(f"A total features: {na}")
    print(f"B total features: {nb}")
    print(f"Components: A-only={a_only}, B-only={b_only}, both={both}")
    if args.out_tsv:
        print(f"Wrote clusters TSV: {args.out_tsv}")
    print(f"Wrote Venn PNG: {args.out}")

if __name__ == "__main__":
    main()

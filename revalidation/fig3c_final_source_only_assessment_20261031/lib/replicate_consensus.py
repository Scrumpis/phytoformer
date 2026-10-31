#!/usr/bin/env python3
"""Reciprocal-overlap consensus for independent replicate MACS peak files."""
from __future__ import annotations
import argparse
import csv
import statistics
from pathlib import Path


def read_peaks(path: Path):
    rows = []
    with path.open() as fh:
        for line in fh:
            if not line.strip() or line.startswith("#"):
                continue
            f = line.rstrip("\n").split("\t")
            if len(f) < 3:
                continue
            start, end = int(f[1]), int(f[2])
            if start < 0 or end <= start:
                raise ValueError(f"invalid MACS interval in {path}: {line.rstrip()}")
            score = f[6] if len(f) > 6 else (f[4] if len(f) > 4 else ".")
            rows.append((f[0], start, end, score))
    return sorted(rows, key=lambda x: (x[0], x[1], x[2]))


def reciprocal_pairs(a, b, fraction=0.5):
    by_chrom = {}
    for j, y in enumerate(b):
        by_chrom.setdefault(y[0], []).append((j,y))
    adjacency=[]
    for x in a:
        found=[]
        for j,y in by_chrom.get(x[0], ()):
            if y[1] >= x[2]: break
            ov=min(x[2],y[2])-max(x[1],y[1])
            if ov>0 and ov/(x[2]-x[1])>=fraction and ov/(y[2]-y[1])>=fraction:
                found.append(j)
        adjacency.append(found)
    owner={}
    def augment(i,seen):
        for j in adjacency[i]:
            if j in seen: continue
            seen.add(j)
            if j not in owner or augment(owner[j],seen):
                owner[j]=i;return True
        return False
    for i in sorted(range(len(a)),key=lambda q:(len(adjacency[q]),q)):
        augment(i,set())
    pairs=[]
    for j,i in owner.items():
        x,y=a[i],b[j];ov=min(x[2],y[2])-max(x[1],y[1])
        pairs.append((x,y,max(x[1],y[1]),min(x[2],y[2]),ov))
    return sorted(pairs,key=lambda z:(z[0][0],z[2],z[3]))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--calls", required=True, type=Path)
    p.add_argument("--outdir", required=True, type=Path)
    p.add_argument("--fraction", type=float, default=0.5)
    a = p.parse_args()
    summary=[]
    for assay, ids, ext in (("H3K4me3", ("SRR1162929", "SRR1162930"), "narrowPeak"),
                            ("H3K27me3", ("SRR1162931", "SRR1162932"), "broadPeak")):
        paths = [a.calls / f"{assay}.{run}_peaks.{ext}" for run in ids]
        peaks = [read_peaks(x) for x in paths]
        pairs = reciprocal_pairs(peaks[0], peaks[1], a.fraction)
        output = a.outdir / f"{assay}.replicate_concordant_core.bed"
        with output.open("w") as out:
            out.write("# BED6+; intersection core of replicate-specific read-backed IP-vs-input MACS3 calls\n")
            out.write("# reciprocal_overlap_fraction_min=" + str(a.fraction) + "\n")
            out.write("#chrom\tstart\tend\tname\tscore\tstrand\trep1_start\trep1_end\trep2_start\trep2_end\toverlap_bp\n")
            for i, (x, y, start, end, ov) in enumerate(pairs, 1):
                out.write(f"{x[0]}\t{start}\t{end}\t{assay}_replicate_core_{i}\t0\t.\t{x[1]}\t{x[2]}\t{y[1]}\t{y[2]}\t{ov}\n")
        print(f"{assay}\trep1={len(peaks[0])}\trep2={len(peaks[1])}\treciprocal_pairs={len(pairs)}")
        summary.append({"mark":assay,"replicate1_calls":len(peaks[0]),"replicate2_calls":len(peaks[1]),
            "one_to_one_reciprocal_50pct_pairs":len(pairs),
            "fraction_rep1_with_pair":len(pairs)/len(peaks[0]) if peaks[0] else 0,
            "fraction_rep2_with_pair":len(pairs)/len(peaks[1]) if peaks[1] else 0,
            "median_start_displacement_bp":statistics.median([abs(x[0][1]-x[1][1]) for x in pairs]) if pairs else "NA",
            "median_end_displacement_bp":statistics.median([abs(x[0][2]-x[1][2]) for x in pairs]) if pairs else "NA",
            "median_reciprocal_overlap_bp":statistics.median([x[4] for x in pairs]) if pairs else "NA",
            "replicate_rule":"one-to-one maximum-cardinality pair; >=50% overlap of each interval"})
    with (a.outdir/"replicate_concordance_summary.tsv").open("w",newline="") as fh:
        writer=csv.DictWriter(fh,fieldnames=list(summary[0]),delimiter="\t");writer.writeheader();writer.writerows(summary)


if __name__ == "__main__":
    main()

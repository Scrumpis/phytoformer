#!/usr/bin/env python3
"""
bw2cre.py — Predicted bigWig → CRE GFF3 (assay-aware, fixed-bin lattice)

What’s new in this version
--------------------------
- Enforces a fixed genomic bin lattice (default 128 bp) for ANY input bigWig.
  Uses pyBigWig.stats(nBins=...) when available (fast) and falls back to interval
  aggregation to compute per-bin means. This makes "true" and "pred" tracks align.

- Two output modes:
  * --mode summits : one feature per local maximum (with width expansion)
  * --mode region  : one feature per contiguous above-threshold region (keeps top summit)

- Optional outputs (off by default because of I/O):
  * --emit-bedgraph   : normalized z per bin (bedGraph)
  * --emit-bin-bed    : per-bin labels (0/1)

Examples
--------
ATAC → single GFF:
  python bw2cre.py --bigwig pred.ATAC.bw --assay atac \
    --track-label Atha_ATAC --out-gff Atha_ATAC.gff3

H3K27ac (broad) → collapsed regions on a 128-bp lattice:
  python bw2cre.py --bigwig true.H3K27ac.bw --assay chip --antibody H3K27ac \
    --mode region --out-gff true_H3K27ac.region.gff3

Dependencies
------------
  pip install numpy pyBigWig
"""
import argparse
import math
import os
from typing import List, Tuple, Optional

try:
    import numpy as np
except Exception as e:
    raise SystemExit("NumPy is required: pip install numpy") from e

try:
    import pyBigWig  # type: ignore
except Exception as e:
    raise SystemExit("pyBigWig is required: pip install pyBigWig") from e


# ------------------------------
# Fixed-bin reading
# ------------------------------

def read_bw_as_bins(
    bw: "pyBigWig.pyBigWig",
    chrom: str,
    chrom_len: int,
    bin_size: int,
    fill_missing: float = 0.0,
) -> np.ndarray:
    """
    Return per-bin mean signal across a fixed lattice of size `bin_size`.

    Prefers bw.stats(chrom, 0, chrom_len, nBins=..., type='mean') for speed.
    Falls back to explicit interval aggregation if stats is unavailable/inexact.

    Output length = ceil(chrom_len / bin_size).
    """
    n_bins = (chrom_len + bin_size - 1) // bin_size
    # Fast path via stats()
    try:
        vals = bw.stats(chrom, 0, chrom_len, nBins=n_bins, type="mean")
        if vals is not None and len(vals) == n_bins:
            arr = np.empty(n_bins, dtype=np.float32)
            for i, v in enumerate(vals):
                if v is None or (isinstance(v, float) and (np.isnan(v) or np.isinf(v))):
                    arr[i] = fill_missing
                else:
                    arr[i] = float(v)
            return arr
    except Exception:
        pass

    # Fallback: aggregate intervals to means per bin
    try:
        ivals = bw.intervals(chrom, 0, chrom_len)
    except Exception:
        try:
            ivals = bw.intervals(chrom)
        except Exception:
            ivals = None

    sums = np.zeros(n_bins, dtype=np.float64)
    counts = np.zeros(n_bins, dtype=np.int64)

    if ivals:
        for s, e, v in ivals:  # s,e: 0-based half-open
            if v is None:
                continue
            if e <= 0 or s >= chrom_len:
                continue
            s = max(0, int(s)); e = min(chrom_len, int(e))
            if s >= e:
                continue
            val = float(v)
            b0 = s // bin_size
            b1 = (e - 1) // bin_size
            if b0 == b1:
                span = e - s
                sums[b0] += val * span
                counts[b0] += span
            else:
                # left partial
                left_end = (b0 + 1) * bin_size
                sums[b0] += val * (left_end - s)
                counts[b0] += (left_end - s)
                # middle full bins
                for b in range(b0 + 1, b1):
                    sums[b] += val * bin_size
                    counts[b] += bin_size
                # right partial
                right_start = b1 * bin_size
                sums[b1] += val * (e - right_start)
                counts[b1] += (e - right_start)

    with np.errstate(invalid="ignore", divide="ignore"):
        arr = np.where(counts > 0, sums / counts, fill_missing).astype(np.float32)
    return arr


# ------------------------------
# Peak calling helpers
# ------------------------------

def gaussian_kernel1d(sigma_bins: float, radius: Optional[int] = None) -> np.ndarray:
    """Create a discrete 1D Gaussian kernel (L1-normalized)."""
    if sigma_bins <= 0:
        return np.array([1.0], dtype=np.float32)
    if radius is None:
        radius = max(1, int(round(3 * sigma_bins)))  # ~99.7% mass within 3σ
    x = np.arange(-radius, radius + 1, dtype=np.float32)
    k = np.exp(-(x ** 2) / (2 * (sigma_bins ** 2)))
    k /= np.sum(k)
    return k.astype(np.float32)


def smooth_signal(arr: np.ndarray, sigma_bins: float) -> np.ndarray:
    if sigma_bins <= 0:
        return arr.astype(np.float32, copy=False)
    k = gaussian_kernel1d(sigma_bins)
    pad = len(k) // 2
    if pad > 0:
        left = arr[:pad][::-1]
        right = arr[-pad:][::-1]
        padded = np.concatenate([left, arr, right]).astype(np.float32)
    else:
        padded = arr.astype(np.float32)
    conv = np.convolve(padded, k, mode="same")
    if pad > 0:
        conv = conv[pad:-pad]
    return conv.astype(np.float32)


def zscore_per_chrom(arr: np.ndarray) -> Tuple[np.ndarray, float, float]:
    finite = np.isfinite(arr)
    if not np.any(finite):
        return np.zeros_like(arr, dtype=np.float32), 0.0, 1.0
    mu = float(np.mean(arr[finite]))
    sd = float(np.std(arr[finite]))
    if sd < 1e-8:
        sd = 1.0
    z = (arr - mu) / sd
    return z.astype(np.float32), mu, sd


def greedy_peak_pick(z: np.ndarray, min_z: float, min_dist_bins: int,
                     max_peaks: Optional[int] = None) -> List[int]:
    """Pick peak indices greedily by height with a minimum bin distance."""
    cands = np.where((z[1:-1] >= z[:-2]) & (z[1:-1] > z[2:]) & (z[1:-1] >= min_z))[0] + 1
    if cands.size == 0:
        return []
    order = np.argsort(z[cands])[::-1]
    chosen: List[int] = []
    taken = np.zeros_like(z, dtype=bool)
    for oi in order:
        idx = cands[oi]
        if taken[idx]:
            continue
        chosen.append(idx)
        L = max(0, idx - min_dist_bins)
        R = min(len(z), idx + min_dist_bins + 1)
        taken[L:R] = True
        if max_peaks is not None and len(chosen) >= max_peaks:
            break
    chosen.sort()
    return chosen


def width_by_threshold(z: np.ndarray, peak_idx: int, min_z: float, frac: float = 0.5) -> Tuple[int, int]:
    """Expand from peak until z falls below max(min_z, frac * z_peak)."""
    thr = max(min_z, float(z[peak_idx]) * frac)
    L = peak_idx
    while L > 0 and z[L] >= thr:
        L -= 1
    R = peak_idx
    N = len(z)
    while R < N - 1 and z[R] >= thr:
        R += 1
    return L, R + 1  # half-open


def infer_defaults(assay: str, antibody: Optional[str]) -> Tuple[float, int, float]:
    """Return (min_z, min_dist_bp, sigma_bins) defaults based on assay/antibody."""
    if assay == "atac":
        return 1.5, 200, 1.0  # TF-like narrow accessibility
    ab = (antibody or "").upper()
    broad_marks = {"H3K27AC", "H3K4ME1", "H3K36ME3", "H3K27ME3", "H3K9ME3"}
    if any(m in ab for m in broad_marks):
        return 1.8, 600, 2.0  # broader peaks
    return 2.0, 200, 1.0


def feature_type_for(assay: str, antibody: Optional[str]) -> str:
    if assay == "atac":
        return "open_chromatin_region"
    ab = (antibody or "").upper()
    if ab.startswith("H2") or ab.startswith("H3") or "AC" in ab or "ME" in ab:
        return "histone_modification_site"
    return "protein_binding_site"


def write_gff3_header(outfh, source: str):
    outfh.write("##gff-version 3\n")
    outfh.write(f"##source-version {source} 1.2\n")


def gff3_row(seqid: str, source: str, ftype: str, start: int, end: int, score: float,
             strand: str, attrs: dict) -> str:
    # GFF is 1-based inclusive; convert from 0-based half-open
    gff_start = start + 1
    gff_end = end
    score_str = "." if (score is None or math.isnan(score)) else f"{score:.3f}"
    parts = []
    for k, v in attrs.items():
        if v is None:
            continue
        s = str(v).replace(" ", "_")
        parts.append(f"{k}={s}")
    attr_str = ";".join(parts) if parts else "."
    return f"{seqid}\t{source}\t{ftype}\t{gff_start}\t{gff_end}\t{score_str}\t{strand}\t.\t{attr_str}\n"


def find_regions_bool(mask: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Return start/end bin indices (half-open) for contiguous True runs in a boolean mask."""
    if mask.size == 0:
        return np.array([], dtype=np.int64), np.array([], dtype=np.int64)
    m = mask.astype(np.int8)
    dm = np.diff(np.concatenate(([0], m, [0])))
    starts = np.flatnonzero(dm == 1)
    ends = np.flatnonzero(dm == -1)
    return starts, ends


# ------------------------------
# Main
# ------------------------------

def main():
    p = argparse.ArgumentParser(description="bigWig → CRE GFF3 on a fixed-bin lattice (assay-aware)")
    p.add_argument("--bigwig", required=True, help="Input bigWig of predicted/true signal")
    p.add_argument("--assay", required=True, choices=["atac", "chip"], help="Assay type for this track")
    p.add_argument("--antibody", default=None, help="ChIP antibody/mark (e.g., H2AZ, H3K27ac)")
    p.add_argument("--track-label", default=None, help="Label for Name/ID attributes")
    p.add_argument("--bin-size", type=int, default=128, help="Bin size (bp) of the lattice")
    p.add_argument("--fill-missing", type=float, default=0.0, help="Value to fill bins with no BW coverage")
    p.add_argument("--min-z", type=float, default=None, help="Override z threshold")
    p.add_argument("--min-dist-bp", type=int, default=None, help="Override min peak spacing (bp)")
    p.add_argument("--sigma-bins", type=float, default=None, help="Smoothing sigma (in bins)")
    p.add_argument("--frac-height", type=float, default=0.5, help="Width threshold as fraction of summit z")
    p.add_argument("--mode", choices=["summits", "region"], default="summits", help="Output mode")
    p.add_argument("--max-peaks-per-chrom", type=int, default=None, help="Cap peaks in summits mode")
    p.add_argument("--source", default="bw2cre", help="GFF3 source field")
    p.add_argument("--out-gff", required=True, help="Output GFF3 path")
    p.add_argument("--emit-bedgraph", default=None, help="Write normalized z-score bedGraph (optional)")
    p.add_argument("--emit-bin-bed", default=None, help="Write per-bin 0/1 labels (optional)")
    p.add_argument("--id-prefix", default="peak", help="ID prefix")
    args = p.parse_args()

    # Defaults based on assay/antibody
    d_min_z, d_min_dist_bp, d_sigma = infer_defaults(args.assay, args.antibody)
    min_z = args.min_z if args.min_z is not None else d_min_z
    min_dist_bp = args.min_dist_bp if args.min_dist_bp is not None else d_min_dist_bp
    sigma_bins = args.sigma_bins if args.sigma_bins is not None else d_sigma

    # Open bigWig
    bw = pyBigWig.open(args.bigwig)
    chroms = [(c, int(l)) for c, l in bw.chroms().items()]

    # Prepare outputs
    out_dir = os.path.dirname(args.out_gff) or "."
    os.makedirs(out_dir, exist_ok=True)
    gff = open(args.out_gff, "w")
    write_gff3_header(gff, args.source)

    bg = open(args.emit_bedgraph, "w") if args.emit_bedgraph else None
    bin_bed = open(args.emit_bin_bed, "w") if args.emit_bin_bed else None

    ftype = feature_type_for(args.assay, args.antibody)
    label = args.track_label or os.path.basename(args.bigwig).rsplit(".", 1)[0]
    id_prefix = args.id_prefix

    min_dist_bins = max(1, int(round(min_dist_bp / max(1, args.bin_size))))
    peak_count_global = 0

    for chrom, length in chroms:
        # Read and re-bin to the fixed lattice
        vals = read_bw_as_bins(bw, chrom, length, args.bin_size, fill_missing=args.fill_missing)
        if vals.size == 0:
            continue

        sm = smooth_signal(vals, sigma_bins)
        z, mu, sd = zscore_per_chrom(sm)

        # Optional outputs
        if bg:
            step = args.bin_size
            for i in range(len(z)):
                s = i * step
                e = min(length, (i + 1) * step)
                bg.write(f"{chrom}\t{s}\t{e}\t{z[i]:.6f}\n")

        if bin_bed:
            step = args.bin_size
            for i in range(len(z)):
                s = i * step
                e = min(length, (i + 1) * step)
                lbl = 1 if z[i] >= min_z else 0
                bin_bed.write(f"{chrom}\t{s}\t{e}\t{label}\t{lbl}\t.\n")

        if args.mode == "region":
            # One feature per contiguous run above min_z; summit = top bin within region
            mask = z >= min_z
            starts, ends = find_regions_bool(mask)
            for Lbin, Rbin in zip(starts, ends):
                region = z[Lbin:Rbin]
                if region.size == 0:
                    continue
                rel_idx = int(np.argmax(region))
                pidx = Lbin + rel_idx
                start = Lbin * args.bin_size
                end = min(length, Rbin * args.bin_size)
                summit_bp = pidx * args.bin_size + args.bin_size // 2
                peak_count_global += 1
                attrs = {
                    "ID": f"{id_prefix}:{label}:{peak_count_global:06d}",
                    "Name": f"{label}_region_{peak_count_global:06d}",
                    "assay": args.assay,
                    "antibody": args.antibody if args.antibody else "NA",
                    "bin": args.bin_size,
                    "sigma_bins": sigma_bins,
                    "min_z": min_z,
                    "min_dist_bp": min_dist_bp,
                    "summit": summit_bp,
                    "label": label,
                }
                score = float(z[pidx])
                gff.write(gff3_row(chrom, args.source, ftype, start, end, score, ".", attrs))
        else:
            # One feature per local maximum
            peak_idxs = greedy_peak_pick(z, min_z=min_z, min_dist_bins=min_dist_bins,
                                         max_peaks=args.max_peaks_per_chrom)
            for pidx in peak_idxs:
                Lbin, Rbin = width_by_threshold(z, pidx, min_z=min_z, frac=args.frac_height)
                start = Lbin * args.bin_size
                end = min(length, Rbin * args.bin_size)
                summit_bp = pidx * args.bin_size + args.bin_size // 2
                peak_count_global += 1
                attrs = {
                    "ID": f"{id_prefix}:{label}:{peak_count_global:06d}",
                    "Name": f"{label}_peak_{peak_count_global:06d}",
                    "assay": args.assay,
                    "antibody": args.antibody if args.antibody else "NA",
                    "bin": args.bin_size,
                    "sigma_bins": sigma_bins,
                    "min_z": min_z,
                    "min_dist_bp": min_dist_bp,
                    "summit": summit_bp,
                    "label": label,
                }
                score = float(z[pidx])
                gff.write(gff3_row(chrom, args.source, ftype, start, end, score, ".", attrs))

    gff.close()
    if bg:
        bg.close()
    if bin_bed:
        bin_bed.close()
    bw.close()

    print(f"Wrote GFF3: {args.out_gff}")
    if args.emit_bedgraph:
        print(f"Wrote normalized bedGraph: {args.emit_bedgraph}")
    if args.emit_bin_bed:
        print(f"Wrote per-bin BED labels: {args.emit_bin_bed}")


if __name__ == "__main__":
    main()

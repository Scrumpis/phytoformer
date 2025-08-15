#!/usr/bin/env python3
"""
tfr_qc.py — quick consistency check for Basenji/Enformer TFRecords

- Reports per-file (bins, tracks) inferred from the 'target' feature
- Verifies all files share the same bin count
- Compares to statistics.json if present (uses it to infer tracks unless --tracks given)
- Exits 0 if consistent, 1 if inconsistent or unreadable
"""

import argparse, json, os, sys, glob
import numpy as np
from tfrecord.torch.dataset import TFRecordDataset as TFDS

DESC = {"sequence": "byte", "target": "byte"}

def find_stats_for_tfr(tfr_path: str):
    """Look for statistics.json at <out_dir>/statistics.json, where tfrs live in <out_dir>/tfrecords/."""
    tfr_dir = os.path.dirname(os.path.abspath(tfr_path))
    out_dir = os.path.abspath(os.path.join(tfr_dir, os.pardir))
    stats_path = os.path.join(out_dir, "statistics.json")
    if os.path.isfile(stats_path):
        try:
            with open(stats_path) as f:
                return json.load(f), stats_path
        except Exception:
            return None, None
    return None, None

def peek_one(path: str):
    ds = TFDS(path, index_path=None, description=DESC, compression_type="gzip")
    ex = next(iter(ds))
    arr = np.frombuffer(ex["target"], dtype=np.float32)
    return int(arr.size)

def main():
    ap = argparse.ArgumentParser(description="QC TFRecords: check (bins, tracks) consistency.")
    ap.add_argument("--dir", help="Directory containing .tfr files (rec: the 'tfrecords' dir).")
    ap.add_argument("--glob", default="*.tfr", help="Glob pattern within --dir (default: *.tfr).")
    ap.add_argument("--tracks", type=int, default=None, help="Expected number of tracks (overrides statistics.json).")
    ap.add_argument("--maxfiles", type=int, default=10**9, help="Limit number of files to scan (default: all).")
    args = ap.parse_args()

    files = []
    if args.dir:
        files = sorted(glob.glob(os.path.join(args.dir, args.glob)))
    else:
        ap.error("Please supply --dir pointing to the TFRecords directory.")

    if not files:
        print("[ERROR] No .tfr files found.", file=sys.stderr)
        sys.exit(1)

    # Try to infer tracks from statistics.json unless user specified --tracks
    stats, stats_path = find_stats_for_tfr(files[0])
    inferred_tracks = None
    if args.tracks is not None:
        inferred_tracks = int(args.tracks)
        print(f"[INFO] Using --tracks={inferred_tracks}")
    elif stats and "num_targets" in stats:
        inferred_tracks = int(stats["num_targets"])
        print(f"[INFO] Using tracks from {stats_path}: {inferred_tracks}")
    else:
        print("[ERROR] Could not infer tracks. Pass --tracks or ensure statistics.json is present.", file=sys.stderr)
        sys.exit(1)

    # Optional: compare intended bins from statistics.json to what we measure
    intended_bins = None
    if stats and all(k in stats for k in ("target_length", "pool_width")):
        intended_bins = int(stats["target_length"])
        print(f"[INFO] statistics.json reports target_length={intended_bins} bins, pool_width={stats['pool_width']}")

    bins_set = set()
    bad = []
    scanned = 0

    for p in files:
        if scanned >= args.maxfiles:
            break
        try:
            total = peek_one(p)
        except Exception as e:
            bad.append((p, f"read error: {repr(e)}"))
            continue

        if total % inferred_tracks != 0:
            bad.append((p, f"target_len={total} not divisible by tracks={inferred_tracks}"))
            continue

        bins = total // inferred_tracks
        bins_set.add(bins)
        print(f"[CHECK] {p} -> bins={bins}, tracks={inferred_tracks}, total={total}")
        scanned += 1

    if bad:
        print("\n[FAIL] Some TFRecords are invalid for tracks={}:".format(inferred_tracks), file=sys.stderr)
        for p, msg in bad:
            print(f"  - {p}: {msg}", file=sys.stderr)
        sys.exit(1)

    print(f"\n[SUMMARY] Unique bin counts observed: {sorted(bins_set)}")
    if len(bins_set) > 1:
        print("[FAIL] Mixed bin counts detected across files.", file=sys.stderr)
        sys.exit(1)

    only_bins = next(iter(bins_set))
    if intended_bins is not None and only_bins != intended_bins:
        print(f"[WARN] Observed bins={only_bins} differ from statistics.json target_length={intended_bins}", file=sys.stderr)

    print("[OK] TFRecords look consistent.")
    sys.exit(0)

if __name__ == "__main__":
    main()

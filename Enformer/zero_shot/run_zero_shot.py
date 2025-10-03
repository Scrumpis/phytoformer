#!/usr/bin/env python3
# run_zero_shot.py  (fixed: monotonic writes + correct fine-tuned call + always-close writers)
import os, csv, sys, re, argparse
from typing import Dict, List, Tuple

import numpy as np
import torch

try:
    import pandas as pd
except Exception:
    pd = None

try:
    import pyBigWig
except Exception as e:
    raise SystemExit("pyBigWig is required. pip install pyBigWig") from e

try:
    from enformer_pytorch import from_pretrained
    from enformer_pytorch.finetune import HeadAdapterWrapper
except Exception as e:
    raise SystemExit("enformer-pytorch is required. pip install enformer-pytorch") from e


def get_args():
    p = argparse.ArgumentParser(description="Zero-shot predictions to per-track bigWigs (fine-tuned or base Enformer).")
    p.add_argument("--targets", required=True, help="Basenji-style targets list (TSV/CSV with header).")
    p.add_argument("--fasta", required=True, help="Genome FASTA.")
    p.add_argument("--outdir", default="run_zero_shot_out", help="Output directory.")
    p.add_argument("--checkpoint", default="", help="Fine-tuned HeadAdapterWrapper .pth (enables fine-tuned mode).")
    p.add_argument("--use-base-enformer", action="store_true",
                   help="Use Enformer’s pretrained human/mouse heads (zero-shot base mode).")
    p.add_argument("--base-head", choices=["human","mouse"], default="human",
                   help="Which pretrained head to use in base mode (ignored in fine-tuned mode).")
    p.add_argument("--base-map", default="",
                   help="Optional TSV for base mode with columns: index,base_channel[,base_head].")
    p.add_argument("--num-tracks", type=int, default=0,
                   help="Override track count (fine-tuned mode only; otherwise inferred from targets).")
    p.add_argument("--genome-id", type=str, default=None,
                   help="Override 'genome' column in output preds_list.tsv (e.g., '3').")
    p.add_argument("--device", type=str, default="cuda" if torch.cuda.is_available() else "cpu")
    p.add_argument("--bin", type=int, default=128, help="Bin size in bp (Enformer outputs at 128bp).")
    p.add_argument("--sequence-length", type=int, default=196_608, help="Input seq length.")
    p.add_argument("--target-bins", type=int, default=896, help="Output bins per forward pass.")
    p.add_argument("--stride-bins", type=int, default=896,
                   help="Stride in output bins between windows. Default 896 (non-overlap).")
    p.add_argument("--min-chrom-len", type=int, default=5_000, help="Skip contigs shorter than this.")
    p.add_argument("--dtype", choices=["auto","fp16","bf16","fp32"], default="auto",
                   help="Inference dtype (auto->fp16 on CUDA).")
    p.add_argument("--batch-windows", type=int, default=1, help="Windows per batch.")
    return p.parse_args()


# --- FASTA helpers (simple streaming) ---
def fasta_iter(fa_path: str):
    chrom = None
    buf = []
    with open(fa_path, "r") as f:
        for ln in f:
            if ln.startswith(">"):
                if chrom is not None:
                    yield chrom, "".join(buf).upper()
                chrom = ln[1:].strip().split()[0]
                buf = []
            else:
                s = ln.strip()
                if s:
                    buf.append(s)
        if chrom is not None:
            yield chrom, "".join(buf).upper()

def fasta_chrom_sizes(fa_path: str) -> Dict[str,int]:
    return {c: len(s) for c,s in fasta_iter(fa_path)}

# --- one-hot ---
BASE_TO_IDX = {"A":0, "C":1, "G":2, "T":3}
def one_hot_encode(seq: str) -> torch.Tensor:
    arr = np.zeros((len(seq),4), dtype=np.float32)
    for i,ch in enumerate(seq):
        k = BASE_TO_IDX.get(ch, -1)
        if k >= 0:
            arr[i,k] = 1.0
    return torch.from_numpy(arr)

# --- misc ---
def sanitize_identifier(s: str) -> str:
    s = re.sub(r"[^\w\-\.]+", "_", str(s).strip())
    return s[:200]

def open_bw_writers(outdir: str, chrom_sizes: Dict[str, int], track_rows: List[Dict], bin_size: int):
    os.makedirs(os.path.join(outdir, "predictions"), exist_ok=True)
    header = list(chrom_sizes.items())
    writers = {}
    last_written = {}  # track_idx -> { chrom -> last_start }
    for r in track_rows:
        idx = int(r["index"])
        ident = sanitize_identifier(r["identifier"])
        path = os.path.join(outdir, "predictions", f"{ident}.pred.bin{bin_size}.bw")
        bw = pyBigWig.open(path, "w")
        bw.addHeader(header)
        writers[idx] = bw
        last_written[idx] = {}
        r["_out_path"] = path
    return writers, last_written

def write_window_to_bws(
    chrom: str,
    cen_start_bp: int,
    bin_bp: int,
    pred_bins_by_track: torch.Tensor,  # (TBINS, Nsel) on CPU
    writers: Dict[int, "pyBigWig.pyBigWig"],
    chrom_len: int,
    index_order: List[int],
    last_written: Dict[int, Dict[str, int]],  # stores LAST END per (track, chrom)
    warn_label: str = ""
):
    """
    Append bins to per-track bigWigs, enforcing monotonic, non-overlapping writes.

    We require: next_start >= last_end (not just > last_start).
    """
    tb, nt = pred_bins_by_track.shape
    starts = np.arange(tb, dtype=np.int64) * bin_bp + cen_start_bp
    ends   = np.minimum(starts + bin_bp, chrom_len)

    # bins that are within chromosome (pyBigWig also rejects out-of-bounds)
    base_mask = starts < chrom_len
    if not np.any(base_mask):
        return

    vals = pred_bins_by_track.numpy().astype(np.float64, copy=False)

    for j, targ_idx in enumerate(index_order):
        w = writers.get(int(targ_idx))
        if w is None:
            continue

        # default "no prior" -> allow everything
        last_end = int(last_written[int(targ_idx)].get(chrom, -1))

        # Enforce strict non-overlap: start >= last_end
        mask = base_mask & (starts >= last_end)
        if not np.any(mask):
            continue

        ss = starts[mask]
        ee = ends[mask]
        vv = vals[mask, j]

        try:
            w.addEntries([chrom] * len(ss), ss.tolist(), ends=ee.tolist(), values=vv.tolist())
        except RuntimeError as e:
            msg = (
                f"[ERR] addEntries failed (chrom={chrom}, track_idx={targ_idx}, "
                f"last_end={last_end}, first_new={int(ss[0])}, n_bins={len(ss)})"
            )
            raise RuntimeError(msg) from e

        # Store the last END we successfully wrote for this (track, chrom)
        last_written[int(targ_idx)][chrom] = int(ee[-1])

        # Optional visibility: how many bins we dropped from this window due to overlap
        dropped = int(base_mask.sum() - mask.sum())
        if dropped > 0 and warn_label:
            # (Logs per track; if too chatty, gate on a single index like before.)
            print(f"[WARN] Dropped {dropped} duplicate/overlapping bins for track {targ_idx} on {chrom} {warn_label}")

# --- base-mode channel selection ---
def load_base_map(path: str) -> Dict[int, Tuple[str,int]]:
    out = {}
    if not path:
        return out
    with open(path, "r") as f:
        reader = csv.DictReader(f, delimiter="\t")
        if reader.fieldnames is None:
            f.seek(0); reader = csv.DictReader(f)
        for r in reader:
            idx = int(r["index"])
            ch  = int(r["base_channel"])
            head = str(r.get("base_head","")).strip().lower()
            if head not in {"human","mouse",""}:
                raise SystemExit(f"[ERR] base_map has invalid base_head for index {idx}: {head}")
            out[idx] = (head, ch)
    return out

def select_head_tensor(base_out, want: str, tbins_expected: int):
    human = mouse = None
    if isinstance(base_out, dict):
        human = base_out.get("human", None)
        mouse = base_out.get("mouse", None)
    elif isinstance(base_out, (list, tuple)) and len(base_out) >= 2:
        human, mouse = base_out[0], base_out[1]
    else:
        human = base_out

    tensor = human if want == "human" else mouse
    if tensor is None:
        raise RuntimeError(f"Base head '{want}' not available from model output.")
    if tensor.dim() != 3:
        raise RuntimeError(f"Unexpected base head tensor shape: {tuple(tensor.shape)}")

    B, D1, D2 = tensor.shape
    # Expect TBINS on either axis 1 or 2
    if D1 == tbins_expected and D2 != tbins_expected:
        return tensor  # already (B, TBINS, C)
    if D2 == tbins_expected and D1 != tbins_expected:
        return tensor.transpose(1, 2)  # (B, TBINS, C)

    # Fallback: prefer putting the smaller dim as TBINS
    return tensor if D1 < D2 else tensor.transpose(1, 2)

# --- model loading ---
def load_model_finetuned(num_tracks: int, checkpoint: str, device: torch.device):
    print("[INFO] Loading Enformer backbone (fine-tuned mode)...")
    enformer = from_pretrained("EleutherAI/enformer-official-rough")
    model = HeadAdapterWrapper(enformer=enformer, num_tracks=num_tracks, post_transformer_embed=False).to(device)
    if not checkpoint:
        raise SystemExit("[ERR] --checkpoint is required for fine-tuned mode.")
    sd = torch.load(checkpoint, map_location=device)
    if isinstance(sd, dict) and "state_dict" in sd:
        sd = sd["state_dict"]
    missing, unexpected = model.load_state_dict(sd, strict=False)
    print(f"[INFO] Loaded checkpoint (missing={len(missing)}, unexpected={len(unexpected)}).")
    model.eval()
    return model

def load_model_base(device: torch.device):
    print("[INFO] Loading base Enformer (pretrained human/mouse heads)...")
    model = from_pretrained("EleutherAI/enformer-official-rough").to(device)
    model.eval()
    return model

def main():
    args = get_args()
    device = torch.device(args.device)

    BIN = int(args.bin)
    SEQ = int(args.sequence_length)
    TBINS = int(args.target_bins)
    STRIDE_BINS = int(args.stride_bins)
    STRIDE_BP = STRIDE_BINS * BIN
    TARGET_SPAN_BP = TBINS * BIN
    OFFSET_BP = (SEQ - TARGET_SPAN_BP) // 2
    assert OFFSET_BP >= 0, "sequence_length must be >= target_bins * bin"

    # dtype policy
    amp_dtype = None
    if args.dtype == "auto":
        amp_dtype = torch.float16 if (device.type == "cuda") else None
    elif args.dtype == "fp16":
        amp_dtype = torch.float16
    elif args.dtype == "bf16":
        amp_dtype = torch.bfloat16
    elif args.dtype == "fp32":
        amp_dtype = None

    # --- read targets.txt ---
    print("[INFO] Reading targets:", args.targets)
    if pd is not None:
        df = pd.read_csv(args.targets, sep=None, engine="python")
        cols = {str(c).lower(): c for c in df.columns}
        def col(name, fallback=None): return cols.get(name.lower(), fallback)
        rows = []
        for _, r in df.iterrows():
            rows.append({
                "index": int(r[col("index", df.columns[0])]),
                "genome": (str(args.genome_id) if args.genome_id is not None else str(r.get(col("genome"), ""))),
                "identifier": str(r.get(col("identifier", df.columns[0]))),
                "file": str(r.get(col("file", df.columns[0]))),
                "sum_stat": (str(r.get(col("sum_stat","mean"))).strip().lower() if not pd.isna(r.get(col("sum_stat","mean"))) else "mean"),
                "description": str(r.get(col("description",""))) if col("description") in df.columns else "",
            })
    else:
        with open(args.targets, "r", newline="") as f:
            sample = f.read(4096)
        dialect = csv.Sniffer().sniff(sample, delimiters="\t,;")
        with open(args.targets, "r", newline="") as f:
            reader = csv.DictReader(f, dialect=dialect)
            rows = [{
                "index": int(r["index"]),
                "genome": (str(args.genome_id) if args.genome_id is not None else str(r.get("genome",""))),
                "identifier": r.get("identifier",""),
                "file": r.get("file",""),
                "sum_stat": str(r.get("sum_stat","mean")).strip().lower(),
                "description": r.get("description",""),
            } for r in reader]

    rows.sort(key=lambda d: d["index"])
    target_indices = [int(d["index"]) for d in rows]
    inferred_tracks = (max(target_indices) + 1) if target_indices else 0

    # --- choose mode & load model ---
    use_base = bool(args.use_base_enformer)
    if use_base and args.checkpoint:
        print("[WARN] Both --use-base-enformer and --checkpoint provided; proceeding in BASE mode.")
    if use_base:
        model = load_model_base(device)
        base_map = load_base_map(args.base_map)  # may be empty
        selection = []
        for r in rows:
            idx = int(r["index"])
            if idx in base_map:
                head, ch = base_map[idx]
                head = head if head in {"human","mouse"} else args.base_head
            else:
                head, ch = args.base_head, idx  # default: channel==index
            selection.append((idx, head, int(ch)))
        by_head = {"human": [], "mouse": []}
        for idx, head, ch in selection:
            by_head[head].append((idx, ch))
        num_tracks = len(selection)
        print(f"[INFO] Base mode: selecting {num_tracks} channels "
              f"({len(by_head['human'])} human, {len(by_head['mouse'])} mouse).")
    else:
        num_tracks = args.num_tracks if args.num_tracks > 0 else inferred_tracks
        if num_tracks <= 0:
            raise SystemExit("[ERR] Could not infer --num-tracks from targets; please provide it or ensure indices start at 0..N-1.")
        model = load_model_finetuned(num_tracks=num_tracks, checkpoint=args.checkpoint, device=device)

    # --- chrom sizes & writers ---
    chrom_sizes = {c: L for c,L in fasta_chrom_sizes(args.fasta).items() if L >= args.min_chrom_len}
    if not chrom_sizes:
        raise SystemExit("[ERR] No chromosomes >= --min-chrom-len.")
    os.makedirs(args.outdir, exist_ok=True)
    writers, last_written = open_bw_writers(args.outdir, chrom_sizes, rows, BIN)

    # --- inference ---
    print("[INFO] Predicting genome-wide…")
    model.eval()
    try:
        for chrom, seq in fasta_iter(args.fasta):
            L = len(seq)
            if chrom not in chrom_sizes or L < SEQ:
                continue
            starts = list(range(0, L - SEQ + 1, STRIDE_BP))
            if starts[-1] != L - SEQ:
                starts.append(L - SEQ)

            batch_oh: List[torch.Tensor] = []
            batch_st: List[int] = []

            def flush_batch():
                if not batch_oh:
                    return
                x = torch.stack(batch_oh, 0).to(device)  # (B, SEQ, 4)

                # AMP
                if args.dtype == "fp32" or (device.type != "cuda"):
                    from contextlib import nullcontext
                    amp_ctx = nullcontext()
                else:
                    dtype = (torch.float16 if args.dtype in ["auto","fp16"] else torch.bfloat16)
                    amp_ctx = torch.autocast(device_type="cuda", dtype=dtype)

                with torch.no_grad(), amp_ctx:
                    out = model(x)

                if use_base:
                    parts = []
                    index_orders = []
                    for head_name in ["human", "mouse"]:
                        if not by_head[head_name]:
                            continue
                        head_tensor = select_head_tensor(out, head_name, TBINS)  # (B, TBINS, Cbase)
                        chans = [ch for (_idx, ch) in by_head[head_name]]
                        Cbase = head_tensor.shape[2]
                        safe = [c for c in chans if 0 <= c < Cbase]
                        if len(safe) < len(chans):
                            missing = set(chans) - set(safe)
                            print(f"[WARN] {head_name}: skipping out-of-range channels {sorted(missing)}")
                        if not safe:
                            continue
                        sel = head_tensor[:, :, safe]           # (B, TBINS, len(safe))
                        parts.append(sel)
                        index_orders.extend([idx for (idx,_c) in by_head[head_name] if 0 <= _c < Cbase])

                    if not parts:
                        raise RuntimeError("No valid base channels selected.")
                    pred_bt = torch.cat(parts, dim=2).float().cpu()  # (B, TBINS, Nsel)
                    for bi, s in enumerate(batch_st):
                        cen_start = s + OFFSET_BP
                        write_window_to_bws(
                           chrom, cen_start, BIN,
                           pred_bt[bi], writers, L, index_orders,
                           last_written=last_written,
                           warn_label="(base)"
                        )
                else:
                    # fine-tuned adapter: (B, TBINS, num_tracks) or (B, num_tracks, TBINS)
                    pred = out
                    if isinstance(pred, (list,tuple)):
                        pred = pred[0]
                    if pred.dim() == 3 and pred.shape[1] != TBINS and pred.shape[-1] == TBINS:
                        pred = pred.transpose(1,2)
                    if pred.shape[1] != TBINS or pred.shape[2] != num_tracks:
                        raise RuntimeError(f"Unexpected fine-tuned output shape {tuple(pred.shape)}; expected (B,{TBINS},{num_tracks}).")
                    pred = pred.float().cpu()
                    index_order = [int(r["index"]) for r in rows]
                    for bi, s in enumerate(batch_st):
                        cen_start = s + OFFSET_BP
                        write_window_to_bws(
                           chrom, cen_start, BIN,
                           pred[bi], writers, L, index_order,
                           last_written=last_written,
                           warn_label="(fine-tuned)"
                        )

                # cleanup
                del x, out
                batch_oh.clear()
                batch_st.clear()
                if device.type == "cuda":
                    torch.cuda.empty_cache()

            for s in starts:
                win = seq[s:s+SEQ]
                batch_oh.append(one_hot_encode(win))
                batch_st.append(s)
                if len(batch_oh) >= args.batch_windows:
                    flush_batch()
            flush_batch()
    finally:
        # close writers even if something throws
        for bw in writers.values():
            try:
                bw.close()
            except Exception:
                pass

    # write preds_list.tsv
    manifest = os.path.join(args.outdir, "preds_list.tsv")
    with open(manifest, "w", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["index","genome","identifier","file","sum_stat","description"])
        for r in rows:
            w.writerow([r["index"], r["genome"], r["identifier"], r["_out_path"], r["sum_stat"], r["description"]])

    print(f"[INFO] Done. Wrote {len(rows)} predicted bigWigs.")
    print(f"[INFO] Pred list -> {manifest}")

if __name__ == "__main__":
    main()

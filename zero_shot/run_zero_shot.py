#!/usr/bin/env python3
# run_zero_shot.py
# Zero-shot predictions → per-track bigWigs for:
#   (A) base Enformer human/mouse (--use-base-enformer)
#   (B) fine-tuned SINGLE-HEAD checkpoints (HeadAdapterWrapper) --checkpoint
#   (C) fine-tuned DUAL-HEAD checkpoints (keys: trunk./base./new.)
#   (D) fine-tuned MULTI-HEAD checkpoints (keys: trunk./heads.<name>.)
#
# Notes:
# - Mode is determined by the checkpoint contents (single/dual/multi). The flag --finetuned-head
#   only chooses WHICH head to use in dual/multi. It's ignored for single-head.
# - If you provide both --use-base-enformer and --checkpoint, base mode wins (legacy behavior).
# - Channel counts for fine-tuned heads are inferred from the checkpoint. We still validate
#   against your targets file length.

import os, csv, re, argparse
from typing import Dict, List, Tuple, Optional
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


# --------------------------- CLI ---------------------------
def get_args():
    p = argparse.ArgumentParser(description="Zero-shot predictions to per-track bigWigs (fine-tuned or base Enformer).")
    p.add_argument("--targets", required=True, help="Basenji-style targets list (TSV/CSV with header).")
    p.add_argument("--fasta", required=True, help="Genome FASTA.")
    p.add_argument("--outdir", default="run_zero_shot_out", help="Output directory.")

    # Modes
    p.add_argument("--checkpoint", default="", help="Fine-tuned checkpoint (.pth). Supports single-/dual-/multi-head.")
    p.add_argument("--base-model", default="EleutherAI/enformer-official-rough",
                   help="Pinned local snapshot or model identifier used to construct the Enformer architecture.")
    p.add_argument("--use-base-enformer", action="store_true",
                   help="Use Enformer’s pretrained human/mouse heads (zero-shot base mode).")

    # Base-mode options
    p.add_argument("--base-head", choices=["human","mouse"], default="human",
                   help="Which pretrained head to use in base mode (ignored in fine-tuned mode).")
    p.add_argument("--base-map", default="",
                   help="Optional TSV for base mode with columns: index,base_channel[,base_head].")

    # Fine-tuned options
    p.add_argument("--num-tracks", type=int, default=0,
                   help="(Fine-tuned) expected channels for the SELECTED head; "
                        "defaults to inference from targets.txt indices. "
                        "Ignored for base-mode. Usually you don't need this.")
    p.add_argument("--finetuned-head", default="",
                   help="(Fine-tuned dual/multi) which head to use (e.g., 'base', 'new', 'athaliana', 'osativa'). "
                        "Ignored for single-head. If omitted: dual→'base'; multi→auto if 1 head, else required.")

    # Output geometry
    p.add_argument("--bin", type=int, default=128, help="Bin size in bp (Enformer outputs at 128bp).")
    p.add_argument("--sequence-length", type=int, default=196_608, help="Input seq length.")
    p.add_argument("--target-bins", type=int, default=896, help="Output bins per forward pass.")
    p.add_argument("--stride-bins", type=int, default=896, help="Stride (in output bins) between windows.")
    p.add_argument("--min-chrom-len", type=int, default=5_000, help="Skip contigs shorter than this.")
    p.add_argument("--chromosomes", nargs="+", default=None,
                   help="Optional exact chromosome/contig names to process.")
    p.add_argument("--terminal-only", action="store_true",
                   help="Predict only the final bin-aligned window for each selected chromosome, "
                        "emitting bins after the preceding regular window. Intended for targeted "
                        "terminal revalidation; requires --chromosomes.")

    # Misc
    p.add_argument("--genome-id", type=str, default=None,
                   help="Override 'genome' column in output preds_list.tsv (e.g., '3').")
    p.add_argument("--device", type=str, default="cuda" if torch.cuda.is_available() else "cpu")
    p.add_argument("--dtype", choices=["auto","fp16","bf16","fp32"], default="auto",
                   help="Inference dtype (auto->fp16 on CUDA).")
    p.add_argument("--batch-windows", type=int, default=1, help="Windows per batch.")
    return p.parse_args()


# ---------------------- FASTA helpers ----------------------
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

def plan_input_starts(
    chrom_len: int,
    sequence_length: int,
    stride_bp: int,
    bin_bp: int,
) -> List[int]:
    """Return full-length input starts while preserving the output-bin phase.

    Regular windows begin on the chromosome origin and advance by a whole
    number of output bins. The terminal window is therefore placed at the
    latest bin-aligned start that still fits inside the chromosome. End-aligning
    the input sequence itself can shift the terminal prediction grid by a
    partial bin, leaving an uncovered seam after overlapping bins are removed.
    Bases that cannot form a complete output bin at the chromosome end remain
    uncovered; no signal is padded or extrapolated.
    """
    if sequence_length <= 0 or stride_bp <= 0 or bin_bp <= 0:
        raise ValueError("sequence_length, stride_bp, and bin_bp must be positive")
    if stride_bp % bin_bp:
        raise ValueError("stride_bp must be an integer multiple of bin_bp")
    if chrom_len < sequence_length:
        return []

    last_full_start = chrom_len - sequence_length
    final_start = (last_full_start // bin_bp) * bin_bp
    starts = list(range(0, last_full_start + 1, stride_bp))
    if not starts or starts[-1] != final_start:
        starts.append(final_start)
    return starts


def terminal_window_and_emit_start(
    chrom_len: int,
    sequence_length: int,
    stride_bp: int,
    bin_bp: int,
    target_bins: int,
) -> Optional[Tuple[int, int]]:
    """Return (terminal input start, first new output-bin start), if terminal-only.

    The previous regular window is defined by the same tiling as full inference.
    Its final emitted end is the lower bound for the terminal window, so duplicate
    bins are discarded while its newly predicted nonoverlapping bins are retained.
    """
    starts = plan_input_starts(chrom_len, sequence_length, stride_bp, bin_bp)
    if len(starts) < 2:
        return None
    regular_last_start = ((chrom_len - sequence_length) // stride_bp) * stride_bp
    if starts[-1] == regular_last_start:
        return None
    output_span = int(target_bins) * int(bin_bp)
    offset = (int(sequence_length) - output_span) // 2
    if offset < 0:
        raise ValueError("sequence_length must be >= target_bins * bin")
    previous_window_end = starts[-2] + offset + output_span
    return starts[-1], min(previous_window_end, chrom_len)


# ------------------------- one-hot -------------------------
BASE_TO_IDX = {"A":0, "C":1, "G":2, "T":3}
def one_hot_encode(seq: str) -> torch.Tensor:
    arr = np.zeros((len(seq),4), dtype=np.float32)
    for i,ch in enumerate(seq):
        k = BASE_TO_IDX.get(ch, -1)
        if k >= 0:
            arr[i,k] = 1.0
    return torch.from_numpy(arr)


# -------------------------- misc ---------------------------
def sanitize_identifier(s: str) -> str:
    s = re.sub(r"[^\w\-\.]+", "_", str(s).strip())
    return s[:200]

def open_bw_writers(outdir: str, chrom_sizes: Dict[str, int], track_rows: List[Dict], bin_size: int):
    os.makedirs(os.path.join(outdir, "predictions"), exist_ok=True)
    header = list(chrom_sizes.items())
    writers = {}
    last_written = {}  # track_idx -> { chrom -> last_end }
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
    last_written: Dict[int, Dict[str, int]],
    warn_label: str = ""
):
    tb, nt = pred_bins_by_track.shape
    starts = np.arange(tb, dtype=np.int64) * bin_bp + cen_start_bp
    ends   = np.minimum(starts + bin_bp, chrom_len)

    base_mask = starts < chrom_len
    if not np.any(base_mask):
        return

    vals = pred_bins_by_track.numpy().astype(np.float64, copy=False)

    for j, targ_idx in enumerate(index_order):
        w = writers.get(int(targ_idx))
        if w is None:
            continue

        last_end = int(last_written[int(targ_idx)].get(chrom, -1))
        mask = base_mask & (starts >= last_end)
        if not np.any(mask):
            continue

        ss = starts[mask]; ee = ends[mask]; vv = vals[mask, j]
        try:
            w.addEntries([chrom] * len(ss), ss.tolist(), ends=ee.tolist(), values=vv.tolist())
        except RuntimeError as e:
            msg = (f"[ERR] addEntries failed (chrom={chrom}, track_idx={targ_idx}, "
                   f"last_end={last_end}, first_new={int(ss[0])}, n_bins={len(ss)})")
            raise RuntimeError(msg) from e

        last_written[int(targ_idx)][chrom] = int(ee[-1])

        dropped = int(base_mask.sum() - mask.sum())
        if dropped > 0 and warn_label:
            print(f"[WARN] Dropped {dropped} overlapping bins for track {targ_idx} on {chrom} {warn_label}")


# --------------- base-mode channel selection ---------------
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
    if D1 == tbins_expected and D2 != tbins_expected:
        return tensor  # (B, TBINS, C)
    if D2 == tbins_expected and D1 != tbins_expected:
        return tensor.transpose(1, 2)  # (B, TBINS, C)

    return tensor if D1 < D2 else tensor.transpose(1, 2)


# -------------------- inference wrappers -------------------
class DualHeadModel(torch.nn.Module):
    """Shared Enformer trunk + two HeadAdapterWrapper heads (base/new)."""
    def __init__(self, enformer, num_tracks_base: int, num_tracks_new: int):
        super().__init__()
        self.trunk = enformer
        self.base = HeadAdapterWrapper(enformer=self.trunk, num_tracks=num_tracks_base, post_transformer_embed=False, output_activation=torch.nn.Softplus())
        self.new  = HeadAdapterWrapper(enformer=self.trunk, num_tracks=num_tracks_new,  post_transformer_embed=False, output_activation=torch.nn.Softplus())
    def forward(self, x, head: str = "base"):
        return self.base(x) if head == "base" else self.new(x)

class MultiHeadModel(torch.nn.Module):
    """Shared Enformer trunk + arbitrary named heads under heads[<name>]."""
    def __init__(self, enformer, head_specs: Dict[str,int]):
        super().__init__()
        self.trunk = enformer
        self.heads = torch.nn.ModuleDict({
            name: HeadAdapterWrapper(enformer=self.trunk, num_tracks=chs, post_transformer_embed=False, output_activation=torch.nn.Softplus())
            for name, chs in head_specs.items()
        })
    def forward(self, x, head: str):
        if head not in self.heads:
            raise KeyError(f"Unknown head '{head}'. Available: {sorted(self.heads.keys())}")
        return self.heads[head](x)


# ---------------------- ckpt utilities ---------------------
def _infer_tracks_for_prefix(sd: Dict[str, torch.Tensor], prefix: str) -> Optional[int]:
    # Try bias first (unambiguous length), then weight row count
    b = sd.get(f"{prefix}.to_tracks.0.bias", None)
    if isinstance(b, torch.Tensor) and b.ndim == 1:
        return int(b.shape[0])
    w = sd.get(f"{prefix}.to_tracks.0.weight", None)
    if isinstance(w, torch.Tensor) and w.ndim == 2:
        return int(w.shape[0])
    return None

def _detect_ckpt_style(sd_keys: List[str]) -> str:
    if any(k.startswith("trunk.") for k in sd_keys):
        if any(k.startswith("heads.") for k in sd_keys):
            return "multi"
        if any(k.startswith("base.") for k in sd_keys) or any(k.startswith("new.") for k in sd_keys):
            return "dual"
        return "unknown_trunk"  # treat as dual-ish but warn
    # Single-head styles usually lack 'trunk.' and use 'enformer.*' + 'head.*' (or head.head.*)
    return "single"

def _extract_multi_head_names(sd_keys: List[str]) -> List[str]:
    names = set()
    for k in sd_keys:
        if k.startswith("heads."):
            # heads.<name>.<rest>
            parts = k.split(".")
            if len(parts) >= 2:
                names.add(parts[1])
    return sorted(names)


# ------------------------ model load -----------------------
def load_model_finetuned(num_tracks_from_targets: int,
                         checkpoint: str,
                         base_model: str,
                         device: torch.device,
                         finetuned_head_flag: str):
    """
    Loads SINGLE, DUAL, or MULTI checkpoints and returns:
      model, kind, chosen_head_name, chosen_head_tracks
    """
    if not checkpoint:
        raise SystemExit("[ERR] --checkpoint is required for fine-tuned mode.")
    print("[INFO] Loading Enformer backbone (fine-tuned mode)...")
    enformer = from_pretrained(base_model)

    sd = torch.load(checkpoint, map_location="cpu")
    if isinstance(sd, dict) and "state_dict" in sd:
        sd = sd["state_dict"]
    if not isinstance(sd, dict):
        raise SystemExit("[ERR] Unsupported checkpoint format.")

    keys = list(sd.keys())
    style = _detect_ckpt_style(keys)

    # ---------- SINGLE-HEAD ----------
    if style == "single":
        model = HeadAdapterWrapper(enformer=enformer,
                                   num_tracks=num_tracks_from_targets,
                                   post_transformer_embed=False,
                                   output_activation=torch.nn.Softplus()).to(device)
        model.load_state_dict(sd, strict=True)
        print("[INFO] Strictly loaded SINGLE-HEAD checkpoint (missing=0, unexpected=0).")
        if finetuned_head_flag:
            print("[INFO] --finetuned-head provided but ignored for single-head.")
        model.eval()
        return model, "single", "single", int(num_tracks_from_targets)

    # ---------- MULTI-HEAD ----------
    if style == "multi":
        head_names = _extract_multi_head_names(keys)
        if not head_names:
            raise SystemExit("[ERR] Detected multi-head style but found no 'heads.<name>.' keys.")

        # Infer tracks per head
        specs = {}
        for name in head_names:
            n = _infer_tracks_for_prefix(sd, f"heads.{name}")
            if n is None:
                # Fall back: if there's exactly one head and inference failed, trust targets
                if len(head_names) == 1:
                    n = int(num_tracks_from_targets)
                else:
                    raise SystemExit(f"[ERR] Could not infer num_tracks for head '{name}'.")
            specs[name] = int(n)

        model = MultiHeadModel(enformer=enformer, head_specs=specs).to(device)
        model.load_state_dict(sd, strict=True)
        print(f"[INFO] Strictly loaded MULTI-HEAD checkpoint (heads={specs}, missing=0, unexpected=0).")

        # Choose head
        chosen = finetuned_head_flag.strip()
        if not chosen:
            if len(head_names) == 1:
                chosen = head_names[0]
                print(f"[INFO] No --finetuned-head provided; using only head '{chosen}'.")
            elif "base" in head_names:
                chosen = "base"
                print(f"[INFO] No --finetuned-head provided; defaulting to 'base'. "
                      f"Available heads: {head_names}")
            else:
                raise SystemExit(f"[ERR] Multiple heads present; pass --finetuned-head from {head_names}")
        elif chosen not in head_names:
            raise SystemExit(f"[ERR] Unknown head '{chosen}'. Available: {head_names}")

        chosen_tracks = int(specs[chosen])
        model.eval()
        return model, "multi", chosen, chosen_tracks

    # ---------- DUAL-HEAD (base/new or trunk-only variant) ----------
    # Infer tracks for base/new (fall back as needed)
    nb = _infer_tracks_for_prefix(sd, "base")  # may be None if not stored
    nn_ = _infer_tracks_for_prefix(sd, "new")

    # Fall-backs if missing explicit head weights
    if nb is None:
        nb = int(num_tracks_from_targets)
    if nn_ is None:
        nn_ = 1

    model = DualHeadModel(enformer=enformer, num_tracks_base=int(nb), num_tracks_new=int(nn_)).to(device)
    model.load_state_dict(sd, strict=True)
    print(f"[INFO] Strictly loaded DUAL-HEAD checkpoint (base={nb}, new={nn_}, missing=0, unexpected=0).")

    # Choose head
    chosen = finetuned_head_flag.strip().lower() if finetuned_head_flag else "base"
    if chosen not in {"base","new"}:
        print(f"[WARN] --finetuned-head '{chosen}' not in {{base,new}}; defaulting to 'base'.")
        chosen = "base"
    chosen_tracks = int(nb if chosen == "base" else nn_)
    model.eval()
    return model, "dual", chosen, chosen_tracks


def load_model_base(device: torch.device, base_model: str):
    print("[INFO] Loading base Enformer (pretrained human/mouse heads)...")
    model = from_pretrained(base_model).to(device)
    model.eval()
    return model


# ============================= main =============================
def main():
    args = get_args()
    device = torch.device(args.device)

    if args.terminal_only and not args.chromosomes:
        raise SystemExit("[ERR] --terminal-only requires an explicit --chromosomes list.")

    # New terminal-only runs must never truncate existing whole-genome outputs.
    # Keep historical full-mode overwrite behavior outside this bounded fix.
    if args.terminal_only and os.path.lexists(args.outdir):
        raise SystemExit("[ERR] Terminal-only output path already exists; use a distinct new directory.")

    BIN = int(args.bin)
    SEQ = int(args.sequence_length)
    TBINS = int(args.target_bins)
    STRIDE_BINS = int(args.stride_bins)
    STRIDE_BP = STRIDE_BINS * BIN
    TARGET_SPAN_BP = TBINS * BIN
    OFFSET_BP = (SEQ - TARGET_SPAN_BP) // 2
    assert OFFSET_BP >= 0, "sequence_length must be >= target_bins * bin"

    # dtype policy
    if args.dtype == "auto":
        amp_dtype = torch.float16 if (device.type == "cuda") else None
    elif args.dtype == "fp16":
        amp_dtype = torch.float16
    elif args.dtype == "bf16":
        amp_dtype = torch.bfloat16
    else:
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
    if target_indices != list(range(len(rows))):
        raise SystemExit(
            "[ERR] Target indices must be unique, contiguous, and ordered 0..N-1; "
            f"observed {target_indices[:5]}...{target_indices[-5:] if target_indices else []}"
        )
    identifiers = [str(d["identifier"]) for d in rows]
    if len(set(identifiers)) != len(identifiers):
        raise SystemExit("[ERR] Target identifiers must be unique.")
    inferred_tracks = (max(target_indices) + 1) if target_indices else 0

    # --- choose mode & load model ---
    use_base = bool(args.use_base_enformer)
    if use_base and args.checkpoint:
        print("[WARN] Both --use-base-enformer and --checkpoint provided; proceeding in BASE mode.")

    if use_base:
        model = load_model_base(device, args.base_model)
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
        num_tracks_expected = len(selection)
        print(f"[INFO] Base mode: selecting {num_tracks_expected} channels "
              f"({len(by_head['human'])} human, {len(by_head['mouse'])} mouse).")

    else:
        if not args.checkpoint:
            raise SystemExit("[ERR] Provide --checkpoint (fine-tuned mode) or --use-base-enformer.")
        # Expected channels for the SELECTED head (default: infer from targets indices)
        expected_from_targets = args.num_tracks if args.num_tracks > 0 else inferred_tracks
        if expected_from_targets <= 0:
            raise SystemExit("[ERR] Could not infer --num-tracks from targets; "
                             "provide it or ensure indices start at 0..N-1.")

        model, finetuned_kind, chosen_head_name, chosen_head_tracks = load_model_finetuned(
            num_tracks_from_targets=expected_from_targets,
            checkpoint=args.checkpoint,
            base_model=args.base_model,
            device=device,
            finetuned_head_flag=args.finetuned_head
        )
        num_tracks_expected = int(expected_from_targets if finetuned_kind == "single"
                                  else chosen_head_tracks)
        print(f"[INFO] Fine-tuned mode: head='{chosen_head_name}' with {num_tracks_expected} tracks expected.")

    # --- chrom sizes & writers ---
    all_chrom_sizes = fasta_chrom_sizes(args.fasta)
    if args.chromosomes:
        requested = set(args.chromosomes)
        missing = requested - set(all_chrom_sizes)
        if missing:
            raise SystemExit(f"[ERR] Requested chromosome(s) absent from FASTA: {sorted(missing)}")
        chrom_sizes = {c: all_chrom_sizes[c] for c in all_chrom_sizes
                       if c in requested and all_chrom_sizes[c] >= args.min_chrom_len}
    else:
        chrom_sizes = {c: L for c,L in all_chrom_sizes.items() if L >= args.min_chrom_len}
    if not chrom_sizes:
        raise SystemExit("[ERR] No chromosomes >= --min-chrom-len.")
    if args.terminal_only:
        # Atomic reservation rechecks races/aliases after model and input setup,
        # before opening any prediction file or invoking the forward pass.
        try:
            os.makedirs(args.outdir, exist_ok=False)
        except FileExistsError as exc:
            raise SystemExit("[ERR] Terminal-only output path already exists; use a distinct new directory.") from exc
    else:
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
            starts = plan_input_starts(L, SEQ, STRIDE_BP, BIN)
            if args.terminal_only:
                terminal = terminal_window_and_emit_start(L, SEQ, STRIDE_BP, BIN, TBINS)
                if terminal is None:
                    print(f"[INFO] No appended terminal window for {chrom}; skipping.")
                    continue
                terminal_start, first_new_bin = terminal
                starts = [terminal_start]
                # Seed the writer at the end of the preceding regular window.
                # This keeps only the terminal window's novel, nonoverlapping bins.
                for track_idx in target_indices:
                    last_written[int(track_idx)][chrom] = first_new_bin
                print(f"[INFO] Terminal-only {chrom}: input_start={terminal_start}, "
                      f"first_new_bin={first_new_bin}, length={L}")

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
                    if use_base:
                        out = model(x)
                    else:
                        # fine-tuned: single/dual/multi
                        if 'finetuned_kind' in locals() and finetuned_kind == "dual":
                            out = model(x, head=chosen_head_name)  # 'base' or 'new'
                        elif 'finetuned_kind' in locals() and finetuned_kind == "multi":
                            out = model(x, head=chosen_head_name)  # arbitrary name
                        else:
                            out = model(x)  # single-head

                if use_base:
                    # Build selections per head from 'by_head'
                    parts = []
                    index_orders = []
                    for head_name in ["human", "mouse"]:
                        if not by_head[head_name]:
                            continue
                        head_tensor = select_head_tensor(out, head_name, TBINS)  # (B, TBINS, C)
                        chans = [ch for (_idx, ch) in by_head[head_name]]
                        Cbase = head_tensor.shape[2]
                        safe = [c for c in chans if 0 <= c < Cbase]
                        if len(safe) < len(chans):
                            missing = set(chans) - set(safe)
                            print(f"[WARN] {head_name}: skipping out-of-range channels {sorted(missing)}")
                        if not safe:
                            continue
                        sel = head_tensor[:, :, safe]  # (B, TBINS, len(safe))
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
                    # fine-tuned adapters: expect (B, TBINS, num_tracks_expected)
                    pred = out
                    if isinstance(pred, (list,tuple)):
                        pred = pred[0]
                    if pred.dim() == 3 and pred.shape[1] != TBINS and pred.shape[-1] == TBINS:
                        pred = pred.transpose(1,2)
                    if pred.shape[1] != TBINS or pred.shape[2] != num_tracks_expected:
                        raise RuntimeError(f"Unexpected fine-tuned output shape {tuple(pred.shape)}; "
                                           f"expected (B,{TBINS},{num_tracks_expected}) for head '{chosen_head_name}'.")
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

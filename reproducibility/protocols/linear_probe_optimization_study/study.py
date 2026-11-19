#!/usr/bin/env python3
"""Isolated validation-only optimization study for cached Enformer probes."""

import argparse
import csv
import glob
import hashlib
import json
import math
import os
import platform
import random
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

DATASET_ID = "dataset_403c3e65774b1253"
DATASET = Path("/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap")
BASE_MODEL = Path("/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c")
BASE_REVISION = "affe5713ae9017460706a44108289b13c5fee16c"
BASE_SHA256 = "99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c"
TARGETS_SHA256 = "90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d"
SEQUENCES_SHA256 = "ddacc644a52006574df2d0182c13079e28d15b76b5721b9b37151c816fd682a0"
STATS_SHA256 = "d56584cf1c28dff4ac283c20a056d86e2c666d40443b6dfcabadf6e5722b09f5"
EXPECTED_STATS = {"num_targets": 176, "seq_length": 196608, "seq_1hot": True,
                  "pool_width": 128, "crop_bp": 40960, "target_length": 896,
                  "train_seqs": 473, "valid_seqs": 46, "test_seqs": 46}
FEATURE_WIDTH = 3072
TARGET_LENGTH = 896
SOURCE_TRACKS = 176
LRS = (1e-4, 3e-4, 1e-3)
MAX_STEPS = 40000
VALIDATION_INTERVAL = 500
BATCH_SIZE = 2
SHUFFLE_BUFFER = 128
WEIGHT_DECAY = 1e-4
GRAD_CLIP = 1.0


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(8 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def atomic_json(path, value):
    path = Path(path)
    temporary = path.with_name(path.name + f".tmp.{os.getpid()}")
    with temporary.open("w") as handle:
        json.dump(value, handle, indent=2, sort_keys=True, allow_nan=False)
        handle.write("\n")
    os.replace(temporary, path)


def read_tsv(path):
    with Path(path).open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()


def subset_contract(repo, subset):
    manifest = repo / "reproducibility/protocols/subset_finetune_frozen_preprocessing/subsets" / f"{subset}.txt"
    if subset != "tair10_targets_8_rep1":
        raise ValueError("this controlled study is restricted to tair10_targets_8_rep1")
    if not manifest.is_file():
        raise FileNotFoundError(manifest)
    rows = read_tsv(manifest)
    assays = [row["description"].split(":", 1)[0].upper() for row in rows]
    if len(rows) != 16 or assays.count("ATAC") != 8 or assays.count("CHIP") != 8:
        raise ValueError("subset must contain exactly 8 ATAC and 8 ChIP tracks")
    parent = read_tsv(DATASET / "targets.txt")
    by_identifier = {row["identifier"]: index for index, row in enumerate(parent)}
    indices = [by_identifier[row["identifier"]] for row in rows]
    if len(set(indices)) != 16:
        raise ValueError("subset contains duplicate parent targets")
    return manifest, rows, indices, assays


def study_contract(args):
    repo = args.repo_root.resolve()
    output_root = args.output_root.resolve()
    canonical_roots = [
        Path("/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_frozen_preprocessing"),
        Path("/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_frozen_preprocessing_linear_probes"),
    ]
    if not args.singularity_image.is_file():
        raise FileNotFoundError(args.singularity_image)
    if output_root != Path("/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/linear_probe_optimization_study"):
        raise ValueError("output root must be the dedicated optimization-study root")
    if any(output_root == root or root in output_root.parents for root in canonical_roots):
        raise ValueError("study output overlaps a canonical result root")
    expected = {
        DATASET / "targets.txt": TARGETS_SHA256,
        DATASET / "sequences.bed": SEQUENCES_SHA256,
        DATASET / "statistics.json": STATS_SHA256,
        BASE_MODEL / "pytorch_model.bin": BASE_SHA256,
    }
    for path, wanted in expected.items():
        if not path.is_file() or sha256(path) != wanted:
            raise ValueError(f"identity check failed: {path}")
    model_config = json.loads((BASE_MODEL / "config.json").read_text())
    if (model_config.get("model_type") != "enformer" or
            model_config.get("dim") != 1536 or
            model_config.get("target_length") != TARGET_LENGTH or
            model_config.get("torch_dtype") != "float32"):
        raise ValueError("pretrained Enformer configuration mismatch")
    if json.loads((DATASET / "statistics.json").read_text()) != EXPECTED_STATS:
        raise ValueError("dataset statistics do not match the frozen contract")
    dataset_manifest = json.loads((repo / "reproducibility/protocols/subset_finetune_frozen_preprocessing/dataset_manifest.json").read_text())
    if dataset_manifest.get("dataset_id") != DATASET_ID:
        raise ValueError("dataset ID mismatch")
    manifest, rows, indices, assays = subset_contract(repo, args.subset)
    if args.seed != 42:
        raise ValueError("this controlled study is restricted to seed 42")
    train_paths = sorted(Path(x) for x in glob.glob(str(DATASET / "tfrecords/train-*.tfr")))
    valid_paths = sorted(Path(x) for x in glob.glob(str(DATASET / "tfrecords/valid-*.tfr")))
    if len(train_paths) != 2 or len(valid_paths) != 1:
        raise ValueError("expected exactly two train shards and one validation shard")
    # Test paths are intentionally never resolved or returned.
    run_root = output_root / args.subset / f"seed{args.seed}"
    return {
        "repo": repo, "output_root": output_root, "run_root": run_root,
        "manifest": manifest, "rows": rows, "indices": indices,
        "assays": assays, "train_paths": train_paths, "valid_paths": valid_paths,
    }


def contract_payload(args, c):
    workflow_script = c["repo"] / "reproducibility/protocols/linear_probe_optimization_study/study.py"
    wrapper_script = c["repo"] / "reproducibility/protocols/linear_probe_optimization_study/run_linear_probe_optimization_study.sh"
    return {
        "schema": 1,
        "record_type": "linear_probe_optimization_study_contract",
        "workflow_files": {str(workflow_script): sha256(workflow_script),
                           str(wrapper_script): sha256(wrapper_script)},
        "dataset_id": DATASET_ID,
        "dataset_path": str(DATASET),
        "dataset_files": {
            "targets.txt": TARGETS_SHA256,
            "sequences.bed": SEQUENCES_SHA256,
            "statistics.json": STATS_SHA256,
            "train": [{"path": str(p), "sha256": sha256(p)} for p in c["train_paths"]],
            "valid": [{"path": str(p), "sha256": sha256(p)} for p in c["valid_paths"]],
        },
        "test_split_policy": "not resolved, opened, cached, evaluated, or used for selection",
        "subset": args.subset,
        "subset_manifest": str(c["manifest"]),
        "subset_manifest_sha256": sha256(c["manifest"]),
        "parent_indices_zero_based": c["indices"],
        "accessions": [row["identifier"] for row in c["rows"]],
        "assays": c["assays"],
        "pretrained": {
            "identifier": "EleutherAI/enformer-official-rough",
            "revision": BASE_REVISION,
            "directory": str(BASE_MODEL),
            "weights_sha256": BASE_SHA256,
            "config_sha256": sha256(BASE_MODEL / "config.json"),
            "post_transformer_embed": False,
            "feature_width": FEATURE_WIDTH,
        },
        "probe": {
            "architecture": "Linear(3072,16)+Softplus",
            "optimizer": "AdamW",
            "learning_rates": list(LRS),
            "weight_decay": WEIGHT_DECAY,
            "batch_size": BATCH_SIZE,
            "gradient_accumulation": 1,
            "gradient_clip_norm": GRAD_CLIP,
            "precision": "float32",
            "loss": "PoissonNLL(log_input=False,full=True,eps=1e-8,mean)",
            "maximum_steps": MAX_STEPS,
            "validation_interval": VALIDATION_INTERVAL,
            "scheduler": None,
            "seed": args.seed,
            "shuffle_buffer": SHUFFLE_BUFFER,
            "training_reverse_complement": True,
            "selection": "lowest finite validation Poisson NLL; no test use",
        },
    }


def preflight(args, emit=True):
    c = study_contract(args)
    payload = contract_payload(args, c)
    if emit:
        print("LINEAR-PROBE OPTIMIZATION STUDY PREFLIGHT")
        print(f"dataset_id: {DATASET_ID}")
        print(f"subset: {args.subset}; tracks: 16; ATAC: 8; ChIP: 8")
        print(f"seed: {args.seed}; LRs: {', '.join(map(str, LRS))}")
        print(f"output_root: {c['output_root']}")
        print("cache: train forward+RC; validation forward only; float32")
        print("test split: structurally excluded")
        print("STATUS: PASS")
    return c, payload


def decode_records(paths, indices):
    from tfrecord.reader import tfrecord_loader
    import torch
    description = {"sequence": "byte", "target": "byte"}
    for shard, path in enumerate(paths):
        count = 0
        for example in tfrecord_loader(str(path), None, description, compression_type="gzip"):
            codes = np.frombuffer(example["sequence"], dtype=np.uint8)
            if codes.size != 196608:
                raise ValueError(f"bad sequence geometry in {path}")
            sequence = torch.nn.functional.one_hot(
                torch.from_numpy(codes.astype(np.int64)), num_classes=5
            ).float()[:, :4]
            buffer = example["target"]
            dtype = np.float16 if len(buffer) == TARGET_LENGTH * SOURCE_TRACKS * 2 else np.float32
            target = np.frombuffer(buffer, dtype=dtype).astype(np.float32).reshape(TARGET_LENGTH, SOURCE_TRACKS)[:, indices]
            if not np.isfinite(target).all() or (target < 0).any():
                raise ValueError(f"invalid target in {path}")
            yield shard, sequence, target.copy()
            count += 1


def reverse_complement(sequence):
    return sequence.flip(1)[:, :, [3, 2, 1, 0]]


def create_memmap(path, shape):
    temporary = path.with_name(path.name + f".tmp.{os.getpid()}")
    array = np.lib.format.open_memmap(temporary, mode="w+", dtype=np.float32, shape=shape)
    return temporary, array


def generate_cache(args, c, payload):
    import torch
    from torch import nn
    from enformer_pytorch import from_pretrained
    from enformer_pytorch.finetune import HeadAdapterWrapper
    if not torch.cuda.is_available():
        raise RuntimeError("feature cache generation requires CUDA")
    cache = c["run_root"] / "feature_cache"
    manifest_path = cache / "cache_manifest.json"
    if cache.exists():
        if not manifest_path.is_file():
            raise FileExistsError(f"incomplete/stale cache exists without manifest: {cache}")
        existing = json.loads(manifest_path.read_text())
        if existing.get("contract") != payload:
            raise ValueError("existing cache contract does not match this study")
        for item in existing["files"]:
            path = cache / item["name"]
            if not path.is_file() or sha256(path) != item["sha256"]:
                raise ValueError(f"cached feature identity failure: {path}")
        print("CACHE VERIFIED: reusing exact completed cache")
        return existing
    cache.mkdir(parents=True)
    torch.manual_seed(args.seed)
    np.random.seed(args.seed)
    random.seed(args.seed)
    torch.cuda.manual_seed_all(args.seed)
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
    torch.use_deterministic_algorithms(True)
    model = HeadAdapterWrapper(
        enformer=from_pretrained(str(BASE_MODEL)), num_tracks=16,
        post_transformer_embed=False, output_activation=nn.Softplus(),
    ).cuda().eval()
    initial_state = {key: value.detach().cpu() for key, value in model.to_tracks[0].state_dict().items()}
    init_path = cache / "initial_linear_head.pt"
    init_tmp = init_path.with_name(init_path.name + f".tmp.{os.getpid()}")
    torch.save(initial_state, init_tmp)
    os.replace(init_tmp, init_path)
    captured = []
    def hook(_module, inputs):
        if len(inputs) != 1 or inputs[0].shape[-1] != FEATURE_WIDTH:
            raise ValueError("unexpected tensor entering canonical linear head")
        captured.append(inputs[0].detach().float().cpu())
    handle = model.to_tracks[0].register_forward_pre_hook(hook)
    split_specs = [("train", c["train_paths"], 473, True),
                   ("valid", c["valid_paths"], 46, False)]
    files = []
    shard_ranges = {}
    with torch.inference_mode():
        for split, paths, count, include_rc in split_specs:
            names = [f"{split}_forward.npy", f"{split}_targets.npy"]
            if include_rc:
                names.append(f"{split}_reverse_complement.npy")
            allocations = {}
            for name in names:
                shape = ((count, TARGET_LENGTH, FEATURE_WIDTH) if "targets" not in name
                         else (count, TARGET_LENGTH, 16))
                allocations[name] = create_memmap(cache / name, shape)
            cursor = 0
            ranges = []
            active_shard = None
            shard_start = 0
            batch = []
            for record in decode_records(paths, c["indices"]):
                batch.append(record)
                if len(batch) < BATCH_SIZE:
                    continue
                sequences = torch.stack([x[1] for x in batch]).cuda()
                targets = np.stack([x[2] for x in batch])
                captured.clear(); model(sequences)
                forward = captured.pop().numpy()
                if forward.shape[1:] != (TARGET_LENGTH, FEATURE_WIDTH):
                    raise ValueError(f"unexpected cached feature shape {forward.shape}")
                size = len(batch)
                allocations[f"{split}_forward.npy"][1][cursor:cursor+size] = forward
                allocations[f"{split}_targets.npy"][1][cursor:cursor+size] = targets
                if include_rc:
                    captured.clear(); model(reverse_complement(sequences))
                    allocations[f"{split}_reverse_complement.npy"][1][cursor:cursor+size] = captured.pop().numpy()
                for shard, _, _ in batch:
                    if active_shard is None:
                        active_shard, shard_start = shard, cursor
                    elif shard != active_shard:
                        ranges.append([active_shard, shard_start, cursor])
                        active_shard, shard_start = shard, cursor
                    cursor += 1
                batch = []
            if batch:
                sequences = torch.stack([x[1] for x in batch]).cuda()
                targets = np.stack([x[2] for x in batch])
                captured.clear(); model(sequences)
                forward = captured.pop().numpy()
                size = len(batch)
                allocations[f"{split}_forward.npy"][1][cursor:cursor+size] = forward
                allocations[f"{split}_targets.npy"][1][cursor:cursor+size] = targets
                if include_rc:
                    captured.clear(); model(reverse_complement(sequences))
                    allocations[f"{split}_reverse_complement.npy"][1][cursor:cursor+size] = captured.pop().numpy()
                for shard, _, _ in batch:
                    if active_shard is None:
                        active_shard, shard_start = shard, cursor
                    elif shard != active_shard:
                        ranges.append([active_shard, shard_start, cursor])
                        active_shard, shard_start = shard, cursor
                    cursor += 1
            if active_shard is not None:
                ranges.append([active_shard, shard_start, cursor])
            if cursor != count:
                raise ValueError(f"{split}: cached {cursor}, expected {count}")
            shard_ranges[split] = ranges
            for name, (temporary, array) in allocations.items():
                array.flush(); del array
                destination = cache / name
                os.replace(temporary, destination)
                files.append({"name": name, "sha256": sha256(destination)})
    handle.remove()
    files.append({"name": init_path.name, "sha256": sha256(init_path)})
    manifest = {
        "record_type": "completed_frozen_feature_cache",
        "contract": payload,
        "feature_extraction": "forward-pre-hook input to HeadAdapterWrapper.to_tracks[0]",
        "dtype": "float32",
        "shapes": {"train_features": [473, 896, 3072], "train_targets": [473, 896, 16],
                   "valid_features": [46, 896, 3072], "valid_targets": [46, 896, 16]},
        "shard_ranges": shard_ranges,
        "files": files,
        "software": {"python": platform.python_version(), "torch": torch.__version__, "numpy": np.__version__},
    }
    atomic_json(manifest_path, manifest)
    print("CACHE GENERATED AND VERIFIED")
    return manifest


def shuffled_epoch_indices(ranges, epoch, seed, buffer_size=SHUFFLE_BUFFER):
    rng = random.Random(seed + epoch)
    ranges = list(ranges)
    rng.shuffle(ranges)
    buffer = []
    output = []
    for _shard, start, stop in ranges:
        for index in range(start, stop):
            buffer.append(index)
            if len(buffer) >= buffer_size:
                output.append(buffer.pop(rng.randrange(len(buffer))))
    while buffer:
        output.append(buffer.pop(rng.randrange(len(buffer))))
    return output


def validation_loss(head, features, targets, device):
    import torch
    import torch.nn.functional as F
    head.eval()
    total = 0.0
    count = 0
    with torch.inference_mode():
        for start in range(0, len(features), BATCH_SIZE):
            x = torch.from_numpy(np.asarray(features[start:start+BATCH_SIZE])).to(device)
            y = torch.from_numpy(np.asarray(targets[start:start+BATCH_SIZE])).to(device)
            loss = F.poisson_nll_loss(head(x), y, log_input=False, full=True,
                                      eps=1e-8, reduction="none")
            if not torch.isfinite(loss).all():
                raise FloatingPointError("nonfinite validation loss")
            total += loss.double().sum().item(); count += loss.numel()
    return total / count


def train_trial(args, c, payload, cache_manifest, lr):
    import torch
    from torch import nn
    import torch.nn.functional as F
    label = f"lr_{lr:.0e}".replace("-", "m")
    trial = c["run_root"] / "trials" / label
    complete = trial / "completion.json"
    if trial.exists():
        if not complete.is_file():
            raise FileExistsError(f"incomplete trial exists; refusing overwrite: {trial}")
        record = json.loads(complete.read_text())
        for item in record["files"]:
            if sha256(trial / item["name"]) != item["sha256"]:
                raise ValueError(f"completed trial hash mismatch: {trial}")
        print(f"TRIAL VERIFIED/SKIPPED: lr={lr}")
        return
    trial.mkdir(parents=True)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if device.type != "cuda":
        raise RuntimeError("study trials require CUDA")
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    cache = c["run_root"] / "feature_cache"
    train_f = np.load(cache / "train_forward.npy", mmap_mode="r")
    train_r = np.load(cache / "train_reverse_complement.npy", mmap_mode="r")
    train_y = np.load(cache / "train_targets.npy", mmap_mode="r")
    valid_f = np.load(cache / "valid_forward.npy", mmap_mode="r")
    valid_y = np.load(cache / "valid_targets.npy", mmap_mode="r")
    torch.manual_seed(args.seed); torch.cuda.manual_seed_all(args.seed)
    head = nn.Sequential(nn.Linear(FEATURE_WIDTH, 16), nn.Softplus()).to(device).float()
    initial = torch.load(cache / "initial_linear_head.pt", map_location="cpu", weights_only=True)
    head[0].load_state_dict(initial, strict=True)
    initial_hash = sha256(cache / "initial_linear_head.pt")
    optimizer = torch.optim.AdamW(head.parameters(), lr=lr, weight_decay=WEIGHT_DECAY)
    augmentation = torch.Generator().manual_seed(args.seed)
    trajectory = trial / "trajectory.tsv"
    started = time.monotonic()
    best = validation_loss(head, valid_f, valid_y, device)
    best_step = 0
    initial_best_tmp = trial / f"best_head.pt.tmp.{os.getpid()}"
    torch.save(head.state_dict(), initial_best_tmp)
    os.replace(initial_best_tmp, trial / "best_head.pt")
    rows = [{"optimizer_step": 0, "train_loss": "", "train_loss_ema": "",
             "validation_poisson_nll": best, "best_validation_nll_so_far": best,
             "gradient_norm_preclip": "", "wall_clock_seconds": 0.0}]
    epoch = 0; order = shuffled_epoch_indices(cache_manifest["shard_ranges"]["train"], epoch, args.seed)
    cursor = 0; ema = None; last_loss = None; last_grad = None
    for step in range(1, MAX_STEPS + 1):
        if cursor >= len(order):
            epoch += 1; order = shuffled_epoch_indices(cache_manifest["shard_ranges"]["train"], epoch, args.seed); cursor = 0
        batch_indices = order[cursor:cursor+BATCH_SIZE]; cursor += len(batch_indices)
        mask = torch.rand(len(batch_indices), generator=augmentation) < 0.5
        xf = torch.from_numpy(np.asarray(train_f[batch_indices])).to(device)
        xr = torch.from_numpy(np.asarray(train_r[batch_indices])).to(device)
        y = torch.from_numpy(np.asarray(train_y[batch_indices])).to(device)
        mask_device = mask.to(device)
        x = torch.where(mask_device[:, None, None], xr, xf)
        y = torch.where(mask_device[:, None, None], y.flip(1), y)
        optimizer.zero_grad(set_to_none=True)
        loss = F.poisson_nll_loss(head(x), y, log_input=False, full=True,
                                  eps=1e-8, reduction="mean")
        if not torch.isfinite(loss):
            raise FloatingPointError(f"nonfinite train loss at step {step}")
        loss.backward()
        grad = torch.nn.utils.clip_grad_norm_(head.parameters(), GRAD_CLIP, error_if_nonfinite=True)
        optimizer.step()
        last_loss = float(loss.detach()); last_grad = float(grad.detach())
        ema = last_loss if ema is None else 0.98 * ema + 0.02 * last_loss
        if step % VALIDATION_INTERVAL == 0:
            value = validation_loss(head, valid_f, valid_y, device)
            if value < best:
                best, best_step = value, step
                tmp = trial / f"best_head.pt.tmp.{os.getpid()}"
                torch.save(head.state_dict(), tmp); os.replace(tmp, trial / "best_head.pt")
            rows.append({"optimizer_step": step, "train_loss": last_loss,
                         "train_loss_ema": ema, "validation_poisson_nll": value,
                         "best_validation_nll_so_far": best,
                         "gradient_norm_preclip": last_grad,
                         "wall_clock_seconds": time.monotonic() - started})
            print(f"[lr={lr:g}] step={step} train_ema={ema:.6f} valid={value:.8f} best={best:.8f}", flush=True)
    fields = list(rows[0])
    with trajectory.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t", lineterminator="\n")
        writer.writeheader(); writer.writerows(rows)
    trial_manifest = {
        "record_type": "completed_validation_only_lr_trial", "contract": payload,
        "learning_rate": lr, "initialization_sha256": initial_hash,
        "best_validation_poisson_nll": best, "best_optimizer_step": best_step,
        "test_used": False, "final_optimizer_step": MAX_STEPS,
    }
    atomic_json(trial / "trial_manifest.json", trial_manifest)
    files = []
    for path in [trajectory, trial / "trial_manifest.json", trial / "best_head.pt"]:
        files.append({"name": path.name, "sha256": sha256(path)})
    atomic_json(complete, {"files": files, **trial_manifest})
    print(f"TRIAL COMPLETE: lr={lr}")


def analyze(args, c, payload):
    summary_rows = []
    for lr in LRS:
        label = f"lr_{lr:.0e}".replace("-", "m")
        trial = c["run_root"] / "trials" / label
        if not (trial / "completion.json").is_file():
            raise FileNotFoundError(f"missing completed trial: {trial}")
        rows = read_tsv(trial / "trajectory.tsv")
        trace = {int(row["optimizer_step"]): float(row["validation_poisson_nll"]) for row in rows}
        required = [0, 5000, 10000, 20000, 30000, 35000, 40000]
        if any(step not in trace for step in required):
            raise ValueError(f"lr={lr}: incomplete trajectory")
        best_step = min(trace, key=trace.get); best = trace[best_step]
        improve_after_5k = (trace[5000] - best) / abs(trace[5000])
        improve_final_5k = (trace[35000] - min(trace[s] for s in trace if 35000 <= s <= 40000)) / abs(trace[35000])
        final_window = [trace[s] for s in sorted(trace) if 35000 <= s <= 40000]
        window_range = (max(final_window) - min(final_window)) / abs(final_window[0])
        plateaued = 0 <= improve_final_5k < 0.001 and window_range < 0.002
        increases = sum(b > a for a, b in zip([trace[s] for s in sorted(trace)][:-1], [trace[s] for s in sorted(trace)][1:]))
        unstable = trace[40000] > best * 1.05 or increases > (len(trace) - 1) * 0.3
        summary_rows.append({
            "learning_rate": lr, "best_validation_poisson_nll": best,
            "best_optimizer_step": best_step,
            "validation_nll_step_5000": trace[5000], "validation_nll_step_10000": trace[10000],
            "validation_nll_step_20000": trace[20000], "validation_nll_step_30000": trace[30000],
            "validation_nll_step_40000": trace[40000],
            "relative_improvement_after_5000": improve_after_5k,
            "relative_improvement_final_5000": improve_final_5k,
            "plateaued": str(plateaued).lower(), "instability_or_divergence": str(unstable).lower(),
        })
    table = c["run_root"] / "convergence_summary.tsv"
    with table.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(summary_rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader(); writer.writerows(summary_rows)
    traces = {}
    for lr in LRS:
        label = f"lr_{lr:.0e}".replace("-", "m")
        traces[lr] = [(int(row["optimizer_step"]), float(row["validation_poisson_nll"]))
                      for row in read_tsv(c["run_root"] / "trials" / label / "trajectory.tsv")]
    all_values = [value for trace in traces.values() for _, value in trace]
    left, right, top, bottom = 70, 780, 30, 430
    ymin, ymax = min(all_values), max(all_values)
    def point(step, value):
        x = left + (right-left) * step / MAX_STEPS
        y = top + (bottom-top) * (value-ymin) / max(ymax-ymin, 1e-12)
        return f"{x:.2f},{y:.2f}"
    colors = {1e-4: "#0072B2", 3e-4: "#009E73", 1e-3: "#D55E00"}
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="820" height="480" viewBox="0 0 820 480">',
           '<rect width="100%" height="100%" fill="white"/>',
           f'<line x1="{left}" y1="{bottom}" x2="{right}" y2="{bottom}" stroke="black"/>',
           f'<line x1="{left}" y1="{top}" x2="{left}" y2="{bottom}" stroke="black"/>',
           '<text x="425" y="468" text-anchor="middle" font-family="sans-serif">Optimizer step</text>',
           '<text x="18" y="230" text-anchor="middle" transform="rotate(-90 18 230)" font-family="sans-serif">Validation Poisson NLL</text>']
    for offset, (lr, trace) in enumerate(traces.items()):
        svg.append(f'<polyline fill="none" stroke="{colors[lr]}" stroke-width="2" points="' +
                   " ".join(point(step, value) for step, value in trace) + '"/>')
        svg.append(f'<text x="620" y="{50 + 20*offset}" fill="{colors[lr]}" font-family="sans-serif">LR {lr:g}</text>')
    svg.append('</svg>')
    (c["run_root"] / "validation_convergence.svg").write_text("\n".join(svg) + "\n")
    stable_plateaued = [row for row in summary_rows if row["plateaued"] == "true" and row["instability_or_divergence"] == "false"]
    recommendation = {"status": "insufficient_evidence_of_convergence", "recommended_protocol": None}
    if stable_plateaued:
        minimum = min(float(row["best_validation_poisson_nll"]) for row in stable_plateaued)
        continuity = next((row for row in stable_plateaued if float(row["learning_rate"]) == 3e-4 and
                           float(row["best_validation_poisson_nll"]) <= minimum * 1.01), None)
        chosen = continuity or min(stable_plateaued, key=lambda row: float(row["best_validation_poisson_nll"]))
        best_step = int(chosen["best_optimizer_step"])
        comfortable = min(MAX_STEPS, max(10000, int(math.ceil(best_step / 5000) * 5000 + 5000)))
        recommendation = {"status": "recommendation_available",
                          "recommended_protocol": {"learning_rate": float(chosen["learning_rate"]),
                          "maximum_steps": comfortable, "validation_interval": VALIDATION_INTERVAL,
                          "selection": "best validation Poisson NLL; test excluded"},
                          "continuity_preference": "prefer 3e-4 when within 1% of best plateaued LR"}
    atomic_json(c["run_root"] / "protocol_recommendation.json", recommendation)
    files = []
    for path in sorted(c["run_root"].rglob("*")):
        if path.is_file() and path.name != "OUTPUT_SHA256SUMS":
            files.append((sha256(path), str(path.relative_to(c["run_root"]))))
    with (c["run_root"] / "OUTPUT_SHA256SUMS").open("w") as handle:
        for digest, relative in files:
            handle.write(f"{digest}  {relative}\n")
    print(f"CONVERGENCE SUMMARY: {table}")
    print(json.dumps(recommendation, indent=2))


def run(args):
    c, payload = preflight(args)
    c["run_root"].parent.mkdir(parents=True, exist_ok=True)
    contract_path = c["run_root"] / "study_contract.json"
    if c["run_root"].exists():
        if not contract_path.is_file() or json.loads(contract_path.read_text()) != payload:
            raise FileExistsError(f"existing study root has no matching contract: {c['run_root']}")
    else:
        c["run_root"].mkdir()
        atomic_json(contract_path, payload)
        provenance = {"git_branch": git(c["repo"], "branch", "--show-current"),
                      "git_commit": git(c["repo"], "rev-parse", "HEAD"),
                      "git_status_short": git(c["repo"], "status", "--short"),
                      "singularity_image": str(args.singularity_image),
                      "singularity_image_sha256": sha256(args.singularity_image),
                      "executed_command": args.executed_command,
                      "start_time_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        atomic_json(c["run_root"] / "provenance.json", provenance)
    cache_manifest = generate_cache(args, c, payload)
    for lr in LRS:
        train_trial(args, c, payload, cache_manifest, lr)
    analyze(args, c, payload)


def parser():
    result = argparse.ArgumentParser()
    result.add_argument("action", choices=("preflight", "run", "analyze"))
    result.add_argument("--repo-root", type=Path, required=True)
    result.add_argument("--output-root", type=Path, required=True)
    result.add_argument("--subset", required=True)
    result.add_argument("--seed", type=int, required=True)
    result.add_argument("--singularity-image", type=Path, required=True)
    result.add_argument("--executed-command", default="")
    return result


def main():
    args = parser().parse_args()
    if args.action == "preflight": preflight(args)
    elif args.action == "run": run(args)
    else:
        c, payload = preflight(args)
        analyze(args, c, payload)


if __name__ == "__main__":
    main()

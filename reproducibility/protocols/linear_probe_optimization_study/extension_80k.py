#!/usr/bin/env python3
"""Validation-only 80k extension of the frozen-feature probe study.

This program treats the completed 40k study and its feature cache as immutable
inputs.  It starts new 3e-4 and 1e-3 trajectories from the original head
initialization and writes only beneath ``extension_80k``.
"""

import argparse
import csv
import hashlib
import importlib.util
import json
import math
import os
import platform
import random
import subprocess
import time
from pathlib import Path

import numpy as np


ORIGINAL_STUDY_SHA256 = "ca6d7c2b9cc9967798384a3cee77cde8d001769b4aeb16f056df2c9416cc6c86"
ORIGINAL_WRAPPER_SHA256 = "721a6b58f1224c816917cd85c6f13def16f4352fe5fe278ced201d4ced414459"
ORIGINAL_CACHE_MANIFEST_SHA256 = "ca5ae5baaca949dcb5ab07375391c69a5e647dc908c359168a640ff47d400e60"
INITIAL_HEAD_SHA256 = "89819f4fd75441b5bcd9ef6ff2390c60d5a776ab406aebe2b27310cbb185c219"
DATASET_ID = "dataset_403c3e65774b1253"
SUBSET = "tair10_targets_8_rep1"
SEED = 42
LRS = (3e-4, 1e-3)
MAX_STEPS = 80000
VALIDATION_INTERVAL = 500
RESUME_INTERVAL = 5000
BATCH_SIZE = 2
WEIGHT_DECAY = 1e-4
GRAD_CLIP = 1.0
FEATURE_WIDTH = 3072
TRACKS = 16
REPRODUCE_STEPS = (500, 1000, 5000, 10000, 20000, 30000, 40000)
REPRODUCE_RTOL = 1e-7
REPRODUCE_ATOL = 1e-9
PLATEAU_IMPROVEMENT_LIMIT = 0.001
PLATEAU_RANGE_LIMIT = 0.002
MATERIAL_OPTIMUM_DIFFERENCE = 0.01


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(8 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def canonical_hash(value):
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"),
                         allow_nan=False).encode()
    return hashlib.sha256(encoded).hexdigest()


def atomic_json(path, value):
    path = Path(path)
    temporary = path.with_name(path.name + f".tmp.{os.getpid()}")
    with temporary.open("w") as handle:
        json.dump(value, handle, indent=2, sort_keys=True, allow_nan=False)
        handle.write("\n")
    os.replace(temporary, path)


def atomic_torch_save(path, value, torch):
    path = Path(path)
    temporary = path.with_name(path.name + f".tmp.{os.getpid()}")
    torch.save(value, temporary)
    os.replace(temporary, path)


def read_tsv(path):
    with Path(path).open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def atomic_tsv(path, rows):
    path = Path(path)
    temporary = path.with_name(path.name + f".tmp.{os.getpid()}")
    fields = list(rows[0])
    with temporary.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t",
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    os.replace(temporary, path)


def lr_label(lr):
    return f"lr_{lr:.0e}".replace("-", "m")


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args],
                                   text=True).strip()


def load_original_module(repo):
    path = repo / "reproducibility/protocols/linear_probe_optimization_study/study.py"
    spec = importlib.util.spec_from_file_location("linear_probe_study_40k", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def verify_original_inputs(args, emit=True):
    repo = args.repo_root.resolve()
    study_root = args.study_output_root.resolve()
    expected_root = Path("/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/linear_probe_optimization_study")
    if study_root != expected_root:
        raise ValueError("study output root does not match the immutable study")
    if args.subset != SUBSET or args.seed != SEED:
        raise ValueError("extension is restricted to tair10_targets_8_rep1 seed 42")
    if os.environ.get("CUBLAS_WORKSPACE_CONFIG") != ":4096:8":
        raise ValueError(
            "CUBLAS_WORKSPACE_CONFIG=:4096:8 must be set before Python starts"
        )
    source = repo / "reproducibility/protocols/linear_probe_optimization_study/study.py"
    wrapper = repo / "reproducibility/protocols/linear_probe_optimization_study/run_linear_probe_optimization_study.sh"
    if sha256(source) != ORIGINAL_STUDY_SHA256:
        raise ValueError("original 40k study implementation changed")
    if sha256(wrapper) != ORIGINAL_WRAPPER_SHA256:
        raise ValueError("original 40k study wrapper changed")
    original = study_root / SUBSET / "seed42"
    cache = original / "feature_cache"
    cache_manifest_path = cache / "cache_manifest.json"
    if sha256(cache_manifest_path) != ORIGINAL_CACHE_MANIFEST_SHA256:
        raise ValueError("original feature-cache manifest changed")
    cache_manifest = json.loads(cache_manifest_path.read_text())
    contract = cache_manifest.get("contract", {})
    if contract.get("dataset_id") != DATASET_ID:
        raise ValueError("dataset ID mismatch")
    if contract.get("subset") != SUBSET or contract.get("probe", {}).get("seed") != SEED:
        raise ValueError("original subset/seed contract mismatch")
    if contract.get("assays", []).count("ATAC") != 8 or contract.get("assays", []).count("CHIP") != 8:
        raise ValueError("original subset is not exactly 8 ATAC + 8 ChIP")
    if contract.get("test_split_policy") != "not resolved, opened, cached, evaluated, or used for selection":
        raise ValueError("original test-exclusion contract mismatch")
    required_cache = {
        "train_forward.npy", "train_reverse_complement.npy", "train_targets.npy",
        "valid_forward.npy", "valid_targets.npy", "initial_linear_head.pt",
    }
    declared = {item["name"]: item["sha256"] for item in cache_manifest["files"]}
    if set(declared) != required_cache:
        raise ValueError("unexpected feature-cache file set")
    for name, wanted in declared.items():
        path = cache / name
        if not path.is_file() or sha256(path) != wanted:
            raise ValueError(f"feature-cache hash mismatch: {path}")
    if declared["initial_linear_head.pt"] != INITIAL_HEAD_SHA256:
        raise ValueError("initial linear-head identity mismatch")
    originals = {}
    for lr in LRS:
        trial = original / "trials" / lr_label(lr)
        completion = json.loads((trial / "completion.json").read_text())
        if (completion.get("final_optimizer_step") != 40000 or
                completion.get("learning_rate") != lr or
                completion.get("initialization_sha256") != INITIAL_HEAD_SHA256 or
                completion.get("test_used") is not False):
            raise ValueError(f"original 40k trial contract mismatch: {lr}")
        for item in completion["files"]:
            if sha256(trial / item["name"]) != item["sha256"]:
                raise ValueError(f"original 40k trial hash mismatch: {lr}")
        originals[lr] = trial / "trajectory.tsv"
    extension = original / "extension_80k"
    if emit:
        print("LINEAR-PROBE 80K EXTENSION PREFLIGHT")
        print(f"dataset_id: {DATASET_ID}")
        print(f"subset: {SUBSET}; tracks: 16; ATAC: 8; ChIP: 8; seed: {SEED}")
        print("learning_rates: 0.0003, 0.001; maximum_steps: 80000")
        print("deterministic_cublas: CUBLAS_WORKSPACE_CONFIG=:4096:8")
        print(f"immutable_cache: {cache}")
        print(f"extension_output: {extension}")
        print("test split: structurally excluded")
        print("STATUS: PASS")
    return {"repo": repo, "original": original, "cache": cache,
            "cache_manifest": cache_manifest, "original_trajectories": originals,
            "extension": extension, "source": source, "wrapper": wrapper}


def extension_contract(args, context):
    extension_source = context["repo"] / "reproducibility/protocols/linear_probe_optimization_study/extension_80k.py"
    extension_wrapper = context["repo"] / "reproducibility/protocols/linear_probe_optimization_study/run_extension_80k.sh"
    return {
        "schema": 1,
        "record_type": "linear_probe_validation_only_extension_contract",
        "dataset_id": DATASET_ID,
        "subset": SUBSET,
        "seed": SEED,
        "immutable_original_study_root": str(context["original"]),
        "immutable_cache_manifest_sha256": ORIGINAL_CACHE_MANIFEST_SHA256,
        "initialization_sha256": INITIAL_HEAD_SHA256,
        "source_40k_study_sha256": ORIGINAL_STUDY_SHA256,
        "workflow_files": {str(extension_source): sha256(extension_source),
                           str(extension_wrapper): sha256(extension_wrapper)},
        "probe": {
            "architecture": "Linear(3072,16)+Softplus",
            "learning_rates": list(LRS),
            "maximum_steps": MAX_STEPS,
            "validation_interval": VALIDATION_INTERVAL,
            "resume_interval": RESUME_INTERVAL,
            "optimizer": "AdamW",
            "weight_decay": WEIGHT_DECAY,
            "batch_size": BATCH_SIZE,
            "gradient_accumulation": 1,
            "gradient_clip_norm": GRAD_CLIP,
            "precision": "float32",
            "scheduler": None,
            "loss": "PoissonNLL(log_input=False,full=True,eps=1e-8,mean)",
            "shuffle_buffer": 128,
            "training_reverse_complement": True,
            "validation_augmentation": False,
            "deterministic_algorithms": True,
            "cublas_workspace_config": ":4096:8",
            "selection": "lowest finite validation Poisson NLL; no test use",
        },
        "reproduction": {"steps": list(REPRODUCE_STEPS),
                         "relative_tolerance": REPRODUCE_RTOL,
                         "absolute_tolerance": REPRODUCE_ATOL},
        "plateau": {"final_window_steps": 5000,
                    "relative_improvement_strictly_less_than": PLATEAU_IMPROVEMENT_LIMIT,
                    "relative_range_strictly_less_than": PLATEAU_RANGE_LIMIT},
        "selection_between_lrs": {
            "material_relative_validation_nll_difference": MATERIAL_OPTIMUM_DIFFERENCE,
            "continuity_rule": "prefer 3e-4 only when both plateau and best NLL values differ by less than 1%",
        },
        "test_split_policy": "not resolved, opened, cached, evaluated, or used for selection",
    }


def capture_rng_state(torch, augmentation):
    return {
        "python_random": random.getstate(),
        "numpy_random": np.random.get_state(),
        "torch_cpu": torch.get_rng_state(),
        "torch_cuda": torch.cuda.get_rng_state_all() if torch.cuda.is_available() else [],
        "augmentation": augmentation.get_state(),
    }


def restore_rng_state(torch, augmentation, state):
    random.setstate(state["python_random"])
    np.random.set_state(state["numpy_random"])
    torch.set_rng_state(state["torch_cpu"])
    if torch.cuda.is_available():
        torch.cuda.set_rng_state_all(state["torch_cuda"])
    augmentation.set_state(state["augmentation"])


def resume_sidecars(trial):
    return sorted(trial.glob("resume_step_*.json"))


def save_resume(trial, step, head, optimizer, augmentation, epoch, cursor,
                ema, last_loss, last_grad, best, best_step, best_sha, rows,
                elapsed_seconds, contract_hash, torch):
    checkpoint = trial / f"resume_step_{step:06d}.pt"
    state = {
        "record_type": "exact_linear_probe_resume_state",
        "optimizer_step": step,
        "head_state": head.state_dict(),
        "optimizer_state": optimizer.state_dict(),
        "rng_state": capture_rng_state(torch, augmentation),
        "epoch": epoch,
        "cursor": cursor,
        "ema": ema,
        "last_loss": last_loss,
        "last_gradient_norm_preclip": last_grad,
        "best_validation_poisson_nll": best,
        "best_optimizer_step": best_step,
        "best_head_sha256": best_sha,
        "trajectory_rows": rows,
        "elapsed_seconds": elapsed_seconds,
        "contract_sha256": contract_hash,
    }
    atomic_torch_save(checkpoint, state, torch)
    sidecar = {
        "record_type": "exact_linear_probe_resume_checkpoint",
        "optimizer_step": step,
        "checkpoint": checkpoint.name,
        "checkpoint_sha256": sha256(checkpoint),
        "contract_sha256": contract_hash,
        "next_minibatch_state": {"epoch": epoch, "cursor": cursor},
        "best_validation_poisson_nll": best,
        "best_optimizer_step": best_step,
        "best_head_sha256": best_sha,
        "test_used": False,
    }
    atomic_json(trial / f"resume_step_{step:06d}.json", sidecar)


def load_resume(trial, contract_hash, head, optimizer, augmentation, torch):
    sidecars = resume_sidecars(trial)
    if not sidecars:
        raise FileExistsError(f"incomplete extension trial has no resumable checkpoint: {trial}")
    sidecar = json.loads(sidecars[-1].read_text())
    checkpoint = trial / sidecar["checkpoint"]
    if (sidecar.get("contract_sha256") != contract_hash or
            sha256(checkpoint) != sidecar.get("checkpoint_sha256")):
        raise ValueError(f"resume identity mismatch: {checkpoint}")
    state = torch.load(checkpoint, map_location="cpu", weights_only=False)
    if state.get("contract_sha256") != contract_hash:
        raise ValueError("resume-state contract mismatch")
    head.load_state_dict(state["head_state"], strict=True)
    optimizer.load_state_dict(state["optimizer_state"])
    restore_rng_state(torch, augmentation, state["rng_state"])
    best_path = trial / "best_head.pt"
    if sha256(best_path) != state["best_head_sha256"]:
        raise ValueError("best-head identity mismatch at resume")
    return state


def validation_loss(head, features, targets, device, torch):
    import torch.nn.functional as F
    head.eval()
    total = 0.0
    count = 0
    with torch.inference_mode():
        for start in range(0, len(features), BATCH_SIZE):
            # The cache is a read-only memmap. Copy only this minibatch so
            # torch never aliases a non-writable NumPy view. Values are
            # unchanged and the multi-GB cache is never materialized in RAM.
            x = torch.from_numpy(
                np.array(features[start:start+BATCH_SIZE], copy=True)
            ).to(device)
            y = torch.from_numpy(
                np.array(targets[start:start+BATCH_SIZE], copy=True)
            ).to(device)
            loss = F.poisson_nll_loss(head(x), y, log_input=False, full=True,
                                      eps=1e-8, reduction="none")
            if not torch.isfinite(loss).all():
                raise FloatingPointError("nonfinite validation loss")
            total += loss.double().sum().item()
            count += loss.numel()
    return total / count


def train_trial(args, context, contract, lr):
    import torch
    from torch import nn
    import torch.nn.functional as F
    original_module = load_original_module(context["repo"])
    trial = context["extension"] / "trials" / lr_label(lr)
    completion_path = trial / "completion.json"
    contract_hash = canonical_hash(contract)
    if completion_path.is_file():
        completion = json.loads(completion_path.read_text())
        if completion.get("contract_sha256") != contract_hash:
            raise ValueError(f"completed extension contract mismatch: {trial}")
        for item in completion["files"]:
            if sha256(trial / item["name"]) != item["sha256"]:
                raise ValueError(f"completed extension hash mismatch: {trial}")
        print(f"EXTENSION VERIFIED/SKIPPED: lr={lr:g}")
        return
    if not torch.cuda.is_available():
        raise RuntimeError("80k extension requires CUDA")
    trial.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)
    torch.cuda.manual_seed_all(SEED)
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
    torch.use_deterministic_algorithms(True)
    device = torch.device("cuda")
    cache = context["cache"]
    train_f = np.load(cache / "train_forward.npy", mmap_mode="r")
    train_r = np.load(cache / "train_reverse_complement.npy", mmap_mode="r")
    train_y = np.load(cache / "train_targets.npy", mmap_mode="r")
    valid_f = np.load(cache / "valid_forward.npy", mmap_mode="r")
    valid_y = np.load(cache / "valid_targets.npy", mmap_mode="r")
    head = nn.Sequential(nn.Linear(FEATURE_WIDTH, TRACKS), nn.Softplus()).to(device).float()
    initial = torch.load(cache / "initial_linear_head.pt", map_location="cpu", weights_only=True)
    head[0].load_state_dict(initial, strict=True)
    optimizer = torch.optim.AdamW(head.parameters(), lr=lr, weight_decay=WEIGHT_DECAY)
    augmentation = torch.Generator().manual_seed(SEED)
    ranges = context["cache_manifest"]["shard_ranges"]["train"]
    epoch = 0
    cursor = 0
    ema = last_loss = last_grad = None
    elapsed_offset = 0.0
    start_step = 0
    if trial.exists() and resume_sidecars(trial):
        state = load_resume(trial, contract_hash, head, optimizer, augmentation, torch)
        start_step = int(state["optimizer_step"])
        epoch = int(state["epoch"])
        cursor = int(state["cursor"])
        ema = state["ema"]
        last_loss = state["last_loss"]
        last_grad = state["last_gradient_norm_preclip"]
        best = float(state["best_validation_poisson_nll"])
        best_step = int(state["best_optimizer_step"])
        rows = state["trajectory_rows"]
        elapsed_offset = float(state["elapsed_seconds"])
        print(f"EXACT RESUME: lr={lr:g} step={start_step}")
    elif any(trial.iterdir()):
        raise FileExistsError(f"incomplete non-resumable extension trial: {trial}")
    else:
        best = validation_loss(head, valid_f, valid_y, device, torch)
        best_step = 0
        atomic_torch_save(trial / "best_head.pt", head.state_dict(), torch)
        rows = [{"optimizer_step": 0, "train_loss": "", "train_loss_ema": "",
                 "validation_poisson_nll": best,
                 "best_validation_nll_so_far": best,
                 "gradient_norm_preclip": "", "wall_clock_seconds": 0.0}]
    started = time.monotonic()
    for step in range(start_step + 1, MAX_STEPS + 1):
        order = original_module.shuffled_epoch_indices(ranges, epoch, SEED)
        if cursor >= len(order):
            epoch += 1
            cursor = 0
            order = original_module.shuffled_epoch_indices(ranges, epoch, SEED)
        batch_indices = order[cursor:cursor+BATCH_SIZE]
        cursor += len(batch_indices)
        mask = torch.rand(len(batch_indices), generator=augmentation) < 0.5
        xf = torch.from_numpy(np.array(train_f[batch_indices], copy=True)).to(device)
        xr = torch.from_numpy(np.array(train_r[batch_indices], copy=True)).to(device)
        y = torch.from_numpy(np.array(train_y[batch_indices], copy=True)).to(device)
        mask_device = mask.to(device)
        x = torch.where(mask_device[:, None, None], xr, xf)
        y = torch.where(mask_device[:, None, None], y.flip(1), y)
        optimizer.zero_grad(set_to_none=True)
        loss = F.poisson_nll_loss(head(x), y, log_input=False, full=True,
                                  eps=1e-8, reduction="mean")
        if not torch.isfinite(loss):
            raise FloatingPointError(f"nonfinite train loss at step {step}")
        loss.backward()
        grad = torch.nn.utils.clip_grad_norm_(head.parameters(), GRAD_CLIP,
                                             error_if_nonfinite=True)
        optimizer.step()
        last_loss = float(loss.detach())
        last_grad = float(grad.detach())
        ema = last_loss if ema is None else 0.98 * ema + 0.02 * last_loss
        if step % VALIDATION_INTERVAL == 0:
            value = validation_loss(head, valid_f, valid_y, device, torch)
            if value < best:
                best = value
                best_step = step
                atomic_torch_save(trial / "best_head.pt", head.state_dict(), torch)
            elapsed = elapsed_offset + time.monotonic() - started
            rows.append({"optimizer_step": step, "train_loss": last_loss,
                         "train_loss_ema": ema, "validation_poisson_nll": value,
                         "best_validation_nll_so_far": best,
                         "gradient_norm_preclip": last_grad,
                         "wall_clock_seconds": elapsed})
            print(f"[extension lr={lr:g}] step={step} train_ema={ema:.6f} "
                  f"valid={value:.8f} best={best:.8f}", flush=True)
        if step % RESUME_INTERVAL == 0:
            elapsed = elapsed_offset + time.monotonic() - started
            save_resume(trial, step, head, optimizer, augmentation, epoch, cursor,
                        ema, last_loss, last_grad, best, best_step,
                        sha256(trial / "best_head.pt"), rows, elapsed,
                        contract_hash, torch)
    trajectory = trial / "trajectory.tsv"
    atomic_tsv(trajectory, rows)
    manifest = {
        "record_type": "completed_validation_only_80k_extension_trial",
        "contract_sha256": contract_hash,
        "learning_rate": lr,
        "initialization_sha256": INITIAL_HEAD_SHA256,
        "best_validation_poisson_nll": best,
        "best_optimizer_step": best_step,
        "final_optimizer_step": MAX_STEPS,
        "final_resume_checkpoint": f"resume_step_{MAX_STEPS:06d}.pt",
        "test_used": False,
    }
    atomic_json(trial / "trial_manifest.json", manifest)
    files = []
    for path in [trajectory, trial / "trial_manifest.json", trial / "best_head.pt",
                 trial / f"resume_step_{MAX_STEPS:06d}.pt",
                 trial / f"resume_step_{MAX_STEPS:06d}.json"]:
        files.append({"name": path.name, "sha256": sha256(path)})
    atomic_json(completion_path, {**manifest, "files": files})
    print(f"EXTENSION COMPLETE: lr={lr:g}")


def reproduce_40k(context, lr, extension_rows):
    original_rows = read_tsv(context["original_trajectories"][lr])
    old = {int(row["optimizer_step"]): float(row["validation_poisson_nll"])
           for row in original_rows}
    new = {int(row["optimizer_step"]): float(row["validation_poisson_nll"])
           for row in extension_rows}
    comparisons = []
    for step in REPRODUCE_STEPS:
        absolute = abs(new[step] - old[step])
        tolerance = REPRODUCE_ATOL + REPRODUCE_RTOL * abs(old[step])
        comparisons.append({"learning_rate": lr, "optimizer_step": step,
                            "original_validation_nll": old[step],
                            "extension_validation_nll": new[step],
                            "absolute_difference": absolute,
                            "tolerance": tolerance,
                            "within_tolerance": str(absolute <= tolerance).lower(),
                            "bitwise_equal_decimal": str(new[step] == old[step]).lower()})
    return comparisons


def analyze(context, contract):
    extension = context["extension"]
    reproduction = []
    traces = {}
    rows_by_lr = {}
    for lr in LRS:
        trial = extension / "trials" / lr_label(lr)
        completion = json.loads((trial / "completion.json").read_text())
        if completion.get("final_optimizer_step") != MAX_STEPS:
            raise ValueError(f"incomplete 80k extension: {lr}")
        rows = read_tsv(trial / "trajectory.tsv")
        rows_by_lr[lr] = rows
        traces[lr] = {int(row["optimizer_step"]): float(row["validation_poisson_nll"])
                      for row in rows}
        reproduction.extend(reproduce_40k(context, lr, rows))
    atomic_tsv(extension / "reproduction_through_40k.tsv", reproduction)
    reproduction_pass = all(row["within_tolerance"] == "true" for row in reproduction)
    summary = []
    milestones = list(range(40000, 80001, 5000))
    for lr in LRS:
        trace = traces[lr]
        final_steps = list(range(75000, 80001, 500))
        final_values = [trace[step] for step in final_steps]
        best_step = min(trace, key=trace.get)
        best = trace[best_step]
        gain_40k = trace[40000] - best
        final_gain = trace[75000] - min(final_values)
        final_range = max(final_values) - min(final_values)
        relative_gain = final_gain / abs(trace[75000])
        relative_range = final_range / abs(trace[75000])
        improving = sum(trace[b] < trace[a]
                        for a, b in zip(final_steps[-11:-1], final_steps[-10:]))
        plateaued = (relative_gain < PLATEAU_IMPROVEMENT_LIMIT and
                     relative_range < PLATEAU_RANGE_LIMIT)
        row_by_step = {int(row["optimizer_step"]): row for row in rows_by_lr[lr]}
        item = {"learning_rate": lr}
        for step in milestones:
            item[f"validation_nll_step_{step}"] = trace[step]
            item[f"training_loss_ema_step_{step}"] = float(row_by_step[step]["train_loss_ema"])
        item.update({
            "best_validation_poisson_nll": best,
            "best_optimizer_step": best_step,
            "gain_40000_to_best": gain_40k,
            "relative_gain_40000_to_best": gain_40k / abs(trace[40000]),
            "gain_final_5000": final_gain,
            "relative_gain_final_5000": relative_gain,
            "validation_range_final_5000": final_range,
            "relative_validation_range_final_5000": relative_range,
            "improving_intervals_final_10": improving,
            "plateaued": str(plateaued).lower(),
            "wall_clock_seconds": float(row_by_step[80000]["wall_clock_seconds"]),
            "reproduced_40k": str(all(x["within_tolerance"] == "true" for x in reproduction
                                      if float(x["learning_rate"]) == lr)).lower(),
        })
        summary.append(item)
    atomic_tsv(extension / "convergence_summary_80k.tsv", summary)
    recommendation = {
        "status": "reproduction_failed" if not reproduction_pass else "insufficient_evidence_of_convergence",
        "recommended_protocol": None,
        "test_used": False,
        "selection_rule": "validation only; 3e-4 preferred only if both plateau and best NLL differs by <1%",
    }
    if reproduction_pass:
        plateaued = [row for row in summary if row["plateaued"] == "true"]
        if plateaued:
            by_lr = {float(row["learning_rate"]): row for row in plateaued}
            best_row = min(plateaued, key=lambda row: float(row["best_validation_poisson_nll"]))
            chosen = best_row
            if 3e-4 in by_lr and 1e-3 in by_lr:
                low = float(best_row["best_validation_poisson_nll"])
                historical = float(by_lr[3e-4]["best_validation_poisson_nll"])
                if (historical - low) / abs(low) < MATERIAL_OPTIMUM_DIFFERENCE:
                    chosen = by_lr[3e-4]
            best_step = int(chosen["best_optimizer_step"])
            ceiling = min(MAX_STEPS, int(math.ceil((best_step + 10000) / 5000) * 5000))
            recommendation = {
                "status": "recommendation_available",
                "recommended_protocol": {
                    "learning_rate": float(chosen["learning_rate"]),
                    "maximum_steps": ceiling,
                    "validation_interval": VALIDATION_INTERVAL,
                    "checkpoint_selection": "lowest finite validation Poisson NLL",
                    "precision": "float32", "optimizer": "AdamW",
                    "weight_decay": WEIGHT_DECAY, "batch_size": BATCH_SIZE,
                    "training_reverse_complement": True, "seed": SEED,
                },
                "test_used": False,
                "material_difference_threshold": MATERIAL_OPTIMUM_DIFFERENCE,
            }
    atomic_json(extension / "protocol_recommendation_80k.json", recommendation)
    files = []
    for path in sorted(extension.rglob("*")):
        if path.is_file() and path.name != "OUTPUT_SHA256SUMS":
            files.append((sha256(path), str(path.relative_to(extension))))
    with (extension / "OUTPUT_SHA256SUMS").open("w") as handle:
        for digest, relative in files:
            handle.write(f"{digest}  {relative}\n")
    print(f"40K REPRODUCTION: {'PASS' if reproduction_pass else 'FAIL'}")
    print(json.dumps(recommendation, indent=2))
    if not reproduction_pass:
        raise RuntimeError("80k trajectories failed to reproduce original 40k study")


def run(args):
    context = verify_original_inputs(args)
    contract = extension_contract(args, context)
    extension = context["extension"]
    contract_path = extension / "extension_contract.json"
    if extension.exists():
        if not contract_path.is_file() or json.loads(contract_path.read_text()) != contract:
            raise FileExistsError(f"existing extension has no matching contract: {extension}")
    else:
        extension.mkdir()
        atomic_json(contract_path, contract)
        provenance = {
            "record_type": "linear_probe_80k_extension_provenance",
            "git_branch": git(context["repo"], "branch", "--show-current"),
            "git_commit": git(context["repo"], "rev-parse", "HEAD"),
            "git_status_short": git(context["repo"], "status", "--short"),
            "singularity_image": str(args.singularity_image),
            "singularity_image_sha256": sha256(args.singularity_image),
            "executed_command": args.executed_command,
            "start_time_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "python": platform.python_version(),
            "test_used": False,
        }
        atomic_json(extension / "provenance.json", provenance)
    for lr in LRS:
        train_trial(args, context, contract, lr)
    analyze(context, contract)


def parser():
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=("preflight", "run", "analyze"))
    p.add_argument("--repo-root", type=Path, required=True)
    p.add_argument("--study-output-root", type=Path, required=True)
    p.add_argument("--subset", required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--singularity-image", type=Path, required=True)
    p.add_argument("--executed-command", default="")
    return p


def main():
    args = parser().parse_args()
    if args.action == "preflight":
        context = verify_original_inputs(args)
        extension_contract(args, context)
    elif args.action == "run":
        run(args)
    else:
        context = verify_original_inputs(args)
        analyze(context, extension_contract(args, context))


if __name__ == "__main__":
    main()

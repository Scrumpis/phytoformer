#!/usr/bin/env python3
"""Exact validation-only continuation of the winning 1e-3 probe to 120k.

The completed step-80,000 resume checkpoint is immutable input.  This program
writes only beneath ``continuation_120k`` and never resolves a test split.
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
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np


DATASET_ID = "dataset_403c3e65774b1253"
SUBSET = "tair10_targets_8_rep1"
SEED = 42
LR = 1e-3
SOURCE_STEP = 80000
MAX_STEPS = 120000
VALIDATION_INTERVAL = 500
RESUME_INTERVAL = 5000
BATCH_SIZE = 2
WEIGHT_DECAY = 1e-4
GRAD_CLIP = 1.0
FEATURE_WIDTH = 3072
TRACKS = 16
PLATEAU_IMROVEMENT_LIMIT = 0.001
PLATEAU_RANGE_LIMIT = 0.002

EXTENSION_SOURCE_SHA256 = "8f092a334c96f9c75b42a4d8e1edfa27c4603304e63020be91aafd3df6c3334a"
EXTENSION_WRAPPER_SHA256 = "0413242e67bbbecdf70fb4184d206c62d6827536d13256d92ba3c88fa0e8be27"
EXTENSION_CONTRACT_SHA256 = "faa6bc5a8c80beaef730879828972d80dc636ca2fbeacb714457057dd8552d42"
EXTENSION_OUTPUT_MANIFEST_SHA256 = "b12cc39180099d0ec26b818d1498dceeb1902e5ccfb08d25ab507304c83bfe83"
SOURCE_COMPLETION_SHA256 = "c404ef11f7f9c341364942ea510dc86efe0f560295494745db5d641747fea653"
SOURCE_RESUME_SHA256 = "ef34ee2412b093c75685059fcbc2d42384bc586b19ef55f11ed086e45c9a5f06"
SOURCE_SIDECAR_SHA256 = "b80c794fa1ddb4728dd838a7a4a6568f536e37ce97747329c122268997ae9eef"
SOURCE_BEST_HEAD_SHA256 = "3549e55e0d022bc88a8eddcaf7d6724732f6ff163822b10f92cc346c29bb008a"
SOURCE_TRAJECTORY_SHA256 = "111b04433aa9575f40abc213c42160f1ad6186fd46a00ceba6a3b90eec5d9853"
SOURCE_CONTRACT_HASH = "4884732fd9171e443111cf178ff819d0baa063f175094aff37feb8df30542e6c"
CACHE_MANIFEST_SHA256 = "ca5ae5baaca949dcb5ab07375391c69a5e647dc908c359168a640ff47d400e60"
INITIAL_HEAD_SHA256 = "89819f4fd75441b5bcd9ef6ff2390c60d5a776ab406aebe2b27310cbb185c219"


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


def read_tsv(path):
    with Path(path).open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args],
                                   text=True).strip()


def import_extension(repo):
    path = repo / "reproducibility/protocols/linear_probe_optimization_study/extension_80k.py"
    spec = importlib.util.spec_from_file_location("linear_probe_extension_80k", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def verify_sha_manifest(root, manifest_path):
    seen = set()
    for line in manifest_path.read_text().splitlines():
        digest, relative = line.split("  ", 1)
        if relative in seen or relative.startswith("/") or ".." in Path(relative).parts:
            raise ValueError("unsafe or duplicate path in 80k SHA manifest")
        seen.add(relative)
        path = root / relative
        if not path.is_file() or sha256(path) != digest:
            raise ValueError(f"80k output hash mismatch: {path}")


def source_paths(args):
    run_root = args.study_output_root.resolve() / SUBSET / "seed42"
    extension = run_root / "extension_80k"
    trial = extension / "trials/lr_1em03"
    return {
        "run_root": run_root,
        "extension": extension,
        "trial": trial,
        "cache": run_root / "feature_cache",
        "checkpoint": trial / "resume_step_080000.pt",
        "sidecar": trial / "resume_step_080000.json",
        "best_head": trial / "best_head.pt",
        "trajectory": trial / "trajectory.tsv",
        "completion": trial / "completion.json",
        "output": run_root / "continuation_120k",
    }


def validate_source(args, load_state=True, emit=True):
    import torch
    repo = args.repo_root.resolve()
    expected_root = Path("/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/linear_probe_optimization_study")
    if args.study_output_root.resolve() != expected_root:
        raise ValueError("study output root does not match the immutable study")
    if args.subset != SUBSET or args.seed != SEED:
        raise ValueError("continuation is restricted to tair10_targets_8_rep1 seed 42")
    if os.environ.get("CUBLAS_WORKSPACE_CONFIG") != ":4096:8":
        raise ValueError("CUBLAS_WORKSPACE_CONFIG=:4096:8 must be set before Python starts")
    paths = source_paths(args)
    source = repo / "reproducibility/protocols/linear_probe_optimization_study/extension_80k.py"
    wrapper = repo / "reproducibility/protocols/linear_probe_optimization_study/run_extension_80k.sh"
    if sha256(source) != EXTENSION_SOURCE_SHA256 or sha256(wrapper) != EXTENSION_WRAPPER_SHA256:
        raise ValueError("80k workflow implementation changed")
    manifest = paths["extension"] / "OUTPUT_SHA256SUMS"
    if sha256(manifest) != EXTENSION_OUTPUT_MANIFEST_SHA256:
        raise ValueError("80k output manifest identity mismatch")
    verify_sha_manifest(paths["extension"], manifest)
    expected = {
        paths["extension"] / "extension_contract.json": EXTENSION_CONTRACT_SHA256,
        paths["completion"]: SOURCE_COMPLETION_SHA256,
        paths["checkpoint"]: SOURCE_RESUME_SHA256,
        paths["sidecar"]: SOURCE_SIDECAR_SHA256,
        paths["best_head"]: SOURCE_BEST_HEAD_SHA256,
        paths["trajectory"]: SOURCE_TRAJECTORY_SHA256,
        paths["cache"] / "cache_manifest.json": CACHE_MANIFEST_SHA256,
    }
    for path, digest in expected.items():
        if not path.is_file() or sha256(path) != digest:
            raise ValueError(f"pinned source identity mismatch: {path}")
    cache_manifest = json.loads((paths["cache"] / "cache_manifest.json").read_text())
    cache_contract = cache_manifest["contract"]
    if cache_contract.get("dataset_id") != DATASET_ID or cache_contract.get("subset") != SUBSET:
        raise ValueError("cache dataset/subset mismatch")
    if cache_contract.get("assays", []).count("ATAC") != 8 or cache_contract.get("assays", []).count("CHIP") != 8:
        raise ValueError("cache is not exactly 8 ATAC + 8 ChIP")
    if cache_contract.get("test_split_policy") != "not resolved, opened, cached, evaluated, or used for selection":
        raise ValueError("cache test-exclusion policy mismatch")
    declared = {item["name"]: item["sha256"] for item in cache_manifest["files"]}
    required = {"train_forward.npy", "train_reverse_complement.npy", "train_targets.npy",
                "valid_forward.npy", "valid_targets.npy", "initial_linear_head.pt"}
    if set(declared) != required or declared["initial_linear_head.pt"] != INITIAL_HEAD_SHA256:
        raise ValueError("unexpected cache file contract")
    for name, digest in declared.items():
        if sha256(paths["cache"] / name) != digest:
            raise ValueError(f"cache hash mismatch: {name}")
    sidecar = json.loads(paths["sidecar"].read_text())
    completion = json.loads(paths["completion"].read_text())
    if (sidecar.get("optimizer_step") != SOURCE_STEP or
            sidecar.get("checkpoint_sha256") != SOURCE_RESUME_SHA256 or
            sidecar.get("contract_sha256") != SOURCE_CONTRACT_HASH or
            sidecar.get("next_minibatch_state") != {"epoch": 337, "cursor": 262} or
            sidecar.get("test_used") is not False):
        raise ValueError("step-80k sidecar contract mismatch")
    if (completion.get("final_optimizer_step") != SOURCE_STEP or
            completion.get("learning_rate") != LR or
            completion.get("contract_sha256") != SOURCE_CONTRACT_HASH or
            completion.get("test_used") is not False):
        raise ValueError("completed 80k trial contract mismatch")
    context = {"repo": repo, "cache_manifest": cache_manifest, **paths}
    if load_state:
        state = torch.load(paths["checkpoint"], map_location="cpu", weights_only=False)
        required_state = {"head_state", "optimizer_state", "rng_state", "epoch", "cursor",
                          "ema", "best_validation_poisson_nll", "best_optimizer_step",
                          "best_head_sha256", "trajectory_rows", "elapsed_seconds"}
        if not required_state.issubset(state):
            raise ValueError("step-80k checkpoint lacks exact-resume fields")
        if (state.get("optimizer_step") != SOURCE_STEP or state.get("epoch") != 337 or
                state.get("cursor") != 262 or state.get("contract_sha256") != SOURCE_CONTRACT_HASH or
                state.get("best_head_sha256") != SOURCE_BEST_HEAD_SHA256 or
                state.get("best_optimizer_step") != 80000 or
                not math.isclose(state.get("best_validation_poisson_nll"), 13.831345718444203,
                                 rel_tol=0, abs_tol=1e-12)):
            raise ValueError("step-80k resume contents mismatch")
        groups = state["optimizer_state"].get("param_groups", [])
        if len(groups) != 1 or groups[0].get("lr") != LR or groups[0].get("weight_decay") != WEIGHT_DECAY:
            raise ValueError("step-80k optimizer settings mismatch")
        rows = state["trajectory_rows"]
        if len(rows) != 161 or int(rows[-1]["optimizer_step"]) != SOURCE_STEP:
            raise ValueError("step-80k validation trajectory is incomplete")
        context["source_state"] = state
        context["next_batch"] = preview_next_batch(context, state, torch)
    if emit:
        print("LINEAR-PROBE 80K -> 120K CONTINUATION PREFLIGHT")
        print(f"dataset_id: {DATASET_ID}")
        print(f"subset: {SUBSET}; tracks: 16; ATAC: 8; ChIP: 8; seed: {SEED}")
        print(f"immutable_resume: {paths['checkpoint']}")
        print(f"immutable_resume_sha256: {SOURCE_RESUME_SHA256}")
        if load_state:
            print(f"next_minibatch: {context['next_batch']}")
        print(f"continuation_output: {paths['output']}")
        print("test split: structurally excluded")
        print("STATUS: PASS")
    return context


def preview_next_batch(context, state, torch):
    extension = import_extension(context["repo"])
    order = extension.load_original_module(context["repo"]).shuffled_epoch_indices(
        context["cache_manifest"]["shard_ranges"]["train"], int(state["epoch"]), SEED)
    epoch, cursor = int(state["epoch"]), int(state["cursor"])
    if cursor >= len(order):
        epoch += 1
        cursor = 0
        order = extension.load_original_module(context["repo"]).shuffled_epoch_indices(
            context["cache_manifest"]["shard_ranges"]["train"], epoch, SEED)
    indices = [int(x) for x in order[cursor:cursor+BATCH_SIZE]]
    generator = torch.Generator()
    generator.set_state(state["rng_state"]["augmentation"])
    rc_mask = [bool(x) for x in (torch.rand(len(indices), generator=generator) < 0.5).tolist()]
    return {"epoch": epoch, "cursor_before": cursor, "indices": indices,
            "reverse_complement": rc_mask}


def continuation_contract(args, context):
    source = context["repo"] / "reproducibility/protocols/linear_probe_optimization_study/continuation_120k.py"
    wrapper = context["repo"] / "reproducibility/protocols/linear_probe_optimization_study/run_continuation_120k.sh"
    return {
        "schema": 1,
        "record_type": "exact_linear_probe_80k_to_120k_continuation_contract",
        "dataset_id": DATASET_ID, "subset": SUBSET, "seed": SEED,
        "source": {
            "resume_checkpoint": str(context["checkpoint"]),
            "resume_checkpoint_sha256": SOURCE_RESUME_SHA256,
            "resume_sidecar_sha256": SOURCE_SIDECAR_SHA256,
            "completed_trial_sha256": SOURCE_COMPLETION_SHA256,
            "best_head_sha256": SOURCE_BEST_HEAD_SHA256,
            "trajectory_sha256": SOURCE_TRAJECTORY_SHA256,
            "extension_output_manifest_sha256": EXTENSION_OUTPUT_MANIFEST_SHA256,
            "optimizer_step": SOURCE_STEP,
            "next_minibatch": context["next_batch"],
        },
        "probe": {
            "architecture": "Linear(3072,16)+Softplus", "learning_rate": LR,
            "source_step": SOURCE_STEP, "maximum_steps": MAX_STEPS,
            "validation_interval": VALIDATION_INTERVAL, "resume_interval": RESUME_INTERVAL,
            "optimizer": "AdamW", "weight_decay": WEIGHT_DECAY,
            "batch_size": BATCH_SIZE, "gradient_accumulation": 1,
            "gradient_clip_norm": GRAD_CLIP, "precision": "float32",
            "scheduler": None, "loss": "PoissonNLL(log_input=False,full=True,eps=1e-8,mean)",
            "training_reverse_complement": True, "reverse_complement_target_bin_reversal": True,
            "validation_augmentation": False, "deterministic_algorithms": True,
            "cublas_workspace_config": ":4096:8",
            "selection": "lowest finite validation Poisson NLL; no test use",
        },
        "restored_state": ["linear head", "AdamW optimizer", "optimizer step",
                           "shuffle epoch/cursor", "Python RNG", "NumPy RNG",
                           "Torch CPU/CUDA RNG", "RC augmentation RNG", "training-loss EMA",
                           "best validation NLL/step/head", "validation trajectory"],
        "plateau": {"final_window_steps": 5000,
                    "relative_improvement_strictly_less_than": PLATEAU_IMROVEMENT_LIMIT,
                    "relative_range_strictly_less_than": PLATEAU_RANGE_LIMIT},
        "workflow_files": {str(source): sha256(source), str(wrapper): sha256(wrapper)},
        "test_split_policy": "not resolved, opened, cached, evaluated, or used for selection",
    }


def validation_loss(head, features, targets, device, torch):
    import torch.nn.functional as functional
    head.eval()
    total = 0.0
    count = 0
    with torch.inference_mode():
        for start in range(0, len(features), BATCH_SIZE):
            x = torch.from_numpy(np.array(features[start:start+BATCH_SIZE], copy=True)).to(device)
            y = torch.from_numpy(np.array(targets[start:start+BATCH_SIZE], copy=True)).to(device)
            loss = functional.poisson_nll_loss(head(x), y, log_input=False, full=True,
                                               eps=1e-8, reduction="none")
            if not torch.isfinite(loss).all():
                raise FloatingPointError("nonfinite validation loss")
            total += loss.double().sum().item()
            count += loss.numel()
    return total / count


def save_resume(context, contract_hash, step, head, optimizer, augmentation,
                epoch, cursor, ema, last_loss, last_grad, best, best_step,
                best_sha, rows, elapsed, torch):
    output = context["output"]
    checkpoint = output / f"resume_step_{step:06d}.pt"
    state = {
        "record_type": "exact_linear_probe_resume_state",
        "continuation_source_resume_sha256": SOURCE_RESUME_SHA256,
        "optimizer_step": step, "head_state": head.state_dict(),
        "optimizer_state": optimizer.state_dict(),
        "rng_state": import_extension(context["repo"]).capture_rng_state(torch, augmentation),
        "epoch": epoch, "cursor": cursor, "ema": ema, "last_loss": last_loss,
        "last_gradient_norm_preclip": last_grad,
        "best_validation_poisson_nll": best, "best_optimizer_step": best_step,
        "best_head_sha256": best_sha, "trajectory_rows": rows,
        "elapsed_seconds": elapsed, "contract_sha256": contract_hash,
    }
    atomic_torch_save(checkpoint, state, torch)
    atomic_json(output / f"resume_step_{step:06d}.json", {
        "record_type": "exact_linear_probe_continuation_resume_checkpoint",
        "optimizer_step": step, "checkpoint": checkpoint.name,
        "checkpoint_sha256": sha256(checkpoint), "contract_sha256": contract_hash,
        "continuation_source_resume_sha256": SOURCE_RESUME_SHA256,
        "next_minibatch_state": {"epoch": epoch, "cursor": cursor},
        "best_validation_poisson_nll": best, "best_optimizer_step": best_step,
        "best_head_sha256": best_sha, "test_used": False,
    })


def load_continuation_resume(context, contract_hash, head, optimizer, augmentation, torch):
    output = context["output"]
    sidecars = sorted(output.glob("resume_step_*.json"))
    if not sidecars:
        raise FileExistsError("partial continuation has no exact-resume checkpoint")
    sidecar = json.loads(sidecars[-1].read_text())
    checkpoint = output / sidecar["checkpoint"]
    if (sidecar.get("contract_sha256") != contract_hash or
            sidecar.get("continuation_source_resume_sha256") != SOURCE_RESUME_SHA256 or
            sha256(checkpoint) != sidecar.get("checkpoint_sha256")):
        raise ValueError("continuation resume identity mismatch")
    state = torch.load(checkpoint, map_location="cpu", weights_only=False)
    if state.get("contract_sha256") != contract_hash:
        raise ValueError("continuation resume contract mismatch")
    head.load_state_dict(state["head_state"], strict=True)
    optimizer.load_state_dict(state["optimizer_state"])
    import_extension(context["repo"]).restore_rng_state(torch, augmentation, state["rng_state"])
    if sha256(output / "best_head.pt") != state["best_head_sha256"]:
        raise ValueError("continuation best-head identity mismatch")
    return state


def initialize_or_resume(args, context, contract, torch):
    from torch import nn
    output = context["output"]
    contract_hash = canonical_hash(contract)
    device = torch.device("cuda")
    head = nn.Sequential(nn.Linear(FEATURE_WIDTH, TRACKS), nn.Softplus()).to(device).float()
    optimizer = torch.optim.AdamW(head.parameters(), lr=LR, weight_decay=WEIGHT_DECAY)
    augmentation = torch.Generator()
    sidecars = sorted(output.glob("resume_step_*.json")) if output.exists() else []
    if sidecars:
        state = load_continuation_resume(context, contract_hash, head, optimizer, augmentation, torch)
        print(f"EXACT CONTINUATION RESUME: step={state['optimizer_step']}")
        return head, optimizer, augmentation, state
    allowed = {"continuation_contract.json", "provenance.json", "best_head.pt"}
    if output.exists() and any(p.name not in allowed for p in output.iterdir()):
        raise FileExistsError("non-resumable files exist in continuation output")
    state = context["source_state"]
    head.load_state_dict(state["head_state"], strict=True)
    optimizer.load_state_dict(state["optimizer_state"])
    import_extension(context["repo"]).restore_rng_state(torch, augmentation, state["rng_state"])
    shutil.copyfile(context["best_head"], output / "best_head.pt")
    if sha256(output / "best_head.pt") != SOURCE_BEST_HEAD_SHA256:
        raise ValueError("failed to copy source best head exactly")
    return head, optimizer, augmentation, state


def train(args, context, contract):
    import torch
    import torch.nn.functional as functional
    if not torch.cuda.is_available():
        raise RuntimeError("120k continuation requires CUDA")
    output = context["output"]
    completion_path = output / "completion.json"
    contract_hash = canonical_hash(contract)
    if completion_path.is_file():
        completion = json.loads(completion_path.read_text())
        if completion.get("contract_sha256") != contract_hash:
            raise ValueError("completed continuation contract mismatch")
        for item in completion["files"]:
            if sha256(output / item["name"]) != item["sha256"]:
                raise ValueError("completed continuation output hash mismatch")
        print("CONTINUATION VERIFIED/SKIPPED: already complete")
        return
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
    head, optimizer, augmentation, state = initialize_or_resume(args, context, contract, torch)
    start_step = int(state["optimizer_step"])
    if start_step < SOURCE_STEP or start_step > MAX_STEPS:
        raise ValueError("invalid continuation start step")
    epoch, cursor = int(state["epoch"]), int(state["cursor"])
    ema, last_loss = state["ema"], state["last_loss"]
    last_grad = state["last_gradient_norm_preclip"]
    best, best_step = float(state["best_validation_poisson_nll"]), int(state["best_optimizer_step"])
    rows = [dict(row) for row in state["trajectory_rows"]]
    for row in rows:
        row.setdefault("continuation_wall_clock_seconds", 0.0 if int(row["optimizer_step"]) == SOURCE_STEP else "")
    source_elapsed = float(context["source_state"]["elapsed_seconds"])
    elapsed_offset = float(state["elapsed_seconds"])
    continuation_offset = max(0.0, elapsed_offset - source_elapsed)
    extension = import_extension(context["repo"])
    original = extension.load_original_module(context["repo"])
    ranges = context["cache_manifest"]["shard_ranges"]["train"]
    started = time.monotonic()
    for step in range(start_step + 1, MAX_STEPS + 1):
        order = original.shuffled_epoch_indices(ranges, epoch, SEED)
        if cursor >= len(order):
            epoch += 1
            cursor = 0
            order = original.shuffled_epoch_indices(ranges, epoch, SEED)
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
        loss = functional.poisson_nll_loss(head(x), y, log_input=False, full=True,
                                           eps=1e-8, reduction="mean")
        if not torch.isfinite(loss):
            raise FloatingPointError(f"nonfinite train loss at step {step}")
        loss.backward()
        grad = torch.nn.utils.clip_grad_norm_(head.parameters(), GRAD_CLIP,
                                             error_if_nonfinite=True)
        optimizer.step()
        last_loss, last_grad = float(loss.detach()), float(grad.detach())
        ema = 0.98 * ema + 0.02 * last_loss
        if step % VALIDATION_INTERVAL == 0:
            value = validation_loss(head, valid_f, valid_y, device, torch)
            if value < best:
                best, best_step = value, step
                atomic_torch_save(output / "best_head.pt", head.state_dict(), torch)
            continuation_elapsed = continuation_offset + time.monotonic() - started
            rows.append({"optimizer_step": step, "train_loss": last_loss,
                         "train_loss_ema": ema, "validation_poisson_nll": value,
                         "best_validation_nll_so_far": best,
                         "gradient_norm_preclip": last_grad,
                         "wall_clock_seconds": source_elapsed + continuation_elapsed,
                         "continuation_wall_clock_seconds": continuation_elapsed})
            print(f"[continuation lr=0.001] step={step} train_ema={ema:.6f} "
                  f"valid={value:.8f} best={best:.8f}", flush=True)
        if step % RESUME_INTERVAL == 0:
            continuation_elapsed = continuation_offset + time.monotonic() - started
            save_resume(context, contract_hash, step, head, optimizer, augmentation,
                        epoch, cursor, ema, last_loss, last_grad, best, best_step,
                        sha256(output / "best_head.pt"), rows,
                        source_elapsed + continuation_elapsed, torch)
    atomic_tsv(output / "trajectory_0_to_120k.tsv", rows)
    manifest = {
        "record_type": "completed_exact_linear_probe_80k_to_120k_continuation",
        "contract_sha256": contract_hash, "learning_rate": LR,
        "source_optimizer_step": SOURCE_STEP, "final_optimizer_step": MAX_STEPS,
        "source_resume_checkpoint_sha256": SOURCE_RESUME_SHA256,
        "best_validation_poisson_nll": best, "best_optimizer_step": best_step,
        "final_resume_checkpoint": "resume_step_120000.pt", "test_used": False,
    }
    atomic_json(output / "continuation_manifest.json", manifest)
    files = []
    for path in [output / "trajectory_0_to_120k.tsv", output / "continuation_manifest.json",
                 output / "best_head.pt", output / "resume_step_120000.pt",
                 output / "resume_step_120000.json"]:
        files.append({"name": path.name, "sha256": sha256(path)})
    atomic_json(completion_path, {**manifest, "files": files})


def analyze(context, contract):
    output = context["output"]
    completion = json.loads((output / "completion.json").read_text())
    if completion.get("final_optimizer_step") != MAX_STEPS or completion.get("test_used") is not False:
        raise ValueError("continuation is not complete and validation-only")
    for item in completion["files"]:
        if sha256(output / item["name"]) != item["sha256"]:
            raise ValueError("continuation completion hash mismatch")
    rows = read_tsv(output / "trajectory_0_to_120k.tsv")
    by_step = {int(row["optimizer_step"]): row for row in rows}
    milestones = list(range(80000, 120001, 5000))
    trace = {step: float(row["validation_poisson_nll"]) for step, row in by_step.items()}
    final_steps = list(range(115000, 120001, 500))
    final_values = [trace[step] for step in final_steps]
    best_step = min(trace, key=trace.get)
    best = trace[best_step]
    final_best = min(final_values)
    final_gain = trace[115000] - final_best
    final_range = max(final_values) - min(final_values)
    relative_gain = final_gain / abs(trace[115000])
    relative_range = final_range / abs(trace[115000])
    improving = sum(trace[b] < trace[a] for a, b in zip(final_steps[-11:-1], final_steps[-10:]))
    plateaued = relative_gain < PLATEAU_IMROVEMENT_LIMIT and relative_range < PLATEAU_RANGE_LIMIT
    summary = {"learning_rate": LR}
    for step in milestones:
        summary[f"validation_nll_step_{step}"] = trace[step]
        summary[f"training_loss_ema_step_{step}"] = float(by_step[step]["train_loss_ema"])
    summary.update({
        "best_validation_poisson_nll": best, "best_optimizer_step": best_step,
        "gain_80000_to_best": trace[80000] - best,
        "relative_gain_80000_to_best": (trace[80000] - best) / abs(trace[80000]),
        "gain_final_5000": final_gain, "relative_gain_final_5000": relative_gain,
        "validation_range_final_5000": final_range,
        "relative_validation_range_final_5000": relative_range,
        "improving_intervals_final_10": improving, "plateaued": str(plateaued).lower(),
        "continuation_wall_clock_seconds": float(by_step[120000]["continuation_wall_clock_seconds"]),
        "cumulative_wall_clock_seconds": float(by_step[120000]["wall_clock_seconds"]),
    })
    atomic_tsv(output / "convergence_summary_120k.tsv", [summary])
    recommendation = {
        "status": "converged" if plateaued else "exact_resume_to_160k_warranted",
        "global_learning_rate": LR if plateaued else None,
        "recommended_global_maximum_steps": 120000 if plateaued else None,
        "checkpoint_selection": "lowest finite validation Poisson NLL",
        "reason": ("both predeclared final-5k plateau conditions passed"
                   if plateaued else "one or both predeclared final-5k plateau conditions failed"),
        "next_action": ("set up but do not launch the final 21-probe workflow"
                        if plateaued else "continue this exact trajectory from 120k to 160k"),
        "test_used": False,
    }
    atomic_json(output / "protocol_decision_120k.json", recommendation)
    files = []
    for path in sorted(output.rglob("*")):
        if path.is_file() and path.name != "OUTPUT_SHA256SUMS":
            files.append((sha256(path), str(path.relative_to(output))))
    with (output / "OUTPUT_SHA256SUMS").open("w") as handle:
        for digest, relative in files:
            handle.write(f"{digest}  {relative}\n")
    print(json.dumps(recommendation, indent=2))


def run(args):
    context = validate_source(args)
    contract = continuation_contract(args, context)
    output = context["output"]
    contract_path = output / "continuation_contract.json"
    if output.exists():
        if not contract_path.is_file() or json.loads(contract_path.read_text()) != contract:
            raise FileExistsError(f"existing continuation has no matching contract: {output}")
    else:
        output.mkdir()
        atomic_json(contract_path, contract)
        atomic_json(output / "provenance.json", {
            "record_type": "linear_probe_120k_continuation_provenance",
            "git_branch": git(context["repo"], "branch", "--show-current"),
            "git_commit": git(context["repo"], "rev-parse", "HEAD"),
            "git_status_short": git(context["repo"], "status", "--short"),
            "singularity_image": str(args.singularity_image),
            "singularity_image_sha256": sha256(args.singularity_image),
            "executed_command": args.executed_command,
            "start_time_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "python": platform.python_version(), "test_used": False,
        })
    train(args, context, contract)
    analyze(context, contract)


def parser():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("preflight", "run", "analyze"))
    parser.add_argument("--repo-root", type=Path, required=True)
    parser.add_argument("--study-output-root", type=Path, required=True)
    parser.add_argument("--subset", required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--singularity-image", type=Path, required=True)
    parser.add_argument("--executed-command", default="")
    return parser


def main():
    args = parser().parse_args()
    if args.action == "preflight":
        context = validate_source(args)
        continuation_contract(args, context)
    elif args.action == "run":
        run(args)
    else:
        context = validate_source(args)
        analyze(context, continuation_contract(args, context))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Validation-only correlation saturation analysis for the 1e-3 probe.

This reads frozen validation features/targets and exact milestone resume states.
It never resolves or opens test records.
"""

import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path

import numpy as np
import torch
from scipy.stats import pearsonr, spearmanr


DATASET_ID = "dataset_403c3e65774b1253"
SUBSET = "tair10_targets_8_rep1"
SEED = 42
MILESTONES = (40000, 60000, 80000, 90000, 100000, 110000, 120000)
CHECKPOINT_SHA256 = {
    40000: "66e5253fe59690628e347ae3853d9b46c768eb9e7b6b551cad5976caa5d1429e",
    60000: "56cf6fb61e4c674b5333eb0e7393716c0f93121665c6f1691251b61d2f48340e",
    80000: "ef34ee2412b093c75685059fcbc2d42384bc586b19ef55f11ed086e45c9a5f06",
    90000: "7a40dfd84ecb92c276550806c126f7a817b02ffede4f62e922397e7ba7cec98b",
    100000: "22e8d017e6bce6ea70c86c05369d8c9a41fd245a56ef980e9abee0852c7cac94",
    110000: "8053c8856834c50458aa618c685860493979f9e774f0bd49779f7597e2d230c3",
    120000: "4d57cbc83e6d01f506c36cffd49118753a244e2673324709447c0e7463727d9b",
}
EXTENSION_OUTPUT_SHA256 = "b12cc39180099d0ec26b818d1498dceeb1902e5ccfb08d25ab507304c83bfe83"
CONTINUATION_OUTPUT_SHA256 = "9b4eb408d3cfec908fb1fcd0395e35a62a6fce489406d71805abdb9a956fc2ee"
CACHE_MANIFEST_SHA256 = "ca5ae5baaca949dcb5ab07375391c69a5e647dc908c359168a640ff47d400e60"
FORMAL_IMPROVEMENT_LIMIT = 0.001
FORMAL_RANGE_LIMIT = 0.002


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(8 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def atomic_json(path, value):
    temporary = Path(str(path) + f".tmp.{os.getpid()}")
    with temporary.open("w") as handle:
        json.dump(value, handle, indent=2, sort_keys=True, allow_nan=False)
        handle.write("\n")
    os.replace(temporary, path)


def atomic_tsv(path, rows):
    temporary = Path(str(path) + f".tmp.{os.getpid()}")
    with temporary.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t",
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    os.replace(temporary, path)


def verify_manifest(root, manifest):
    for line in manifest.read_text().splitlines():
        digest, relative = line.split("  ", 1)
        path = root / relative
        if not path.is_file() or sha256(path) != digest:
            raise ValueError(f"source hash mismatch: {path}")


def checkpoint_path(run_root, step):
    branch = "extension_80k/trials/lr_1em03" if step <= 80000 else "continuation_120k"
    return run_root / branch / f"resume_step_{step:06d}.pt"


def per_track_correlations(predictions, targets):
    predictions = predictions.reshape(-1, predictions.shape[-1])
    targets = targets.reshape(-1, targets.shape[-1])
    pearson, spearman = [], []
    for index in range(predictions.shape[-1]):
        p, y = predictions[:, index], targets[:, index]
        if not np.isfinite(p).all() or not np.isfinite(y).all() or np.ptp(p) == 0 or np.ptp(y) == 0:
            raise ValueError(f"undefined validation correlation for track {index}")
        pearson.append(float(pearsonr(p, y).statistic))
        spearman.append(float(spearmanr(p, y).statistic))
    return np.asarray(pearson), np.asarray(spearman)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--study-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run_root = args.study_root.resolve() / SUBSET / "seed42"
    cache = run_root / "feature_cache"
    extension = run_root / "extension_80k"
    continuation = run_root / "continuation_120k"
    if sha256(extension / "OUTPUT_SHA256SUMS") != EXTENSION_OUTPUT_SHA256:
        raise ValueError("80k output-manifest identity mismatch")
    if sha256(continuation / "OUTPUT_SHA256SUMS") != CONTINUATION_OUTPUT_SHA256:
        raise ValueError("120k output-manifest identity mismatch")
    verify_manifest(extension, extension / "OUTPUT_SHA256SUMS")
    verify_manifest(continuation, continuation / "OUTPUT_SHA256SUMS")
    cache_manifest_path = cache / "cache_manifest.json"
    if sha256(cache_manifest_path) != CACHE_MANIFEST_SHA256:
        raise ValueError("cache-manifest identity mismatch")
    cache_manifest = json.loads(cache_manifest_path.read_text())
    contract = cache_manifest["contract"]
    if (contract.get("dataset_id") != DATASET_ID or contract.get("subset") != SUBSET or
            contract.get("test_split_policy") != "not resolved, opened, cached, evaluated, or used for selection"):
        raise ValueError("validation cache contract mismatch")
    assays, accessions = contract["assays"], contract["accessions"]
    if assays != ["ATAC"] * 8 + ["CHIP"] * 8:
        raise ValueError("unexpected assay ordering")
    declared = {item["name"]: item["sha256"] for item in cache_manifest["files"]}
    for name in ("valid_forward.npy", "valid_targets.npy"):
        if sha256(cache / name) != declared[name]:
            raise ValueError(f"validation cache hash mismatch: {name}")
    with (continuation / "convergence_summary_120k.tsv").open(newline="") as handle:
        formal_summary = next(csv.DictReader(handle, delimiter="\t"))
    # Read the authoritative trajectory for exact milestone NLL values.
    with (continuation / "trajectory_0_to_120k.tsv").open(newline="") as handle:
        trajectory = {int(row["optimizer_step"]): row for row in csv.DictReader(handle, delimiter="\t")}
    features = np.load(cache / "valid_forward.npy", mmap_mode="r")
    targets = np.load(cache / "valid_targets.npy", mmap_mode="r")
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is required to reproduce the study validation path")
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
    torch.use_deterministic_algorithms(True)
    device = torch.device("cuda")
    output = args.output.resolve()
    if output.exists():
        raise FileExistsError(f"refusing existing analysis output: {output}")
    output.mkdir(parents=True)
    summaries, track_rows = [], []
    for step in MILESTONES:
        checkpoint = checkpoint_path(run_root, step)
        if sha256(checkpoint) != CHECKPOINT_SHA256[step]:
            raise ValueError(f"milestone checkpoint changed: {step}")
        state = torch.load(checkpoint, map_location="cpu", weights_only=False)
        if state.get("optimizer_step") != step:
            raise ValueError(f"checkpoint step mismatch: {step}")
        head = torch.nn.Sequential(torch.nn.Linear(3072, 16), torch.nn.Softplus()).to(device).float()
        head.load_state_dict(state["head_state"], strict=True)
        head.eval()
        predictions, poisson_sum, poisson_count = [], 0.0, 0
        with torch.inference_mode():
            for start in range(0, len(features), 2):
                x = torch.from_numpy(np.array(features[start:start+2], copy=True)).to(device)
                y = torch.from_numpy(np.array(targets[start:start+2], copy=True)).to(device)
                prediction = head(x)
                element_loss = torch.nn.functional.poisson_nll_loss(
                    prediction, y, log_input=False, full=True, eps=1e-8, reduction="none")
                poisson_sum += element_loss.double().sum().item()
                poisson_count += element_loss.numel()
                predictions.append(prediction.cpu().numpy())
        predictions = np.concatenate(predictions).astype(np.float32, copy=False)
        observed = np.asarray(targets, dtype=np.float32)
        pearson, spearman = per_track_correlations(predictions, observed)
        nll = float(trajectory[step]["validation_poisson_nll"])
        recomputed_nll = poisson_sum / poisson_count
        if not math.isclose(nll, recomputed_nll, rel_tol=1e-7, abs_tol=1e-9):
            raise ValueError(f"stored/recomputed NLL mismatch at {step}: {nll} vs {recomputed_nll}")
        assay_values = {}
        for assay in ("ATAC", "CHIP"):
            mask = np.asarray([value == assay for value in assays])
            assay_values[assay] = (float(np.median(pearson[mask])), float(np.mean(pearson[mask])))
        summaries.append({
            "optimizer_step": step, "checkpoint": str(checkpoint),
            "checkpoint_sha256": CHECKPOINT_SHA256[step], "validation_poisson_nll": nll,
            "median_pearson": float(np.median(pearson)), "mean_pearson": float(np.mean(pearson)),
            "median_spearman": float(np.median(spearman)),
            "atac_median_pearson": assay_values["ATAC"][0],
            "atac_mean_pearson": assay_values["ATAC"][1],
            "chip_median_pearson": assay_values["CHIP"][0],
            "chip_mean_pearson": assay_values["CHIP"][1],
        })
        for index in range(16):
            track_rows.append({"optimizer_step": step, "track_index": index,
                               "accession": accessions[index], "assay": assays[index],
                               "pearson_r": pearson[index], "spearman_rho": spearman[index]})
    by_step = {row["optimizer_step"]: row for row in summaries}
    comparisons = []
    for start, end in ((40000, 60000), (60000, 80000), (80000, 100000),
                       (100000, 110000), (110000, 120000), (80000, 120000),
                       (100000, 120000)):
        before, after = by_step[start]["median_pearson"], by_step[end]["median_pearson"]
        comparisons.append({"start_step": start, "end_step": end,
                            "start_median_pearson": before, "end_median_pearson": after,
                            "absolute_delta_pearson": after - before,
                            "relative_delta": (after - before) / abs(before)})
    # Practical saturation is recorded transparently, separately from formal NLL convergence.
    max_late_change = max(abs(row["absolute_delta_pearson"]) for row in comparisons
                          if row["start_step"] >= 100000)
    practical_saturation = max_late_change <= 0.003
    formal_nll = formal_summary["plateaued"].lower() == "true"
    atomic_tsv(output / "milestone_summary.tsv", summaries)
    atomic_tsv(output / "per_track_metrics.tsv", track_rows)
    atomic_tsv(output / "median_pearson_changes.tsv", comparisons)
    decision = {
        "record_type": "validation_only_linear_probe_practical_saturation_decision",
        "dataset_id": DATASET_ID, "subset": SUBSET, "seed": SEED,
        "learning_rate": 0.001, "formal_nll_convergence": formal_nll,
        "formal_nll_criterion": {"final_5k_improvement_lt": FORMAL_IMPROVEMENT_LIMIT,
                                 "final_5k_range_lt": FORMAL_RANGE_LIMIT},
        "practical_pearson_saturation": practical_saturation,
        "practical_rule": "absolute median-Pearson changes from 100k onward are all <=0.003",
        "maximum_absolute_late_delta": max_late_change,
        "test_used": False,
    }
    atomic_json(output / "decision.json", decision)
    files = []
    for path in sorted(output.iterdir()):
        if path.name != "SHA256SUMS":
            files.append((sha256(path), path.name))
    with (output / "SHA256SUMS").open("w") as handle:
        for digest, name in files:
            handle.write(f"{digest}  {name}\n")
    print(json.dumps(decision, indent=2))


if __name__ == "__main__":
    main()

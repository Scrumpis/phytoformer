#!/usr/bin/env python3
"""Strict, test-only publication evaluation of the 176-track Enformer checkpoint."""

import argparse
import csv
import hashlib
import json
import os
import platform
import random
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import scipy
from scipy.stats import pearsonr, spearmanr
import torch
import torch.nn as nn
from enformer_pytorch import from_pretrained
from enformer_pytorch.finetune import HeadAdapterWrapper
from tfrecord.torch.dataset import TFRecordDataset
from torch.amp import autocast
from torch.utils.data import DataLoader, IterableDataset


EXPECTED_SEQUENCE_LENGTH = 196_608
EXPECTED_TARGET_LENGTH = 896
EXPECTED_TRACKS = 176
EXPECTED_TEST_EXAMPLES = 46


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def git_value(repo, *args):
    return subprocess.check_output(
        ["git", "-C", str(repo), *args], text=True
    ).strip()


def assay_category(description):
    """Validated repository convention: uppercase prefix before the first colon."""
    return description.split(":", 1)[0].strip().upper()


def read_targets(path):
    with open(path, newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    required = {"index", "identifier", "description"}
    if not rows or not required.issubset(rows[0]):
        raise ValueError(f"Target metadata lacks required columns: {sorted(required)}")
    indices = [int(row["index"]) for row in rows]
    if indices != list(range(len(rows))):
        raise ValueError("Target metadata indices are not contiguous and ordered from zero")
    for row in rows:
        row["assay_category"] = assay_category(row["description"])
    return rows


def resolve_repository_path(value, repo_root):
    """Resolve an absolute or repository-relative input path.

    Older subset wrappers could prepend ``repo_root`` to an already-absolute
    path, producing ``<repo_root>/mnt/...``.  Recover that representation only
    when the malformed path does not exist and the unambiguously recovered
    absolute path does exist.
    """
    repo_root = Path(repo_root).expanduser().resolve()
    supplied = Path(value).expanduser()
    candidate = (supplied if supplied.is_absolute() else repo_root / supplied).resolve()
    if candidate.exists():
        return candidate

    repo_prefix = str(repo_root).rstrip("/")
    candidate_text = str(candidate)
    duplicated_prefix = f"{repo_prefix}/"
    if candidate_text.startswith(duplicated_prefix):
        recovered = Path(candidate_text[len(repo_prefix):])
        if recovered.is_absolute() and recovered.exists():
            return recovered.resolve()
    return candidate


def resolve_selected_targets(parent_metadata, selected_path):
    """Map an ordered subset table to zero-based parent target positions."""
    selected = read_targets(selected_path)
    parent_by_identifier = {
        row["identifier"]: index for index, row in enumerate(parent_metadata)
    }
    if len(parent_by_identifier) != len(parent_metadata):
        raise ValueError("Parent target identifiers are not unique")
    identifiers = [row["identifier"] for row in selected]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError("Selected target identifiers are duplicated")
    missing = [value for value in identifiers if value not in parent_by_identifier]
    if missing:
        raise ValueError(
            f"Selected target identifiers absent from parent metadata: {missing}"
        )
    indices = [parent_by_identifier[value] for value in identifiers]
    resolved = []
    for subset_index, (row, parent_index) in enumerate(zip(selected, indices)):
        parent = parent_metadata[parent_index]
        for field in ("identifier", "description"):
            if row[field] != parent[field]:
                raise ValueError(
                    f"Selected target {subset_index} {field} does not match parent"
                )
        resolved.append({
            **row, "index": str(subset_index), "parent_index": parent_index
        })
    return indices, resolved


class TestTFRecords(IterableDataset):
    def __init__(self, paths, input_num_tracks, selected_indices=None):
        self.paths = [str(path) for path in paths]
        self.input_num_tracks = input_num_tracks
        self.selected_indices = selected_indices

    def __iter__(self):
        description = {"sequence": "byte", "target": "byte"}
        for path in self.paths:
            records = TFRecordDataset(
                path, index_path=None, description=description, compression_type="gzip"
            )
            for example in records:
                codes = np.frombuffer(example["sequence"], dtype=np.uint8)
                if codes.size != EXPECTED_SEQUENCE_LENGTH:
                    raise ValueError(
                        f"{path}: sequence length {codes.size}, expected "
                        f"{EXPECTED_SEQUENCE_LENGTH}"
                    )
                sequence = torch.nn.functional.one_hot(
                    torch.from_numpy(codes.astype(np.int64)), num_classes=5
                ).float()[:, :4]
                buffer = example["target"]
                expected_values = EXPECTED_TARGET_LENGTH * self.input_num_tracks
                if len(buffer) == expected_values * 2:
                    values = np.frombuffer(buffer, dtype=np.float16).astype(np.float32)
                elif len(buffer) == expected_values * 4:
                    values = np.frombuffer(buffer, dtype=np.float32)
                else:
                    raise ValueError(
                        f"{path}: target buffer has {len(buffer)} bytes; expected "
                        f"{expected_values * 2} or {expected_values * 4}"
                    )
                target = values.reshape(
                    EXPECTED_TARGET_LENGTH, self.input_num_tracks
                )
                if self.selected_indices is not None:
                    target = target[:, self.selected_indices]
                yield sequence, torch.from_numpy(target.copy())


def reverse_complement(sequence):
    return sequence.flip(1)[:, :, [3, 2, 1, 0]]


def predict(model, sequence, use_rc_tta):
    with autocast(device_type="cuda", dtype=torch.bfloat16):
        forward = model(sequence)
        if not use_rc_tta:
            return forward.float()
        reverse = model(reverse_complement(sequence)).flip(1)
        return ((forward + reverse) / 2).float()


def per_track_correlations(predictions, targets):
    """Compute correlations across all examples and bins, separately per track."""
    if predictions.shape != targets.shape or predictions.ndim != 3:
        raise ValueError("Predictions and targets must have identical [N, L, T] shape")
    tracks = predictions.shape[-1]
    pearson = np.full(tracks, np.nan, dtype=np.float64)
    spearman = np.full(tracks, np.nan, dtype=np.float64)
    reasons = [""] * tracks
    for track in range(tracks):
        x = predictions[:, :, track].reshape(-1)
        y = targets[:, :, track].reshape(-1)
        finite = np.isfinite(x) & np.isfinite(y)
        if finite.sum() < 2:
            reasons[track] = "fewer than two finite prediction/target pairs"
            continue
        x, y = x[finite], y[finite]
        constant = []
        if np.ptp(x) == 0:
            constant.append("prediction")
        if np.ptp(y) == 0:
            constant.append("target")
        if constant:
            reasons[track] = "constant " + " and ".join(constant)
            continue
        pearson[track] = pearsonr(x, y).statistic
        spearman[track] = spearmanr(x, y).statistic
    return pearson, spearman, reasons


def checkpoint_output_width(state):
    """Return and cross-check the adapter output width encoded in a state dict."""
    candidates = {}
    for key, value in state.items():
        if key.endswith("to_tracks.0.weight"):
            candidates[key] = int(value.shape[0])
        elif key.endswith("to_tracks.0.bias"):
            candidates[key] = int(value.shape[0])
    if not candidates:
        raise ValueError("Checkpoint has no adapter to_tracks output tensors")
    widths = set(candidates.values())
    if len(widths) != 1:
        raise ValueError(f"Checkpoint adapter output widths disagree: {candidates}")
    return widths.pop()


def refuse_collisions(outdir):
    if outdir.exists():
        raise FileExistsError(f"Refusing to overwrite existing output directory: {outdir}")
    outdir.mkdir(parents=True)


def parse_args(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--checkpoint-sha256", required=True)
    parser.add_argument("--base-model-dir", required=True)
    parser.add_argument("--base-model-sha256", required=True)
    parser.add_argument("--test-glob", required=True)
    parser.add_argument("--statistics", required=True)
    parser.add_argument("--sequences-bed", required=True)
    parser.add_argument("--targets", required=True)
    parser.add_argument(
        "--selected-targets",
        help="Ordered subset table; full-width TFRecord targets are sliced by identifier.",
    )
    parser.add_argument(
        "--model-type",
        choices=("finetuned", "linear_probe"),
        default="finetuned",
    )
    parser.add_argument("--outdir", required=True)
    parser.add_argument("--repo-root", required=True)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--rc-tta", action="store_true")
    parser.add_argument(
        "--training-amp-mode",
        choices=("fp16", "bf16", "off", "not_applicable"),
        required=True,
        help=(
            "Training precision provenance only; evaluation always uses "
            "explicit CUDA BF16 autocast and FP32 metric tensors."
        ),
    )
    parser.add_argument(
        "--model-selection-statement",
        required=True,
        help="Auditable statement of how the checkpoint was fixed before test use.",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    start = utc_now()
    outdir = Path(args.outdir).resolve()
    refuse_collisions(outdir)
    exit_status = 1
    provenance_path = outdir / "provenance.json"
    provenance = {
        "record_type": "publication_held_out_test_evaluation",
        "start_time_utc": start,
        "completion_time_utc": None,
        "final_exit_status": None,
        "command": [sys.executable, *sys.argv],
    }
    try:
        checkpoint = Path(args.checkpoint).resolve()
        base_model_dir = Path(args.base_model_dir).resolve()
        base_weights = base_model_dir / "pytorch_model.bin"
        statistics_path = Path(args.statistics).resolve()
        bed_path = Path(args.sequences_bed).resolve()
        targets_path = Path(args.targets).resolve()
        repo = Path(args.repo_root).resolve()
        import glob
        test_paths = [Path(path).resolve() for path in sorted(glob.glob(args.test_glob))]
        if not test_paths:
            raise ValueError(f"Test glob matched no files: {args.test_glob}")
        if any(not path.name.startswith("test-") or path.suffix != ".tfr"
               for path in test_paths):
            raise ValueError("Every evaluation record must be named test-*.tfr")
        expected_tfr_dir = statistics_path.parent / "tfrecords"
        if any(path.parent != expected_tfr_dir for path in test_paths):
            raise ValueError("Test TFRecords are not in the statistics dataset directory")

        with open(statistics_path) as handle:
            statistics = json.load(handle)
        expected_statistics = {
            "num_targets": EXPECTED_TRACKS,
            "seq_length": EXPECTED_SEQUENCE_LENGTH,
            "target_length": EXPECTED_TARGET_LENGTH,
            "test_seqs": EXPECTED_TEST_EXAMPLES,
            "pool_width": 128,
        }
        for key, expected in expected_statistics.items():
            if statistics.get(key) != expected:
                raise ValueError(
                    f"statistics.json {key}={statistics.get(key)!r}, expected {expected}"
                )
        parent_metadata = read_targets(targets_path)
        if len(parent_metadata) != EXPECTED_TRACKS:
            raise ValueError(
                f"Found {len(parent_metadata)} parent target rows, expected "
                f"{EXPECTED_TRACKS}"
            )
        selected_targets_path = (
            resolve_repository_path(args.selected_targets, repo)
            if args.selected_targets else None
        )
        if selected_targets_path is None:
            selected_indices = None
            metadata = parent_metadata
        else:
            selected_indices, metadata = resolve_selected_targets(
                parent_metadata, selected_targets_path
            )
        num_tracks = len(metadata)
        if num_tracks < 1:
            raise ValueError("At least one target must be selected")

        checkpoint_hash = sha256(checkpoint)
        base_hash = sha256(base_weights)
        if checkpoint_hash != args.checkpoint_sha256:
            raise ValueError("Checkpoint SHA-256 mismatch")
        if base_hash != args.base_model_sha256:
            raise ValueError("Base-model SHA-256 mismatch")

        if not torch.cuda.is_available():
            raise RuntimeError("CUDA is required and is not visible")
        device_name = torch.cuda.get_device_name(0)
        if "H200" not in device_name:
            raise RuntimeError(f"Expected an H200, found {device_name}")
        torch.manual_seed(args.seed)
        np.random.seed(args.seed)
        random.seed(args.seed)
        torch.cuda.manual_seed_all(args.seed)
        torch.backends.cuda.matmul.allow_tf32 = True
        torch.backends.cudnn.allow_tf32 = True

        print(f"[INFO] Checkpoint SHA-256 verified: {checkpoint_hash}", flush=True)
        print(f"[INFO] Base-model SHA-256 verified: {base_hash}", flush=True)
        print(f"[INFO] Test files only: {[str(path) for path in test_paths]}", flush=True)
        print(f"[INFO] CUDA device: {device_name}", flush=True)
        print(
            "[INFO] Evaluation autocast: enabled=true device_type=cuda "
            "dtype=bfloat16",
            flush=True,
        )
        print(
            "[INFO] Evaluation predictions: converted to float32 before "
            "validation, Poisson NLL accumulation, NumPy storage, and "
            "correlation calculations",
            flush=True,
        )
        print(
            f"[INFO] Precision settings are distinct: training_amp_mode="
            f"{args.training_amp_mode}; evaluation_autocast_dtype=bfloat16",
            flush=True,
        )
        print("[INFO] Constructing the training-matched 176-track adapter", flush=True)
        enformer = from_pretrained(str(base_model_dir), local_files_only=True)
        model = HeadAdapterWrapper(
            enformer=enformer,
            num_tracks=num_tracks,
            post_transformer_embed=False,
            output_activation=nn.Softplus(),
        ).to("cuda")
        state = torch.load(checkpoint, map_location="cpu", weights_only=True)
        checkpoint_tracks = checkpoint_output_width(state)
        if checkpoint_tracks != num_tracks:
            raise ValueError(
                f"Checkpoint output width {checkpoint_tracks} != selected target "
                f"count {num_tracks}"
            )
        model.load_state_dict(state, strict=True)
        model.eval()
        print(
            "[INFO] Strict checkpoint load succeeded: missing=0 unexpected=0",
            flush=True,
        )

        loader = DataLoader(
            TestTFRecords(test_paths, EXPECTED_TRACKS, selected_indices),
            batch_size=args.batch_size,
            pin_memory=True,
            num_workers=0,
        )
        all_predictions, all_targets = [], []
        poisson_sum = 0.0
        poisson_count = 0
        with torch.inference_mode():
            for batch_index, (sequence, target) in enumerate(loader, start=1):
                sequence = sequence.to("cuda", non_blocking=True)
                target = target.to("cuda", non_blocking=True).float()
                prediction = predict(model, sequence, args.rc_tta)
                if prediction.dtype != torch.float32:
                    raise ValueError(
                        f"Prediction dtype {prediction.dtype} != torch.float32"
                    )
                if prediction.shape != target.shape:
                    raise ValueError(
                        f"Prediction shape {tuple(prediction.shape)} != "
                        f"target shape {tuple(target.shape)}"
                    )
                if not torch.isfinite(target).all() or (target < 0).any():
                    raise ValueError("Targets contain non-finite or negative values")
                if not torch.isfinite(prediction).all() or (prediction < 0).any():
                    raise ValueError("Predictions contain non-finite or negative values")
                element_loss = torch.nn.functional.poisson_nll_loss(
                    prediction, target, log_input=False, full=True,
                    eps=1e-8, reduction="none"
                )
                poisson_sum += element_loss.double().sum().item()
                poisson_count += element_loss.numel()
                all_predictions.append(prediction.cpu().numpy())
                all_targets.append(target.cpu().numpy())
                print(
                    f"[INFO] Inference batch {batch_index}: "
                    f"{sum(x.shape[0] for x in all_targets)} examples",
                    flush=True,
                )

        predictions = np.concatenate(all_predictions)
        targets = np.concatenate(all_targets)
        if predictions.dtype != np.float32 or targets.dtype != np.float32:
            raise ValueError(
                "Saved and aggregated predictions/targets must be float32"
            )
        expected_shape = (
            EXPECTED_TEST_EXAMPLES, EXPECTED_TARGET_LENGTH, num_tracks
        )
        if predictions.shape != expected_shape:
            raise ValueError(
                f"Observed evaluation shape {predictions.shape}, expected {expected_shape}"
            )
        pearson, spearman, undefined_reasons = per_track_correlations(
            predictions, targets
        )

        per_track_path = outdir / "per_track_metrics.tsv"
        fieldnames = list(metadata[0]) + [
            "pearson_r", "spearman_rho", "correlation_status"
        ]
        with open(per_track_path, "w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames, delimiter="\t")
            writer.writeheader()
            for index, row in enumerate(metadata):
                writer.writerow({
                    **row,
                    "pearson_r": pearson[index],
                    "spearman_rho": spearman[index],
                    "correlation_status": undefined_reasons[index] or "defined",
                })

        finite_pearson = np.isfinite(pearson)
        finite_spearman = np.isfinite(spearman)
        groups = {}
        for category in sorted({row["assay_category"] for row in metadata}):
            indices = np.array([
                i for i, row in enumerate(metadata)
                if row["assay_category"] == category
            ])
            groups[category] = {
                "track_count": int(indices.size),
                "mean_pearson": float(np.nanmean(pearson[indices])),
                "median_pearson": float(np.nanmedian(pearson[indices])),
                "mean_spearman": float(np.nanmean(spearman[indices])),
                "median_spearman": float(np.nanmedian(spearman[indices])),
            }
        summary = {
            "test_examples": int(predictions.shape[0]),
            "target_bins": int(predictions.shape[1]),
            "tracks": int(predictions.shape[2]),
            "model_type": args.model_type,
            "mean_pearson": float(np.nanmean(pearson)),
            "median_pearson": float(np.nanmedian(pearson)),
            "finite_pearson_tracks": int(finite_pearson.sum()),
            "mean_spearman": float(np.nanmean(spearman)),
            "median_spearman": float(np.nanmedian(spearman)),
            "finite_spearman_tracks": int(finite_spearman.sum()),
            "mean_poisson_nll_full": poisson_sum / poisson_count,
            "undefined_pearson_tracks": int((~finite_pearson).sum()),
            "undefined_spearman_tracks": int((~finite_spearman).sum()),
            "per_track_metrics_path": str(per_track_path),
            "minimum_pearson": float(np.nanmin(pearson)),
            "maximum_pearson": float(np.nanmax(pearson)),
            "minimum_spearman": float(np.nanmin(spearman)),
            "maximum_spearman": float(np.nanmax(spearman)),
            "assay_groups": groups,
            "rc_tta": bool(args.rc_tta),
            "model_selection_statement": args.model_selection_statement,
        }
        with open(outdir / "summary.json", "w") as handle:
            json.dump(summary, handle, indent=2, allow_nan=False)
        with open(outdir / "summary.tsv", "w", newline="") as handle:
            flat = {key: value for key, value in summary.items()
                    if not isinstance(value, dict)}
            writer = csv.DictWriter(handle, fieldnames=flat.keys(), delimiter="\t")
            writer.writeheader()
            writer.writerow(flat)
        np.savez_compressed(
            outdir / "predictions_and_targets.npz",
            predictions=predictions,
            targets=targets,
        )

        provenance.update({
            "checkpoint": str(checkpoint),
            "checkpoint_sha256": checkpoint_hash,
            "checkpoint_strict_load": {
                "succeeded": True, "missing_keys": [], "unexpected_keys": []
            },
            "base_model_identifier": "EleutherAI/enformer-official-rough",
            "base_model_revision": base_model_dir.name,
            "base_model_directory": str(base_model_dir),
            "base_model_weights_sha256": base_hash,
            "repository": str(repo),
            "git_branch": git_value(repo, "branch", "--show-current"),
            "git_commit": git_value(repo, "rev-parse", "HEAD"),
            "git_status_short": git_value(repo, "status", "--short"),
            "dataset": {
                "test_glob": args.test_glob,
                "test_files": [
                    {"path": str(path), "sha256": sha256(path)}
                    for path in test_paths
                ],
                "statistics": {
                    "path": str(statistics_path), "sha256": sha256(statistics_path)
                },
                "sequences_bed": {
                    "path": str(bed_path), "sha256": sha256(bed_path)
                },
                "targets": {
                    "path": str(targets_path), "sha256": sha256(targets_path)
                },
                "selected_targets": (
                    None if selected_targets_path is None else {
                        "path": str(selected_targets_path),
                        "sha256": sha256(selected_targets_path),
                        "parent_indices_zero_based": selected_indices,
                        "identifiers": [
                            row["identifier"] for row in metadata
                        ],
                    }
                ),
            },
            "software": {
                "python": platform.python_version(),
                "torch": torch.__version__,
                "torch_cuda": torch.version.cuda,
                "cudnn": torch.backends.cudnn.version(),
                "numpy": np.__version__,
                "scipy": scipy.__version__,
            },
            "gpu": {
                "name": device_name,
                "count": torch.cuda.device_count(),
                "cuda_visible_devices": os.environ.get("CUDA_VISIBLE_DEVICES"),
            },
            "architecture": {
                "num_tracks": num_tracks,
                "post_transformer_embed": False,
                "output_activation": "Softplus",
                "sequence_length": EXPECTED_SEQUENCE_LENGTH,
                "target_length": EXPECTED_TARGET_LENGTH,
            },
            "evaluation": summary,
            "numerical_precision": {
                "training_amp_mode": args.training_amp_mode,
                "evaluation_autocast_enabled": True,
                "evaluation_autocast_device_type": "cuda",
                "evaluation_autocast_dtype": "bfloat16",
                "prediction_tensor_dtype_after_autocast": "float32",
                "poisson_nll_accumulation_input_dtype": "float32",
                "numpy_storage_dtype": "float32",
                "correlation_input_dtype": "float32",
                "training_and_evaluation_precision_are_distinct": True,
            },
            "activation_contract": {
                "model_type": args.model_type,
                "wrapper": "HeadAdapterWrapper",
                "model_output": "nonnegative_poisson_rate",
                "internal_activation": "Softplus",
                "evaluator_side_activation": None,
                "activation_count": 1,
            },
        })
        exit_status = 0
        print("[INFO] Evaluation completed successfully", flush=True)
    finally:
        provenance["completion_time_utc"] = utc_now()
        provenance["final_exit_status"] = exit_status
        with open(provenance_path, "w") as handle:
            json.dump(provenance, handle, indent=2, allow_nan=False)
    return exit_status


if __name__ == "__main__":
    raise SystemExit(main())

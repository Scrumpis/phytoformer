#!/usr/bin/env python3
"""Canonical human-Enformer -> A. thaliana held-out-test regeneration."""

import argparse
import csv
import hashlib
import importlib.metadata
import json
import os
import platform
import random
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy.stats import rankdata


SEQUENCE_LENGTH = 196_608
TARGET_LENGTH = 896
BIN_BP = 128
TARGET_SPAN = TARGET_LENGTH * BIN_BP
INPUT_FLANK = (SEQUENCE_LENGTH - TARGET_SPAN) // 2
HUMAN_TRACKS = 5_313
PLANT_TRACKS = 176
TEST_EXAMPLES = 46


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_targets(path, expected):
    with open(path, newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    required = {"index", "identifier", "description"}
    if not rows or not required.issubset(rows[0]):
        raise ValueError(f"{path}: missing target metadata columns {sorted(required)}")
    indices = [int(row["index"]) for row in rows]
    identifiers = [row["identifier"] for row in rows]
    if indices != list(range(expected)) or len(rows) != expected:
        raise ValueError(f"{path}: expected ordered indices 0..{expected - 1}")
    if len(set(identifiers)) != expected:
        raise ValueError(f"{path}: target identifiers are not unique")
    return rows


def read_test_regions(path):
    regions = []
    with open(path) as handle:
        for line in handle:
            fields = line.rstrip().split("\t")
            if len(fields) >= 4 and fields[3] == "test":
                regions.append((fields[0], int(fields[1]), int(fields[2])))
    if len(regions) != TEST_EXAMPLES:
        raise ValueError(f"Expected {TEST_EXAMPLES} test regions, found {len(regions)}")
    if any(end - start != TARGET_SPAN for _, start, end in regions):
        raise ValueError("Every test target interval must span exactly 114,688 bp")
    return regions


def fasta_dict(path):
    result, chrom, chunks = {}, None, []
    with open(path) as handle:
        for line in handle:
            if line.startswith(">"):
                if chrom is not None:
                    result[chrom] = "".join(chunks).upper()
                chrom, chunks = line[1:].split()[0], []
            else:
                chunks.append(line.strip())
    if chrom is not None:
        result[chrom] = "".join(chunks).upper()
    return result


def codes_for_sequence(sequence):
    table = np.full(256, 4, dtype=np.uint8)
    for index, base in enumerate(b"ACGT"):
        table[base] = index
    return table[np.frombuffer(sequence.encode("ascii"), dtype=np.uint8)]


def fetch_padded_sequence(genome, chrom, start, end):
    """Reproduce Basenji's fetch_dna semantics outside chromosome bounds."""
    if chrom not in genome:
        raise ValueError(f"FASTA does not contain {chrom}")
    if end <= start:
        raise ValueError(f"Invalid sequence interval {chrom}:{start}-{end}")
    chrom_sequence = genome[chrom]
    left_pad = max(0, -start)
    right_pad = max(0, end - len(chrom_sequence))
    sequence = (
        "N" * left_pad
        + chrom_sequence[max(0, start):min(len(chrom_sequence), end)]
        + "N" * right_pad
    )
    if len(sequence) != end - start:
        raise ValueError(f"Could not construct full sequence for {chrom}:{start}-{end}")
    return sequence, left_pad, right_pad


def centered_unit_columns(values):
    values = np.asarray(values, dtype=np.float64)
    if values.ndim != 2:
        raise ValueError("Correlation input must be a two-dimensional matrix")
    if not np.isfinite(values).all():
        raise ValueError("Correlation input contains non-finite values")
    centered = values - values.mean(axis=0, keepdims=True)
    norms = np.sqrt(np.einsum("ij,ij->j", centered, centered))
    valid = np.isfinite(norms) & (norms > 0)
    centered[:, valid] /= norms[valid]
    centered[:, ~valid] = 0
    return centered, valid


def correlation_matrix(predictions, targets, method="pearson", block=128):
    """Pairwise column correlations; constant columns are explicitly undefined."""
    if predictions.shape[0] != targets.shape[0]:
        raise ValueError("Prediction/target vector-length mismatch")
    pred = np.asarray(predictions)
    targ = np.asarray(targets)
    if method == "spearman":
        pred = np.column_stack([rankdata(pred[:, i], method="average")
                                for i in range(pred.shape[1])])
        targ = np.column_stack([rankdata(targ[:, i], method="average")
                                for i in range(targ.shape[1])])
    elif method != "pearson":
        raise ValueError(f"Unknown correlation method: {method}")
    targ_norm, targ_valid = centered_unit_columns(targ)
    result = np.full((pred.shape[1], targ.shape[1]), np.nan, dtype=np.float64)
    for start in range(0, pred.shape[1], block):
        end = min(start + block, pred.shape[1])
        pred_norm, pred_valid = centered_unit_columns(pred[:, start:end])
        values = pred_norm.T @ targ_norm
        values[~pred_valid, :] = np.nan
        values[:, ~targ_valid] = np.nan
        result[start:end] = np.clip(values, -1.0, 1.0)
    return result


def find_covering_region(regions, chrom, start, end):
    hits = [(i, r) for i, r in enumerate(regions)
            if r[0] == chrom and r[1] <= start and r[2] >= end]
    if len(hits) != 1:
        raise ValueError(f"Expected one test interval covering {chrom}:{start}-{end}; found {hits}")
    return hits[0]


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()


def command_option(command, option):
    """Return one unambiguous value for an option recorded in provenance."""
    positions = [i for i, value in enumerate(command) if value == option]
    if len(positions) != 1 or positions[0] + 1 >= len(command):
        raise ValueError(f"Recorded command must contain exactly one {option} value")
    return command[positions[0] + 1]


def output_hashes(root):
    rows = []
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.name != "OUTPUT_SHA256SUMS.txt":
            rows.append((sha256(path), str(path.relative_to(root))))
    with open(root / "OUTPUT_SHA256SUMS.txt", "w") as handle:
        for digest, relative in rows:
            handle.write(f"{digest}  {relative}\n")


def write_pairwise(path, pearson, spearman, humans, plants):
    fields = ["pred_index", "pred_identifier", "pred_description", "pred_dtype",
              "targ_index", "targ_identifier", "targ_description", "targ_dtype",
              "pearson", "spearman"]
    with open(path, "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        for pi, prow in enumerate(humans):
            pdtype = prow["description"].split(":", 1)[0].upper()
            for ti, trow in enumerate(plants):
                tdtype = trow["description"].split(":", 1)[0].upper()
                writer.writerow({
                    "pred_index": pi, "pred_identifier": prow["identifier"],
                    "pred_description": prow["description"], "pred_dtype": pdtype,
                    "targ_index": ti, "targ_identifier": trow["identifier"],
                    "targ_description": trow["description"], "targ_dtype": tdtype,
                    "pearson": pearson[pi, ti], "spearman": spearman[pi, ti],
                })


def write_best(path, pearson, spearman, humans, plants):
    fields = ["targ_index", "targ_identifier", "targ_description",
              "best_pearson_pred_index", "best_pearson_pred_identifier", "best_pearson",
              "best_pearson_pair_spearman", "best_spearman_pred_index",
              "best_spearman_pred_identifier", "best_spearman"]
    with open(path, "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        for ti, target in enumerate(plants):
            pcol, scol = pearson[:, ti], spearman[:, ti]
            pi = int(np.nanargmax(pcol)); si = int(np.nanargmax(scol))
            writer.writerow({
                "targ_index": ti, "targ_identifier": target["identifier"],
                "targ_description": target["description"],
                "best_pearson_pred_index": pi,
                "best_pearson_pred_identifier": humans[pi]["identifier"],
                "best_pearson": pcol[pi], "best_pearson_pair_spearman": scol[pi],
                "best_spearman_pred_index": si,
                "best_spearman_pred_identifier": humans[si]["identifier"],
                "best_spearman": scol[si],
            })


def parse_args(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--base-model-dir", required=True)
    p.add_argument("--base-weights-sha256", required=True)
    p.add_argument("--test-tfr", required=True)
    p.add_argument("--statistics", required=True)
    p.add_argument("--sequences-bed", required=True)
    p.add_argument("--human-targets", required=True)
    p.add_argument("--plant-targets", required=True)
    p.add_argument("--fasta", required=True)
    p.add_argument("--container", required=True)
    p.add_argument("--container-sha256", required=True)
    p.add_argument("--runtime-requirements", required=True)
    p.add_argument("--repo-root", required=True)
    p.add_argument("--outdir", required=True)
    p.add_argument("--batch-size", type=int, default=1)
    p.add_argument("--dtype", choices=("bf16", "fp32"), default="bf16")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--smoke-test", action="store_true",
                   help="Validate dependencies, inputs, checkpoint, and one real prediction, then stop")
    p.add_argument("--resume", action="store_true",
                   help="Resume a failed run only after validating its provenance and completed rows")
    p.add_argument("--stop-after-index", type=int,
                   help="Validation-only controlled stop after this zero-based test index")
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    # Heavy imports are intentionally delayed so CPU-only unit tests can import helpers.
    import scipy
    import torch
    import torch.nn.functional as F
    from enformer_pytorch import from_pretrained
    from tfrecord.torch.dataset import TFRecordDataset

    outdir = Path(args.outdir).resolve()
    if args.resume:
        if not outdir.is_dir():
            raise FileNotFoundError(f"Resume output directory does not exist: {outdir}")
    else:
        if outdir.exists():
            raise FileExistsError(f"Refusing to overwrite existing output directory: {outdir}")
        outdir.mkdir(parents=True)
    exit_status = 1
    provenance_path = outdir / "provenance.json"
    preserve_existing_provenance = args.resume
    provenance = {"start_time_utc": datetime.now(timezone.utc).isoformat(),
                  "command": [sys.executable, *sys.argv], "final_exit_status": None,
                  "input_identity": {}}
    try:
        repo = Path(args.repo_root).resolve()
        base_dir = Path(args.base_model_dir).resolve()
        weights = base_dir / "pytorch_model.bin"
        config = base_dir / "config.json"
        test_tfr = Path(args.test_tfr).resolve()
        statistics = Path(args.statistics).resolve()
        sequences_bed = Path(args.sequences_bed).resolve()
        human_targets = Path(args.human_targets).resolve()
        plant_targets = Path(args.plant_targets).resolve()
        fasta = Path(args.fasta).resolve()
        container = Path(args.container).resolve()
        runtime_requirements = Path(args.runtime_requirements).resolve()
        weights_hash = sha256(weights)
        provenance["input_identity"]["base_weights_sha256"] = weights_hash
        if weights_hash != args.base_weights_sha256:
            raise ValueError("Pretrained human checkpoint SHA-256 mismatch")
        container_hash = sha256(container)
        provenance["input_identity"]["container_sha256"] = container_hash
        if container_hash != args.container_sha256:
            raise ValueError("Container SHA-256 mismatch")
        input_identity = {
            "base_weights_sha256": weights_hash,
            "test_tfr_sha256": sha256(test_tfr),
            "statistics_sha256": sha256(statistics),
            "sequences_bed_sha256": sha256(sequences_bed),
            "human_targets_sha256": sha256(human_targets),
            "plant_targets_sha256": sha256(plant_targets),
            "fasta_sha256": sha256(fasta),
            "container_sha256": container_hash,
            "runtime_requirements_sha256": sha256(runtime_requirements),
        }
        provenance["input_identity"] = input_identity
        with open(statistics) as handle:
            stats = json.load(handle)
        expected = {"num_targets": PLANT_TRACKS, "seq_length": SEQUENCE_LENGTH,
                    "target_length": TARGET_LENGTH, "test_seqs": TEST_EXAMPLES,
                    "pool_width": BIN_BP}
        for key, value in expected.items():
            if stats.get(key) != value:
                raise ValueError(f"statistics.json {key}={stats.get(key)!r}, expected {value}")
        humans = read_targets(human_targets, HUMAN_TRACKS)
        plants = read_targets(plant_targets, PLANT_TRACKS)
        regions = read_test_regions(sequences_bed)
        genome = fasta_dict(fasta)
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA is required")
        gpu = torch.cuda.get_device_name(0)
        if "H200" not in gpu:
            raise RuntimeError(f"Expected H200 GPU, found {gpu}")
        random.seed(args.seed); np.random.seed(args.seed); torch.manual_seed(args.seed)
        torch.cuda.manual_seed_all(args.seed)

        model = from_pretrained(str(base_dir), local_files_only=True)
        state = torch.load(weights, map_location="cpu", weights_only=True)
        model.load_state_dict(state, strict=True)
        model = model.to("cuda").eval()
        print("[INFO] Strict pretrained checkpoint reload succeeded: missing=0 unexpected=0", flush=True)

        records = TFRecordDataset(str(test_tfr), index_path=None,
                                  description={"sequence": "byte", "target": "byte"},
                                  compression_type="gzip")
        if args.smoke_test:
            example = next(iter(records))
            codes = np.frombuffer(example["sequence"], dtype=np.uint8)
            chrom, start, end = regions[0]
            seq_start, seq_end = start - INPUT_FLANK, end + INPUT_FLANK
            if seq_start < 0 or seq_end > len(genome[chrom]):
                raise ValueError("Smoke-test interval cannot provide full model input")
            expected_sequence, _, _ = fetch_padded_sequence(genome, chrom, seq_start, seq_end)
            expected_codes = codes_for_sequence(expected_sequence)
            if codes.shape != (SEQUENCE_LENGTH,) or not np.array_equal(codes, expected_codes):
                raise ValueError("Smoke-test TFRecord sequence does not match hashed FASTA/sequence BED")
            values = np.frombuffer(example["target"], dtype=np.float16)
            if values.size != TARGET_LENGTH * PLANT_TRACKS or not np.isfinite(values).all():
                raise ValueError("Smoke-test target has unexpected length, dtype, or values")
            sequence = F.one_hot(torch.from_numpy(codes.astype(np.int64)), num_classes=5)
            sequence = sequence[:, :4].float().unsqueeze(0).to("cuda")
            with torch.inference_mode(), torch.autocast(
                    device_type="cuda", dtype=torch.bfloat16, enabled=args.dtype == "bf16"):
                output = model(sequence)["human"].float().cpu().numpy()[0]
            if output.shape != (TARGET_LENGTH, HUMAN_TRACKS) or not np.isfinite(output).all():
                raise ValueError("Smoke-test human-head prediction has unexpected shape or values")
            np.savez_compressed(outdir / "smoke_prediction.npz",
                               prediction=output, target=values.reshape(TARGET_LENGTH, PLANT_TRACKS))
            provenance.update({
                "checkpoint": {"directory": str(base_dir), "weights": str(weights),
                    "weights_sha256": sha256(weights), "config_sha256": sha256(config),
                    "strict_reload": {"succeeded": True, "missing": [], "unexpected": []}},
                "dataset": {"test_tfr": {"path": str(test_tfr), "sha256": sha256(test_tfr)},
                    "statistics": {"path": str(statistics), "sha256": sha256(statistics)},
                    "sequences_bed": {"path": str(sequences_bed), "sha256": sha256(sequences_bed)},
                    "plant_targets": {"path": str(plant_targets), "sha256": sha256(plant_targets)}},
                "fasta": {"path": str(fasta), "sha256": sha256(fasta),
                    "smoke_sequence_verified": True},
                "human_targets": {"path": str(human_targets), "sha256": sha256(human_targets)},
                "container": {"path": str(container), "sha256": sha256(container)},
                "runtime_overlay": {"requirements": str(runtime_requirements),
                    "requirements_sha256": sha256(runtime_requirements),
                    "protobuf": importlib.metadata.version("protobuf"),
                    "tfrecord": importlib.metadata.version("tfrecord"), "USE_TF": os.environ.get("USE_TF")},
                "code": {"repo": str(repo), "branch": git(repo, "branch", "--show-current"),
                    "commit": git(repo, "rev-parse", "HEAD"), "status": git(repo, "status", "--short"),
                    "script_sha256": sha256(Path(__file__).resolve())},
                "environment": {"python": platform.python_version(), "torch": torch.__version__,
                    "numpy": np.__version__, "scipy": scipy.__version__, "gpu": gpu,
                    "cuda": torch.version.cuda, "dtype": args.dtype},
                "smoke_test": {"passed": True, "records_predicted": 1,
                    "prediction_shape": list(output.shape), "target_shape": [TARGET_LENGTH, PLANT_TRACKS]},
            })
            print("[INFO] Smoke test passed: one real TFRecord/FASTA-verified human-head prediction", flush=True)
            exit_status = 0
            return exit_status

        prediction_path = outdir / "human_test_predictions.float32.npy"
        target_path = outdir / "plant_test_targets.float32.npy"
        array_mode = "r+" if args.resume else "w+"
        predictions = np.lib.format.open_memmap(
            prediction_path, mode=array_mode, dtype=np.float32,
            shape=(TEST_EXAMPLES, TARGET_LENGTH, HUMAN_TRACKS))
        targets = np.lib.format.open_memmap(
            target_path, mode=array_mode, dtype=np.float32,
            shape=(TEST_EXAMPLES, TARGET_LENGTH, PLANT_TRACKS))
        if args.resume:
            with open(provenance_path) as handle:
                previous_provenance = json.load(handle)
            previous_command = previous_provenance.get("command", [])
            required_options = {"--test-tfr": test_tfr, "--sequences-bed": sequences_bed,
                                "--fasta": fasta, "--base-model-dir": base_dir}
            command_matches = all(
                Path(command_option(previous_command, option)).resolve() == path
                for option, path in required_options.items())
            if previous_provenance.get("final_exit_status") != 1 or not command_matches:
                raise ValueError("Refusing resume: prior failed-run provenance does not match canonical inputs")
            previous_identity = previous_provenance.get("input_identity")
            if previous_identity is not None and previous_identity != input_identity:
                raise ValueError("Refusing resume: canonical input hashes changed since the prior run")
            provenance["resumed_from"] = previous_provenance
            provenance["legacy_resume_recovery"] = previous_identity is None
            preserve_existing_provenance = False
        amp_dtype = torch.bfloat16 if args.dtype == "bf16" else None
        completed_indices = []
        stopped_early = False
        for index, example in enumerate(records):
            if index >= TEST_EXAMPLES:
                raise ValueError("TFRecord contains more test examples than expected")
            codes = np.frombuffer(example["sequence"], dtype=np.uint8)
            chrom, start, end = regions[index]
            seq_start, seq_end = start - INPUT_FLANK, end + INPUT_FLANK
            expected_sequence, left_pad, right_pad = fetch_padded_sequence(
                genome, chrom, seq_start, seq_end)
            expected_codes = codes_for_sequence(expected_sequence)
            if codes.shape != (SEQUENCE_LENGTH,) or not np.array_equal(codes, expected_codes):
                raise ValueError(f"TFRecord sequence {index} does not match hashed FASTA/sequence BED")
            values = np.frombuffer(example["target"], dtype=np.float16)
            if values.size != TARGET_LENGTH * PLANT_TRACKS:
                raise ValueError(f"TFRecord target {index} has unexpected length/dtype")
            target = values.astype(np.float32).reshape(TARGET_LENGTH, PLANT_TRACKS)
            if args.resume:
                target_matches = np.array_equal(targets[index], target)
                prediction_complete = (np.isfinite(predictions[index]).all()
                                       and np.any(predictions[index] != 0))
                if target_matches and prediction_complete:
                    completed_indices.append(index)
                    print(f"[INFO] Reusing validated inference {index + 1}/{TEST_EXAMPLES}", flush=True)
                    if args.stop_after_index == index:
                        stopped_early = True
                        break
                    continue
                if target_matches != prediction_complete:
                    raise ValueError(f"Refusing resume: interval {index} has inconsistent partial output")
            sequence = F.one_hot(torch.from_numpy(codes.astype(np.int64)), num_classes=5)
            sequence = sequence[:, :4].float().unsqueeze(0).to("cuda")
            with torch.inference_mode(), torch.autocast(
                    device_type="cuda", dtype=torch.bfloat16, enabled=amp_dtype is not None):
                output = model(sequence)["human"]
            output = output.float().cpu().numpy()[0]
            if output.shape != (TARGET_LENGTH, HUMAN_TRACKS):
                raise ValueError(f"Human head output shape is {output.shape}")
            if not np.isfinite(output).all() or not np.isfinite(target).all():
                raise ValueError("Prediction or target contains non-finite values")
            predictions[index] = output; targets[index] = target
            predictions.flush(); targets.flush()
            completed_indices.append(index)
            print(f"[INFO] Inference {index + 1}/{TEST_EXAMPLES}", flush=True)
            if left_pad or right_pad:
                print(f"[INFO] Interval {index} used canonical N padding: left={left_pad} right={right_pad}", flush=True)
            if args.stop_after_index == index:
                stopped_early = True
                break
        provenance["resume"] = {"requested": args.resume,
            "validated_completed_indices": completed_indices,
            "stop_after_index": args.stop_after_index, "stopped_early": stopped_early}
        if stopped_early:
            print(f"[INFO] Controlled stop after interval {index}; aggregate evaluation not run", flush=True)
            exit_status = 1
            return 0
        if index + 1 != TEST_EXAMPLES:
            raise ValueError(f"TFRecord contains {index + 1} examples, expected {TEST_EXAMPLES}")
        predictions.flush(); targets.flush()
        pred2 = predictions.reshape(-1, HUMAN_TRACKS)
        targ2 = targets.reshape(-1, PLANT_TRACKS)
        pearson = correlation_matrix(pred2, targ2, "pearson")
        spearman = correlation_matrix(pred2, targ2, "spearman")
        np.save(outdir / "pearson_matrix.npy", pearson)
        np.save(outdir / "spearman_matrix.npy", spearman)
        write_pairwise(outdir / "pairwise_metrics.tsv", pearson, spearman, humans, plants)
        write_best(outdir / "best_matches_per_target.tsv", pearson, spearman, humans, plants)

        best_p = np.nanmax(pearson, axis=0); best_s = np.nanmax(spearman, axis=0)
        summary = {
            "pair_count": int(pearson.size), "human_tracks": HUMAN_TRACKS,
            "plant_targets": PLANT_TRACKS, "test_examples": TEST_EXAMPLES,
            "values_per_track": TEST_EXAMPLES * TARGET_LENGTH,
            "finite_pearson_pairs": int(np.isfinite(pearson).sum()),
            "finite_spearman_pairs": int(np.isfinite(spearman).sum()),
            "all_pairs_pearson_mean": float(np.nanmean(pearson)),
            "all_pairs_pearson_median": float(np.nanmedian(pearson)),
            "all_pairs_spearman_mean": float(np.nanmean(spearman)),
            "all_pairs_spearman_median": float(np.nanmedian(spearman)),
            "best_pearson_mean": float(np.nanmean(best_p)),
            "best_pearson_median": float(np.nanmedian(best_p)),
            "best_spearman_mean": float(np.nanmean(best_s)),
            "best_spearman_median": float(np.nanmedian(best_s)),
        }
        with open(outdir / "summary.json", "w") as handle:
            json.dump(summary, handle, indent=2, allow_nan=False)

        # The Figure 2C canonical plant tracks and display locus are fixed by its script.
        fig2_targets = {"ATAC": "SRR12362023_avg4", "CAGE": "SRR10881981_avg3",
                        "ChIP": "SRR31357470_avg2"}
        region_index, covering = find_covering_region(regions, "Chr4", 14_310_000, 14_325_000)
        bin_start = (14_310_000 - covering[1]) // BIN_BP
        bin_end = int(np.ceil((14_325_000 - covering[1]) / BIN_BP))
        with open(outdir / "fig2c_canonical_zero_shot_tracks.tsv", "w", newline="") as handle:
            fields = ["assay", "plant_target_index", "plant_identifier", "human_pred_index",
                      "human_pred_identifier", "test_set_pearson", "test_set_spearman",
                      "test_region_index", "chromosome", "region_start", "region_end"]
            writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t"); writer.writeheader()
            for assay, identifier in fig2_targets.items():
                ti = next(i for i, row in enumerate(plants) if row["identifier"] == identifier)
                pi = int(np.nanargmax(pearson[:, ti]))
                writer.writerow({"assay": assay, "plant_target_index": ti,
                    "plant_identifier": identifier, "human_pred_index": pi,
                    "human_pred_identifier": humans[pi]["identifier"],
                    "test_set_pearson": pearson[pi, ti], "test_set_spearman": spearman[pi, ti],
                    "test_region_index": region_index, "chromosome": "Chr4",
                    "region_start": 14_310_000, "region_end": 14_325_000})
                with open(outdir / f"fig2c_{assay.lower()}_canonical_zero_shot.tsv", "w", newline="") as track:
                    tw = csv.writer(track, delimiter="\t"); tw.writerow(["chromosome", "start", "end", "score"])
                    for b in range(bin_start, bin_end):
                        start = covering[1] + b * BIN_BP
                        tw.writerow(["Chr4", start, start + BIN_BP,
                                     predictions[region_index, b, pi]])

        provenance.update({
            "checkpoint": {"directory": str(base_dir), "weights": str(weights),
                "weights_sha256": sha256(weights), "config_sha256": sha256(config),
                "strict_reload": {"succeeded": True, "missing": [], "unexpected": []}},
            "dataset": {"test_tfr": {"path": str(test_tfr), "sha256": sha256(test_tfr)},
                "statistics": {"path": str(statistics), "sha256": sha256(statistics)},
                "sequences_bed": {"path": str(sequences_bed), "sha256": sha256(sequences_bed)},
                "plant_targets": {"path": str(plant_targets), "sha256": sha256(plant_targets)}},
            "fasta": {"path": str(fasta), "sha256": sha256(fasta),
                "all_test_sequences_verified": True},
            "human_targets": {"path": str(human_targets), "sha256": sha256(human_targets)},
            "container": {"path": str(container), "sha256": sha256(container)},
            "runtime_overlay": {
                "requirements": str(runtime_requirements),
                "requirements_sha256": sha256(runtime_requirements),
                "protobuf": importlib.metadata.version("protobuf"),
                "tfrecord": importlib.metadata.version("tfrecord"),
                "USE_TF": os.environ.get("USE_TF"),
            },
            "code": {"repo": str(repo), "branch": git(repo, "branch", "--show-current"),
                "commit": git(repo, "rev-parse", "HEAD"), "status": git(repo, "status", "--short"),
                "script_sha256": sha256(Path(__file__).resolve())},
            "environment": {"python": platform.python_version(), "torch": torch.__version__,
                "numpy": np.__version__, "scipy": scipy.__version__, "gpu": gpu,
                "cuda": torch.version.cuda, "dtype": args.dtype},
            "evaluation": summary,
        })
        exit_status = 0
    except Exception as error:
        provenance["failure"] = {
            "type": type(error).__name__, "message": str(error),
            "traceback": traceback.format_exc(),
        }
        raise
    finally:
        provenance["completion_time_utc"] = datetime.now(timezone.utc).isoformat()
        provenance["final_exit_status"] = exit_status
        if not preserve_existing_provenance:
            with open(provenance_path, "w") as handle:
                json.dump(provenance, handle, indent=2, allow_nan=False)
        if exit_status == 0:
            output_hashes(outdir)
    return exit_status


if __name__ == "__main__":
    raise SystemExit(main())

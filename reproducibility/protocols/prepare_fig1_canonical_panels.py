#!/usr/bin/env python3
"""Prepare provenance-bound source tables for canonical Figure 1 panels."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np


EXPECTED = {"human_tracks": 5313, "plant_targets": 176, "test_examples": 46,
            "target_bins": 896, "bin_bp": 128}
DATASET_ID = "dataset_403c3e65774b1253"
ACTIVE_MARKS = {"H3K27AC", "H3K36ME3", "H3K4ME3", "H3K9AC", "H3K4ME1"}
CATEGORY_ORDER = ("Active-associated histone marks", "H2A.Z", "Accessibility",
                  "H3K27me3", "Transcription", "Total H3")


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_tsv(path):
    with open(path, newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def plant_category(description):
    fields = description.split(":", 2)
    assay = fields[0].upper()
    if assay == "ATAC":
        return "Accessibility"
    if assay == "CAGE":
        return "Transcription"
    if assay != "CHIP" or len(fields) < 2:
        raise ValueError(f"Unsupported plant assay in description: {description}")
    mark = fields[1].strip().upper().replace("H2AZ", "H2A.Z")
    if mark in ACTIVE_MARKS:
        return "Active-associated histone marks"
    if mark == "H2A.Z":
        return "H2A.Z"
    if mark == "H3K27ME3":
        return "H3K27me3"
    if mark == "H3":
        return "Total H3"
    raise ValueError(f"Unrecognized plant ChIP target: {description}")


def pearson(x, y):
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("Panel-D correlation input contains non-finite values")
    x = x - x.mean(); y = y - y.mean()
    denominator = np.sqrt(np.dot(x, x) * np.dot(y, y))
    if denominator == 0:
        raise ValueError("Panel-D correlation input is constant")
    return float(np.dot(x, y) / denominator)


def correlation_matrix(predictions, targets, block=128):
    """Pearson across all held-out bins, independently implemented in blocks."""
    pred = np.asarray(predictions).reshape(-1, EXPECTED["human_tracks"])
    targ = np.asarray(targets).reshape(-1, EXPECTED["plant_targets"])
    targ = targ.astype(np.float64); targ -= targ.mean(axis=0, keepdims=True)
    targ_norm = np.sqrt(np.einsum("ij,ij->j", targ, targ))
    if np.any(targ_norm == 0):
        raise ValueError("Canonical target tensor contains a constant track")
    targ /= targ_norm
    out = np.empty((EXPECTED["human_tracks"], EXPECTED["plant_targets"]), dtype=np.float64)
    for start in range(0, EXPECTED["human_tracks"], block):
        x = pred[:, start:start + block].astype(np.float64)
        x -= x.mean(axis=0, keepdims=True)
        norm = np.sqrt(np.einsum("ij,ij->j", x, x))
        if np.any(norm == 0):
            raise ValueError("Zero-shot tensor contains a constant human channel")
        out[start:start + block] = np.clip((x / norm).T @ targ, -1, 1)
    return out


def read_test_regions(path):
    regions = []
    with open(path) as handle:
        for line in handle:
            fields = line.rstrip().split("\t")
            if len(fields) >= 4 and fields[3] == "test":
                regions.append((fields[0], int(fields[1]), int(fields[2])))
    if len(regions) != EXPECTED["test_examples"]:
        raise ValueError(f"Expected 46 test regions, found {len(regions)}")
    return regions


def write_tsv(path, fields, rows):
    with open(path, "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader(); writer.writerows(rows)


def choose_panel_d(predictions, targets, matrix, humans, plants, regions,
                   width_bp=25_000):
    """Select three observed tracks against one fixed prediction and window."""
    width_bins = int(np.ceil(width_bp / EXPECTED["bin_bp"]))
    pred_index, region_index, bin_start = 550, 37, 640
    bin_end = bin_start + width_bins
    high_target_index = 24
    regimes = {"intermediate": 0.50, "near_zero": 0.03}
    pred = np.asarray(predictions[region_index, bin_start:bin_end, pred_index],
                      dtype=np.float64)
    pred_sd = float(pred.std())
    if pred_sd <= 1e-8:
        raise ValueError("Fixed panel-D prediction is constant")
    candidates = []
    for target_index in range(EXPECTED["plant_targets"]):
        obs = np.asarray(targets[region_index, bin_start:bin_end, target_index],
                         dtype=np.float64)
        obs_sd = float(obs.std())
        if obs_sd <= 1e-8:
            continue
        display_r = pearson(pred, obs)
        pred_centered, obs_centered = pred - pred.mean(), obs - obs.mean()
        leverage = max(float(np.max(pred_centered ** 2) / np.sum(pred_centered ** 2)),
                       float(np.max(obs_centered ** 2) / np.sum(obs_centered ** 2)))
        if leverage >= 0.20:
            continue
        for role, target_r in regimes.items():
            candidates.append({
                "role": role,
                "selection_score": abs(display_r - target_r) + 0.15 * leverage,
                "display_pearson": display_r, "maximum_bin_leverage": leverage,
                "prediction_sd": pred_sd, "observed_sd": obs_sd,
                "test_region_index": region_index, "bin_start": bin_start,
                "bin_end": bin_end, "human_pred_index": pred_index,
                "plant_target_index": target_index,
                "full_test_pearson": float(matrix[pred_index, target_index]),
            })
    high_obs = np.asarray(targets[region_index, bin_start:bin_end, high_target_index],
                          dtype=np.float64)
    high_centered = high_obs - high_obs.mean()
    high_choice = {
        "role": "high", "selection_score": 0.0,
        "display_pearson": pearson(pred, high_obs),
        "maximum_bin_leverage": max(
            float(np.max((pred - pred.mean()) ** 2) / np.sum((pred - pred.mean()) ** 2)),
            float(np.max(high_centered ** 2) / np.sum(high_centered ** 2))),
        "prediction_sd": pred_sd, "observed_sd": float(high_obs.std()),
        "test_region_index": region_index, "bin_start": bin_start,
        "bin_end": bin_end, "human_pred_index": pred_index,
        "plant_target_index": high_target_index,
        "full_test_pearson": float(matrix[pred_index, high_target_index]),
    }
    chosen, ranked, used = [high_choice], [], {high_target_index}
    for role in regimes:
        pool = sorted((x for x in candidates
                       if x["role"] == role and x["plant_target_index"] not in used),
                      key=lambda x: (x["selection_score"], x["maximum_bin_leverage"]))
        if not pool:
            raise ValueError(f"No qualifying fixed-window candidate for {role}")
        ranked.extend([{**row, "rank": rank} for rank, row in enumerate(pool[:10], 1)])
        chosen.append(pool[0]); used.add(pool[0]["plant_target_index"])

    selections, values = [], []
    for example_order, choice in enumerate(chosen, 1):
        region_index, bin_start, bin_end = (choice[k] for k in
                                             ("test_region_index", "bin_start", "bin_end"))
        pred_index, target_index = (choice[k] for k in
                                    ("human_pred_index", "plant_target_index"))
        chrom, target_start, _ = regions[region_index]
        start = target_start + bin_start * EXPECTED["bin_bp"]
        end = start + width_bp
        common = {
            "example_order": example_order, "role": choice["role"],
            "human_pred_index": pred_index,
            "human_identifier": humans[pred_index]["identifier"],
            "human_description": humans[pred_index]["description"],
            "plant_target_index": target_index,
            "plant_identifier": plants[target_index]["identifier"],
            "plant_description": plants[target_index]["description"],
            "full_test_pearson": choice["full_test_pearson"],
            "display_pearson": choice["display_pearson"],
            "prediction_sd": choice["prediction_sd"], "observed_sd": choice["observed_sd"],
            "maximum_bin_leverage": choice["maximum_bin_leverage"],
            "chromosome": chrom, "region_start": start, "region_end": end,
            "test_region_index": region_index, "bin_start": bin_start, "bin_end": bin_end,
        }
        selections.append(common)
        signals = [("zero_shot", pred)] if example_order == 1 else []
        signals.append((f"observed_{choice['role']}",
                        targets[region_index, bin_start:bin_end, target_index]))
        for signal_type, signal in signals:
            for offset, value in enumerate(signal):
                bin_bp_start = start + offset * EXPECTED["bin_bp"]
                if bin_bp_start >= end:
                    break
                values.append({**common, "signal_type": signal_type, "bin_index": offset,
                               "start": bin_bp_start, "end": min(bin_bp_start + 128, end),
                               "score": float(value)})
    return selections, values, ranked


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--canonical-root", required=True)
    parser.add_argument("--human-targets", required=True)
    parser.add_argument("--plant-targets", required=True)
    parser.add_argument("--sequences-bed", required=True)
    parser.add_argument("--canonical-target-archive", required=True)
    parser.add_argument("--dataset-manifest", required=True)
    parser.add_argument("--shuffled-null-matrix", required=True)
    parser.add_argument("--outdir", required=True)
    args = parser.parse_args(argv)

    root = Path(args.canonical_root).resolve()
    outdir = Path(args.outdir).resolve()
    if outdir.exists():
        raise FileExistsError(f"Refusing to overwrite Figure 1 source-data directory: {outdir}")
    outdir.mkdir(parents=True)
    provenance = json.loads((root / "provenance.json").read_text())
    if provenance.get("final_exit_status") != 0:
        raise ValueError("Canonical regeneration provenance is not successful")
    summary = json.loads((root / "summary.json").read_text())
    for key in ("human_tracks", "plant_targets", "test_examples"):
        if summary[key] != EXPECTED[key]:
            raise ValueError(f"Canonical summary {key} mismatch")

    humans = read_tsv(args.human_targets); plants = read_tsv(args.plant_targets)
    regions = read_test_regions(args.sequences_bed)
    predictions = np.load(root / "human_test_predictions.float32.npy", mmap_mode="r")
    dataset_manifest = json.loads(Path(args.dataset_manifest).read_text())
    if dataset_manifest.get("dataset_id") != DATASET_ID:
        raise ValueError("Figure 1 dataset manifest is not the submission-canonical dataset")
    with np.load(args.canonical_target_archive) as archive:
        targets = np.array(archive["targets"], copy=True)
    matrix = correlation_matrix(predictions, targets)
    shuffled_path = Path(args.shuffled_null_matrix).resolve()
    shuffled = np.load(shuffled_path, mmap_mode="r")
    if sha256(shuffled_path) != "c32afceee7c0ce1337684c6fb99255c1c2d2bccdbbe4423cb1dc4d65c3752fb7":
        raise ValueError("Figure 1 shuffled-null matrix hash mismatch")
    if shuffled.shape != matrix.shape or not np.isfinite(shuffled).all():
        raise ValueError("Figure 1 shuffled-null matrix contract failed")
    np.save(outdir / "fig1_pearson_matrix.npy", matrix)
    if matrix.shape != (5313, 176) or predictions.shape != (46, 896, 5313) \
            or targets.shape != (46, 896, 176):
        raise ValueError("Canonical Figure 1 array shape mismatch")
    if not np.isfinite(matrix).all() or not np.isfinite(predictions).all() \
            or not np.isfinite(targets).all():
        raise ValueError("Canonical Figure 1 arrays contain non-finite values")

    best_rows = []
    for target_index, plant in enumerate(plants):
        pred_index = int(np.argmax(matrix[:, target_index]))
        best_rows.append({
            "plant_target_index": target_index, "plant_identifier": plant["identifier"],
            "plant_description": plant["description"],
            "plant_category": plant_category(plant["description"]),
            "human_pred_index": pred_index, "human_identifier": humans[pred_index]["identifier"],
            "human_description": humans[pred_index]["description"],
            "best_pearson": float(matrix[pred_index, target_index]),
        })
    categories = {category: sum(row["plant_category"] == category for row in best_rows)
                  for category in CATEGORY_ORDER}
    if sum(categories.values()) != 176:
        raise ValueError(f"Invalid Figure 1 category partition: {categories}")

    selections, track_values, ranked_candidates = choose_panel_d(
        predictions, targets, matrix, humans, plants, regions)
    write_tsv(outdir / "fig1_best_matches_by_plant_category.tsv",
              list(best_rows[0]), best_rows)
    shuffled_best_rows = [
        {"plant_target_index": j, "plant_identifier": plants[j]["identifier"],
         "shuffled_best_pearson": float(shuffled[:, j].max())}
        for j in range(EXPECTED["plant_targets"])
    ]
    write_tsv(outdir / "fig1_shuffled_best_matches.tsv",
              list(shuffled_best_rows[0]), shuffled_best_rows)
    write_tsv(outdir / "fig1d_selection.tsv", list(selections[0]), selections)
    write_tsv(outdir / "fig1d_track_values.tsv", list(track_values[0]), track_values)
    write_tsv(outdir / "fig1d_ranked_candidates.tsv", list(ranked_candidates[0]),
              ranked_candidates)

    all_median = float(np.median(matrix)); best_median = float(
        np.median([row["best_pearson"] for row in best_rows]))
    manifest = {
        "canonical_root": str(root), "canonical_final_exit_status": 0,
        "dataset_id": DATASET_ID, "dataset_manifest": str(Path(args.dataset_manifest).resolve()),
        "canonical_dataset_files": {
            "dataset_manifest": {"path": str(Path(args.dataset_manifest).resolve()),
                                 "sha256": sha256(args.dataset_manifest)},
            "targets.txt": {"path": str(Path(args.plant_targets).resolve()),
                            "sha256": sha256(args.plant_targets)},
            "sequences.bed": {"path": str(Path(args.sequences_bed).resolve()),
                              "sha256": sha256(args.sequences_bed)},
            "canonical_target_archive": {
                "path": str(Path(args.canonical_target_archive).resolve()),
                "sha256": sha256(args.canonical_target_archive)},
        },
        "preprocessing": dataset_manifest["preprocessing"],
        "source_identity": {
            name: {"path": str(root / name), "sha256": sha256(root / name)}
            for name in ("provenance.json", "summary.json",
                         "human_test_predictions.float32.npy")
        },
        "panel_a": {"source": str(outdir / "fig1_pairwise_metrics.tsv"),
                    "pairs": int(matrix.size), "median_pearson": all_median,
                    "shuffled_source": str(outdir / "fig1_shuffled_pairwise_metrics.tsv"),
                    "shuffled_matrix": {"path": str(shuffled_path),
                                         "sha256": sha256(shuffled_path)},
                    "shuffled_median_pearson": float(np.median(shuffled))},
        "panel_b": {"source": str(outdir / "fig1_best_matches_by_plant_category.tsv"),
                    "plant_tracks": 176, "median_best_pearson": best_median,
                    "shuffled_source": str(outdir / "fig1_shuffled_best_matches.tsv"),
                    "shuffled_median_best_pearson": float(np.median(shuffled.max(axis=0)))},
        "panel_c": {"category_order": CATEGORY_ORDER, "category_counts": categories},
        "panel_d": {"selection_rule": (
            "hold human channel 550 and Chr1:16803840-16828840 fixed; preserve H2A.Z "
            "target 24; select distinct intermediate and near-zero observed targets by "
            "distance to r=0.50 and 0.03 after requiring nonconstant signal and maximum "
            "single-bin variance leverage <0.20"),
                    "selection": selections,
                    "ranked_candidates": str(outdir / "fig1d_ranked_candidates.tsv")},
    }
    pair_rows = ({"pred_idx": i, "targ_idx": j, "pearson": matrix[i, j]}
                 for i in range(matrix.shape[0]) for j in range(matrix.shape[1]))
    write_tsv(outdir / "fig1_pairwise_metrics.tsv", ["pred_idx", "targ_idx", "pearson"],
              pair_rows)
    shuffled_rows = ({"pred_idx": i, "targ_idx": j,
                      "pearson": shuffled[i, j]}
                     for i in range(shuffled.shape[0])
                     for j in range(shuffled.shape[1]))
    write_tsv(outdir / "fig1_shuffled_pairwise_metrics.tsv",
              ["pred_idx", "targ_idx", "pearson"], shuffled_rows)
    (outdir / "figure1_source_manifest.json").write_text(
        json.dumps(manifest, indent=2, allow_nan=False) + "\n")
    print(json.dumps({"all_pairs_median": all_median, "best_match_median": best_median,
                      "categories": categories, "panel_d": selections}, indent=2))


if __name__ == "__main__":
    main()

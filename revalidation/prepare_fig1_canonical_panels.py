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
ACTIVE_MARKS = ("H3K27AC", "H3K36ME3", "H3K4ME3", "H3K9AC", "H3K4ME1",
                "H3K79ME2", "H2AZ", "H2A.Z", "H2AFZ")
REPRESSIVE_MARKS = ("H3K27ME3", "H3K9ME2", "H3K9ME3")
CATEGORY_ORDER = ("Accessibility", "Active histone", "Repressive histone",
                  "Transcription", "Other ChIP")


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
    text = description.upper()
    assay = text.split(":", 1)[0]
    if assay == "ATAC":
        return "Accessibility"
    if assay == "CAGE":
        return "Transcription"
    if assay != "CHIP":
        raise ValueError(f"Unsupported plant assay in description: {description}")
    if any(mark in text for mark in REPRESSIVE_MARKS):
        return "Repressive histone"
    if any(mark in text for mark in ACTIVE_MARKS):
        return "Active histone"
    return "Other ChIP"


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
                   width_bins=80, step_bins=8):
    """Choose one global-max prediction and a deterministic interpretable locus."""
    pred_index, high_index = np.unravel_index(np.argmax(matrix), matrix.shape)
    correlations = matrix[pred_index]
    intermediate_index = int(np.argmin(np.abs(correlations - correlations[high_index] / 2)))
    zero_index = int(np.argmin(np.abs(correlations)))
    target_indices = (int(high_index), intermediate_index, zero_index)

    candidates = []
    for region_index in range(EXPECTED["test_examples"]):
        for bin_start in range(0, EXPECTED["target_bins"] - width_bins + 1, step_bins):
            bin_end = bin_start + width_bins
            pred = predictions[region_index, bin_start:bin_end, pred_index]
            try:
                values = tuple(pearson(pred, targets[region_index, bin_start:bin_end, ti])
                               for ti in target_indices)
            except ValueError:
                continue
            high_r, intermediate_r, zero_r = values
            score = ((high_r - 0.65) ** 2 + (intermediate_r - 0.30) ** 2
                     + 4 * zero_r ** 2
                     + 10 * max(0, intermediate_r - high_r + 0.15) ** 2
                     + 10 * max(0, zero_r - intermediate_r + 0.10) ** 2)
            candidates.append((score, region_index, bin_start, values))
    if not candidates:
        raise ValueError("No nonconstant candidate region for panel D")
    score, region_index, bin_start, displayed = min(candidates)
    bin_end = bin_start + width_bins
    if not (displayed[0] > displayed[1] > displayed[2]
            and displayed[0] - displayed[1] >= 0.15
            and displayed[1] - displayed[2] >= 0.10):
        raise ValueError(f"Selected panel-D region is not interpretable: {displayed}")

    chrom, region_start, _ = regions[region_index]
    start = region_start + bin_start * EXPECTED["bin_bp"]
    end = region_start + bin_end * EXPECTED["bin_bp"]
    roles = ("high", "intermediate", "near_zero")
    selections = [{
        "track_order": 0, "role": "prediction", "identifier": humans[pred_index]["identifier"],
        "description": humans[pred_index]["description"], "human_pred_index": int(pred_index),
        "plant_target_index": "", "full_test_pearson": "", "display_pearson": "",
        "chromosome": chrom, "region_start": start, "region_end": end,
    }]
    for order, (role, target_index, display_r) in enumerate(
            zip(roles, target_indices, displayed), start=1):
        selections.append({
            "track_order": order, "role": role, "identifier": plants[target_index]["identifier"],
            "description": plants[target_index]["description"], "human_pred_index": int(pred_index),
            "plant_target_index": int(target_index),
            "full_test_pearson": float(correlations[target_index]),
            "display_pearson": float(display_r), "chromosome": chrom,
            "region_start": start, "region_end": end,
        })

    values = []
    for selection in selections:
        if selection["role"] == "prediction":
            signal = predictions[region_index, bin_start:bin_end, pred_index]
        else:
            signal = targets[region_index, bin_start:bin_end,
                             int(selection["plant_target_index"])]
        for offset, value in enumerate(signal):
            bin_bp_start = start + offset * EXPECTED["bin_bp"]
            values.append({
                **selection, "bin_index": offset, "start": bin_bp_start,
                "end": bin_bp_start + EXPECTED["bin_bp"], "score": float(value),
            })
    return selections, values, {"selection_score": float(score),
                                "test_region_index": int(region_index),
                                "bin_start": int(bin_start), "bin_end": int(bin_end)}


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--canonical-root", required=True)
    parser.add_argument("--human-targets", required=True)
    parser.add_argument("--plant-targets", required=True)
    parser.add_argument("--sequences-bed", required=True)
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
    matrix = np.load(root / "pearson_matrix.npy")
    predictions = np.load(root / "human_test_predictions.float32.npy", mmap_mode="r")
    targets = np.load(root / "plant_test_targets.float32.npy", mmap_mode="r")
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

    selections, track_values, selection_meta = choose_panel_d(
        predictions, targets, matrix, humans, plants, regions)
    write_tsv(outdir / "fig1_best_matches_by_plant_category.tsv",
              list(best_rows[0]), best_rows)
    write_tsv(outdir / "fig1d_selection.tsv", list(selections[0]), selections)
    write_tsv(outdir / "fig1d_track_values.tsv", list(track_values[0]), track_values)

    all_median = float(np.median(matrix)); best_median = float(
        np.median([row["best_pearson"] for row in best_rows]))
    if not np.isclose(all_median, summary["all_pairs_pearson_median"], atol=1e-15) \
            or not np.isclose(best_median, summary["best_pearson_median"], atol=1e-15):
        raise ValueError("Prepared Figure 1 medians disagree with canonical summary")
    manifest = {
        "canonical_root": str(root), "canonical_final_exit_status": 0,
        "source_identity": {
            name: {"path": str(root / name), "sha256": sha256(root / name)}
            for name in ("provenance.json", "summary.json", "pearson_matrix.npy",
                         "pairwise_metrics.tsv", "human_test_predictions.float32.npy",
                         "plant_test_targets.float32.npy")
        },
        "panel_a": {"source": str(root / "pairwise_metrics.tsv"),
                    "pairs": int(matrix.size), "median_pearson": all_median},
        "panel_b": {"source": str(outdir / "fig1_best_matches_by_plant_category.tsv"),
                    "plant_tracks": 176, "median_best_pearson": best_median},
        "panel_c": {"category_order": CATEGORY_ORDER, "category_counts": categories},
        "panel_d": {"selection_rule": (
            "global-max human channel; high=its maximum plant correlation; "
            "intermediate=closest to half its maximum; near_zero=closest absolute zero; "
            "10.24-kb held-out segment minimizes the declared interpretability score"),
                    "selection": selections, **selection_meta},
    }
    (outdir / "figure1_source_manifest.json").write_text(
        json.dumps(manifest, indent=2, allow_nan=False) + "\n")
    print(json.dumps({"all_pairs_median": all_median, "best_match_median": best_median,
                      "categories": categories, "panel_d": selections}, indent=2))


if __name__ == "__main__":
    main()

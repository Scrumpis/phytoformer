#!/usr/bin/env python3
"""Extract publication-facing Figure 2 numbers from immutable canonical artifacts.

This is analysis-only. It does not perform model inference or modify source results.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


DATASET_ID = "dataset_403c3e65774b1253"
DATASET = Path("/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap")
FULL_ROOT = Path("/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100")
FULL_EVAL = FULL_ROOT / "test_evaluation_rc_tta.20260828T093011-0400"
FULL_CHECKPOINT = FULL_ROOT / "seed42/model.pth"
ZERO_ROOT = Path("/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826")
SUBSET_FIG = Path("/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_frozen_preprocessing/figure2b_converged_probes_20260830")
PROBE_ROOT = Path("/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/linear_probe_converged_final")
MATCHED_FULL = Path("/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/full_176_matched_subset_bf16_lr1e-4")
FIG2_FINAL = Path("/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_final")
FIG2C_CONTRACT = Path(__file__).resolve().parent / "canonical_fig2c_20260831/fig2c_data_contract.json"
HUMAN_TARGETS = Path(__file__).resolve().parents[2] / "preprocess/targets_human.txt"

EXPECTED = {
    FULL_CHECKPOINT: "52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4",
    DATASET / "tfrecords/test-0.tfr": "04f30a43dad957dff541cb68055a4a637db653c5f70bfd9d96e4edf6d8f7bfc0",
    DATASET / "targets.txt": "90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d",
    ZERO_ROOT / "human_test_predictions.float32.npy": "7d7c35cfb8e8e11aee84d407e1520514057e83b2835f9cfa1af4ffc1426a45ee",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(16 << 20), b""):
            h.update(block)
    return h.hexdigest()


def describe(values, prefix=""):
    x = np.asarray(values, dtype=np.float64)
    x = x[np.isfinite(x)]
    if not len(x):
        raise ValueError("empty finite distribution")
    sd = float(np.std(x, ddof=1)) if len(x) > 1 else 0.0
    return {
        prefix + "n": int(len(x)), prefix + "mean": float(np.mean(x)),
        prefix + "median": float(np.median(x)), prefix + "sd": sd,
        prefix + "se": sd / math.sqrt(len(x)), prefix + "minimum": float(np.min(x)),
        prefix + "p10": float(np.quantile(x, .10)),
        prefix + "q1": float(np.quantile(x, .25)), prefix + "q3": float(np.quantile(x, .75)),
        prefix + "iqr": float(np.quantile(x, .75) - np.quantile(x, .25)),
        prefix + "p90": float(np.quantile(x, .90)),
        prefix + "maximum": float(np.max(x)),
    }


def centered_unit(x):
    x = np.asarray(x, dtype=np.float64)
    x -= x.mean(axis=0, keepdims=True)
    norm = np.sqrt(np.einsum("ij,ij->j", x, x))
    valid = norm > 0
    x[:, valid] /= norm[valid]
    x[:, ~valid] = 0
    return x, valid


def correlation_matrix(pred, target, block=128):
    """Pearson across concatenated 46*896 test bins, matching the evaluator."""
    target_u, target_valid = centered_unit(target)
    out = np.full((pred.shape[1], target.shape[1]), np.nan, dtype=np.float64)
    for start in range(0, pred.shape[1], block):
        pred_u, pred_valid = centered_unit(pred[:, start:start + block])
        value = pred_u.T @ target_u
        value[~pred_valid, :] = np.nan
        value[:, ~target_valid] = np.nan
        out[start:start + block] = np.clip(value, -1, 1)
    return out


def write_tsv(path, frame):
    frame.to_csv(path, sep="\t", index=False, lineterminator="\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    for path, digest in EXPECTED.items():
        if not path.is_file() or sha256(path) != digest:
            raise ValueError(f"canonical input identity failure: {path}")
    dataset_manifest = json.loads((Path(__file__).resolve().parents[1] / "subset_finetune_frozen_preprocessing/dataset_manifest.json").read_text())
    if dataset_manifest["dataset_id"] != DATASET_ID:
        raise ValueError("dataset ID mismatch")

    full = pd.read_csv(FULL_EVAL / "per_track_metrics.tsv", sep="\t")
    full_summary = json.loads((FULL_EVAL / "summary.json").read_text())
    full_provenance = json.loads((FULL_EVAL / "provenance.json").read_text())
    if len(full) != 176 or full_summary["test_examples"] != 46 or not full_provenance["evaluation"]["rc_tta"]:
        raise ValueError("full evaluation contract mismatch")
    if full_provenance["dataset"]["test_files"][0]["sha256"] != EXPECTED[DATASET / "tfrecords/test-0.tfr"]:
        raise ValueError("full evaluation test TFRecord mismatch")

    overall_rows = []
    for metric, column in (("Pearson R", "pearson_r"), ("Spearman rho", "spearman_rho")):
        row = {"metric": metric, **describe(full[column])}
        if metric == "Pearson R":
            for threshold in (0, .25, .5, .6, .7, .75):
                count = int((full[column] > threshold).sum()) if threshold == 0 else int((full[column] >= threshold).sum())
                tag = str(threshold).replace(".", "p")
                row[f"count_ge_{tag}"] = count
                row[f"percent_ge_{tag}"] = 100 * count / len(full)
        overall_rows.append(row)
    overall = pd.DataFrame(overall_rows)
    write_tsv(args.output / "full_176_overall_summary.tsv", overall)

    assay_rows = []
    for assay, group in full.groupby("assay_category", sort=False):
        assay_rows.append({"assay": assay, **describe(group.pearson_r),
                           "sample_skewness": float(stats.skew(group.pearson_r, bias=False))})
    assay = pd.DataFrame(assay_rows).sort_values("assay", key=lambda s: s.map({"ATAC": 0, "CAGE": 1, "CHIP": 2}))
    write_tsv(args.output / "full_176_assay_summary.tsv", assay)

    # Optional, metadata-derived ChIP mark summaries; only groups with n>=2.
    chip = full[full.assay_category.eq("CHIP")].copy()
    chip["histone_mark"] = chip.description.str.extract(r"(?i)CHIP:([^:]+)", expand=False).str.upper()
    mark_rows = [{"histone_mark": mark, **describe(g.pearson_r)} for mark, g in chip.groupby("histone_mark") if len(g) >= 2]
    write_tsv(args.output / "optional_chip_mark_summary.tsv", pd.DataFrame(mark_rows).sort_values("histone_mark"))

    # Reuse the provenance-complete human-head tensor, but correlate it with the
    # canonical current targets from the fine-tuned evaluation archive.
    zero_predictions = np.load(ZERO_ROOT / "human_test_predictions.float32.npy", mmap_mode="r")
    with np.load(FULL_EVAL / "predictions_and_targets.npz") as archive:
        canonical_targets = archive["targets"]
    if zero_predictions.shape != (46, 896, 5313) or canonical_targets.shape != (46, 896, 176):
        raise ValueError("zero-shot/current-target tensor geometry mismatch")
    matrix = correlation_matrix(zero_predictions.reshape(-1, 5313), canonical_targets.reshape(-1, 176))
    best_idx = np.nanargmax(matrix, axis=0)
    best_r = matrix[best_idx, np.arange(176)]
    humans = pd.read_csv(HUMAN_TARGETS, sep="\t")
    plants = pd.read_csv(DATASET / "targets.txt", sep="\t")
    zero_track = pd.DataFrame({
        "plant_index": np.arange(176), "plant_identifier": plants.identifier,
        "plant_description": plants.description, "assay": plants.description.str.split(":", n=1).str[0].str.upper(),
        "best_human_index": best_idx, "best_human_identifier": humans.iloc[best_idx].identifier.to_numpy(),
        "best_human_description": humans.iloc[best_idx].description.to_numpy(), "zero_shot_best_pearson_r": best_r,
        "fine_tuned_pearson_r": full.sort_values("index").pearson_r.to_numpy(),
    })
    zero_track["paired_delta_finetuned_minus_zero"] = zero_track.fine_tuned_pearson_r - zero_track.zero_shot_best_pearson_r
    write_tsv(args.output / "zero_shot_best_matches_current_targets.tsv", zero_track)
    zero_ft_rows = []
    for label, values in (("zero_shot_best_match", best_r), ("fine_tuned", zero_track.fine_tuned_pearson_r),
                          ("paired_delta_finetuned_minus_zero", zero_track.paired_delta_finetuned_minus_zero)):
        zero_ft_rows.append({"distribution": label, **describe(values)})
    zero_ft = pd.DataFrame(zero_ft_rows)
    write_tsv(args.output / "zero_shot_finetuned_summary.tsv", zero_ft)
    zero_assay_rows = []
    for assay_name, group in zero_track.groupby("assay", sort=False):
        for label, values in (("zero_shot_best_match", group.zero_shot_best_pearson_r),
                              ("fine_tuned", group.fine_tuned_pearson_r),
                              ("paired_delta", group.paired_delta_finetuned_minus_zero)):
            zero_assay_rows.append({"assay": assay_name, "distribution": label, **describe(values)})
    write_tsv(args.output / "zero_shot_finetuned_assay_summary.tsv", pd.DataFrame(zero_assay_rows))
    extremes = pd.concat([
        zero_track.nsmallest(5, "paired_delta_finetuned_minus_zero").assign(extreme="smallest_gain"),
        zero_track.nlargest(5, "paired_delta_finetuned_minus_zero").assign(extreme="largest_gain"),
    ], ignore_index=True)
    write_tsv(args.output / "paired_delta_extremes.tsv", extremes)
    delta = zero_track.paired_delta_finetuned_minus_zero.to_numpy()
    paired_extra = {
        "difference_of_global_medians": float(np.median(zero_track.fine_tuned_pearson_r) - np.median(best_r)),
        "improved_count": int(np.sum(delta > 0)), "unchanged_count_exact": int(np.sum(delta == 0)),
        "worse_count": int(np.sum(delta < 0)), "improved_percent": float(100 * np.mean(delta > 0)),
        "wilcoxon_statistic": float(stats.wilcoxon(delta).statistic),
        "wilcoxon_pvalue_two_sided": float(stats.wilcoxon(delta).pvalue),
    }
    (args.output / "zero_shot_finetuned_paired.json").write_text(json.dumps(paired_extra, indent=2) + "\n")

    cells = pd.read_csv(SUBSET_FIG / "subset_cell_metrics.tsv", sep="\t")
    aggregates = pd.read_csv(SUBSET_FIG / "subset_aggregate_metrics.tsv", sep="\t")
    if len(cells) != 42 or len(aggregates) != 14:
        raise ValueError("subset grid incomplete")
    write_tsv(args.output / "subset_replicate_values.tsv", cells)
    subset_rows = []
    for (model, size), group in cells.groupby(["model_type", "subset_size"], sort=False):
        values = group.sort_values("replicate").median_pearson.to_numpy()
        subset_rows.append({
            "model_type": model, "per_assay_tracks": int(size) // 2, "total_tracks": int(size),
            "atac_tracks": int(size) // 2, "chip_tracks": int(size) // 2, "cage_tracks": 0,
            "n_replicates": len(group), "seeds": "42,42,42",
            "replicate_1": values[0], "replicate_2": values[1], "replicate_3": values[2],
            **describe(values),
        })
    subset = pd.DataFrame(subset_rows).sort_values(["model_type", "total_tracks"])
    write_tsv(args.output / "subset_curve_summary.tsv", subset)

    comparison_rows = []
    for size in sorted(cells.subset_size.unique()):
        ft = cells[(cells.model_type == "finetuned") & (cells.subset_size == size)].sort_values("replicate")
        lp = cells[(cells.model_type == "linear_probe") & (cells.subset_size == size)].sort_values("replicate")
        diffs = ft.median_pearson.to_numpy() - lp.median_pearson.to_numpy()
        comparison_rows.append({"total_tracks": int(size), "per_assay_tracks": int(size)//2,
                                "fine_tuned_mean": float(ft.median_pearson.mean()),
                                "linear_probe_mean": float(lp.median_pearson.mean()),
                                "difference_of_means": float(ft.median_pearson.mean()-lp.median_pearson.mean()),
                                "replicate_1_delta": diffs[0], "replicate_2_delta": diffs[1], "replicate_3_delta": diffs[2],
                                "all_replicates_finetuned_better": bool(np.all(diffs > 0))})
    comparison = pd.DataFrame(comparison_rows)
    write_tsv(args.output / "fine_tuned_vs_linear_probe.tsv", comparison)

    saturation_rows = []
    for model in ("finetuned", "linear_probe"):
        g = subset[subset.model_type.eq(model)].sort_values("total_tracks").copy()
        maximum = float(g["mean"].max()); largest = float(g.iloc[-1]["mean"])
        previous = np.nan
        for _, row in g.iterrows():
            saturation_rows.append({"model_type": model, "total_tracks": int(row.total_tracks),
                                    "per_assay_tracks": int(row.per_assay_tracks), "mean": row["mean"], "se": row.se,
                                    "change_from_previous": row["mean"]-previous if np.isfinite(previous) else np.nan,
                                    "difference_from_maximum": row["mean"]-maximum,
                                    "difference_from_largest_subset": row["mean"]-largest,
                                    "percent_of_maximum": 100*row["mean"]/maximum})
            previous = row["mean"]
    saturation = pd.DataFrame(saturation_rows)
    write_tsv(args.output / "subset_saturation.tsv", saturation)
    thresholds = []
    for model, g in saturation.groupby("model_type"):
        for pct in (90, 95, 99):
            hit = g[g.percent_of_maximum >= pct].sort_values("total_tracks").iloc[0]
            thresholds.append({"model_type": model, "threshold_percent": pct,
                               "first_total_tracks": int(hit.total_tracks), "first_per_assay_tracks": int(hit.per_assay_tracks),
                               "observed_percent_of_maximum": hit.percent_of_maximum})
    write_tsv(args.output / "subset_saturation_thresholds.tsv", pd.DataFrame(thresholds))

    # Figure 2c values are recomputed from exactly the table consumed by the final figure.
    fig2c = pd.read_csv(FIG2_FINAL / "source_data/fig2c_track_values.tsv", sep="\t")
    contract = json.loads(FIG2C_CONTRACT.read_text())
    fig2c_rows = []
    for assay_name, assay_label in (("ATAC", "ATAC"), ("CAGE", "CAGE"), ("ChIP", "CHIP")):
        g = fig2c[fig2c.assay.eq(assay_name)]
        truth = g[g.signal_type.eq("truth")].sort_values("start")
        pred = g[g.signal_type.eq("prediction")].sort_values("start")
        zero = g[g.signal_type.eq("zero_shot")].sort_values("start")
        if not (len(truth) == len(pred) == len(zero) == 119 and
                np.array_equal(truth[["start", "end"]].to_numpy(), pred[["start", "end"]].to_numpy()) and
                np.array_equal(truth[["start", "end"]].to_numpy(), zero[["start", "end"]].to_numpy())):
            raise ValueError(f"Figure 2c alignment mismatch: {assay_name}")
        plant_index = int(pred.track_index.iloc[0]); human_index = int(zero.track_index.iloc[0])
        local_zero = float(stats.pearsonr(zero.score, truth.score).statistic)
        local_fine = float(stats.pearsonr(pred.score, truth.score).statistic)
        order = np.argsort(-matrix[:, plant_index], kind="stable")
        selected_rank = int(np.where(order == human_index)[0][0] + 1)
        fig2c_rows.append({
            "assay": assay_name, "plant_track_index": plant_index,
            "plant_identifier": plants.iloc[plant_index].identifier,
            "plant_description": plants.iloc[plant_index].description,
            "human_channel_index": human_index, "human_identifier": humans.iloc[human_index].identifier,
            "human_description": humans.iloc[human_index].description,
            "selected_human_channel_global_rank_current_targets": selected_rank,
            "selected_human_channel_whole_test_pearson": matrix[human_index, plant_index],
            "globally_best_human_channel": humans.iloc[best_idx[plant_index]].identifier,
            "globally_best_human_channel_pearson": best_r[plant_index],
            "local_zero_shot_pearson": local_zero, "local_fine_tuned_pearson": local_fine,
            "local_delta": local_fine-local_zero, "bins": len(truth),
            "fine_tuned_whole_test_pearson": float(full.set_index("index").loc[plant_index, "pearson_r"]),
        })
    fig2c_summary = pd.DataFrame(fig2c_rows)
    write_tsv(args.output / "figure2c_local_and_trackwide_summary.tsv", fig2c_summary)

    matched_summary = json.loads((MATCHED_FULL / "evaluation/summary.json").read_text())
    sources = [
        {"component": "full_176_finetuned", "path": str(FULL_EVAL), "status": "canonical", "dataset_id": DATASET_ID,
         "checkpoint": str(FULL_CHECKPOINT), "checkpoint_sha256": EXPECTED[FULL_CHECKPOINT], "test_windows": 46, "tracks": 176, "rc_tta": True},
        {"component": "mammalian_zero_shot_predictions", "path": str(ZERO_ROOT / "human_test_predictions.float32.npy"), "status": "canonical sequence-only tensor; correlations recomputed against current targets", "dataset_id": DATASET_ID,
         "checkpoint": "EleutherAI/enformer-official-rough@affe5713ae9017460706a44108289b13c5fee16c", "checkpoint_sha256": "99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c", "test_windows": 46, "tracks": 5313, "rc_tta": False},
        {"component": "subset_finetuning", "path": str(SUBSET_FIG / "subset_cell_metrics.tsv"), "status": "canonical", "dataset_id": DATASET_ID, "checkpoint": "21 validation-selected checkpoints listed in cells", "checkpoint_sha256": "per-row", "test_windows": 46, "tracks": "2-128", "rc_tta": True},
        {"component": "subset_linear_probe", "path": str(PROBE_ROOT), "status": "canonical converged 120k protocol", "dataset_id": DATASET_ID, "checkpoint": "21 validation-selected linear heads", "checkpoint_sha256": "per-row", "test_windows": 46, "tracks": "2-128", "rc_tta": True},
        {"component": "figure2c", "path": str(FIG2C_CONTRACT), "status": "canonical", "dataset_id": DATASET_ID, "checkpoint": str(FULL_CHECKPOINT), "checkpoint_sha256": EXPECTED[FULL_CHECKPOINT], "test_windows": 1, "tracks": 3, "rc_tta": "fine-tuned yes; zero-shot no"},
        {"component": "full_176_matched_subset_protocol_control", "path": str(MATCHED_FULL / "evaluation"), "status": "noncanonical sanity control", "dataset_id": DATASET_ID, "checkpoint": str(MATCHED_FULL / "full_176_finetuned.pth"), "checkpoint_sha256": sha256(MATCHED_FULL / "full_176_finetuned.pth"), "test_windows": 46, "tracks": 176, "rc_tta": True},
    ]
    write_tsv(args.output / "canonical_sources.tsv", pd.DataFrame(sources))

    audit = {
        "record_type": "figure2_results_numbers_audit", "dataset_id": DATASET_ID,
        "definitions": {
            "per_track_correlation": "Pearson/Spearman across 46*896=41,216 concatenated held-out test bins for one output track",
            "subset_plotted_statistic": "median per-track Pearson within each run, then arithmetic mean across three independently sampled target subsets; SE is sample SD/sqrt(3)",
            "sd_convention": "sample SD (n-1)", "quantile_convention": "NumPy linear interpolation",
            "zero_shot": "maximum Pearson over 5,313 human Enformer-head channels separately for each of 176 plant targets, using canonical current target tensors",
        },
        "full_summary_json": full_summary, "matched_full_control_summary_json": matched_summary,
        "zero_shot_paired": paired_extra, "figure2c_contract": contract,
        "output_hashes": {},
    }
    for path in sorted(args.output.glob("*.tsv")):
        audit["output_hashes"][path.name] = sha256(path)
    (args.output / "audit_summary.json").write_text(json.dumps(audit, indent=2, allow_nan=False) + "\n")
    print(json.dumps({"status": "PASS", "output": str(args.output), "files": len(list(args.output.iterdir())),
                      "zero_best_median": float(np.median(best_r)), "fine_median": float(np.median(full.pearson_r)),
                      "difference_of_medians": paired_extra["difference_of_global_medians"]}, indent=2))


if __name__ == "__main__":
    main()

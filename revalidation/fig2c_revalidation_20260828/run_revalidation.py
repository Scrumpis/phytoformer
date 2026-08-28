#!/usr/bin/env python3
"""Recreate Figure 2C tracks and compare historical versus revalidated models."""

import argparse
import csv
import hashlib
import json
import os
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/phytoformer-matplotlib")
import matplotlib.pyplot as plt
import numpy as np
import pyBigWig


FIG2_TRACKS = {
    "ATAC": "SRR12362023_avg4",
    "CAGE": "SRR10881981_avg3",
    "ChIP": "SRR31357470_avg2",
}
FIG2_REGION = ("Chr4", 14_310_000, 14_325_000)
STRONG_CHIP = "SRR15853528_avg2"
STRONG_REGION = ("Chr3", 13_589_000, 13_604_000)
EXPECTED_SHAPE = (46, 896, 176)
BIN_BP = 128
DISPLAY_BIN_BP = 25
COLORS = {
    "Zero-shot": "#3B6C8E",
    "Fine-tuned": "#D989A6",
    "True data": "#f28e1c",
    "Historical prediction": "#AD6A8A",
    "Historical truth": "#D59B45",
    "New prediction": "#D989A6",
    "New truth": "#f28e1c",
}


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def refuse(path):
    path = Path(path)
    if path.exists():
        raise FileExistsError(f"Refusing to overwrite existing output: {path}")
    return path


def read_tsv(path):
    with open(path, newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_tsv(path, rows, fields=None):
    path = refuse(path)
    if not rows:
        raise ValueError(f"No rows for {path}")
    fields = fields or list(rows[0])
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def test_windows(path):
    rows = []
    with open(path) as handle:
        for source_line, line in enumerate(handle, 1):
            fields = line.rstrip("\n").split("\t")
            if len(fields) >= 4 and fields[3] == "test":
                rows.append((fields[0], int(fields[1]), int(fields[2]), source_line))
    if len(rows) != 46:
        raise ValueError(f"Expected 46 test windows, found {len(rows)}")
    return rows


def containing_window(windows, region):
    chrom, start, end = region
    hits = [(i, w) for i, w in enumerate(windows)
            if w[0] == chrom and w[1] <= start and w[2] >= end]
    if len(hits) != 1:
        raise ValueError(f"Expected one test window containing {region}, found {hits}")
    return hits[0]


def load_eval(root):
    root = Path(root).resolve()
    provenance = json.load(open(root / "provenance.json"))
    summary = json.load(open(root / "summary.json"))
    if provenance.get("final_exit_status") != 0:
        raise ValueError(f"Evaluation did not complete cleanly: {root}")
    required = {
        "test_examples": 46, "target_bins": 896, "tracks": 176,
        "rc_tta": True,
    }
    for key, expected in required.items():
        if summary.get(key) != expected:
            raise ValueError(f"{root}: summary {key} mismatch")
    precision = provenance.get("numerical_precision", {})
    expected_precision = {
        "evaluation_autocast_dtype": "bfloat16",
        "prediction_tensor_dtype_after_autocast": "float32",
        "correlation_input_dtype": "float32",
    }
    for key, expected in expected_precision.items():
        if precision.get(key) != expected:
            raise ValueError(f"{root}: precision contract {key} mismatch")
    with np.load(root / "predictions_and_targets.npz") as z:
        prediction = z["predictions"].copy()
        target = z["targets"].copy()
    if prediction.shape != EXPECTED_SHAPE or target.shape != EXPECTED_SHAPE:
        raise ValueError(f"Unexpected arrays in {root}")
    if prediction.dtype != np.float32 or target.dtype != np.float32:
        raise ValueError(f"Arrays are not float32 in {root}")
    return {
        "root": root, "provenance": provenance, "summary": summary,
        "metrics": read_tsv(root / "per_track_metrics.tsv"),
        "prediction": prediction, "target": target,
    }


def validate_identity(old_rows, new_rows):
    if len(old_rows) != 176 or len(new_rows) != 176:
        raise ValueError("Both manifests must contain 176 tracks")
    for i, (old, new) in enumerate(zip(old_rows, new_rows)):
        for key in ("index", "identifier", "file"):
            if old[key] != new[key]:
                raise ValueError(f"Track identity mismatch at row {i}: {key}")
        if int(old["index"]) != i:
            raise ValueError("Track indices are not contiguous")


def assay(row):
    value = row.get("assay_category") or row["description"].split(":", 1)[0]
    return "ChIP" if value.upper() == "CHIP" else value.upper()


def metric_join(historical, new, label):
    validate_identity(historical, new)
    rows = []
    for old, current in zip(historical, new):
        hp, np_ = float(old["pearson_r"]), float(current["pearson_r"])
        hs, ns = float(old["spearman_rho"]), float(current["spearman_rho"])
        rows.append({
            "comparison": label,
            "index": old["index"],
            "identifier": old["identifier"],
            "file": old["file"],
            "assay": assay(current),
            "historical_description": old["description"],
            "new_description": current["description"],
            "historical_pearson": hp,
            "new_pearson": np_,
            "delta_pearson": np_ - hp,
            "historical_spearman": hs,
            "new_spearman": ns,
            "delta_spearman": ns - hs,
        })
    return rows


def summarize(rows, comparison):
    dp = np.array([r["delta_pearson"] for r in rows])
    ds = np.array([r["delta_spearman"] for r in rows])
    return {
        "comparison": comparison,
        "track_count": len(rows),
        "pearson_improved": int((dp > 0).sum()),
        "pearson_worsened": int((dp < 0).sum()),
        "pearson_unchanged": int((dp == 0).sum()),
        "mean_delta_pearson": float(dp.mean()),
        "median_delta_pearson": float(np.median(dp)),
        "spearman_improved": int((ds > 0).sum()),
        "spearman_worsened": int((ds < 0).sum()),
        "spearman_unchanged": int((ds == 0).sum()),
        "mean_delta_spearman": float(ds.mean()),
        "median_delta_spearman": float(np.median(ds)),
    }


def assay_summary(rows, comparison):
    output = []
    for name in ("ATAC", "CAGE", "ChIP"):
        selected = [r for r in rows if r["assay"] == name]
        hp = np.array([r["historical_pearson"] for r in selected])
        np_ = np.array([r["new_pearson"] for r in selected])
        hs = np.array([r["historical_spearman"] for r in selected])
        ns = np.array([r["new_spearman"] for r in selected])
        output.append({
            "comparison": comparison, "assay": name, "track_count": len(selected),
            "mean_historical_pearson": hp.mean(), "mean_new_pearson": np_.mean(),
            "delta_mean_pearson": np_.mean() - hp.mean(),
            "median_delta_pearson": np.median(np_ - hp),
            "fraction_pearson_improved": (np_ > hp).mean(),
            "mean_historical_spearman": hs.mean(), "mean_new_spearman": ns.mean(),
            "delta_mean_spearman": ns.mean() - hs.mean(),
            "median_delta_spearman": np.median(ns - hs),
            "fraction_spearman_improved": (ns > hs).mean(),
        })
    return output


def extremes(rows, comparison):
    output = []
    for metric in ("pearson", "spearman"):
        key = f"delta_{metric}"
        for direction, ordered in (
            ("improvement", sorted(rows, key=lambda r: r[key], reverse=True)[:10]),
            ("decline", sorted(rows, key=lambda r: r[key])[:10]),
        ):
            for rank, row in enumerate(ordered, 1):
                output.append({
                    "comparison": comparison, "metric": metric,
                    "direction": direction, "rank": rank,
                    "index": row["index"], "identifier": row["identifier"],
                    "assay": row["assay"], "description": row["new_description"],
                    "historical_value": row[f"historical_{metric}"],
                    "new_value": row[f"new_{metric}"], "delta": row[key],
                })
    return output


def bins_for_region(values, window, region):
    chrom, start, end = region
    if window[0] != chrom:
        raise ValueError("Region/window chromosome mismatch")
    rows = []
    for b, score in enumerate(values):
        left = window[1] + b * BIN_BP
        right = left + BIN_BP
        if left < end and right > start:
            rows.append((left, right - 1, float(score)))
    if not rows:
        raise ValueError(f"No decoded bins overlap {region}")
    return rows


def extract_tracks(old_eval, new_eval, old_manifest, new_manifest, windows):
    output = []
    configurations = [
        ("Historical", old_eval, old_manifest),
        ("New", new_eval, new_manifest),
    ]
    for plot_name, region, tracks in (
        ("canonical_fig2c", FIG2_REGION, FIG2_TRACKS),
        ("strong_chip", STRONG_REGION, {"ChIP": STRONG_CHIP}),
    ):
        example, window = containing_window(windows, region)
        for regime, evaluation, manifest in configurations:
            by_id = {r["identifier"]: r for r in manifest}
            for assay_name, identifier in tracks.items():
                index = int(by_id[identifier]["index"])
                for signal_type, array in (
                    ("prediction", evaluation["prediction"]),
                    ("truth", evaluation["target"]),
                ):
                    for left, right, score in bins_for_region(
                            array[example, :, index], window, region):
                        output.append({
                            "plot": plot_name, "assay": assay_name,
                            "identifier": identifier, "track_index": index,
                            "regime": regime, "signal_type": signal_type,
                            "test_example_index": example, "chromosome": region[0],
                            "region_start": region[1], "region_end": region[2],
                            "start": left, "end": right, "score": score,
                        })
    return output


def longest_equal_run(values, value):
    best = current = 0
    for hit in values == value:
        current = current + 1 if hit else 0
        best = max(best, current)
    return best


def target_diagnostics(old_eval, new_eval, old_manifest, new_manifest, windows):
    rows = []
    regimes = [
        ("Historical hard clip", old_eval["target"], old_manifest, 32.0, "hard"),
        ("New soft clip", new_eval["target"], new_manifest, 608.0, "soft"),
    ]
    scopes = [("full_test_chIP", None, None)]
    for plot_name, region, identifier in (
        ("canonical_fig2c_chIP", FIG2_REGION, FIG2_TRACKS["ChIP"]),
        ("strong_chIP", STRONG_REGION, STRONG_CHIP),
    ):
        example, window = containing_window(windows, region)
        scopes.append((plot_name, (example, region), identifier))
    for regime, targets, manifest, threshold, method in regimes:
        chip_indices = [int(r["index"]) for r in manifest if assay(r) == "ChIP"]
        by_id = {r["identifier"]: r for r in manifest}
        for scope, selection, identifier in scopes:
            if selection is None:
                values = targets[:, :, chip_indices].reshape(-1)
                track_count = len(chip_indices)
            else:
                example, region = selection
                index = int(by_id[identifier]["index"])
                _, window = containing_window(windows, region)
                selected = bins_for_region(targets[example, :, index], window, region)
                values = np.array([row[2] for row in selected])
                track_count = 1
            maximum = float(values.max())
            rows.append({
                "regime": regime, "scope": scope, "identifier": identifier or "ALL_CHIP",
                "track_count": track_count, "observation_count": values.size,
                "clip_method": method, "threshold": threshold,
                "minimum": float(values.min()), "median": float(np.median(values)),
                "p90": float(np.quantile(values, .9)),
                "p95": float(np.quantile(values, .95)),
                "p99": float(np.quantile(values, .99)),
                "p99_5": float(np.quantile(values, .995)),
                "p99_9": float(np.quantile(values, .999)), "maximum": maximum,
                "fraction_equal_threshold": float((values == threshold).mean()),
                "fraction_above_threshold": float((values > threshold).mean()),
                "fraction_equal_maximum": float((values == maximum).mean()),
                "distinct_values": int(np.unique(values).size),
                "longest_run_at_maximum_bins": longest_equal_run(values, maximum),
                "historical_equivalent_corrected_unit_max": (
                    maximum * 64 if regime.startswith("Historical") else maximum
                ),
            })
    return rows


def bw_region(path, region):
    chrom, start, end = region
    with pyBigWig.open(path) as bw:
        values = np.asarray(bw.values(chrom, start, end, numpy=True), dtype=float)
    values[~np.isfinite(values)] = 0
    return values


def table_region(rows, plot_name, assay_name, regime, signal_type):
    selected = [r for r in rows if r["plot"] == plot_name and r["assay"] == assay_name
                and r["regime"] == regime and r["signal_type"] == signal_type]
    if not selected:
        raise ValueError(f"Missing table trace: {plot_name}/{assay_name}/{regime}/{signal_type}")
    region = (selected[0]["chromosome"], int(selected[0]["region_start"]),
              int(selected[0]["region_end"]))
    values = np.zeros(region[2] - region[1], dtype=float)
    for row in selected:
        left = max(int(row["start"]), region[1]) - region[1]
        right = min(int(row["end"]) + 1, region[2]) - region[1]
        values[left:right] = float(row["score"])
    return region, values


def display_bin(values, width=DISPLAY_BIN_BP):
    n = (values.size + width - 1) // width
    return np.array([values[i * width:min((i + 1) * width, values.size)].mean()
                     for i in range(n)])


def trace(ax, values, region, color, label=None, scale=None):
    values = display_bin(values)
    if scale is None:
        scale = float(np.quantile(values[np.isfinite(values)], .995))
    scale = scale if scale > 0 else 1.0
    shown = np.minimum(values, scale)
    x = np.linspace(region[1], region[2], shown.size, endpoint=False)
    ax.fill_between(x, 0, shown, step="post", color=color, linewidth=0)
    ax.set_xlim(region[1], region[2])
    ax.set_ylim(0, scale * 1.35)
    ax.axis("off")
    if label:
        ax.text(-.035, .5, label, rotation=90, transform=ax.transAxes,
                ha="center", va="center", fontsize=7)


def pearson(x, y):
    x, y = display_bin(x), display_bin(y)
    if x.size != y.size or np.ptp(x) == 0 or np.ptp(y) == 0:
        return float("nan")
    return float(np.corrcoef(x, y)[0, 1])


def save_figure(fig, outbase, width, height):
    fig.set_size_inches(width, height)
    for suffix, kwargs in (("svg", {}), ("png", {"dpi": 600}), ("pdf", {})):
        path = refuse(f"{outbase}.{suffix}")
        fig.savefig(path, bbox_inches="tight", **kwargs)
    plt.close(fig)


def plot_figures(track_rows, outdir):
    zero_paths = {
        "ATAC": "/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/fig2/fig2c/human_zeroshot/predictions/ENCFF133IZI.pred.bin128.bw",
        "CAGE": "/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/fig2/fig2c/human_zeroshot/predictions/ENCFF006FZE.pred.bin128.bw",
        "ChIP": "/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/fig2/fig2c/human_zeroshot/predictions/ENCFF967TSR.pred.bin128.bw",
    }
    assays = ("ATAC", "CAGE", "ChIP")
    fig, axes = plt.subplots(3, 3, gridspec_kw={"hspace": .32, "wspace": .08})
    for col, name in enumerate(assays):
        region, truth = table_region(track_rows, "canonical_fig2c", name, "New", "truth")
        _, prediction = table_region(track_rows, "canonical_fig2c", name, "New", "prediction")
        zero = bw_region(zero_paths[name], region)
        axes[0, col].set_title(name, fontsize=10)
        for row, (label, values) in enumerate((
            ("Zero-shot", zero), ("Fine-tuned", prediction), ("True data", truth)
        )):
            trace(axes[row, col], values, region, COLORS.get(label, "#D989A6"),
                  label if col == 0 else None)
            if row < 2:
                axes[row, col].text(.97, .82, f"R = {pearson(values, truth):.2f}",
                                    transform=axes[row, col].transAxes, ha="right",
                                    va="center", fontsize=7)
    fig.text(.5, .01, "Chr4:14.31–14.33 Mb", ha="center", fontsize=9)
    save_figure(fig, Path(outdir) / "fig2c_revalidated_checkpoint", 10.2, 3.9)

    fig, axes = plt.subplots(4, 3, gridspec_kw={"hspace": .28, "wspace": .08})
    rows = (("Historical truth", "Historical", "truth"),
            ("Historical prediction", "Historical", "prediction"),
            ("New truth", "New", "truth"),
            ("New prediction", "New", "prediction"))
    for col, name in enumerate(assays):
        axes[0, col].set_title(name, fontsize=10)
        for row, (label, regime, kind) in enumerate(rows):
            region, values = table_region(track_rows, "canonical_fig2c", name, regime, kind)
            trace(axes[row, col], values, region, COLORS[label], label if col == 0 else None)
            if kind == "prediction":
                _, truth = table_region(track_rows, "canonical_fig2c", name, regime, "truth")
                axes[row, col].text(.97, .82, f"R = {pearson(values, truth):.2f}",
                                    transform=axes[row, col].transAxes, ha="right",
                                    va="center", fontsize=7)
    fig.text(.5, .01, "Chr4:14.31–14.33 Mb", ha="center", fontsize=9)
    save_figure(fig, Path(outdir) / "fig2c_old_vs_new_comparison", 10.2, 5.0)

    fig, axes = plt.subplots(4, 1, gridspec_kw={"hspace": .24})
    for row, (label, regime, kind) in enumerate(rows):
        region, values = table_region(track_rows, "strong_chip", "ChIP", regime, kind)
        trace(axes[row], values, region, COLORS[label], label)
        if kind == "prediction":
            _, truth = table_region(track_rows, "strong_chip", "ChIP", regime, "truth")
            axes[row].text(.98, .82, f"R = {pearson(values, truth):.2f}",
                           transform=axes[row].transAxes, ha="right", fontsize=7)
    fig.suptitle("Strong coherent H3K4me1 ChIP domain — SRR15853528_avg2", fontsize=10)
    fig.text(.5, .01, "Chr3:13.589–13.604 Mb", ha="center", fontsize=9)
    save_figure(fig, Path(outdir) / "strong_chip_old_vs_new_comparison", 10.2, 4.7)


def displayed_correlations(track_rows):
    rows = []
    for plot_name, assays in (("canonical_fig2c", ("ATAC", "CAGE", "ChIP")),
                              ("strong_chip", ("ChIP",))):
        for assay_name in assays:
            for regime in ("Historical", "New"):
                region, prediction = table_region(
                    track_rows, plot_name, assay_name, regime, "prediction"
                )
                _, truth = table_region(track_rows, plot_name, assay_name, regime, "truth")
                selected = next(r for r in track_rows if r["plot"] == plot_name
                                and r["assay"] == assay_name)
                rows.append({
                    "plot": plot_name, "assay": assay_name,
                    "identifier": selected["identifier"], "regime": regime,
                    "pearson_r_display_25bp": pearson(prediction, truth),
                    "chromosome": region[0], "region_start": region[1],
                    "region_end": region[2], "model_bin_bp": BIN_BP,
                    "display_bin_bp": DISPLAY_BIN_BP,
                })
    return rows


def plot_metric_summaries(rows, outdir):
    colors = {"ATAC": "#3B6C8E", "CAGE": "#f28e1c", "ChIP": "#D989A6"}
    fig, axes = plt.subplots(2, 2, figsize=(10, 7))
    dp = np.array([r["delta_pearson"] for r in rows])
    ds = np.array([r["delta_spearman"] for r in rows])
    axes[0, 0].hist(dp, bins=25, color="#555555")
    axes[0, 0].axvline(0, color="black", lw=.8)
    axes[0, 0].set(xlabel="New − historical Pearson", ylabel="Tracks")
    axes[0, 1].hist(ds, bins=25, color="#777777")
    axes[0, 1].axvline(0, color="black", lw=.8)
    axes[0, 1].set(xlabel="New − historical Spearman", ylabel="Tracks")
    for name in ("ATAC", "CAGE", "ChIP"):
        selected = [r for r in rows if r["assay"] == name]
        axes[1, 0].scatter([r["historical_pearson"] for r in selected],
                           [r["new_pearson"] for r in selected], s=15,
                           alpha=.75, color=colors[name], label=name)
        axes[1, 1].scatter([int(r["index"]) for r in selected],
                           [r["delta_pearson"] for r in selected], s=15,
                           alpha=.75, color=colors[name], label=name)
    axes[1, 0].plot([0, 1], [0, 1], color="black", lw=.8)
    axes[1, 0].set(xlabel="Historical Pearson", ylabel="New Pearson",
                   xlim=(0, 1), ylim=(0, 1))
    axes[1, 1].axhline(0, color="black", lw=.8)
    axes[1, 1].set(xlabel="Track index", ylabel="New − historical Pearson")
    axes[1, 0].legend(frameon=False)
    fig.tight_layout()
    save_figure(fig, Path(outdir) / "ab_metric_summary", 10, 7)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--historical-canonical-eval", required=True)
    parser.add_argument("--historical-protocol-eval", required=True)
    parser.add_argument("--new-eval", required=True)
    parser.add_argument("--historical-targets", required=True)
    parser.add_argument("--new-targets", required=True)
    parser.add_argument("--sequences-bed", required=True)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()
    outdir = Path(args.output_dir).resolve()
    if not outdir.is_dir():
        raise ValueError(f"Output directory does not exist: {outdir}")

    old_manifest, new_manifest = read_tsv(args.historical_targets), read_tsv(args.new_targets)
    validate_identity(old_manifest, new_manifest)
    canonical = load_eval(args.historical_canonical_eval)
    protocol = load_eval(args.historical_protocol_eval)
    new = load_eval(args.new_eval)
    if not np.array_equal(canonical["target"], protocol["target"]):
        raise ValueError("Historical evaluation target arrays differ")
    windows = test_windows(args.sequences_bed)

    primary = metric_join(canonical["metrics"], new["metrics"], "canonical_bf16_vs_new_fp16")
    matched = metric_join(protocol["metrics"], new["metrics"], "historical_fp16_vs_new_fp16")
    write_tsv(outdir / "joined_per_track_metrics.tsv", primary)
    write_tsv(outdir / "joined_per_track_metrics_protocol_matched.tsv", matched)
    write_tsv(outdir / "overall_summary.tsv", [
        summarize(primary, "canonical_bf16_vs_new_fp16"),
        summarize(matched, "historical_fp16_vs_new_fp16"),
    ])
    write_tsv(outdir / "assay_summary.tsv",
              assay_summary(primary, "canonical_bf16_vs_new_fp16") +
              assay_summary(matched, "historical_fp16_vs_new_fp16"))
    write_tsv(outdir / "metric_extremes.tsv",
              extremes(primary, "canonical_bf16_vs_new_fp16") +
              extremes(matched, "historical_fp16_vs_new_fp16"))

    tracks = extract_tracks(canonical, new, old_manifest, new_manifest, windows)
    write_tsv(outdir / "fig2c_track_values.tsv", tracks)
    diagnostics = target_diagnostics(canonical, new, old_manifest, new_manifest, windows)
    write_tsv(outdir / "chip_target_diagnostics.tsv", diagnostics)
    write_tsv(outdir / "fig2c_displayed_region_correlations.tsv",
              displayed_correlations(tracks))
    plot_figures(tracks, outdir)
    plot_metric_summaries(primary, outdir)

    provenance = {
        "record_type": "fig2c_and_full176_preprocessing_ab_revalidation",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "command": [os.sys.executable, *os.sys.argv],
        "git_branch": subprocess.check_output(["git", "branch", "--show-current"], text=True).strip(),
        "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "git_status_short": subprocess.check_output(["git", "status", "--short"], text=True).strip(),
        "python": platform.python_version(), "numpy": np.__version__,
        "matplotlib": plt.matplotlib.__version__,
        "inputs": {},
        "canonical_figure_contract": {
            "region": FIG2_REGION, "tracks": FIG2_TRACKS,
            "test_example_zero_based": containing_window(windows, FIG2_REGION)[0],
            "model_bins_bp": BIN_BP, "display_bins_bp": DISPLAY_BIN_BP,
            "visual_upper_quantile": 0.995,
        },
        "supplemental_strong_chip": {
            "region": STRONG_REGION, "identifier": STRONG_CHIP,
            "test_example_zero_based": containing_window(windows, STRONG_REGION)[0],
        },
        "interpretation_boundary": (
            "Primary canonical comparison differs in preprocessing and training implementation "
            "(historical BF16 versus new FP16). Protocol-matched sensitivity uses FP16 for both, "
            "but the new run had a 100-epoch maximum and selected epoch 66 versus historical "
            "60-epoch maximum/epoch 26. Neither is a pure one-variable preprocessing experiment."
        ),
        "soft_clip_equation": "f(x)=x for x<=T; f(x)=T+sqrt(x-T) for x>T",
    }
    input_paths = {
        "historical_canonical_evaluation": args.historical_canonical_eval,
        "historical_protocol_evaluation": args.historical_protocol_eval,
        "new_evaluation": args.new_eval,
        "historical_targets": args.historical_targets,
        "new_targets": args.new_targets,
        "sequences_bed": args.sequences_bed,
    }
    for key, path in input_paths.items():
        p = Path(path)
        if p.is_dir():
            provenance["inputs"][key] = {
                "path": str(p.resolve()),
                "files": {name: sha256(p / name) for name in (
                    "provenance.json", "summary.json", "per_track_metrics.tsv",
                    "predictions_and_targets.npz")},
            }
        else:
            provenance["inputs"][key] = {"path": str(p.resolve()), "sha256": sha256(p)}
    refuse(outdir / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    print("FIG2C/A-B REVALIDATION: COMPLETE")


if __name__ == "__main__":
    main()

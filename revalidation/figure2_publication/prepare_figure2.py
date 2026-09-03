#!/usr/bin/env python3
"""Fail-closed preparation of canonical Figure 2 source tables."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
from pathlib import Path

DATASET_ID = "dataset_403c3e65774b1253"
EXPECTED_CHECKPOINT_SHA = "52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4"
EXPECTED_TRACKS = {"ATAC": "SRR12362023_avg4", "CAGE": "SRR10881981_avg3", "ChIP": "SRR31357470_avg2"}
EXPECTED_ZERO = {"ATAC": "ENCFF133IZI", "CAGE": "ENCFF006FZE", "ChIP": "ENCFF967TSR"}
EXPECTED_SUBSET_SIZES = [2, 4, 8, 16, 32, 64, 128]


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_tsv(path: Path, data: list[dict], fields: list[str] | None = None) -> None:
    if not data:
        raise ValueError(f"refusing empty table: {path}")
    fields = fields or list(data[0])
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--full-eval", required=True, type=Path)
    ap.add_argument("--checkpoint", required=True, type=Path)
    ap.add_argument("--subset-figure-root", required=True, type=Path)
    ap.add_argument("--fig2c-revalidation", required=True, type=Path)
    ap.add_argument("--fig2c-canonical", required=True, type=Path)
    ap.add_argument("--dataset-manifest", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()
    if args.output.exists():
        raise FileExistsError(f"collision-protected output exists: {args.output}")

    summary_path = args.full_eval / "summary.json"
    metrics_path = args.full_eval / "per_track_metrics.tsv"
    provenance_path = args.full_eval / "provenance.json"
    for path in (summary_path, metrics_path, provenance_path, args.checkpoint):
        if not path.is_file():
            raise FileNotFoundError(path)
    summary = json.loads(summary_path.read_text())
    provenance = json.loads(provenance_path.read_text())
    metrics = rows(metrics_path)
    if (summary["test_examples"], summary["target_bins"], summary["tracks"]) != (46, 896, 176):
        raise ValueError("full-model geometry/count contract failed")
    if len(metrics) != 176 or any(r["correlation_status"] != "defined" for r in metrics):
        raise ValueError("full-model metric table is incomplete")
    if sha(args.checkpoint) != EXPECTED_CHECKPOINT_SHA:
        raise ValueError("canonical full-model checkpoint hash mismatch")
    dataset_manifest = json.loads(args.dataset_manifest.read_text())
    if dataset_manifest.get("dataset_id") != DATASET_ID:
        raise ValueError("canonical dataset manifest ID mismatch")
    recorded_dataset_files = provenance.get("dataset", {})
    provenance_hashes = {
        "statistics.json": recorded_dataset_files.get("statistics", {}).get("sha256"),
        "sequences.bed": recorded_dataset_files.get("sequences_bed", {}).get("sha256"),
        "targets.txt": recorded_dataset_files.get("targets", {}).get("sha256"),
    }
    test_files = recorded_dataset_files.get("test_files", [])
    if len(test_files) != 1:
        raise ValueError("full-model evaluation must record exactly one test TFRecord")
    provenance_hashes["tfrecords/test-0.tfr"] = test_files[0].get("sha256")
    for name, observed in provenance_hashes.items():
        expected = dataset_manifest["files"].get(name)
        if observed != expected:
            raise ValueError(f"full-model evaluation dataset hash mismatch for {name}")

    subset_agg = args.subset_figure_root / "subset_aggregate_metrics.tsv"
    subset_cells = args.subset_figure_root / "subset_cell_metrics.tsv"
    subset_manifest = args.subset_figure_root / "completion_manifest.json"
    subset_sha = args.subset_figure_root / "SHA256SUMS"
    for path in (subset_agg, subset_cells, subset_manifest, subset_sha):
        if not path.is_file():
            raise FileNotFoundError(path)
    agg = rows(subset_agg)
    cells = rows(subset_cells)
    if len(agg) != 14 or len(cells) != 42:
        raise ValueError("Figure 2b must contain 14 aggregates and 42 replicate cells")
    for model in ("finetuned", "linear_probe"):
        sizes = sorted(int(r["subset_size"]) for r in agg if r["model_type"] == model)
        if sizes != EXPECTED_SUBSET_SIZES:
            raise ValueError(f"incomplete subset sizes for {model}: {sizes}")
    for r in agg:
        if int(r["n_replicate_subsets"]) != 3:
            raise ValueError("Figure 2b aggregate does not use three replicates")
    subset_contract = json.loads(subset_manifest.read_text())
    if DATASET_ID not in json.dumps(subset_contract, sort_keys=True):
        raise ValueError("Figure 2b is not bound to the canonical dataset ID")

    # The preserved preferred-Chr4 contract stores canonical zero-shot values
    # separately; its paired fine-tuned/observed rows remain in the immutable
    # 2026-08-28 revalidation table used by the original publication build.
    track_values_path = args.fig2c_revalidation / "fig2c_track_values.tsv"
    if not track_values_path.is_file():
        raise FileNotFoundError(track_values_path)
    track_values = rows(track_values_path)
    selected = [r for r in track_values if r["plot"] == "canonical_fig2c" and
                r["regime"] == "New" and r["signal_type"] in {"prediction", "truth"}]
    if len(selected) != 714:
        raise ValueError("canonical Figure 2c plant rows are incomplete")
    identities = {r["assay"]: r["identifier"] for r in selected}
    if identities != EXPECTED_TRACKS:
        raise ValueError(f"Figure 2c track identity mismatch: {identities}")
    if {r["signal_type"] for r in selected} != {"prediction", "truth"}:
        raise ValueError("Figure 2c requires both prediction and truth rows")
    fig2c_contract_path = args.fig2c_canonical / "fig2c_data_contract.json"
    zero_shot_path = args.fig2c_canonical / "fig2c_zero_shot_tracks.tsv"
    fig2c_contract_sha = args.fig2c_canonical / "SHA256SUMS"
    for path in (fig2c_contract_path, zero_shot_path, fig2c_contract_sha):
        if not path.is_file():
            raise FileNotFoundError(path)
    fig2c_contract = json.loads(fig2c_contract_path.read_text())
    if fig2c_contract.get("record_type") != "canonical_figure2c_data_contract":
        raise ValueError("Figure 2c canonical data contract type mismatch")
    if fig2c_contract.get("dataset_id") != DATASET_ID:
        raise ValueError("Figure 2c canonical data contract dataset mismatch")
    example = fig2c_contract.get("test_example", {})
    if (example.get("split"), example.get("shard"), example.get("record_index_zero_based"),
            example.get("chromosome"), example.get("target_start"), example.get("target_end"),
            example.get("display_start"), example.get("display_end"),
            example.get("sequence_sha256")) != (
            "test", "test-0.tfr", 5, "Chr4", 14_210_432, 14_325_120,
            14_310_000, 14_325_000,
            "b68ce8bae7722315bb8a773ec6e7ce82838c0afcab3358b8723d40edbaf8bc7e"):
        raise ValueError("Figure 2c canonical test-example contract mismatch")
    if fig2c_contract.get("sequence_equivalence", {}).get("exact_byte_equality") is not True:
        raise ValueError("Figure 2c zero-shot sequence equivalence was not established")
    if fig2c_contract.get("observed", {}).get("canonical_record_equals_evaluation_target_exactly") is not True:
        raise ValueError("Figure 2c observed targets are not proven canonical")
    zero_shot_rows = rows(zero_shot_path)
    if len(zero_shot_rows) != 357 or {r["signal_type"] for r in zero_shot_rows} != {"zero_shot"}:
        raise ValueError("Figure 2c canonical zero-shot table is incomplete")
    zero_identities = {r["assay"]: r["identifier"] for r in zero_shot_rows}
    if zero_identities != EXPECTED_ZERO:
        raise ValueError(f"Figure 2c zero-shot target identity mismatch: {zero_identities}")
    selected_contract = fig2c_contract.get("selected_tracks", {})
    if set(selected_contract) != set(EXPECTED_TRACKS):
        raise ValueError("Figure 2c selected-track contract is incomplete")
    for assay, expected_identifier in EXPECTED_ZERO.items():
        entry = selected_contract[assay]
        if (entry.get("plant_identifier") != EXPECTED_TRACKS[assay] or
                entry.get("human_identifier") != expected_identifier):
            raise ValueError(f"Figure 2c preferred Chr4 track pairing mismatch: {assay}")
    expected_example = example["record_index_zero_based"]
    if ({int(r["test_example_index"]) for r in selected} != {expected_example} or
            {int(r["test_example_index"]) for r in zero_shot_rows} != {expected_example}):
        raise ValueError("Figure 2c rows do not match the selected held-out test example")
    for assay in EXPECTED_TRACKS:
        truth_coordinates = {(r["start"], r["end"]) for r in selected
                             if r["assay"] == assay and r["signal_type"] == "truth"}
        zero_coordinates = {(r["start"], r["end"]) for r in zero_shot_rows
                            if r["assay"] == assay}
        if zero_coordinates != truth_coordinates:
            raise ValueError(f"Figure 2c zero-shot/observed coordinates differ: {assay}")
    selected.extend(zero_shot_rows)

    args.output.mkdir(parents=True)
    source = args.output / "source_data"
    source.mkdir()
    shutil.copy2(metrics_path, source / "fig2a_per_track_metrics.tsv")
    shutil.copy2(subset_agg, source / "fig2b_subset_aggregate_metrics.tsv")
    shutil.copy2(subset_cells, source / "fig2b_subset_cell_metrics.tsv")
    write_tsv(source / "fig2c_track_values.tsv", selected)

    panel_a = {
        "panel": "a", "scientific_content": "full-model per-track predictive performance",
        "source": str(metrics_path), "run_path": str(args.full_eval.parent),
        "dataset_id": DATASET_ID, "tracks": 176, "windows": 46,
        "model_type": "fine-tuned full 176-track model", "checkpoint": str(args.checkpoint),
        "checkpoint_sha256": EXPECTED_CHECKPOINT_SHA, "completed": True,
        "metric": "distribution of per-track held-out Pearson R",
        "summary": f"median={summary['median_pearson']:.9f}; mean={summary['mean_pearson']:.9f}",
    }
    panel_b = {
        "panel": "b", "scientific_content": "limited-track fine-tuning versus converged linear probe",
        "source": str(subset_agg), "run_path": str(args.subset_figure_root),
        "dataset_id": DATASET_ID, "tracks": "2,4,8,16,32,64,128", "windows": 46,
        "model_type": "fine-tuned and frozen-trunk linear probe", "checkpoint": "21 validation-selected checkpoints per model type",
        "checkpoint_sha256": "see cell-level completion manifests", "completed": True,
        "metric": "mean of three replicate-level median held-out Pearson R +/- SE",
        "summary": "see fig2b_subset_aggregate_metrics.tsv",
    }
    panel_c = {
        "panel": "c", "scientific_content": "representative held-out full-model predictions",
        "source": str(track_values_path), "run_path": str(args.fig2c_canonical),
        "dataset_id": DATASET_ID, "tracks": 3, "windows": 1,
        "model_type": "fine-tuned full 176-track model", "checkpoint": str(args.checkpoint),
        "checkpoint_sha256": EXPECTED_CHECKPOINT_SHA, "completed": True,
        "metric": "Pearson R over displayed 128-bp bins, calculated from plotted data",
        "summary": ("canonical-sequence zero-shot, fine-tuned, and observed ATAC/CAGE/ChIP "
                    f"at held-out test record {expected_example}, {example['chromosome']}:"
                    f"{example['display_start']}-{example['display_end']}"),
    }
    write_tsv(args.output / "figure2_panel_provenance.tsv", [panel_a, panel_b, panel_c])
    manifest = {
        "record_type": "publication_ready_figure2_source_contract",
        "dataset_id": DATASET_ID,
        "dataset": "/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap",
        "geometry": {"train": 473, "valid": 46, "test": 46, "target_bins": 896, "tracks": 176},
        "preprocessing": {"sum_stat": "sum", "scale": 1, "soft_clip": {"ATAC": 256, "CAGE": 64, "ChIP": 608}},
        "canonical_full_model_reason": "preserved publication model selected by lower validation Poisson NLL; matched-subset full-176 run was a noncanonical sanity control",
        "panel_c_data_contract": fig2c_contract,
        "inputs": {str(p): sha(p) for p in (summary_path, metrics_path, provenance_path, args.checkpoint, args.dataset_manifest, subset_agg, subset_cells, subset_manifest, track_values_path, fig2c_contract_path, zero_shot_path, fig2c_contract_sha)},
        "prepared_outputs": {str(p.relative_to(args.output)): sha(p) for p in source.iterdir()},
    }
    (args.output / "figure2_source_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "full_tracks": len(metrics), "subset_cells": len(cells), "fig2c_rows": len(selected)}, indent=2))


if __name__ == "__main__":
    main()

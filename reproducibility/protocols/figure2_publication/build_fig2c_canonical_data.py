#!/usr/bin/env python3
"""Build a fail-closed, minimal Figure 2c provenance/data artifact.

This performs no inference. It reuses the canonical human-head prediction
tensor only after proving that its source record's encoded sequence is exactly
equal to the corresponding record in the publication-canonical TFRecord.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from tfrecord.torch.dataset import TFRecordDataset


DATASET_ID = "dataset_403c3e65774b1253"
TARGET_BINS = 896
PLANT_TRACKS = {
    "ATAC": (126, "SRR13866939_avg3"),
    "CAGE": (141, "SRR10881986_avg3"),
    "ChIP": (2, "SRR31357470_avg2"),
}
PREVIOUS_EXAMPLES = {
    "ATAC": {"plant_index": 21, "plant_identifier": "SRR12362023_avg4",
             "human_index": 4431, "human_identifier": "ENCFF662IZN"},
    "CAGE": {"plant_index": 142, "plant_identifier": "SRR10881981_avg3",
             "human_index": 3987, "human_identifier": "ENCFF394UYP"},
    "ChIP": {"plant_index": 2, "plant_identifier": "SRR31357470_avg2",
             "human_index": 792, "human_identifier": "ENCFF146IXR"},
}
EXPECTED_BASE_SHA = "99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c"


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def array_sha(array: np.ndarray) -> str:
    return hashlib.sha256(np.ascontiguousarray(array).tobytes()).hexdigest()


def pearson_all_channels(predictions: np.ndarray, target: np.ndarray) -> np.ndarray:
    """Pearson for every human channel over the complete concatenated test set."""
    x = np.asarray(predictions, dtype=np.float64).reshape(-1, predictions.shape[-1])
    y = np.asarray(target, dtype=np.float64).reshape(-1)
    y -= y.mean()
    y_norm = np.linalg.norm(y)
    if y_norm == 0:
        raise ValueError("constant plant target cannot define a best match")
    result = np.empty(x.shape[1], dtype=np.float64)
    for start in range(0, x.shape[1], 128):
        block = x[:, start:start + 128]
        block -= block.mean(axis=0, keepdims=True)
        norm = np.linalg.norm(block, axis=0)
        result[start:start + block.shape[1]] = (block.T @ y) / (norm * y_norm)
    if not np.isfinite(result).all():
        raise ValueError("nonfinite whole-test human-channel correlation")
    return np.clip(result, -1, 1)


def pearson(x: np.ndarray, y: np.ndarray) -> float:
    return float(np.corrcoef(np.asarray(x, dtype=np.float64),
                             np.asarray(y, dtype=np.float64))[0, 1])


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def record(path: Path, index: int) -> tuple[bytes, bytes]:
    dataset = TFRecordDataset(
        str(path), index_path=None,
        description={"sequence": "byte", "target": "byte"},
        compression_type="gzip",
    )
    for observed, example in enumerate(dataset):
        if observed == index:
            return bytes(example["sequence"]), bytes(example["target"])
    raise ValueError(f"{path}: record {index} does not exist")


def test_windows(path: Path) -> list[tuple[str, int, int, int]]:
    result = []
    with path.open() as handle:
        for line_number, line in enumerate(handle, 1):
            fields = line.rstrip("\n").split("\t")
            if len(fields) >= 4 and fields[3] == "test":
                result.append((fields[0], int(fields[1]), int(fields[2]), line_number))
    if len(result) != 46:
        raise ValueError(f"expected 46 test windows, found {len(result)}")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset-manifest", required=True, type=Path)
    parser.add_argument("--canonical-root", required=True, type=Path)
    parser.add_argument("--legacy-root", required=True, type=Path)
    parser.add_argument("--fine-eval", required=True, type=Path)
    parser.add_argument("--zero-shot-root", required=True, type=Path)
    parser.add_argument("--human-targets", required=True, type=Path)
    parser.add_argument("--best-matches", required=True, type=Path)
    parser.add_argument("--shared-locus-audit", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(f"refusing existing output: {args.output}")

    shared_audit = json.loads(args.shared_locus_audit.read_text())
    if shared_audit.get("dataset_id") != DATASET_ID:
        raise ValueError("shared-locus audit dataset ID mismatch")
    locus = shared_audit.get("selected_locus", {})
    if int(locus.get("overall_rank", -1)) != 1 or not locus.get("information_eligible"):
        raise ValueError("shared locus is not the rank-1 observed-informative candidate")
    example_index = int(locus["parent_test_record_index"])
    display = (locus["chromosome"], int(locus["start"]), int(locus["end"]))
    if display[2] - display[1] != 15_000 or int(locus["output_bins"]) != 119:
        raise ValueError("shared-locus display geometry mismatch")

    manifest = json.loads(args.dataset_manifest.read_text())
    if manifest.get("dataset_id") != DATASET_ID:
        raise ValueError("wrong canonical dataset ID")
    canonical_files = {
        "sequences.bed": args.canonical_root / "sequences.bed",
        "statistics.json": args.canonical_root / "statistics.json",
        "targets.txt": args.canonical_root / "targets.txt",
        "tfrecords/test-0.tfr": args.canonical_root / "tfrecords/test-0.tfr",
    }
    for relative, path in canonical_files.items():
        if sha(path) != manifest["files"][relative]:
            raise ValueError(f"canonical dataset hash mismatch: {relative}")

    windows = test_windows(canonical_files["sequences.bed"])
    chrom, target_start, target_end, source_line = windows[example_index]
    if (chrom, target_start, target_end, source_line) != (
            display[0], int(locus["parent_target_start"]), int(locus["parent_target_end"]),
            int(locus["parent_sequences_bed_source_line"])):
        raise ValueError("shared-locus parent test-window contract mismatch")
    if not (target_start <= display[1] and target_end >= display[2]):
        raise ValueError("display window is not contained in the target window")
    input_start = target_start - 40_960
    input_end = target_end + 40_960

    canonical_seq, canonical_target_bytes = record(
        canonical_files["tfrecords/test-0.tfr"], example_index
    )
    legacy_tfr = args.legacy_root / "tfrecords/test-0.tfr"
    legacy_seq, _ = record(legacy_tfr, example_index)
    if canonical_seq != legacy_seq:
        raise ValueError("legacy zero-shot sequence is not canonical-sequence equivalent")
    sequence_sha = hashlib.sha256(canonical_seq).hexdigest()

    expected_values = TARGET_BINS * 176
    if len(canonical_target_bytes) != expected_values * 2:
        raise ValueError("canonical target record is not float16 [896,176]")
    canonical_targets = np.frombuffer(
        canonical_target_bytes, dtype=np.float16
    ).astype(np.float32).reshape(TARGET_BINS, 176)
    with np.load(args.fine_eval / "predictions_and_targets.npz") as archive:
        fine_predictions = archive["predictions"][example_index].copy()
        evaluation_targets = archive["targets"][example_index].copy()
        all_evaluation_targets = archive["targets"].copy()
    if not np.array_equal(canonical_targets, evaluation_targets):
        raise ValueError("fine-tuned evaluation targets differ from canonical TFRecord")

    target_rows = read_rows(canonical_files["targets.txt"])
    human_rows = read_rows(args.human_targets)
    if len(target_rows) != 176 or len(human_rows) != 5313:
        raise ValueError("target metadata width mismatch")
    for assay, (plant_index, plant_id) in PLANT_TRACKS.items():
        if (int(target_rows[plant_index]["index"]), target_rows[plant_index]["identifier"]) != (plant_index, plant_id):
            raise ValueError(f"plant target mismatch: {assay}")

    zero_provenance_path = args.zero_shot_root / "provenance.json"
    zero_provenance = json.loads(zero_provenance_path.read_text())
    if zero_provenance.get("final_exit_status") != 0:
        raise ValueError("canonical zero-shot tensor did not complete")
    checkpoint = zero_provenance.get("checkpoint", {})
    if checkpoint.get("weights_sha256") != EXPECTED_BASE_SHA:
        raise ValueError("canonical zero-shot base-model hash mismatch")
    recorded_tfr = zero_provenance.get("dataset", {}).get("test_tfr", {})
    if recorded_tfr.get("sha256") != sha(legacy_tfr):
        raise ValueError("zero-shot tensor TFRecord provenance mismatch")
    prediction_path = args.zero_shot_root / "human_test_predictions.float32.npy"
    predictions = np.load(prediction_path, mmap_mode="r")
    if predictions.shape != (46, TARGET_BINS, 5313) or predictions.dtype != np.float32:
        raise ValueError("canonical zero-shot prediction tensor contract failed")
    fine_provenance_path = args.fine_eval / "provenance.json"
    fine_provenance = json.loads(fine_provenance_path.read_text())
    fine_checkpoint_sha = fine_provenance.get("checkpoint_sha256")
    if fine_checkpoint_sha != "52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4":
        raise ValueError("fine-tuned checkpoint identity mismatch")

    best_rows = {int(row["plant_index"]): row for row in read_rows(args.best_matches)}
    if len(best_rows) != 176:
        raise ValueError("canonical best-match table is incomplete")
    selected_matches = {}
    assay_top5_rows = []
    for assay, (plant_index, plant_id) in PLANT_TRACKS.items():
        eligible = [row for row in best_rows.values() if row["assay"].upper() == assay.upper()]
        if len(eligible) != {"ATAC": 64, "CAGE": 3, "ChIP": 109}[assay]:
            raise ValueError(f"unexpected eligible plant-target count: {assay}")
        eligible.sort(key=lambda row: (-float(row["zero_shot_best_pearson_r"]),
                                       int(row["plant_index"])))
        if (int(eligible[0]["plant_index"]), eligible[0]["plant_identifier"]) != (plant_index, plant_id):
            raise ValueError(f"frozen example is not the assay-global best plant target: {assay}")
        for assay_rank, row in enumerate(eligible[:5], 1):
            assay_top5_rows.append({
                "assay": assay, "assay_rank": assay_rank,
                "plant_index": int(row["plant_index"]),
                "plant_identifier": row["plant_identifier"],
                "plant_description": row["plant_description"],
                "human_index": int(row["best_human_index"]),
                "human_identifier": row["best_human_identifier"],
                "human_description": row["best_human_description"],
                "whole_test_zero_shot_pearson_r": float(row["zero_shot_best_pearson_r"]),
                "fine_tuned_whole_test_pearson_r": float(row["fine_tuned_pearson_r"]),
            })
        correlations = pearson_all_channels(predictions, all_evaluation_targets[:, :, plant_index])
        order = np.argsort(-correlations, kind="stable")
        best_index = int(order[0])
        best_row = best_rows[plant_index]
        if (best_row["plant_identifier"] != plant_id or
                int(best_row["best_human_index"]) != best_index or
                best_row["best_human_identifier"] != human_rows[best_index]["identifier"] or
                not np.isclose(float(best_row["zero_shot_best_pearson_r"]),
                               correlations[best_index], rtol=0, atol=1e-12)):
            raise ValueError(f"best-match table does not reproduce rank 1: {assay}")
        selected_matches[assay] = (best_index, human_rows[best_index]["identifier"],
                                   float(correlations[best_index]))

    plant_output_rows = []
    zero_output_rows = []
    selected_hashes = {}
    display_indices = []
    for bin_index in range(TARGET_BINS):
        start = target_start + bin_index * 128
        end = start + 127
        if start < display[2] and end + 1 > display[1]:
            display_indices.append(bin_index)
    if len(display_indices) != 119:
        raise ValueError("Figure 2c display does not contain 119 bins")
    for assay, (plant_index, plant_id) in PLANT_TRACKS.items():
        human_index, human_id, whole_test_r = selected_matches[assay]
        selected = np.asarray(predictions[example_index, :, human_index])
        local_zero_r = pearson(selected[display_indices], canonical_targets[display_indices, plant_index])
        local_fine_r = pearson(fine_predictions[display_indices, plant_index], canonical_targets[display_indices, plant_index])
        selected_hashes[assay] = {
            "plant_index": plant_index, "plant_identifier": plant_id,
            "plant_description": target_rows[plant_index]["description"],
            "eligible_plant_tracks_in_assay": {"ATAC": 64, "CAGE": 3, "ChIP": 109}[assay],
            "plant_target_rank_by_best_zero_shot_r_within_assay": 1,
            "human_index": human_index, "human_identifier": human_id,
            "human_description": human_rows[human_index]["description"],
            "whole_test_selection_bins": 46 * TARGET_BINS,
            "whole_test_pearson_r": whole_test_r,
            "whole_test_rank": 1,
            "local_display_bins": len(display_indices),
            "local_zero_shot_pearson_r": local_zero_r,
            "local_fine_tuned_pearson_r": local_fine_r,
            "zero_shot_selected_array_sha256": array_sha(selected),
            "canonical_target_selected_array_sha256": array_sha(canonical_targets[:, plant_index]),
            "fine_tuned_selected_array_sha256": array_sha(fine_predictions[:, plant_index]),
        }
        for bin_index, value in enumerate(selected):
            start = target_start + bin_index * 128
            end = start + 127
            if start < display[2] and end + 1 > display[1]:
                common = {
                    "plot": "canonical_fig2c", "assay": assay,
                    "test_example_index": example_index,
                    "chromosome": display[0], "region_start": display[1],
                    "region_end": display[2], "start": start, "end": end,
                }
                zero_output_rows.append({**common, "identifier": human_id,
                    "track_index": human_index, "regime": "New",
                    "signal_type": "zero_shot", "score": float(value)})
                plant_output_rows.extend([
                    {**common, "identifier": plant_id, "track_index": plant_index,
                     "regime": "New", "signal_type": "prediction",
                     "score": float(fine_predictions[bin_index, plant_index])},
                    {**common, "identifier": plant_id, "track_index": plant_index,
                     "regime": "New", "signal_type": "truth",
                     "score": float(canonical_targets[bin_index, plant_index])},
                ])

    output_rows = plant_output_rows + zero_output_rows

    args.output.mkdir(parents=True)
    zero_path = args.output / "fig2c_zero_shot_tracks.tsv"
    with zero_path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(output_rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader(); writer.writerows(zero_output_rows)
    track_values_path = args.output / "fig2c_track_values.tsv"
    with track_values_path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(output_rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader(); writer.writerows(output_rows)
    top5_path = args.output / "fig2c_assay_top5.tsv"
    with top5_path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(assay_top5_rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader(); writer.writerows(assay_top5_rows)
    contract = {
        "record_type": "canonical_figure2c_data_contract",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "dataset_id": DATASET_ID,
        "canonical_preprocessing_root": str(args.canonical_root.resolve()),
        "canonical_dataset_manifest": {"path": str(args.dataset_manifest.resolve()), "sha256": sha(args.dataset_manifest)},
        "canonical_files": {key: {"path": str(path.resolve()), "sha256": sha(path)} for key, path in canonical_files.items()},
        "test_example": {
            "split": "test", "shard": "test-0.tfr", "record_index_zero_based": example_index,
            "sequences_bed_test_index_zero_based": example_index, "sequences_bed_source_line": source_line,
            "chromosome": chrom, "target_start": target_start, "target_end": target_end,
            "input_start": input_start, "input_end": input_end,
            "display_start": display[1], "display_end": display[2],
            "sequence_sha256": sequence_sha, "sequence_bytes": len(canonical_seq),
            "target_record_sha256": hashlib.sha256(canonical_target_bytes).hexdigest(),
        },
        "sequence_equivalence": {
            "legacy_tfrecord_path": str(legacy_tfr.resolve()), "legacy_tfrecord_sha256": sha(legacy_tfr),
            "legacy_record_sequence_sha256": hashlib.sha256(legacy_seq).hexdigest(),
            "exact_byte_equality": True,
            "reuse_justification": "The canonical zero-shot tensor was inferred from this byte-identical encoded sequence; target-byte differences cannot affect sequence-only Enformer inference.",
        },
        "observed": {
            "source": str(canonical_files["tfrecords/test-0.tfr"].resolve()),
            "evaluation_archive": str((args.fine_eval / "predictions_and_targets.npz").resolve()),
            "evaluation_archive_sha256": sha(args.fine_eval / "predictions_and_targets.npz"),
            "canonical_record_equals_evaluation_target_exactly": True,
        },
        "fine_tuned": {
            "evaluation_provenance": str(fine_provenance_path.resolve()),
            "evaluation_provenance_sha256": sha(fine_provenance_path),
            "prediction_archive": str((args.fine_eval / "predictions_and_targets.npz").resolve()),
            "checkpoint": fine_provenance.get("checkpoint"),
            "checkpoint_sha256": fine_checkpoint_sha,
        },
        "zero_shot": {
            "model_identifier": "EleutherAI/enformer-official-rough", "revision": "affe5713ae9017460706a44108289b13c5fee16c",
            "weights_sha256": EXPECTED_BASE_SHA, "head": "human", "autocast_dtype": "bfloat16",
            "prediction_tensor": str(prediction_path.resolve()), "prediction_tensor_sha256": sha(prediction_path),
            "prediction_provenance": str(zero_provenance_path.resolve()), "prediction_provenance_sha256": sha(zero_provenance_path),
            "generated_track_table": str(zero_path.resolve()),
            "whole_test_best_matches": str(args.best_matches.resolve()),
            "whole_test_best_matches_sha256": sha(args.best_matches),
            "selection_rule": "within each assay, select the plant target with the maximum rank-1 human-channel Pearson correlation across all 46 x 896 canonical held-out test bins; never select targets, channels, or loci on the displayed window",
        },
        "shared_locus_selection": {
            "audit": str(args.shared_locus_audit.resolve()),
            "audit_sha256": sha(args.shared_locus_audit),
            "selection_rule": shared_audit["representativeness"]["joint_score"],
            "overall_rank": int(locus["overall_rank"]),
            "total_candidates": shared_audit["candidate_definition"]["total_candidates"],
            "eligible_candidates": shared_audit["information_filter"]["eligible_candidates"],
        },
        "previous_selected_examples": PREVIOUS_EXAMPLES,
        "assay_top5_table": {"path": str(top5_path.resolve()), "sha256": sha(top5_path)},
        "complete_track_values": {"path": str(track_values_path.resolve()), "sha256": sha(track_values_path)},
        "selected_tracks": selected_hashes,
    }
    contract_path = args.output / "fig2c_data_contract.json"
    contract_path.write_text(json.dumps(contract, indent=2) + "\n")
    (args.output / "SHA256SUMS").write_text(
        f"{sha(zero_path)}  {zero_path.name}\n{sha(track_values_path)}  {track_values_path.name}\n"
        f"{sha(top5_path)}  {top5_path.name}\n{sha(contract_path)}  {contract_path.name}\n"
    )
    print(json.dumps({"status": "PASS", "sequence_sha256": sequence_sha, "rows": len(output_rows)}, indent=2))


if __name__ == "__main__":
    main()

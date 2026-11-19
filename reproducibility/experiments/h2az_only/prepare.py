#!/usr/bin/env python3
"""Pin supervision, check original artifacts, snapshot executable code; no fitting."""
import argparse
import csv
import hashlib
import json
import shutil
import subprocess
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = next(p for p in Path(__file__).resolve().parents if (p / 'finetune/finetune_enformer.py').is_file())
SOURCE_TRACKS = {
    139: ("SRR11680167_avg2", ["SRR11680167", "SRR11680168"]),
    38: ("SRR31537811_avg2", ["SRR31537811", "SRR31537810"]),
    99: ("SRR22306265_avg2", ["SRR22306265", "SRR22306266"]),
}


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def select_target(targets, source_index=139):
    identifier = SOURCE_TRACKS[source_index][0]
    selected = [r for r in targets if r["identifier"] == identifier]
    if len(selected) != 1 or selected[0]["index"] != str(source_index) or not selected[0]["description"].startswith("CHIP:H2AZ:"):
        raise ValueError(f"Supervision must be exactly source {source_index} / {identifier} / CHIP:H2AZ")
    return selected[0]


def validate_target_bytes(buf, source_index=139):
    if len(buf) != 2 * 896 * 176:
        raise ValueError("Expected exactly float16 [896,176]; ambiguous dtype/geometry forbidden")
    y = np.frombuffer(buf, dtype=np.float16).reshape(896, 176)
    selected = y[:, source_index]
    if not np.isfinite(selected).all() or (selected < 0).any():
        raise ValueError("Nonfinite or negative H2A.Z supervision")
    return selected


def verify_hash(path, expected):
    actual = sha(path)
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch: {path}: {actual}")
    return actual


def train_command(config, out, smoke=False):
    data = Path(config["data"])
    cmd = [config["python"], "-u", str(out / "code/finetune/finetune_enformer.py"),
           "--base_model", config["base_model"],
           "--train_glob", str(data / "tfrecords/train-*.tfr"),
           "--valid_glob", str(data / "tfrecords/valid-*.tfr"),
           "--save_path", str(out / "model.pth"),
           "--input_num_tracks", "176", "--num_tracks", "1", "--target_indices", str(config["source_index"]),
           "--diagnostics_path", str(out / "numerical_diagnostics.jsonl"),
           "--checkpoint_metadata_path", str(out / "checkpoint_metadata.json"),
           "--training_summary_path", str(out / "training_summary.json")]
    for name, value in config["training"].items():
        cmd.extend(["--" + name, str(value)])
    if smoke:
        # GradScaler may skip early boundaries during scale calibration.
        cmd.extend(["--max-optimizer-steps", "8"])
    return cmd


def prepare(out, smoke=False, amp_mode=None, source_index=139):
    config = json.loads((HERE / "config.json").read_text())
    overrides = {}
    if amp_mode is not None:
        config["training"]["amp-mode"] = amp_mode
        overrides["training.amp-mode"] = amp_mode
    identifier, replicate_runs = SOURCE_TRACKS[source_index]
    if source_index != 139:
        config.update(source_index=source_index, identifier=identifier, replicates=replicate_runs,
                      selection_reason="Metadata-fixed disjoint single-track replicate; wild-type standard-condition H2A.Z; no A. lyrata score selection")
        config["full_prediction"] = str(Path(config["full_prediction"]).with_name(identifier + ".pred.bin128.bw"))
        overrides["source_index"] = source_index
    if out.exists():
        raise FileExistsError(f"Refusing existing run directory: {out}")
    data = Path(config["data"])
    hashes = {}
    for rel, expected in config["data_hashes"].items():
        hashes[str(data / rel)] = verify_hash(data / rel, expected)
    weights = Path(config["base_model"]) / "pytorch_model.bin"
    hashes[str(weights)] = verify_hash(weights, config["base_sha256"])
    targets = rows(data / "targets.txt")
    selected = select_target(targets, source_index)
    if selected["sum_stat"] != "sum" or selected["scale"] != "1" or selected["clip_soft"] != "608":
        raise ValueError("Primary target preprocessing changed")
    if [int(r["index"]) for r in targets] != list(range(176)):
        raise ValueError("Parent channel order is invalid")
    meta = rows(config["replicate_metadata"])
    reps = [r for r in meta if r["Run"] in config["replicates"]]
    if {r["Run"] for r in reps} != set(config["replicates"]) or len({r["Group_ID"] for r in reps}) != 1:
        raise ValueError("Replicate membership not verified")
    hashes[config["replicate_metadata"]] = sha(config["replicate_metadata"])
    # This is the existing independent, canonical leakage/record validator.
    import importlib.util
    validator = REPO / "reproducibility/protocols/preprocessing_ab_20260828/validate_dataset.py"
    spec = importlib.util.spec_from_file_location("canonical_validator", validator)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    bed = module.read_bed(data / "sequences.bed")
    overlaps = module.overlap_counts(bed, context=40960)
    if any(n for pair, n in overlaps.items() if pair.split("-")[0] != pair.split("-")[1]):
        raise ValueError(f"Expanded input windows cross splits: {overlaps}")
    counts = Counter(r[3] for r in bed)
    if dict(counts) != {"train": 473, "valid": 46, "test": 46}:
        raise ValueError(f"Split counts changed: {counts}")
    statistics = json.loads((data / "statistics.json").read_text())
    if statistics != module.EXPECTED_STATS:
        raise ValueError("Canonical sequence/target geometry changed")
    # Validate all records' sequence geometry, encoding, channel slice, counts and hashes.
    from tfrecord.reader import tfrecord_loader
    record_counts = {}
    for split in ("train", "valid", "test"):
        n = 0
        for path in sorted((data / "tfrecords").glob(split + "-*.tfr")):
            hashes[str(path)] = sha(path)
            for ex in tfrecord_loader(str(path), None, {"sequence": "byte", "target": "byte"}, compression_type="gzip"):
                seq = np.frombuffer(ex["sequence"], dtype=np.uint8)
                if seq.size != 196608 or (seq > 4).any():
                    raise ValueError("Invalid sequence shape/encoding")
                validate_target_bytes(ex["target"], source_index)
                n += 1
        if n != counts[split]:
            raise ValueError(f"TFRecord count differs for {split}: {n}")
        record_counts[split] = n
    coordinate_validation = module.validate_records(data, bed, Path(config["ath_fasta"]))
    hashes[str(validator)] = sha(validator)
    hashes[config["observed_manifest"]] = verify_hash(config["observed_manifest"], config["observed_manifest_sha256"])
    observed = rows(config["observed_manifest"])
    for r in observed:
        hashes[r["file"]] = verify_hash(r["file"], r["derived_bigwig_sha256"])
    hashes[config["full_checkpoint"]] = verify_hash(config["full_checkpoint"], config["full_checkpoint_sha256"])
    expected_predictions = {}
    for line in Path(config["full_prediction_manifest"]).read_text().splitlines():
        checksum, filename = line.split(maxsplit=1)
        expected_predictions[filename.strip()] = checksum
    hashes[config["full_prediction"]] = verify_hash(config["full_prediction"], expected_predictions[config["full_prediction"]])
    for key in ("aly_fasta", "aly_gff", "ath_fasta"):
        hashes[config[key]] = sha(config[key])
    for rel in ("sequences.bed", "statistics.json", "targets.txt"):
        path = Path(config["aly_dataset"]) / rel
        hashes[str(path)] = sha(path)
    expected_aly = {"sequences.bed": "0a1d413e55345fd52775574123cf9183d5f53253770696692af78c80af7b3154",
                    "statistics.json": "431a1954f6420e50674fbc0a542fe93912568ae815fbfefc18c7af994da9a8a9",
                    "targets.txt": "587e7f9d1695a3ccf08d62d8c83f54beb109700e876f702d4875d07d31d26654"}
    for rel, expected in expected_aly.items():
        verify_hash(Path(config["aly_dataset"]) / rel, expected)
    out.mkdir(parents=True)
    # Snapshot all source used by the scheduled pipeline, including dirty canonical sources.
    sources = [REPO / p for p in ("finetune/finetune_enformer.py", "finetune/training_utils.py",
               "reproducibility/protocols/evaluate_publication_checkpoint.py", "zero_shot/run_zero_shot.py")]
    sources += list(HERE.glob("*.py")) + [HERE / "config.json"]
    sources += [REPO / "plots/public_font.py"]  # External licensed fonts are never copied into source snapshots.
    for src in sources:
        dest = out / "code" / src.relative_to(REPO)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        hashes[str(dest)] = sha(dest)
    # New head numbering must start at zero for the existing inference loader.
    with (out / "targets.txt").open("x", newline="") as f:
        w = csv.DictWriter(f, fieldnames=selected.keys(), delimiter="\t")
        w.writeheader()
        w.writerow({**selected, "index": "0"})
    for split in ("valid", "test"):
        with (out / f"aly_{split}.bed").open("x") as f:
            for c, s, e, label in module.read_bed(Path(config["aly_dataset"]) / "sequences.bed"):
                if label == split:
                    f.write(f"{c}\t{s}\t{e}\n")
    for path in (out / "targets.txt", out / "aly_valid.bed", out / "aly_test.bed"):
        hashes[str(path)] = sha(path)
    cmd = train_command(config, out, smoke)
    provenance = dict(created_utc=datetime.now(timezone.utc).isoformat(), config=config, configuration_overrides=overrides,
                      git_branch=subprocess.check_output(["git", "branch", "--show-current"], cwd=REPO, text=True).strip(),
                      git_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
                      input_and_code_sha256=hashes, supervision=selected, replicate_metadata=reps,
                      record_counts=record_counts, expanded_input_overlap_counts=overlaps,
                      sequence_fasta_coordinate_validation=coordinate_validation,
                      training_command=cmd, smoke_only=smoke,
                      observed_alyrata_h2az_available=any("H2AZ" in r["description"].upper() for r in observed))
    (out / "run_manifest.json").write_text(json.dumps(provenance, indent=2) + "\n")
    (out / "git_status.txt").write_text(subprocess.check_output(["git", "status", "--short"], cwd=REPO, text=True))
    print(json.dumps({"status": "prepared", "out": str(out), "record_counts": record_counts, "supervision": selected["identifier"]}))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--smoke", action="store_true")
    p.add_argument("--amp-mode", choices=("fp16", "bf16"), help="Explicit numerical precision override; recorded in manifest")
    p.add_argument("--source-index", type=int, choices=tuple(SOURCE_TRACKS), default=139,
                   help="Metadata-fixed single-track replicate:139 primary,38/99 additional disjoint WT assays")
    a = p.parse_args()
    prepare(a.out.resolve(), a.smoke, a.amp_mode, a.source_index)

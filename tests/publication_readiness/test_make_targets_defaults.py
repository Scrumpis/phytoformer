"""Protect the prospective Phytoformer sum x1 target representation."""
from __future__ import annotations

import csv
import subprocess
import sys
from pathlib import Path


REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "preprocess" / "scripts" / "make_targets.py"


def test_all_supported_assays_generate_sum_scale_one(tmp_path):
    """Failure mode: an assay silently inherits mean pooling or a non-unit scale."""
    metadata = tmp_path / "metadata.tsv"
    bw_dir = tmp_path / "bigwigs"
    bw_dir.mkdir()
    rows = [
        ("SRR10000001_avg2", "ATAC-Seq"),
        ("SRR10000002_avg2", "ChIP-Seq"),
        ("SRR10000003_avg2", "CAGE-Seq"),
    ]
    for run, _ in rows:
        (bw_dir / f"{run}.dedup.bw").touch()
    with metadata.open("w", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            delimiter="\t",
            fieldnames=["Run", "LibraryStrategy", "GEO_Title", "Track_Label"],
        )
        writer.writeheader()
        for run, strategy in rows:
            writer.writerow(
                {
                    "Run": run,
                    "LibraryStrategy": strategy,
                    "GEO_Title": f"{strategy} representative",
                    "Track_Label": "test",
                }
            )
    output = tmp_path / "targets.txt"
    subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--tsv",
            str(metadata),
            "--bw_dir",
            str(bw_dir),
            "--bw_pattern",
            "{srr}.dedup.bw",
            "--out",
            str(output),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    with output.open(newline="") as handle:
        generated = list(csv.DictReader(handle, delimiter="\t"))
    assert len(generated) == 3
    assert [row["identifier"] for row in generated] == [row[0] for row in rows]
    assert {row["scale"] for row in generated} == {"1"}
    assert {row["sum_stat"] for row in generated} == {"sum"}
    assert list(generated[0]) == [
        "index", "genome", "identifier", "file", "clip", "scale",
        "sum_stat", "description",
    ]

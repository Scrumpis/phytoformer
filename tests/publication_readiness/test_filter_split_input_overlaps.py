import subprocess
import sys
from pathlib import Path


SCRIPT = (
    Path(__file__).parents[2]
    / "preprocess"
    / "scripts"
    / "filter_split_input_overlaps.py"
)


def test_priority_and_chromosome_clipping_remove_expected_windows(tmp_path):
    """Protect against cross-split context leakage and incorrect priority."""
    fasta = tmp_path / "genome.fa"
    fasta.write_text(">Chr1 description\n" + "A" * 1000 + "\n")
    sequences = tmp_path / "sequences.bed"
    sequences.write_text(
        "Chr1\t0\t100\ttest\n"
        "Chr1\t150\t250\tvalid\n"
        "Chr1\t300\t400\ttrain\n"
        "Chr1\t700\t800\ttrain\n"
    )
    outdir = tmp_path / "filtered"

    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--sequences",
            str(sequences),
            "--fasta",
            str(fasta),
            "--outdir",
            str(outdir),
            "--context",
            "100",
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    assert (outdir / "sequences.bed").read_text() == (
        "Chr1\t0\t100\ttest\nChr1\t700\t800\ttrain\n"
    )
    assert (outdir / "removed_valid_cross_split_windows.bed").read_text() == (
        "Chr1\t150\t250\tvalid\n"
    )
    assert (outdir / "removed_train_cross_split_windows.bed").read_text() == (
        "Chr1\t300\t400\ttrain\n"
    )
    assert (outdir / "removed_train_within_split_windows.bed").read_text() == ""
    assert (outdir / "removed_valid_within_split_windows.bed").read_text() == ""
    assert "train-valid: 1" in result.stdout
    assert "valid-test: 1" in result.stdout
    assert "train-train: 0" in result.stdout


def test_within_train_overlap_uses_greedy_interval_scheduling(tmp_path):
    """Protect the approved maximum-cardinality within-training selection."""
    fasta = tmp_path / "genome.fa"
    fasta.write_text(">Chr1\n" + "A" * 1000 + "\n")
    sequences = tmp_path / "sequences.bed"
    sequences.write_text(
        "Chr1\t100\t200\ttrain\n"
        "Chr1\t250\t350\ttrain\n"
        "Chr1\t700\t800\ttest\n"
    )
    outdir = tmp_path / "filtered"

    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--sequences",
            str(sequences),
            "--fasta",
            str(fasta),
            "--outdir",
            str(outdir),
            "--context",
            "100",
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    assert "train-train: 0" in result.stdout
    assert (outdir / "sequences.bed").read_text() == (
        "Chr1\t100\t200\ttrain\nChr1\t700\t800\ttest\n"
    )
    assert (outdir / "removed_train_within_split_windows.bed").read_text() == (
        "Chr1\t250\t350\ttrain\n"
    )


def test_within_test_overlap_fails_without_writing_outputs(tmp_path):
    """Protect the requirement that test data are never silently removed."""
    fasta = tmp_path / "genome.fa"
    fasta.write_text(">Chr1\n" + "A" * 1000 + "\n")
    sequences = tmp_path / "sequences.bed"
    sequences.write_text(
        "Chr1\t100\t200\ttest\n"
        "Chr1\t250\t350\ttest\n"
        "Chr1\t700\t800\ttrain\n"
    )
    outdir = tmp_path / "filtered"

    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--sequences",
            str(sequences),
            "--fasta",
            str(fasta),
            "--outdir",
            str(outdir),
            "--context",
            "100",
        ],
        capture_output=True,
        text=True,
    )

    assert result.returncode != 0
    assert "within-test full-input overlap detected" in result.stderr
    assert not (outdir / "sequences.bed").exists()

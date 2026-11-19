"""Scientific contracts for canonical Figure 3 regeneration."""

import re
import os
from pathlib import Path
import subprocess
import sys

import pandas as pd
import pytest

from reproducibility.protocols import run_retrieval_threshold_grid as grid
from annotation import regulatory_retrieval_metrics as retrieval
from reproducibility.protocols.select_fig3c_channels import select


ROOT = Path(__file__).resolve().parents[2]
LAUNCHER = ROOT / "reproducibility/protocols/run_fig3_canonical_regeneration.sh"


def _launcher_text():
    return LAUNCHER.read_text()


def test_launcher_uses_complete_historical_scaffold_geometry():
    """Predictions must cover the same 14 scaffolds as canonical targets/artifacts."""
    text = _launcher_text()
    assert "Alyrata_384_v1_scaffolds1_15.fa" in text
    assert 'fasta="/mnt/gs21/scratch/john7932/enformer/alyrata/preprocess/Alyrata_384_v1_scaffs1-8.fa"' not in text


def test_launcher_uses_historical_twelve_retrieval_thresholds():
    """Retrieval comparison must reproduce the canonical threshold grid exactly."""
    text = _launcher_text()
    match = re.search(r"percents=\(([^)]*)\)", text)
    assert match is not None
    assert match.group(1).split() == [
        "0.1", "0.25", "0.5", "1", "2", "2.5",
        "5", "7.5", "10", "15", "20", "30",
    ]


def test_retrieval_resume_accepts_only_complete_matching_threshold(tmp_path):
    """A resume must neither overwrite a complete result nor accept partial/wrong output."""
    prefix = grid.output_prefix(tmp_path, "H3K4me3", "0.1")
    assert not grid.complete_threshold(prefix, 0.001, write_bed=False)
    Path(f"{prefix}.summary.tsv").write_text("peak_quantile\n0.001\n")
    with pytest.raises(RuntimeError, match="partial"):
        grid.complete_threshold(prefix, 0.001, write_bed=False)
    Path(f"{prefix}.precision_recall_curve.tsv").write_text("recall\tprecision\n")
    Path(f"{prefix}.roc_curve.tsv").write_text("false_positive_rate\ttrue_positive_rate\n")
    assert grid.complete_threshold(prefix, 0.001, write_bed=False)
    pd.DataFrame([{"peak_quantile": 0.002}]).to_csv(
        f"{prefix}.summary.tsv", sep="\t", index=False
    )
    with pytest.raises(RuntimeError, match="wrong quantile"):
        grid.complete_threshold(prefix, 0.001, write_bed=False)


def test_retrieval_grid_launches_by_absolute_path_without_pythonpath(tmp_path):
    """The canonical launcher must find repository modules without ambient PYTHONPATH."""
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    result = subprocess.run(
        [sys.executable, str(ROOT / "reproducibility/protocols/run_retrieval_threshold_grid.py"), "--help"],
        cwd=tmp_path, env=env, text=True, capture_output=True,
    )
    assert result.returncode == 0, result.stderr


def test_bed_intervals_are_clipped_filtered_and_merged(tmp_path):
    """Held-out retrieval must use exactly valid BED geometry without duplicate bins."""
    bed = tmp_path / "test.bed"
    bed.write_text("chr1\t-5\t128\nchr1\t100\t256\nmissing\t0\t100\nchr2\t0\t999\n")
    assert retrieval.read_bed_intervals(bed, {"chr1": 512, "chr2": 128}) == [
        ("chr1", 0, 256), ("chr2", 0, 128)
    ]


def test_output_prefix_records_held_out_region(tmp_path):
    assert grid.output_prefix(tmp_path, "H3K4me3", "1", "test").name == \
        "H3K4me3_test_top1_retrieval"


def test_channel_selection_is_same_mark_and_deterministic():
    rows = []
    for target in ("H3K4me3", "H3K27me3"):
        for idx, desc, score in (
            (1, f"CHIP:{target.upper()}:a", .4),
            (2, f"CHIP:{target.upper()}:b", .5),
            (3, "CHIP:H2AZ:x", .9),
        ):
            rows.append({"targ_description": target, "pred_description": desc,
                         "pearson": score, "pred_index": idx,
                         "pred_identifier": str(idx), "pred_file": str(idx),
                         "targ_identifier": target, "targ_file": target})
    result = select(pd.DataFrame(rows))
    assert result.prediction_index.tolist() == [2, 2]
    assert result.n_candidates.tolist() == [2, 2]

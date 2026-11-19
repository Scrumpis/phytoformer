import unittest
from pathlib import Path

from reproducibility.protocols.validate_subset_dataset import (
    CANONICAL_ROOT,
    overlap_counts,
    resolve_indices,
    validate,
)


class SubsetDatasetValidationTest(unittest.TestCase):
    """Protect the publication subset experiment from dataset/target drift."""

    def test_expanded_within_and_cross_split_overlaps_are_detected(self):
        rows = [
            ("Chr1", 100000, 214688, "train"),
            ("Chr1", 250000, 364688, "train"),
            ("Chr1", 400000, 514688, "valid"),
            ("Chr1", 520000, 634688, "test"),
        ]
        counts = overlap_counts(rows, context=40960)
        self.assertEqual(counts["train-train"], 1)
        self.assertEqual(counts["valid-test"], 1)
        self.assertEqual(counts["train-valid"], 1)

    def test_target_resolution_preserves_order(self):
        parent = [
            {"identifier": "a", "genome": "2", "file": "a.bw", "clip": "64",
             "scale": "1", "sum_stat": "sum", "description": "ATAC:a"},
            {"identifier": "b", "genome": "2", "file": "b.bw", "clip": "32",
             "scale": "2", "sum_stat": "mean", "description": "CHIP:b"},
        ]
        self.assertEqual(resolve_indices(parent, [parent[1], parent[0]]), [1, 0])

    def test_duplicate_target_selection_is_rejected(self):
        row = {"identifier": "a", "genome": "2", "file": "a.bw", "clip": "64",
               "scale": "1", "sum_stat": "sum", "description": "ATAC:a"}
        with self.assertRaisesRegex(ValueError, "duplicate"):
            resolve_indices([row], [row, row])

    def test_legacy_data_root_is_rejected_before_training(self):
        legacy = CANONICAL_ROOT.parent / "tair10_targets"
        with self.assertRaisesRegex(ValueError, "legacy/noncanonical"):
            validate(legacy, Path("/unused"), legacy)

    def test_shared_runner_has_mandatory_canonical_preflight(self):
        runner = (
            Path(__file__).resolve().parents[2] / "reproducibility" / "protocols" / "run_subset_task.sh"
        ).read_text()
        self.assertIn("validate_subset_dataset.py", runner)
        self.assertIn('--data-root "${DATA_ROOT}"', runner)
        self.assertNotIn("/evaluation/subsets/${name}/tfrecords", runner)


if __name__ == "__main__":
    unittest.main()

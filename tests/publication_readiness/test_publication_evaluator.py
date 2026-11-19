import importlib.util
import csv
import inspect
import tempfile
import unittest
from pathlib import Path

import numpy as np


SCRIPT = (
    Path(__file__).parents[2]
    / "reproducibility" / "protocols"
    / "evaluate_publication_checkpoint.py"
)
SPEC = importlib.util.spec_from_file_location("publication_evaluator", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class PublicationEvaluatorTests(unittest.TestCase):
    def test_subset_path_resolution_accepts_absolute_relative_and_legacy_duplicate(self):
        """Prevent repository root from being prepended to an absolute path."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "mnt" / "gs21" / "phytoformer"
            selected = (
                repo
                / "reproducibility" / "protocols"
                / "subset_finetune_frozen_preprocessing"
                / "subsets"
                / "tair10_targets_1_rep1.txt"
            )
            selected.parent.mkdir(parents=True)
            selected.write_text("index\tidentifier\tdescription\n")

            absolute = MODULE.resolve_repository_path(selected, repo)
            relative = MODULE.resolve_repository_path(selected.relative_to(repo), repo)
            malformed = Path(f"{repo}{selected}")
            legacy = MODULE.resolve_repository_path(malformed, repo)

            self.assertEqual(absolute, selected.resolve())
            self.assertEqual(relative, selected.resolve())
            self.assertEqual(legacy, selected.resolve())
            self.assertNotIn(f"{repo}/mnt/", str(legacy))

            actual_repo = Path(
                "/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer"
            )
            actual_selected = actual_repo / (
                "reproducibility/protocols/subset_finetune_frozen_preprocessing/subsets/"
                "tair10_targets_1_rep1.txt"
            )
            self.assertEqual(
                MODULE.resolve_repository_path(actual_selected, actual_repo),
                actual_selected.resolve(),
            )

    def test_correlations_are_per_track_over_all_examples_and_bins(self):
        """Protect against pooling tracks or averaging batch-wise correlations."""
        target = np.array([
            [[0.0, 0.0], [1.0, 1.0]],
            [[2.0, 2.0], [3.0, 3.0]],
        ])
        prediction = np.array([
            [[0.0, 3.0], [1.0, 2.0]],
            [[2.0, 1.0], [3.0, 0.0]],
        ])
        pearson, spearman, reasons = MODULE.per_track_correlations(
            prediction, target
        )
        np.testing.assert_allclose(pearson, [1.0, -1.0])
        np.testing.assert_allclose(spearman, [1.0, -1.0])
        self.assertEqual(reasons, ["", ""])

    def test_tied_values_use_standard_average_rank_spearman(self):
        """Protect against argsort-of-argsort assigning arbitrary ranks to ties."""
        target = np.array([[[0.0], [0.0], [1.0], [2.0]]])
        prediction = np.array([[[0.0], [1.0], [1.0], [2.0]]])
        _, observed, _ = MODULE.per_track_correlations(prediction, target)
        self.assertAlmostEqual(observed[0], 5.0 / 6.0)

    def test_constant_track_is_reported_undefined(self):
        """Protect against silently reporting zero for undefined correlations."""
        target = np.ones((2, 3, 1))
        prediction = np.arange(6.0).reshape(2, 3, 1)
        pearson, spearman, reasons = MODULE.per_track_correlations(
            prediction, target
        )
        self.assertTrue(np.isnan(pearson[0]))
        self.assertTrue(np.isnan(spearman[0]))
        self.assertEqual(reasons[0], "constant target")

    def test_existing_output_directory_is_never_reused(self):
        """Protect publication outputs from accidental overwrite or mixing."""
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileExistsError):
                MODULE.refuse_collisions(Path(tmp))

    def test_assay_group_uses_validated_description_prefix(self):
        self.assertEqual(MODULE.assay_category("CHIP:Col-0 H3K27ac"), "CHIP")
        self.assertEqual(MODULE.assay_category("ATAC:leaf"), "ATAC")

    def test_selected_target_identifiers_preserve_requested_order(self):
        parent = [
            {"index": "0", "identifier": "A", "description": "ATAC:a"},
            {"index": "1", "identifier": "B", "description": "CHIP:b"},
            {"index": "2", "identifier": "C", "description": "ATAC:c"},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            selected = Path(tmp) / "selected.tsv"
            with selected.open("w", newline="") as handle:
                writer = csv.DictWriter(
                    handle,
                    ["index", "identifier", "description"],
                    delimiter="\t",
                )
                writer.writeheader()
                writer.writerows([
                    {"index": "0", "identifier": "C", "description": "ATAC:c"},
                    {"index": "1", "identifier": "A", "description": "ATAC:a"},
                ])
            indices, rows = MODULE.resolve_selected_targets(parent, selected)
        self.assertEqual(indices, [2, 0])
        self.assertEqual([row["identifier"] for row in rows], ["C", "A"])

    def test_duplicate_selected_identifier_is_rejected(self):
        parent = [{"index": "0", "identifier": "A", "description": "ATAC:a"}]
        with tempfile.TemporaryDirectory() as tmp:
            selected = Path(tmp) / "selected.tsv"
            selected.write_text(
                "index\tidentifier\tdescription\n"
                "0\tA\tATAC:a\n1\tA\tATAC:a\n"
            )
            with self.assertRaisesRegex(ValueError, "duplicated"):
                MODULE.resolve_selected_targets(parent, selected)

    def test_checkpoint_output_width_must_be_unambiguous(self):
        state = {
            "to_tracks.0.weight": np.zeros((4, 3072)),
            "to_tracks.0.bias": np.zeros(4),
        }
        self.assertEqual(MODULE.checkpoint_output_width(state), 4)
        state["to_tracks.0.bias"] = np.zeros(3)
        with self.assertRaisesRegex(ValueError, "disagree"):
            MODULE.checkpoint_output_width(state)

    def test_evaluator_uses_strict_checkpoint_loading(self):
        source = inspect.getsource(MODULE.main)
        self.assertIn("model.load_state_dict(state, strict=True)", source)
        self.assertNotIn("strict=False", source)

    def test_no_evaluator_side_softplus(self):
        source = inspect.getsource(MODULE.predict)
        self.assertNotIn("softplus", source.lower())

    def test_cuda_evaluator_uses_explicit_bfloat16_autocast(self):
        """Protect against evaluation precision changing with implicit defaults."""
        source = inspect.getsource(MODULE.predict)
        self.assertIn(
            'autocast(device_type="cuda", dtype=torch.bfloat16)', source
        )
        self.assertIn("return forward.float()", source)

    def test_reverse_complement_prediction_is_bin_realigned(self):
        torch = MODULE.torch

        class PositionModel:
            def __call__(self, sequence):
                return sequence[:, :, :1]

        sequence = torch.zeros((1, 4, 4))
        sequence[0, :, 0] = torch.tensor([1.0, 2.0, 3.0, 4.0])
        sequence[0, :, 3] = torch.tensor([8.0, 7.0, 6.0, 5.0])
        observed = MODULE.predict(PositionModel(), sequence, use_rc_tta=True)
        expected = torch.tensor([[[4.5], [4.5], [4.5], [4.5]]])
        torch.testing.assert_close(observed, expected)

    def test_test_evaluator_has_no_train_or_validation_loader(self):
        source = inspect.getsource(MODULE.main)
        self.assertNotIn("train_glob", source)
        self.assertNotIn("valid_glob", source)

    def test_provenance_declares_single_internal_activation(self):
        source = SCRIPT.read_text()
        self.assertIn('"internal_activation": "Softplus"', source)
        self.assertIn('"evaluator_side_activation": None', source)
        self.assertIn('"activation_count": 1', source)

    def test_summary_records_finite_and_undefined_track_counts(self):
        source = SCRIPT.read_text()
        self.assertIn('"finite_pearson_tracks"', source)
        self.assertIn('"undefined_pearson_tracks"', source)
        self.assertIn('"per_track_metrics_path"', source)


if __name__ == "__main__":
    unittest.main()

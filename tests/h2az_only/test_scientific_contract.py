"""Deterministic negative controls for the supplementary experiment."""
import ast
import copy
import unittest
import tempfile
import json
from pathlib import Path
import numpy as np

from reproducibility.experiments.h2az_only.analysis import categories, marked, nearest_distance, matched_effect
from reproducibility.experiments.h2az_only.prepare import select_target, validate_target_bytes, train_command, SOURCE_TRACKS


class ScientificContract(unittest.TestCase):
    def test_three_single_track_replicates_have_disjoint_srrs(self):
        self.assertEqual(set(SOURCE_TRACKS), {139, 38, 99})
        identifiers = [v[0] for v in SOURCE_TRACKS.values()]
        runs = [r for _, rr in SOURCE_TRACKS.values() for r in rr]
        self.assertEqual(len(set(identifiers)), 3)
        self.assertEqual(len(runs), 6)
        self.assertEqual(len(set(runs)), 6)
        for index, (identifier, _) in SOURCE_TRACKS.items():
            self.assertEqual(select_target([dict(index=str(index), identifier=identifier,
                                               description='CHIP:H2AZ:WT seedling')], index)['identifier'], identifier)

    def test_precision_restart_changes_only_amp_argument(self):
        config = json.loads(Path('reproducibility/experiments/h2az_only/config.json').read_text())
        original = train_command(config, Path('/tmp/h2az_contract'))
        override = copy.deepcopy(config)
        override['training']['amp-mode'] = 'bf16'
        changed = train_command(override, Path('/tmp/h2az_contract'))
        different = [i for i, (a, b) in enumerate(zip(original, changed)) if a != b]
        self.assertEqual(different, [original.index('--amp-mode') + 1])
        self.assertEqual(changed[different[0]], 'bf16')

    def test_non_h2az_or_wrong_identity_cannot_be_supervision(self):
        row = dict(index="139", identifier="SRR11680167_avg2", description="CHIP:H2AZ:seedling")
        self.assertEqual(select_target([row])["identifier"], row["identifier"])
        for key, value in [("description", "CHIP:H3K4me3:seedling"), ("identifier", "other")]:
            with self.assertRaises(ValueError):
                select_target([{**row, key: value}])

    def test_source_channel_is_sliced_before_loss(self):
        # Execute the actual canonical dataset class, with a fake record reader.
        # Changing any excluded assay must leave both the target and loss unchanged.
        import torch
        import random
        import hashlib
        tree = ast.parse(Path("finetune/finetune_enformer.py").read_text())
        node = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "EnformerTFRecordDataset")
        targets = np.arange(896 * 176, dtype=np.float32).reshape(896, 176) % 300
        targets = targets.astype(np.float16)
        record = {"sequence": np.zeros(196608, dtype=np.uint8).tobytes(), "target": targets.tobytes()}
        ns = dict(np=np, torch=torch, random=random, hashlib=hashlib, Path=Path,
                  IterableDataset=torch.utils.data.IterableDataset, input_num_tracks=176,
                  target_indices=[139], TFRecordTorchDataset=lambda *a, **k: [record])
        exec(compile(ast.Module(body=[node], type_ignores=[]), "canonical_dataset", "exec"), ns)
        ds = ns["EnformerTFRecordDataset"](["synthetic.tfr"], {})
        y = next(iter(ds))[1]
        np.testing.assert_array_equal(y.numpy()[:, 0], targets[:, 139].astype(np.float32))
        targets[:, :139] = 999
        targets[:, 140:] = 999
        record["target"] = targets.tobytes()
        torch.testing.assert_close(y, next(iter(ds))[1])
        pred = torch.ones_like(y)
        self.assertEqual(torch.nn.functional.poisson_nll_loss(pred, y, log_input=False),
                         torch.nn.functional.poisson_nll_loss(pred, next(iter(ds))[1], log_input=False))
        # Mutation check: intentionally remove the channel selection, without
        # touching production source. The invariant must detect the wider target.
        mutant = copy.deepcopy(node)
        for branch in ast.walk(mutant):
            if isinstance(branch, ast.If) and ast.unparse(branch.test) == "target_indices is not None":
                branch.body = [ast.copy_location(ast.Pass(), branch)]
        mutant = ast.fix_missing_locations(ast.Module(body=[mutant], type_ignores=[]))
        exec(compile(mutant, "deliberately_unsliced_dataset", "exec"), ns)
        wide = next(iter(ns["EnformerTFRecordDataset"](["synthetic.tfr"], {})))[1]
        self.assertEqual(tuple(wide.shape), (896, 176))
        with self.assertRaises(AssertionError):
            torch.testing.assert_close(y, wide)

    def test_float32_cannot_be_misread_as_float16(self):
        with self.assertRaises(ValueError):
            validate_target_bytes(np.zeros((896, 176), np.float32).tobytes())

    def test_four_categories_are_mutually_exclusive(self):
        np.testing.assert_array_equal(categories([True, False, True, False], [False, True, True, False]), [1, 2, 3, 0])

    def test_zero_signal_and_ties_are_not_arbitrary_peak_calls(self):
        np.testing.assert_array_equal(marked(np.zeros(20), .1)[0], np.zeros(20, bool))
        mask, threshold = marked(np.array([0, 0, 2, 2]), .25)
        np.testing.assert_array_equal(mask, [False, False, True, True])
        self.assertEqual(threshold, 2)

    def test_promoter_distance_includes_minus_strand_and_boundaries(self):
        np.testing.assert_array_equal(nearest_distance(np.array([0, 9, 20, 25]), np.array([0, 20])), [0, 9, 0, 5])

    def test_matching_removes_pure_promoter_confounding(self):
        # Raw means differ (8 versus 4); within distance strata they are identical.
        y = np.array([10, 10, 10, 0, 10, 0, 0, 0], float)
        cat = np.array([1, 1, 1, 1, 0, 0, 0, 0])
        strata = np.array(["near"] * 3 + ["far", "near"] + ["far"] * 3)
        result = matched_effect(y, y >= 5, cat, strata, 1)
        self.assertAlmostEqual(result["mean_difference"], 0)
        self.assertAlmostEqual(result["high_enrichment"], 1)
        self.assertEqual(result["matched_fraction"], 1)

    def test_unmatched_regions_remain_visible(self):
        r = matched_effect(np.array([5., 0.]), np.array([True, False]), np.array([1, 0]), np.array(["a", "b"]), 1)
        self.assertEqual(r["matched_fraction"], 0)
        self.assertTrue(np.isnan(r["mean_difference"]))

    def test_common_mask_excludes_gaps_and_partial_bins(self):
        import pyBigWig
        from reproducibility.experiments.h2az_only.analysis import bin_signals
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "fixture.bw")
            bw = pyBigWig.open(path, "w")
            bw.addHeader([("scaffold_4", 512)])
            bw.addEntries(["scaffold_4"] * 3, [0, 128, 384], ends=[128, 192, 512], values=[1., 2., 3.])
            bw.close()
            bw = pyBigWig.open(path)
            values, valid = bin_signals([bw], "scaffold_4", 0, 512)
            np.testing.assert_array_equal(valid, [True, False, False, True])
            bw.close()

    def test_gff_tss_conversion_handles_reverse_strand(self):
        from reproducibility.experiments.h2az_only.analysis import read_genes
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.gff"
            path.write_text("s\tx\tgene\t101\t200\t.\t+\t.\tID=a\ns\tx\tgene\t301\t400\t.\t-\t.\tID=b\n")
            self.assertEqual(read_genes(path), {"s": [(100, "+"), (399, "-")]})

    def test_tied_spearman_matches_analytic_expectation(self):
        from reproducibility.experiments.h2az_only.analysis import correlation
        # Average ranks (1.5,1.5,3) versus (1,2,3) give sqrt(3)/2.
        r, rho = correlation(np.array([0., 0., 2.]), np.array([1., 2., 3.]))
        self.assertAlmostEqual(rho, np.sqrt(3) / 2)


if __name__ == "__main__":
    unittest.main()

import tempfile
import unittest
from pathlib import Path

from finetune.scripts.sequence_filter import filter_pairs, read_sequence_bed, resolve_selection


class SequenceFilterTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); root = Path(self.tmp.name)
        self.bed = root / "sequences.bed"
        self.bed.write_text("Chr1\t100\t200\ttrain\nChr1\t250\t350\ttest\nChr1\t400\t500\ttest\n")
        self.include = root / "include.tsv"; self.include.write_text("sequence_id\n2\n")
    def tearDown(self): self.tmp.cleanup()

    def test_coordinate_ids_filter_synthetic_predictions(self):
        rows = read_sequence_bed(self.bed); plan = resolve_selection(rows, "test", include_path=self.include)
        kept = filter_pairs(plan["all_ids"], [(0.1, 0.2), (0.9, 1.0)], plan["included_ids"])
        self.assertEqual(kept, [(2, (0.9, 1.0))])
        self.assertEqual((len(plan["all_ids"]), len(plan["included_ids"]), len(plan["excluded_ids"])), (2, 1, 1))

    def test_unknown_and_conflicting_lists_fail(self):
        unknown = Path(self.tmp.name) / "unknown.txt"; unknown.write_text("99\n")
        rows = read_sequence_bed(self.bed)
        with self.assertRaisesRegex(ValueError, "Unknown"):
            resolve_selection(rows, "test", include_path=unknown)
        with self.assertRaisesRegex(ValueError, "either"):
            resolve_selection(rows, "test", include_path=self.include, exclude_path=self.include)

    def test_default_includes_everything(self):
        plan = resolve_selection(read_sequence_bed(self.bed), "test")
        self.assertEqual(plan["included_ids"], [1, 2]); self.assertEqual(plan["excluded_ids"], [])


if __name__ == "__main__": unittest.main()

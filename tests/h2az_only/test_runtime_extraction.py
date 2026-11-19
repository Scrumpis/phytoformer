"""Timing evidence must not mix hours/minutes, local/UTC or incomplete runs."""
import unittest
from reproducibility.protocols.runtime_supplement_20261022.build_table import duration, elapsed_value


class TimingContract(unittest.TestCase):
    def test_hms_and_ms_parse_without_factor_60_error(self):
        self.assertEqual(elapsed_value('1:02:03'), 3723)
        self.assertEqual(elapsed_value('51:16.5'), 3076.5)
        with self.assertRaises(ValueError):
            elapsed_value('1:99')

    def test_timezone_offsets_are_normalized(self):
        self.assertEqual(duration('2026-08-28T08:25:02-04:00', '2026-08-28T13:16:18Z'), 3076)
        with self.assertRaises(ValueError):
            duration('2026-08-28T08:25:02', '2026-08-28T09:16:18')
        with self.assertRaises(ValueError):
            duration('2026-08-28T13:16:18Z', '2026-08-28T08:25:02-04:00')

    def test_repository_relocation_does_not_relocate_external_run_roots(self):
        from reproducibility.protocols.runtime_supplement_20261022 import build_table as runtime
        from reproducibility.experiments.full176_seed_repeats import workflow
        assert runtime.SUBSETS == runtime.ATH / 'revalidation/subset_frozen_preprocessing'
        assert runtime.PROBES == runtime.ATH / 'revalidation/linear_probe_converged_final'
        assert runtime.FIG3 == runtime.ALY / 'revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2'
        # Repository source and original external run records are distinct namespaces.
        assert (workflow.REPO / 'reproducibility/protocols/evaluate_publication_checkpoint.py').is_file()


if __name__ == '__main__':
    unittest.main()

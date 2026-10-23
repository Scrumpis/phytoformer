"""Timing evidence must not mix hours/minutes, local/UTC or incomplete runs."""
import unittest
from revalidation.runtime_supplement_20261022.build_table import duration, elapsed_value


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


if __name__ == '__main__':
    unittest.main()

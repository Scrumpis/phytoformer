"""Independent location/identity contracts; no numerical recomputation or data imports."""

import hashlib
import json
from pathlib import Path
import unittest

from tools.legacy_paths import canonical_path

ROOT = Path(__file__).resolve().parents[2]


class AuthorityLocationsTests(unittest.TestCase):
    def test_scientific_contracts_resolve_to_literal_owned_locations(self):
        expected = {
            'CANONICAL_SCIENTIFIC_MANIFEST.json': 'reproducibility/manifests/CANONICAL_SCIENTIFIC_MANIFEST.json',
            'CANONICAL_MANUSCRIPT_FIG1.json': 'reproducibility/manifests/CANONICAL_MANUSCRIPT_FIG1.json',
            'CANONICAL_MANUSCRIPT_EXTENDED_DATA_FIG2.json': 'reproducibility/manifests/CANONICAL_MANUSCRIPT_EXTENDED_DATA_FIG2.json',
            'CURRENT_ANALYSIS_RESULTS.json': 'analysis_records/20261022/CURRENT_ANALYSIS_RESULTS.json',
            'PUBLICATION_STATUS.md': 'docs/reorganization/historical_root/PUBLICATION_STATUS.md',
        }
        for old, new in expected.items():
            with self.subTest(old=old):
                self.assertEqual(canonical_path(ROOT, old), ROOT / new)
                self.assertTrue((ROOT / new).is_file())
                self.assertFalse((ROOT / old).is_file() and not (ROOT / old).is_symlink())

    def test_hash_bound_component_identity_survives_location_change(self):
        manifest = json.loads((ROOT / 'reproducibility/manifests/CANONICAL_SCIENTIFIC_MANIFEST.json').read_text())
        identity = manifest['artifact_inventory']['CANONICAL_MANUSCRIPT_EXTENDED_DATA_FIG2.json']
        # This recorded path must remain unchanged, even though physical ownership moved.
        self.assertEqual(identity['path'], 'CANONICAL_MANUSCRIPT_EXTENDED_DATA_FIG2.json')
        physical = ROOT / 'reproducibility/manifests/CANONICAL_MANUSCRIPT_EXTENDED_DATA_FIG2.json'
        self.assertEqual(canonical_path(ROOT, identity['path']), physical)
        self.assertEqual(hashlib.sha256(physical.read_bytes()).hexdigest(), identity['sha256'])
        self.assertEqual(physical.stat().st_size, identity['bytes'])

    def test_recorded_additional_analysis_indices_keep_their_original_spelling(self):
        manifest = json.loads((ROOT / 'reproducibility/manifests/CANONICAL_SCIENTIFIC_MANIFEST.json').read_text())
        records = manifest['current_reviewed_additional_analyses']
        self.assertEqual(records['index'], 'CURRENT_ANALYSIS_RESULTS.json')
        self.assertEqual(records['readable_index'], 'CURRENT_ANALYSIS_RESULTS.md')
        self.assertEqual(canonical_path(ROOT, records['index']), ROOT / 'analysis_records/20261022/CURRENT_ANALYSIS_RESULTS.json')
        self.assertEqual(canonical_path(ROOT, records['readable_index']), ROOT / 'analysis_records/20261022/CURRENT_ANALYSIS_RESULTS.md')
        self.assertTrue(canonical_path(ROOT, records['readable_index']).is_file())


if __name__ == '__main__':
    unittest.main()

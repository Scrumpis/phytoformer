"""Permanent deposit metadata and compatibility naming; no scientific execution/downloads."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]


class ZenodoMetadataTests(unittest.TestCase):
    def setUp(self):
        self.deposit = json.loads((ROOT / 'reproducibility/manifests/zenodo-v0.2.0.json').read_text())

    def test_permanent_metadata_has_no_staging_status(self):
        self.assertNotIn('status', self.deposit)
        self.assertEqual(self.deposit['software_release'], 'v0.2.0')
        self.assertEqual(self.deposit['version'], '0.2.0')
        self.assertEqual(self.deposit['data_record_identifier'], '10.5281/zenodo.20388787')
        self.assertIsNone(re.search(r'STAGED_NOT_PUBLISHED|pending|planned|awaiting approval', json.dumps(self.deposit), re.I))

    def test_all_eight_identities_match_the_frozen_scientific_inventory(self):
        inventory = json.loads((ROOT / 'reproducibility/manifests/data_release.json').read_text())
        expected = {r['destination']: (r['bytes'], r['sha256']) for r in inventory['artifacts']
                    if r['destination'].startswith('datasets/athaliana/') or r['destination'] == 'models/athaliana/full176/model.pth'}
        actual = {r['path']: (r['bytes'], r['sha256']) for r in self.deposit['files']}
        self.assertEqual(len(self.deposit['files']), 8)
        self.assertEqual(actual, expected)

    def test_public_name_and_internal_name_are_explicitly_distinct(self):
        model = next(r for r in self.deposit['files'] if r['path'] == 'models/athaliana/full176/model.pth')
        self.assertEqual(model['archive_filename'], 'athaliana_176.pth')
        self.assertEqual(model['bytes'], 1007316143)
        self.assertEqual(model['sha256'], '52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4')
        for name in ['README.md', 'docs/INSTALLATION.md', 'docs/DATA_DISTRIBUTION.md', 'zero_shot/README.md']:
            self.assertIn('athaliana_176.pth', (ROOT / name).read_text())
        self.assertIn('--checkpoint /checkpoints/athaliana_176.pth', (ROOT / 'docs/INSTALLATION.md').read_text())

    def test_dataset_archive_identity_is_unchanged(self):
        self.assertEqual(self.deposit['dataset_archive'], {
            'filename': 'phytoformer-v0.2.0-athaliana-dataset.tar.gz',
            'bytes': 193678040,
            'sha256': 'd533f452c2aed3e4149fd5ce7d9a847ce674c3d84c70abdfb1a255e14fe0465b'})


if __name__ == '__main__':
    unittest.main()

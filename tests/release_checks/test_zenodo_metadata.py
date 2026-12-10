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
        self.assertIn('--checkpoint /checkpoints/athaliana_176.pth', (ROOT / 'docs/DATA_DISTRIBUTION.md').read_text())

    def test_dataset_archive_identity_is_unchanged(self):
        self.assertEqual(self.deposit['dataset_archive'], {
            'filename': 'phytoformer-v0.2.0-athaliana-dataset.tar.gz',
            'bytes': 193678040,
            'sha256': 'd533f452c2aed3e4149fd5ce7d9a847ce674c3d84c70abdfb1a255e14fe0465b'})

    def test_original_weight_terms_are_separate_from_the_port_declaration(self):
        model = self.deposit['model']
        self.assertEqual(model['original_weight_terms']['license'], 'Apache-2.0')
        self.assertIn('8c36970fcd0b8caf17cb60c039d0fcba8020ce3c', model['original_weight_terms']['model_entry'])
        self.assertIn('008b2116a3e6674dca5c988948982cdaa45517b2', model['original_weight_terms']['publication_policy'])
        self.assertIn('CC BY 4.0', model['upstream_license'])
        self.assertIn('athaliana_176.pth', model['modification_notice'])

    def test_source_accessions_cover_all_targets_and_public_replicates(self):
        sources = self.deposit['dataset_sources']['targets']
        self.assertEqual(len(sources), 176)
        self.assertEqual({r['target_index'] for r in sources}, set(range(176)))
        self.assertEqual(len({x for r in sources for x in r['sra_runs']}), 409)
        self.assertEqual(len({x for r in sources for x in r['sra_studies']}), 82)
        self.assertEqual(len({x for r in sources for x in r['bioprojects']}), 82)
        for r in sources:
            self.assertEqual(len(r['sra_runs']), len(r['geo_samples']))
            for key, pattern in [('sra_runs', r'SRR[0-9]+'), ('sra_studies', r'SRP[0-9]+'),
                                 ('bioprojects', r'PRJNA[0-9]+'), ('geo_samples', r'GSM[0-9]+')]:
                for accession in r[key]:
                    self.assertRegex(accession, '^' + pattern + '$')

    def test_project_grant_does_not_relicense_third_party_material(self):
        grant = self.deposit['project_contributions_license']
        self.assertEqual(grant['spdx'], 'CC-BY-4.0')
        self.assertEqual(grant['url'], 'https://creativecommons.org/licenses/by/4.0/')
        self.assertIn('does not relicense upstream weights', grant['scope'])
        self.assertIn('Only licensable rights controlled by the authorizing licensors', grant['scope'])
        self.assertIn('other third-party rights', grant['scope'])


if __name__ == '__main__':
    unittest.main()

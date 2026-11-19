from pathlib import Path
import hashlib,importlib.util,json,tempfile,unittest
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('structure',ROOT/'tools/validate_repository_structure.py')
structure=importlib.util.module_from_spec(spec);spec.loader.exec_module(structure)


class CurrentContractTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        data={'producer.py':b'pass\n','data.tsv':b'value\n1\n','reference.svg':b'<svg/>\n'}
        for name,body in data.items():(self.root/name).write_bytes(body)
        (self.root/'reproducibility').mkdir()
        lock=''.join(hashlib.sha256(body).hexdigest()+'  '+name+'\n' for name,body in data.items())
        (self.root/'reproducibility/SHA256SUMS').write_text(lock)
        m={'schema_version':1,'reference_integrity':'reproducibility/SHA256SUMS','external_artifacts':[],
           'figures':{'fixture':{'approved_artifacts':['reference.svg'],'render':{'entrypoint':'producer.py','required_inputs':['data.tsv']},'numerical_producer':None}}}
        (self.root/'reproducibility/manifest.json').write_text(json.dumps(m))

    def test_current_contract_passes_without_any_historical_aliases(self):structure.validate(root=self.root)

    def test_missing_scientific_input_fails_in_public_mode(self):
        (self.root/'data.tsv').unlink()
        with self.assertRaisesRegex(AssertionError,'Missing required file'):structure.validate(root=self.root,public_export=True)

    def test_changed_reference_fails_closed(self):
        (self.root/'reference.svg').write_bytes(b'<SVG/>\n')
        with self.assertRaisesRegex(AssertionError,'Changed content'):structure.validate(root=self.root)

    def test_external_symlink_cannot_replace_a_locked_input(self):
        (self.root/'data.tsv').unlink();(self.root/'data.tsv').symlink_to('/etc/passwd')
        with self.assertRaisesRegex(AssertionError,'unsafe symlink'):structure.validate(root=self.root)

    def test_unbound_producer_cannot_silently_escape_integrity_check(self):
        p=self.root/'reproducibility/SHA256SUMS';p.write_text('\n'.join(x for x in p.read_text().splitlines() if not x.endswith('producer.py'))+'\n')
        with self.assertRaisesRegex(AssertionError,'Unbound required source'):structure.validate(root=self.root)

    def test_traversal_in_integrity_contract_is_rejected(self):
        (self.root/'reproducibility/SHA256SUMS').write_text('0'*64+'  ../outside\n')
        with self.assertRaisesRegex(AssertionError,'Unsafe path'):structure.validate(root=self.root)

    def test_all_nine_main_and_extended_figures_have_references(self):
        m=json.loads((ROOT/'reproducibility/manifest.json').read_text())
        self.assertEqual(set(m['figures']),{'fig1','fig2','fig3','ed1','ed234','ed5','ed6'})
        for entry in m['figures'].values():self.assertTrue(entry['approved_artifacts'])
        self.assertIn('scratch comparison',m['figures']['ed5']['title'])


class ReproducibilityLayoutTests(unittest.TestCase):
    def test_manuscript_material_has_one_home_without_root_aliases(self):
        for name in ('analysis_records', 'research', 'revalidation'):
            self.assertFalse((ROOT / name).exists(), name)
            self.assertFalse((ROOT / name).is_symlink(), name)
        for name in ('records/20261022', 'experiments/h2az_only',
                     'experiments/full176_seed_repeats', 'protocols',
                     'analyses', 'figures', 'data', 'manifests'):
            path = ROOT / 'reproducibility' / name
            self.assertTrue(path.is_dir(), name)
            self.assertFalse(path.is_symlink(), name)

    def test_frozen_reviewed_records_verify_from_an_unrelated_working_directory(self):
        import subprocess
        import sys
        with tempfile.TemporaryDirectory() as temp:
            result = subprocess.run(
                [sys.executable, '-B', str(ROOT / 'reproducibility/records/20261022/verify_record.py')],
                cwd=temp, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('72 reviewed result/provenance files', result.stdout)


if __name__=='__main__':unittest.main()

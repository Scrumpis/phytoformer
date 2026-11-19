"""Safety checks for the small history-free reviewer handoff, without weights."""
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('reviewer_demo', ROOT/'reproducibility/reviewer_demo.py')
demo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(demo)


class ReviewerPackageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.package = self.root/'package'
        self.package.mkdir()
        (self.package/'source.py').write_bytes(b'print("fixture")\n')
        sha = hashlib.sha256((self.package/'source.py').read_bytes()).hexdigest()
        (self.package/'SHA256SUMS').write_text(sha+'  source.py\n')

    def test_changed_source_fails_integrity_before_execution(self):
        demo.verify_package(self.package)
        (self.package/'source.py').write_bytes(b'print("changed")\n')
        with self.assertRaisesRegex(ValueError, 'Checksum mismatch'):
            demo.verify_package(self.package)

    def test_unlisted_private_file_is_not_accepted(self):
        (self.package/'private-notes.txt').write_text('private fixture')
        with self.assertRaisesRegex(ValueError, 'unexpected files'):
            demo.verify_package(self.package)

    def test_manifest_cannot_escape_package(self):
        with self.assertRaisesRegex(ValueError, 'Unsafe'):
            demo.sealed_files(self.package, {'../outside': {'sha256': '0'*64}})

    def test_symlink_cannot_import_unlisted_material(self):
        (self.package/'linked-directory').symlink_to(self.root, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'symlinks'):
            demo.verify_package(self.package)

    def test_existing_outputs_and_resolved_input_aliases_are_preserved(self):
        output = self.root/'previous-run'
        output.mkdir()
        marker = output/'keep.txt'
        marker.write_text('original')
        with self.assertRaises(FileExistsError):
            demo.reserve_output(output, [self.package])
        alias = self.root/'alias'
        alias.symlink_to(self.package, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'outside'):
            demo.reserve_output(alias/'new-run', [self.package])
        self.assertEqual(marker.read_text(), 'original')
        self.assertFalse((self.package/'new-run').exists())


if __name__ == '__main__':
    unittest.main()

"""Retired root paths must stay recoverable without weakening source checks."""

import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from tools.legacy_paths import canonical_path, check_aliases, load_aliases, restore_aliases


class LegacyPathsTests(unittest.TestCase):
    def fixture(self, root):
        (root / 'owned/figure').mkdir(parents=True)
        (root / 'owned/figure/rows.tsv').write_text('value\n17\n')
        (root / 'owned/run.sh').write_text('#!/bin/bash\nexit 0\n')
        path = root / 'docs/reorganization/retired_root_aliases.json'
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps({'schema_version': 1, 'aliases': [
            {'name': 'old_figure', 'target': 'owned/figure'},
            {'name': 'old_run.sh', 'target': 'owned/run.sh'},
        ]}))
        return path

    def test_default_resolution_requires_no_root_alias(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); self.fixture(root)
            self.assertEqual(canonical_path(root, 'old_figure/rows.tsv'), root / 'owned/figure/rows.tsv')
            self.assertEqual(canonical_path(root, 'owned/run.sh'), root / 'owned/run.sh')
            self.assertFalse((root / 'old_figure').exists())

    def test_restore_is_relative_idempotent_and_preserves_source(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); self.fixture(root)
            before = hashlib.sha256((root / 'owned/figure/rows.tsv').read_bytes()).hexdigest()
            self.assertEqual(set(restore_aliases(root)), {'old_figure', 'old_run.sh'})
            self.assertEqual((root / 'old_figure').readlink(), Path('owned/figure'))
            self.assertEqual((root / 'old_figure/rows.tsv').read_text(), 'value\n17\n')
            self.assertEqual(restore_aliases(root), [])
            self.assertEqual(hashlib.sha256((root / 'owned/figure/rows.tsv').read_bytes()).hexdigest(), before)

    def test_missing_late_target_creates_no_partial_workspace(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); self.fixture(root)
            (root / 'owned/run.sh').unlink()
            with self.assertRaises(FileNotFoundError): restore_aliases(root)
            self.assertFalse((root / 'old_figure').is_symlink())

    def test_file_collision_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); self.fixture(root)
            (root / 'old_run.sh').write_text('manual work')
            with self.assertRaises(FileExistsError): restore_aliases(root)
            self.assertEqual((root / 'old_run.sh').read_text(), 'manual work')
            self.assertFalse((root / 'old_figure').exists())

    def test_dangling_or_wrong_alias_is_never_replaced(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); self.fixture(root)
            (root / 'old_run.sh').symlink_to('missing')
            with self.assertRaises(FileExistsError): restore_aliases(root)
            self.assertEqual((root / 'old_run.sh').readlink(), Path('missing'))

    def test_injected_link_failure_rolls_back_only_this_invocation(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); self.fixture(root)
            original = Path.symlink_to
            def fail_late(path, target, **kwargs):
                if path.name == 'old_run.sh': raise OSError('injected link failure')
                return original(path, target, **kwargs)
            with patch.object(Path, 'symlink_to', fail_late), self.assertRaises(OSError):
                restore_aliases(root)
            self.assertFalse((root / 'old_figure').is_symlink())
            self.assertTrue((root / 'owned/figure/rows.tsv').is_file())

    def test_preexisting_correct_alias_survives_later_failure(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); self.fixture(root)
            (root / 'old_figure').symlink_to('owned/figure')
            with patch.object(Path, 'symlink_to', side_effect=OSError('failure')), self.assertRaises(OSError):
                restore_aliases(root)
            self.assertEqual((root / 'old_figure').readlink(), Path('owned/figure'))

    def test_registry_rejects_escapes_duplicates_and_protected_targets(self):
        for entry in [
            {'name': '../outside', 'target': 'owned/run.sh'},
            {'name': 'x', 'target': '../outside'},
            {'name': 'x', 'target': '.git/config'},
            {'name': 'x', 'target': 'x/loop'},
        ]:
            with self.subTest(entry=entry), tempfile.TemporaryDirectory() as temp:
                root = Path(temp); path = self.fixture(root)
                path.write_text(json.dumps({'schema_version': 1, 'aliases': [entry]}))
                with self.assertRaises(ValueError): load_aliases(root)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); path = self.fixture(root)
            doc = json.loads(path.read_text()); doc['aliases'].append(doc['aliases'][0])
            path.write_text(json.dumps(doc))
            with self.assertRaises(ValueError): load_aliases(root)

    def test_symlinked_target_cannot_escape_the_source_copy(self):
        with tempfile.TemporaryDirectory() as temp, tempfile.TemporaryDirectory() as outside:
            root = Path(temp); self.fixture(root)
            (root / 'owned/run.sh').unlink(); (root / 'owned/run.sh').symlink_to(Path(outside) / 'secret')
            with self.assertRaises(ValueError): load_aliases(root)

    def test_absolute_or_traversing_input_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); self.fixture(root)
            for name in ['/etc/passwd', '../file']:
                with self.assertRaises(ValueError): canonical_path(root, name)

    def test_restore_refuses_tracked_legacy_names(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); self.fixture(root)
            subprocess.run(['git', 'init', '--quiet', str(root)], check=True)
            (root / 'old_figure').symlink_to('owned/figure')
            subprocess.run(['git', 'add', 'old_figure'], cwd=root, check=True)
            with self.assertRaisesRegex(ValueError, 'still tracked'): restore_aliases(root)
            self.assertFalse((root / 'old_run.sh').exists())

    def test_check_detects_optional_alias_drift(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); self.fixture(root)
            self.assertEqual(len(check_aliases(root)), 2)
            (root / 'old_figure').symlink_to('owned')
            with self.assertRaises(FileExistsError): check_aliases(root)


if __name__ == '__main__':
    unittest.main()

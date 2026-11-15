"""CPU source-tool tests; no scientific runtime or external data required."""

import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("release_artifacts", ROOT / "tools/verify_release_artifacts.py")
artifacts = importlib.util.module_from_spec(spec)
spec.loader.exec_module(artifacts)


class ArtifactVerificationTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.row = {"destination": "data/test.tfr", "bytes": 3,
                    "sha256": hashlib.sha256(b"abc").hexdigest(), "roles": ["retraining"]}
        self.manifest = {"schema_version": 1, "artifacts": [self.row]}

    def load(self):
        path = self.root / "manifest.json"
        path.write_text(json.dumps(self.manifest))
        return artifacts.load_manifest(path)

    def test_detects_corruption_with_unchanged_length(self):
        path = self.root / self.row["destination"]
        path.parent.mkdir()
        path.write_bytes(b"abc")
        self.assertEqual(artifacts.verify(self.load(), self.root)[0]["status"], "PASS")
        path.write_bytes(b"abd")
        self.assertEqual(artifacts.verify(self.load(), self.root)[0]["status"], "HASH_MISMATCH")

    def test_missing_and_unresolved_are_not_success(self):
        self.assertEqual(artifacts.verify(self.load(), self.root)[0]["status"], "MISSING")
        self.row["sha256"] = None
        self.assertEqual(artifacts.verify(self.load(), self.root)[0]["status"], "UNRESOLVED_IDENTITY")

    def test_rejects_traversal_absolute_and_duplicate_destinations(self):
        for name in ["../weights.pth", "/tmp/weights.pth", "a/../../weights.pth", "a\\b"]:
            with self.subTest(name=name):
                self.row["destination"] = name
                with self.assertRaises(ValueError):
                    self.load()
        self.row["destination"] = "weights.pth"
        self.manifest["artifacts"].append(dict(self.row))
        with self.assertRaises(ValueError):
            self.load()

    def test_external_symlink_is_rejected(self):
        (self.root / "data").symlink_to(self.root.parent)
        self.assertEqual(artifacts.verify(self.load(), self.root)[0]["status"], "OUTSIDE_ROOT")

    def test_unknown_group_does_not_vacuously_pass(self):
        with self.assertRaises(ValueError):
            artifacts.verify(self.load(), self.root, "missing-group")

    def test_malformed_identity_is_rejected(self):
        self.row["sha256"] = "a" * 63
        with self.assertRaises(ValueError):
            self.load()

    def test_unpublished_url_blocks_download_before_network_or_writes(self):
        self.row["download_url"] = None
        with mock.patch.object(artifacts.urllib.request, "urlopen") as request:
            with self.assertRaises(ValueError):
                artifacts.download(self.load(), self.root / "new")
            request.assert_not_called()
        self.assertFalse((self.root / "new").exists())

    def test_download_is_verified_and_never_overwrites_corrupt_existing_file(self):
        self.row["download_url"] = "https://example.org/frozen-file"
        response = mock.MagicMock()
        response.__enter__.return_value = response
        response.geturl.return_value = self.row["download_url"]
        response.read.side_effect = [b"abc", b""]
        with mock.patch.object(artifacts.urllib.request, "urlopen", return_value=response):
            result = artifacts.download(self.load(), self.root)
        self.assertEqual(result[0]["status"], "PASS")
        path = self.root / self.row["destination"]
        path.write_bytes(b"bad")
        with mock.patch.object(artifacts.urllib.request, "urlopen") as request:
            with self.assertRaises(ValueError):
                artifacts.download(self.load(), self.root)
            request.assert_not_called()
        self.assertEqual(path.read_bytes(), b"bad")

    def test_download_corruption_is_not_published(self):
        self.row["download_url"] = "https://example.org/frozen-file"
        response = mock.MagicMock()
        response.__enter__.return_value = response
        response.geturl.return_value = self.row["download_url"]
        response.read.side_effect = [b"abd", b""]
        with mock.patch.object(artifacts.urllib.request, "urlopen", return_value=response):
            with self.assertRaises(ValueError):
                artifacts.download(self.load(), self.root)
        self.assertFalse((self.root / self.row["destination"]).exists())
        self.assertEqual(list((self.root / "data").iterdir()), [])


if __name__ == "__main__":
    unittest.main()

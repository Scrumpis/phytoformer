"""Failure-mode checks for release filtering and frozen runtime verification."""

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


exporter = module("public_export", ROOT / "tools/prepare_public_export.py")
runtime = module("release_runtime", ROOT / "zero_shot/docker/check_release_runtime.py")
structure = module("release_structure", ROOT / "tools/validate_repository_structure.py")
source_check = module("release_source_check", ROOT / "tools/check_release_source.py")


class FinalReleaseTests(unittest.TestCase):
    def test_source_ci_rejects_force_added_and_renamed_font_programs(self):
        for name, payload in [("forced.TTF", b"fixture"), ("renamed.bin", b"OTTO"),
                              ("large.bin", b"\x00\x01\x00\x00" + b"x" * 2_000_001)]:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / name).write_bytes(payload)
                with mock.patch.object(source_check.subprocess, "run", return_value=
                                       subprocess.CompletedProcess([], 0, (name + "\0").encode())):
                    report = source_check.check(root)
                self.assertIn(f"Standalone font program in distribution: {name}", report["errors"])

    def test_source_ci_rejects_tracked_local_configuration_without_reading_it(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            name = ".aws/credentials"
            # Missing file is intentional: reject the selected path before opening it.
            with mock.patch.object(source_check.subprocess, "run", return_value=
                                   subprocess.CompletedProcess([], 0, (name + "\0").encode())):
                report = source_check.check(root)
            self.assertIn(f"Local credential/configuration directory in distribution: {name}",
                          report["errors"])

    def test_source_ci_rejects_external_and_broken_distribution_symlinks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "source"
            root.mkdir()
            external = Path(directory) / "outside.txt"
            external.write_text("fixture")
            (root / "external").symlink_to(external)
            (root / "broken").symlink_to(root / "missing")
            with mock.patch.object(source_check.subprocess, "run", return_value=
                                   subprocess.CompletedProcess([], 0, b"external\0broken\0")):
                report = source_check.check(root)
            for name in ["external", "broken"]:
                self.assertIn(f"Broken or external distribution symlink: {name}", report["errors"])

    def test_standalone_export_screen_checks_unlisted_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "PUBLIC_EXPORT_REVIEW.json").write_text("{}")
            (root / "unexpected.txt").write_text("ghp_" + "A" * 36)
            report = source_check.check(root, export_tree=True)
            self.assertTrue(any("unexpected.txt" in item for item in report["errors"]))

    def test_hpc_handoff_rejects_bad_mode_before_execution(self):
        result = subprocess.run(["bash", str(ROOT / "tools/validate_hpc_runtime.sh"), "invalid"],
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Usage:", result.stderr)

    def test_hpc_handoff_reports_missing_image_prerequisite(self):
        # Exercise the image preflight independently of uncommitted scientific sources.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tools").mkdir()
            script = root / "tools/validate_hpc_runtime.sh"
            script.write_bytes((ROOT / "tools/validate_hpc_runtime.sh").read_bytes())
            required = [
                "zero_shot/eval_zero_shot.py", "zero_shot/run_zero_shot.py",
                "tests/publication_readiness/test_zero_shot_boundary_geometry.py",
                "tests/publication_readiness/test_merge_terminal_predictions.py",
                "reproducibility/protocols/merge_terminal_predictions.py",
                "preprocess/scripts/filter_metadata.py",
            ]
            for name in required:
                source = root / name
                source.parent.mkdir(parents=True, exist_ok=True)
                source.write_text("# Presence fixture; must never execute.\n")
            env = {k: v for k, v in os.environ.items() if not k.startswith("PHYTOFORMER_")}
            result = subprocess.run(["bash", str(script), "cpu"],
                                    env=env, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("PHYTOFORMER_MODEL_SIF", result.stderr)
            self.assertFalse((root / "logs").exists())

    def test_hpc_handoff_rejects_missing_test_source_before_runtime(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tools").mkdir()
            script = root / "tools/validate_hpc_runtime.sh"
            script.write_bytes((ROOT / "tools/validate_hpc_runtime.sh").read_bytes())
            result = subprocess.run(["bash", str(script), "cpu"], capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn("Missing smoke prerequisite:", result.stderr)
            self.assertFalse((root / "logs").exists())

    def test_runtime_detects_missing_and_changed_packages(self):
        expected = {"PyYAML": "6.0.3", "numpy": "1.26.4"}
        self.assertEqual(runtime.check_versions(expected, dict(expected)), [])
        self.assertEqual(len(runtime.check_versions(expected, {"PyYAML": "6.0.2"})), 2)

    def test_renamed_font_program_is_still_filtered(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "unlabelled.bin"
            path.write_bytes(b"OTTO" + b"font fixture")
            self.assertTrue(exporter.font_program(path))

    def test_export_excludes_fonts_and_preserves_originals(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            root = base / "source"
            root.mkdir()
            (root / "font.ttf").write_bytes(b"font fixture")
            (root / "stage.py").write_bytes(b"print('fixture')\n")
            policy = root / "policy.json"
            policy.write_text(json.dumps({"include_new": [], "exclude_paths": []}))
            def git(args, **kwargs):
                return b"font.ttf\0stage.py\0" if "ls-files" in args else "0" * 40
            with mock.patch.object(exporter.subprocess, "check_output", side_effect=git):
                report = exporter.prepare(base / "export", policy, root)
            self.assertFalse((base / "export/font.ttf").exists())
            self.assertEqual((root / "font.ttf").read_bytes(), b"font fixture")
            self.assertEqual((base / "export/stage.py").read_bytes(), (root / "stage.py").read_bytes())
            self.assertFalse(report["history_copied"])

    def test_export_refuses_existing_destination(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaises(ValueError):
                exporter.prepare(root, root / "unused.json", root)

    def test_public_structure_mode_does_not_hide_missing_scientific_source(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "reproducibility").mkdir()
            (root / "reproducibility/manifest.json").write_text(json.dumps({
                "schema_version":1,"reference_integrity":"reproducibility/SHA256SUMS",
                "figures":{"fixture":{"approved_artifacts":["zero_shot/run_zero_shot.py"],
                    "render":{"entrypoint":"zero_shot/run_zero_shot.py","required_inputs":["zero_shot/run_zero_shot.py"]}}},
                "external_artifacts":[]}))
            (root / "reproducibility/SHA256SUMS").write_text("0"*64+"  zero_shot/run_zero_shot.py\n")
            with self.assertRaisesRegex(AssertionError, "Missing required file"):
                structure.validate(root=root, public_export=True)


class RuntimeInventoryTests(unittest.TestCase):
    def test_artifact_authority_pointers_resolve_current_manifest(self):
        authority=json.loads((ROOT/'reproducibility/manifest.json').read_text())
        inventory=json.loads((ROOT/'reproducibility/manifests/data_release.json').read_text())
        pointers=[row['canonical_manifest_pointer'] for row in inventory['artifacts']
                  if 'canonical_manifest_pointer' in row]
        self.assertEqual(len(pointers),43)
        for pointer in pointers:
            value=authority
            for token in pointer.lstrip('/').split('/'):
                value=value[token.replace('~1','/').replace('~0','~')]
            self.assertTrue(value)


    def test_vendored_only_packages_are_not_global_requirements(self):
        contract=json.loads((ROOT/'zero_shot/docker/frozen-runtime-packages.json').read_text())
        self.assertEqual(len(contract['packages']),85)
        self.assertEqual(len(contract['vendored_metadata']),10)
        self.assertNotIn('tomli',contract['packages'])
        self.assertNotIn('jaraco.context',contract['packages'])
        self.assertEqual(contract['packages']['packaging'],'26.3')
        self.assertEqual(contract['packages']['importlib_metadata'],'9.0.1')
        self.assertTrue(all('/_vendor/' in v['location'] for v in contract['vendored_metadata']))
        self.assertFalse(contract['inventory_correction']['environment_changed'])

    def test_constraints_match_every_active_distribution(self):
        contract=json.loads((ROOT/'zero_shot/docker/frozen-runtime-packages.json').read_text())
        lines=(ROOT/'zero_shot/docker/constraints-frozen.txt').read_text().splitlines()
        constraints=dict(line.split('==') for line in lines if line and not line.startswith('#'))
        self.assertEqual(constraints,contract['packages'])

    def test_unrelated_vendor_presence_never_masks_active_corruption(self):
        self.assertEqual(runtime.check_versions({'numpy':'1.26.4'},{'setuptools-vendored-numpy':'1.26.4'}),
                         ['numpy: expected 1.26.4, found missing'])
        self.assertEqual(runtime.check_versions({'numpy':'1.26.4'},{'numpy':'2.0.0'}),
                         ['numpy: expected 1.26.4, found 2.0.0'])


if __name__ == "__main__":
    unittest.main()

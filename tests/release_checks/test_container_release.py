"""Offline failure-mode tests for release promotion; never contact or write a registry."""
import copy
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock
import urllib.error

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('container_release', ROOT/'tools/prepare_container_release.py')
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)
SHA = 'a'*64
OTHER = 'b'*64


def bindings():
    return {'version': 'v0.2.0', 'images': {
        role: {'target_repository': repo, 'source_ref': f'docker.io/{repo}@sha256:{SHA}',
               'validated': True, 'validation_evidence': 'fixture: actual image tests reviewed'}
        for role, repo in release.TARGETS.items()}}


class ContainerReleaseTests(unittest.TestCase):
    def test_missing_real_image_bindings_fail_closed(self):
        document = bindings()
        for row in document['images'].values():
            row.update(source_ref=None, validated=False, validation_evidence=None)
        with self.assertRaisesRegex(ValueError, 'source_ref'):
            release.plan(document, 'v0.2.0')

    def test_repository_binding_structure_is_valid_before_or_after_approval(self):
        document = json.loads((ROOT/'containers/release-images.json').read_text())
        self.assertEqual(set(document['images']), set(release.TARGETS))
        for role, repository in release.TARGETS.items():
            self.assertEqual(document['images'][role]['target_repository'], repository)
            self.assertTrue((ROOT/document['images'][role]['recipe']).is_file())

    def test_floating_refs_version_mismatch_and_target_pivots_are_rejected(self):
        for change in ['floating', 'version', 'namespace', 'source-repository']:
            document = bindings()
            if change == 'floating': document['images']['model']['source_ref'] = 'docker.io/scrumpis/enformer-pytorch:latest'
            if change == 'source-repository': document['images']['model']['source_ref'] = f'docker.io/scrumpis/geoquery@sha256:{SHA}'
            if change == 'version': document['version'] = 'v0.1.0'
            if change == 'namespace': document['images']['model']['target_repository'] = 'elsewhere/model'
            with self.subTest(change=change), self.assertRaises(ValueError):
                release.plan(document, 'v0.2.0')

    def test_publishing_requires_approved_repository_tag_and_immutability(self):
        env = {'GITHUB_REPOSITORY': 'Scrumpis/phytoformer', 'GITHUB_REF': 'refs/tags/v0.2.0',
               'PHYTOFORMER_DOCKER_RELEASE_APPROVED_VERSION': 'v0.2.0',
               'PHYTOFORMER_DOCKER_TAGS_IMMUTABLE': 'true'}
        release.publication_guard('v0.2.0', 'a'*40, env)
        for key in env:
            changed = dict(env); changed[key] = 'incorrect'
            with self.subTest(key=key), self.assertRaises(ValueError):
                release.publication_guard('v0.2.0', 'a'*40, changed)

    def test_identical_existing_tags_are_reused_without_writes(self):
        execute = mock.Mock()
        release.publish(release.plan(bindings(), 'v0.2.0'), 'v0.2.0',
                        inspect=lambda repo, ref: 'sha256:'+SHA, execute=execute)
        execute.assert_not_called()

    def test_conflict_in_last_image_prevents_every_write(self):
        def inspect(repo, ref):
            if ref.startswith('sha256:'): return ref
            return 'sha256:'+OTHER if repo.endswith('enformer-pytorch') else None
        execute = mock.Mock()
        with self.assertRaisesRegex(ValueError, 'refusing overwrite'):
            release.publish(release.plan(bindings(), 'v0.2.0'), 'v0.2.0', inspect=inspect, execute=execute)
        execute.assert_not_called()

    def test_new_tags_are_promoted_only_from_reviewed_digests(self):
        tags = {}; calls = []
        def inspect(repo, ref): return ref if ref.startswith('sha256:') else tags.get(repo)
        def execute(command, check):
            self.assertEqual(command[:5], ['docker', 'buildx', 'imagetools', 'create', '--prefer-index=false'])
            target = command[-2].removeprefix('docker.io/').rsplit(':', 1)[0]
            tags[target] = command[-1].rsplit('@', 1)[1]; calls.append(command)
        release.publish(release.plan(bindings(), 'v0.2.0'), 'v0.2.0', inspect=inspect, execute=execute)
        self.assertEqual(len(calls), 3)
        self.assertTrue(all(x == 'sha256:'+SHA for x in tags.values()))

    def test_missing_source_never_authorizes_a_target_write(self):
        execute = mock.Mock()
        with self.assertRaisesRegex(ValueError, 'source manifest is absent'):
            release.publish(release.plan(bindings(), 'v0.2.0'), 'v0.2.0', inspect=lambda repo, ref: None, execute=execute)
        execute.assert_not_called()

    def test_authentication_and_rate_limit_failures_are_not_absence(self):
        for code in [401, 403, 429]:
            token = mock.MagicMock(); token.__enter__.return_value = io.BytesIO(b'{"token":"fixture-token"}')
            error = urllib.error.HTTPError('https://registry-1.docker.io/fixture', code, 'fixture', {}, None)
            with self.subTest(code=code), mock.patch.object(release.urllib.request, 'urlopen', side_effect=[token, error]):
                with self.assertRaisesRegex(RuntimeError, 'no tag write authorized'):
                    release.manifest_digest('scrumpis/geoquery', 'v0.2.0')

    def test_confirmed_manifest_404_is_the_only_missing_state(self):
        token = mock.MagicMock(); token.__enter__.return_value = io.BytesIO(b'{"token":"fixture-token"}')
        error = urllib.error.HTTPError('https://registry-1.docker.io/fixture', 404, 'fixture', {}, None)
        with mock.patch.object(release.urllib.request, 'urlopen', side_effect=[token, error]):
            self.assertIsNone(release.manifest_digest('scrumpis/geoquery', 'v0.2.0'))

    def test_placeholder_creators_cannot_pass_release_citation_gate(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'CITATION.cff'
            path.write_text('version: 0.2.0\nauthors:\n  - name: Phytoformer contributors\n')
            with self.assertRaisesRegex(ValueError, 'creator list'):
                release.citation_ready(path, 'v0.2.0')
            path.write_text('version: 0.2.0\nauthors:\n  - family-names: Fixture\n    given-names: Example\n')
            release.citation_ready(path, 'v0.2.0')


if __name__ == '__main__':
    unittest.main()

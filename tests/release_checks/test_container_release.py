"""Offline failure-mode tests for release promotion; never contact or write a registry."""
import copy
import importlib.util
import io
import json
import hashlib
import os
import subprocess
import sys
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
               'validated': True, 'validation_evidence': 'fixture: actual image tests reviewed', 'source_commit': 'c'*40}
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
               'PHYTOFORMER_DOCKER_RELEASE_APPROVED_SHA': 'a'*40,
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
        def inspect(repo, ref): return ref if ref.startswith('sha256:') else tags.get((repo, ref))
        def execute(command, check):
            self.assertEqual(command[:5], ['docker', 'buildx', 'imagetools', 'create', '--prefer-index=false'])
            repository, tag = command[-2].removeprefix('docker.io/').rsplit(':', 1)
            tags[repository, tag] = command[-1].rsplit('@', 1)[1]; calls.append(command)
        release.publish(release.plan(bindings(), 'v0.2.0'), 'v0.2.0', inspect=inspect, execute=execute)
        self.assertEqual(len(calls), 6)
        self.assertTrue(all(x == 'sha256:'+SHA for x in tags.values()))
        self.assertTrue(all(c[-2].endswith(':v0.2.0') for c in calls[:3]))
        self.assertTrue(all(c[-2].endswith(':latest') for c in calls[3:]))

    def test_existing_version_is_untouched_while_latest_moves_to_the_same_digest(self):
        tags = {(repo, tag): ('sha256:'+SHA if tag == 'v0.2.0' else 'sha256:'+OTHER)
                for repo in release.TARGETS.values() for tag in ['v0.2.0', 'latest']}
        commands = []
        def inspect(repo, ref): return ref if ref.startswith('sha256:') else tags.get((repo, ref))
        def execute(command, check):
            repo, tag = command[-2].removeprefix('docker.io/').rsplit(':', 1)
            self.assertEqual(tag, 'latest')
            tags[repo, tag] = command[-1].rsplit('@', 1)[1]
            commands.append(command)
        release.publish(release.plan(bindings(), 'v0.2.0'), 'v0.2.0', inspect=inspect, execute=execute)
        self.assertEqual(len(commands), 3)
        self.assertTrue(all(value == 'sha256:'+SHA for value in tags.values()))

    def test_latest_read_failure_prevents_every_registry_write(self):
        def inspect(repo, ref):
            if ref == 'latest': raise RuntimeError('Registry metadata read failed')
            return ref if ref.startswith('sha256:') else None
        execute = mock.Mock()
        with self.assertRaisesRegex(RuntimeError, 'metadata read failed'):
            release.publish(release.plan(bindings(), 'v0.2.0'), 'v0.2.0', inspect=inspect, execute=execute)
        execute.assert_not_called()

    def test_failed_version_promotion_never_updates_latest(self):
        calls = []
        def execute(command, check):
            calls.append(command)
            raise subprocess.CalledProcessError(1, command)
        with self.assertRaises(subprocess.CalledProcessError):
            release.publish(release.plan(bindings(), 'v0.2.0'), 'v0.2.0',
                            inspect=lambda repo, ref: ref if ref.startswith('sha256:') else None,
                            execute=execute)
        self.assertTrue(calls[0][-2].endswith(':v0.2.0'))
        self.assertFalse(any(c[-2].endswith(':latest') for c in calls))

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

    def test_recovered_bases_are_immutable_and_have_complete_build_contexts(self):
        document = json.loads((ROOT/'containers/release-images.json').read_text())
        self.assertEqual(release.validate_configuration(document), document['version'])
        for role in release.TARGETS:
            self.assertRegex(release.candidate_base(document, role), r'^docker\.io/scrumpis/.+@sha256:[0-9a-f]{64}$')
        for value in ['docker.io/scrumpis/enformer-pytorch:latest', 'docker.io/other/model@sha256:'+SHA]:
            document['images']['model']['base_ref'] = value
            with self.assertRaises(ValueError):
                release.candidate_base(document, 'model')

    def test_preprocess_build_applies_the_executed_local_reader_and_gzip_writer(self):
        recipe = (ROOT/'preprocess/docker/basenji-preprocess/Dockerfile').read_text()
        reader = ROOT/'preprocess/scripts/basenji_data_read.py'
        writer = ROOT/'preprocess/docker/basenji_minimal/basenji_data_write.py'
        self.assertEqual(hashlib.sha256(reader.read_bytes()).hexdigest(), '13a5cb28a3a301bcaf15fd6578734ad34832d8991ee08550e925bacbfbd10982')
        self.assertEqual(hashlib.sha256(writer.read_bytes()).hexdigest(), 'd6c6ec3583526d1df7e1078ecd5ba68fc77ecc7501655a9cf8652292efec60bc')
        self.assertLess(recipe.index('COPY preprocess/docker/basenji_minimal/'), recipe.index('COPY preprocess/scripts/basenji_data_read.py'))
        self.assertIn('13a5cb28a3a301bcaf15fd6578734ad34832d8991ee08550e925bacbfbd10982', recipe)
        self.assertNotIn('git clone', recipe)
        self.assertNotIn('pip install', recipe)

    def test_model_builder_uses_root_context_and_never_pushes(self):
        with tempfile.TemporaryDirectory() as folder:
            binary = Path(folder)/'docker'
            binary.write_text('#!/bin/sh\nprintf "%s\\n" "$@"\n')
            binary.chmod(0o755)
            env = dict(os.environ, PATH=folder+os.pathsep+os.environ['PATH'])
            env.pop('MODEL_RUNTIME_IMAGE', None)
            result = subprocess.run(['bash', str(ROOT/'containers/build_model_candidate.sh'), 'test'],
                                    env=env, capture_output=True, text=True, check=True)
            args = result.stdout.splitlines()
            self.assertEqual(args[0], 'build')
            self.assertEqual(args[-1], str(ROOT))
            self.assertIn('MODEL_RUNTIME_IMAGE='+release.candidate_base(json.loads((ROOT/'containers/release-images.json').read_text()), 'model'), args)
            self.assertNotIn('push', args)

    def test_inspection_flags_cannot_turn_into_publication(self):
        result = subprocess.run([sys.executable, '-B', str(ROOT/'tools/prepare_container_release.py'),
                                 '--publish', '--base-ref', 'model'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn('Inspection flags cannot', result.stderr)

    def test_container_fixes_can_use_the_next_semantic_patch(self):
        document = bindings(); document['version'] = 'v0.2.1'
        rows = release.plan(document, 'v0.2.1')
        self.assertTrue(all(row['target'].endswith(':v0.2.1') for row in rows))

    def test_only_explicit_staging_repository_and_exact_source_commit_are_accepted(self):
        document = bindings(); document['staging_repository'] = 'scrumpis/private-fixture'
        for row in document['images'].values():
            row['source_ref'] = 'docker.io/scrumpis/private-fixture@sha256:'+SHA
        self.assertEqual(len(release.plan(document, 'v0.2.0')), 3)
        document['staging_repository'] = 'scrumpis/other-fixture'
        with self.assertRaisesRegex(ValueError, 'approved Docker Hub staging'):
            release.plan(document, 'v0.2.0')
        document = bindings(); document['images']['model']['source_commit'] = None
        with self.assertRaisesRegex(ValueError, 'source_commit'):
            release.plan(document, 'v0.2.0')

    def candidate_environment(self):
        return {'GITHUB_REPOSITORY': 'Scrumpis/phytoformer', 'GITHUB_SHA': 'c'*40,
                'GITHUB_RUN_ID': '123', 'GITHUB_RUN_ATTEMPT': '1',
                'PHYTOFORMER_DOCKER_CANDIDATE_APPROVED_SHA': 'c'*40,
                'PHYTOFORMER_DOCKER_STAGING_REPOSITORY': 'scrumpis/private-fixture'}

    def local_candidate(self):
        return {'Id': 'sha256:'+OTHER, 'Os': 'linux', 'Architecture': 'amd64',
                'Config': {'Labels': {'org.opencontainers.image.revision': 'c'*40}}}

    def test_preserve_uploads_the_tested_local_config_without_building(self):
        execute = mock.Mock()
        payload = json.dumps({'config': {'digest': 'sha256:'+OTHER}}).encode()
        with mock.patch.dict(os.environ, self.candidate_environment(), clear=True), \
             mock.patch.object(release, 'source_guard'), mock.patch.object(release, 'private_staging'), \
             mock.patch.object(release.subprocess, 'check_output', return_value=json.dumps(self.local_candidate())), \
             mock.patch.object(release.subprocess, 'run', execute), \
             mock.patch.object(release, 'manifest_digest', side_effect=[None, 'sha256:'+SHA]), \
             mock.patch.object(release, 'registry_manifest', return_value=('sha256:'+SHA, payload)):
            record = release.preserve_candidate('model', 'c'*40)
        self.assertEqual(record['source_ref'], 'docker.io/scrumpis/private-fixture@sha256:'+SHA)
        self.assertEqual(record['source_commit'], 'c'*40)
        self.assertEqual(record['image_config_digest'], 'sha256:'+OTHER)
        self.assertTrue(record['validated'])
        self.assertEqual([call.args[0][1] for call in execute.call_args_list], ['tag', 'push'])
        self.assertIn('candidate-model-'+('c'*40)+'-123-1', execute.call_args_list[0].args[0][-1])

    def test_preserve_requires_explicit_commit_approval_and_private_destination(self):
        env = self.candidate_environment(); env['PHYTOFORMER_DOCKER_CANDIDATE_APPROVED_SHA'] = 'd'*40
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(release, 'source_guard'), \
             mock.patch.object(release.subprocess, 'run') as execute:
            with self.assertRaisesRegex(ValueError, 'owner-approved'):
                release.preserve_candidate('model', 'c'*40)
            execute.assert_not_called()
        for visibility in [False, None]:
            auth = mock.MagicMock(); auth.__enter__.return_value = io.BytesIO(b'{"access_token":"fixture"}')
            metadata = mock.MagicMock(); metadata.__enter__.return_value = io.BytesIO(json.dumps(
                {'namespace': 'scrumpis', 'name': 'private-fixture', 'is_private': visibility}).encode())
            with mock.patch.dict(os.environ, {'DOCKERHUB_USERNAME':'fixture','DOCKERHUB_TOKEN':'fixture'}, clear=True), \
                 mock.patch.object(release.urllib.request, 'urlopen', side_effect=[auth, metadata]):
                with self.assertRaisesRegex(ValueError, 'not verified private'):
                    release.private_staging('scrumpis/private-fixture')

    def test_private_repository_metadata_must_match_the_selected_destination(self):
        auth = mock.MagicMock(); auth.__enter__.return_value = io.BytesIO(b'{"access_token":"fixture"}')
        metadata = mock.MagicMock(); metadata.__enter__.return_value = io.BytesIO(
            b'{"namespace":"scrumpis","name":"private-fixture","is_private":true}')
        with mock.patch.dict(os.environ, {'DOCKERHUB_USERNAME':'fixture','DOCKERHUB_TOKEN':'fixture'}, clear=True), \
             mock.patch.object(release.urllib.request, 'urlopen', side_effect=[auth, metadata]) as request:
            release.private_staging('scrumpis/private-fixture')
            self.assertEqual(request.call_args_list[-1].args[0].get_method(), 'GET')

    def test_preserve_rejects_existing_candidate_tag_and_wrong_image_identity(self):
        with mock.patch.dict(os.environ, self.candidate_environment(), clear=True), \
             mock.patch.object(release, 'source_guard'), mock.patch.object(release, 'private_staging'), \
             mock.patch.object(release.subprocess, 'check_output', return_value=json.dumps(self.local_candidate())), \
             mock.patch.object(release.subprocess, 'run') as execute, \
             mock.patch.object(release, 'manifest_digest', return_value='sha256:'+SHA):
            with self.assertRaisesRegex(ValueError, 'already exists'):
                release.preserve_candidate('model', 'c'*40)
            execute.assert_not_called()
        local = self.local_candidate(); local['Config']['Labels']['org.opencontainers.image.revision'] = 'd'*40
        with mock.patch.dict(os.environ, self.candidate_environment(), clear=True), \
             mock.patch.object(release, 'source_guard'), mock.patch.object(release, 'private_staging'), \
             mock.patch.object(release.subprocess, 'check_output', return_value=json.dumps(local)), \
             mock.patch.object(release.subprocess, 'run') as execute:
            with self.assertRaisesRegex(ValueError, 'identity mismatch'):
                release.preserve_candidate('model', 'c'*40)
            execute.assert_not_called()

    def test_preserve_does_not_approve_changed_registry_config(self):
        with mock.patch.dict(os.environ, self.candidate_environment(), clear=True), \
             mock.patch.object(release, 'source_guard'), mock.patch.object(release, 'private_staging'), \
             mock.patch.object(release.subprocess, 'check_output', return_value=json.dumps(self.local_candidate())), \
             mock.patch.object(release.subprocess, 'run'), \
             mock.patch.object(release, 'manifest_digest', side_effect=[None, 'sha256:'+SHA]), \
             mock.patch.object(release, 'registry_manifest', return_value=('sha256:'+SHA, b'{"config":{"digest":"wrong"}}')):
            with self.assertRaisesRegex(ValueError, 'differs from the tested'):
                release.preserve_candidate('model', 'c'*40)

    def test_release_must_preserve_validated_source_bytes_except_digest_bindings(self):
        rows = release.plan(bindings(), 'v0.2.0')
        with mock.patch.object(release.subprocess, 'run') as command, \
             mock.patch.object(release.subprocess, 'check_output', return_value=''):
            release.source_payload_guard(rows)
            self.assertEqual(command.call_args.args[0][:3], ['git', 'merge-base', '--is-ancestor'])
        with mock.patch.object(release.subprocess, 'run'), \
             mock.patch.object(release.subprocess, 'check_output', return_value='zero_shot/run_zero_shot.py\n'):
            with self.assertRaisesRegex(ValueError, 'differs from validated candidate'):
                release.source_payload_guard(rows)

    def test_real_git_source_check_allows_only_the_reviewed_binding_update(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            def git(*args):
                return subprocess.check_output(['git', '-c', 'user.name=Fixture',
                    '-c', 'user.email=fixture@example.invalid', '-c', 'commit.gpgsign=false',
                    '-c', 'core.hooksPath=/dev/null', *args], cwd=path, text=True).strip()
            git('init', '-q', '--initial-branch=main')
            (path/'containers').mkdir()
            (path/'containers/release-images.json').write_text('{}\n')
            (path/'source.py').write_text('original = True\n')
            git('add', '--', 'containers/release-images.json', 'source.py')
            git('commit', '-q', '-m', 'fixture source')
            source = git('rev-parse', 'HEAD')
            (path/'containers/release-images.json').write_text('{"verified_binding": true}\n')
            git('add', '--', 'containers/release-images.json')
            git('commit', '-q', '-m', 'fixture bindings')
            with mock.patch.object(release, 'ROOT', path):
                release.source_guard(git('rev-parse', 'HEAD'))
                release.source_payload_guard([{'source_commit': source}])
                (path/'untracked.txt').write_text('fixture\n')
                with self.assertRaisesRegex(ValueError, 'clean checkout'):
                    release.source_guard(git('rev-parse', 'HEAD'))
                (path/'untracked.txt').unlink()
                (path/'source.py').write_text('original = False\n')
                git('add', '--', 'source.py')
                git('commit', '-q', '-m', 'fixture source change')
                with self.assertRaisesRegex(ValueError, 'differs from validated candidate'):
                    release.source_payload_guard([{'source_commit': source}])

    def test_registry_manifest_body_must_match_its_header_digest(self):
        payload = b'{"config":{"digest":"fixture"}}'
        checksum = 'sha256:'+hashlib.sha256(payload).hexdigest()
        for raw in [payload, payload+b'altered']:
            auth = mock.MagicMock(); auth.__enter__.return_value = io.BytesIO(b'{"token":"fixture"}')
            response = mock.MagicMock(); response.__enter__.return_value.headers = {'Docker-Content-Digest':checksum}
            response.__enter__.return_value.read.return_value = raw
            with mock.patch.object(release.urllib.request, 'urlopen', side_effect=[auth, response]):
                if raw == payload:
                    self.assertEqual(release.registry_manifest('scrumpis/private-fixture', checksum, body=True), (checksum, payload))
                else:
                    with self.assertRaisesRegex(ValueError, 'bytes do not match'):
                        release.registry_manifest('scrumpis/private-fixture', checksum, body=True)

    def test_build_context_omits_research_payloads_and_keeps_required_notices(self):
        ignore = (ROOT/'.dockerignore').read_text().splitlines()
        self.assertIn('**', ignore)
        for name in ['!LICENSE', '!NOTICE', '!docs/licenses/enformer-pytorch-MIT.txt', '!preprocess/scripts/basenji_data_read.py']:
            self.assertIn(name, ignore)
        self.assertFalse(any(line.startswith('!') and any(word in line for word in ['.pth', '.tfr', '.ttf', 'archive/', 'PRIVATE_QC']) for line in ignore))


if __name__ == '__main__':
    unittest.main()

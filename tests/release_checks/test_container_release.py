"""Offline direct-publication failure tests. Docker and registry mutations are simulated."""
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
release = importlib.util.module_from_spec(spec); spec.loader.exec_module(release)
SHA = 'a'*64
OTHER = 'b'*64
SOURCE_SHA = 'c'*40


def rows():
    return release.plan(json.loads((ROOT/'containers/release-images.json').read_text()),'v0.2.0')


def image(role):
    return {'Id':'sha256:'+SHA,'Os':'linux','Architecture':'amd64',
            'Config':{'Labels':{'org.opencontainers.image.revision':SOURCE_SHA}}}


class RegistryFixture:
    def __init__(self):
        self.tags = {}; self.calls = []
    def inspect(self, repo, tag, body=False):
        record=self.tags.get((repo,tag))
        return (None,None) if record is None else (record['digest'],json.dumps({'config':{'digest':record['config']}}).encode() if body else None)
    def execute(self, command, **kwargs):
        self.calls.append(command)
        if command[1]=='push':
            repo,tag=command[-1].removeprefix('docker.io/').rsplit(':',1)
            self.tags[repo,tag]={'digest':'sha256:'+hashlib.sha256(repo.encode()).hexdigest(),'config':'sha256:'+SHA}
        elif command[1]=='buildx':
            repo,tag=command[-2].removeprefix('docker.io/').rsplit(':',1)
            self.tags[repo,tag]={'digest':command[-1].rsplit('@',1)[1],'config':'sha256:'+SHA}
    def publish(self, local=image, policy=lambda *args:None):
        release.publish(rows(),'v0.2.0',SOURCE_SHA,inspect=self.inspect,local=local,execute=self.execute,policy=policy)


class ContainerReleaseTests(unittest.TestCase):
    def test_repository_binding_structure_is_valid_before_or_after_approval(self):
            document = json.loads((ROOT/'containers/release-images.json').read_text())
            self.assertEqual(set(document['images']), set(release.TARGETS))
            for role, repository in release.TARGETS.items():
                self.assertEqual(document['images'][role]['target_repository'], repository)
                self.assertTrue((ROOT/document['images'][role]['recipe']).is_file())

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

    def test_all_versions_verify_before_any_latest_update(self):
        registry=RegistryFixture();registry.publish()
        pushes=[i for i,c in enumerate(registry.calls) if c[1]=='push']
        aliases=[i for i,c in enumerate(registry.calls) if c[1]=='buildx']
        self.assertEqual(len(pushes),3);self.assertEqual(len(aliases),3)
        self.assertLess(max(pushes),min(aliases))
        for repo in release.TARGETS.values():
            self.assertEqual(registry.tags[repo,'v0.2.0']['digest'],registry.tags[repo,'latest']['digest'])
        self.assertFalse(any('build' in c for c in registry.calls))

    def test_last_image_version_conflict_prevents_all_writes(self):
        registry=RegistryFixture();repo=list(release.TARGETS.values())[-1]
        registry.tags[repo,'v0.2.0']={'digest':'sha256:'+OTHER,'config':'sha256:'+OTHER}
        with self.assertRaisesRegex(ValueError,'refusing overwrite'):registry.publish()
        self.assertEqual(registry.calls,[])

    def test_identical_existing_versions_are_reused_without_push(self):
        registry=RegistryFixture()
        for repo in release.TARGETS.values():
            for tag in ['v0.2.0','latest']:
                registry.tags[repo,tag]={'digest':'sha256:'+OTHER,'config':'sha256:'+SHA}
        registry.publish();self.assertEqual(registry.calls,[])

    def test_version_recheck_catches_a_concurrent_conflict(self):
        registry=RegistryFixture();original=registry.inspect;counts={}
        def inspect(repo,tag,body=False):
            key=(repo,tag);counts[key]=counts.get(key,0)+1
            if tag=='v0.2.0' and counts[key]==2:
                return 'sha256:'+OTHER,json.dumps({'config':{'digest':'sha256:'+OTHER}}).encode()
            return original(repo,tag,body)
        registry.inspect=inspect
        with self.assertRaisesRegex(ValueError,'refusing overwrite'):registry.publish()
        self.assertEqual(registry.calls,[])

    def test_failed_push_never_updates_latest(self):
        registry=RegistryFixture()
        def execute(command,**kwargs):
            registry.calls.append(command)
            if command[1]=='push':raise subprocess.CalledProcessError(1,command)
        registry.execute=execute
        with self.assertRaises(subprocess.CalledProcessError):registry.publish()
        self.assertFalse(any(c[1]=='buildx' for c in registry.calls))

    def test_pushed_manifest_must_match_the_tested_local_config(self):
        registry=RegistryFixture();original=registry.execute
        def execute(command,**kwargs):
            original(command,**kwargs)
            if command[1]=='push':
                for record in registry.tags.values():record['config']='sha256:'+OTHER
        registry.execute=execute
        with self.assertRaisesRegex(ValueError,'different content'):registry.publish()
        self.assertFalse(any(c[1]=='buildx' for c in registry.calls))

    def test_missing_uploaded_manifest_cannot_be_reported_as_success(self):
        registry=RegistryFixture();registry.execute=lambda command,**kwargs:registry.calls.append(command)
        with self.assertRaisesRegex(ValueError,'no verified registry manifest'):registry.publish()
        self.assertFalse(any(c[1]=='buildx' for c in registry.calls))

    def test_platform_or_source_mismatch_prevents_every_write(self):
        for field in ['platform','source']:
            registry=RegistryFixture()
            def wrong(role):
                value=image(role)
                if field=='platform':value['Architecture']='arm64'
                else:value['Config']['Labels']['org.opencontainers.image.revision']='d'*40
                return value
            with self.assertRaisesRegex(ValueError,'identity mismatch'):registry.publish(local=wrong)
            self.assertEqual(registry.calls,[])

    def test_real_registry_policy_must_protect_versions_and_allow_latest(self):
        release.version_policy({'immutable_tags_settings':{'enabled':True,'rules':['^v[0-9]+\\.[0-9]+\\.[0-9]+$']}},'v0.2.0')
        for settings in [{},{'enabled':False,'rules':['^v.*']},{'enabled':True,'rules':[]},{'enabled':True,'rules':['.*']}]:
            with self.assertRaisesRegex(ValueError,'immutable'):
                release.version_policy({'immutable_tags_settings':settings},'v0.2.0')
        registry=RegistryFixture()
        def denied(*args):raise ValueError('Registry protection unavailable')
        with self.assertRaisesRegex(ValueError,'protection'):registry.publish(policy=denied)
        self.assertEqual(registry.calls,[])

    def test_publication_requires_manual_dispatch_and_exact_version_ref(self):
        env={'GITHUB_REPOSITORY':'Scrumpis/phytoformer','GITHUB_REF':'refs/tags/v0.2.0','GITHUB_EVENT_NAME':'workflow_dispatch'}
        release.publication_guard('v0.2.0',SOURCE_SHA,env)
        for key in env:
            changed=dict(env);changed[key]='wrong'
            with self.assertRaises(ValueError):release.publication_guard('v0.2.0',SOURCE_SHA,changed)
        with self.assertRaises(ValueError):release.publication_guard('v0.2.0','short',env)

    def test_future_version_requires_matching_source_metadata(self):
        document=json.loads((ROOT/'containers/release-images.json').read_text())
        with self.assertRaisesRegex(ValueError,'Version must match'):release.plan(document,'v0.2.1')
        self.assertNotIn('staging_repository',document)
        for row in document['images'].values():self.assertNotIn('source_ref',row)


if __name__ == '__main__':
    unittest.main()
